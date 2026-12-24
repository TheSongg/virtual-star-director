#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build independent per-shot ComfyUI MiniMax H3 workflows and an exact overlap merge plan.

The standard and low-VRAM ComfyUI graph templates are bundled in this Skill's
assets/templates directory. A manifest contains the final prompt for each approved
storyboard shot and uploaded media metadata.
"""
from __future__ import annotations

import argparse
import copy
import json
import math
import re
import sys
import shutil
from pathlib import Path
from typing import Any

FPS_DEFAULT = 24
OVERLAP_SECONDS = 0.5
OVERLAP_FRAMES = 12  # 0.5 seconds at the fixed 24 fps.
H3_FRAME_BASE = 5
H3_FRAME_STEP = 17
MIN_H3_SHOT_FRAMES = 107  # First H3-valid duration at or above 4 seconds.
MAX_H3_SHOT_FRAMES = 345  # Last H3-valid duration at or below 15 seconds.
MAX_IMAGES_PER_SEGMENT = 9
MAX_AUDIOS_PER_SEGMENT = 3


def slugify(value: str) -> str:
    slug = re.sub(r"[^A-Za-z0-9._-]+", "-", value.strip()).strip("-._")
    return slug or "mv-project"


def seconds(value: Any) -> float:
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip()
    if not text:
        raise ValueError("Empty time value.")
    if re.fullmatch(r"\d+(?:\.\d+)?", text):
        return float(text)
    parts = text.split(":")
    if len(parts) == 2:
        minutes, sec = parts
        return int(minutes) * 60 + float(sec)
    if len(parts) == 3:
        hours, minutes, sec = parts
        return int(hours) * 3600 + int(minutes) * 60 + float(sec)
    raise ValueError(f"Unsupported time value: {value!r}. Use seconds, MM:SS.mmm, or HH:MM:SS.mmm.")


def normalize_assets(raw_assets: Any, kind: str) -> list[dict[str, Any]]:
    if raw_assets is None:
        return []
    if not isinstance(raw_assets, list):
        raise ValueError(f"'{kind}' must be a JSON array.")
    normalized = []
    seen = set()
    for index, raw in enumerate(raw_assets, start=1):
        if not isinstance(raw, dict):
            raise ValueError(f"{kind}[{index - 1}] must be an object.")
        asset = dict(raw)
        asset_id = str(asset.get("id") or f"{kind[:-1]}-{index:03d}")
        file_path = str(asset.get("file") or "").strip()
        if not file_path:
            raise ValueError(f"{kind}[{index - 1}] is missing 'file'. Use a path relative to ComfyUI/input.")
        normalized_path = file_path.replace("\\", "/")
        if normalized_path.startswith("/") or re.match(r"^[A-Za-z]:", normalized_path) or ".." in Path(normalized_path).parts:
            raise ValueError(f"{kind}[{index - 1}] file must be a safe path relative to ComfyUI/input.")
        if asset_id in seen:
            raise ValueError(f"Duplicate {kind} asset id: {asset_id}")
        seen.add(asset_id)
        asset["id"] = asset_id
        asset.setdefault("name", Path(file_path).name)
        asset["file"] = normalized_path
        normalized.append(asset)
    return normalized


def aligned_h3_frames_at_least(requested_frames: int) -> int:
    """Round a requested clip length up to MiniMax H3's 5 + 17*n frame grid."""
    requested = max(H3_FRAME_BASE, int(requested_frames))
    n = max(0, math.ceil((requested - H3_FRAME_BASE) / H3_FRAME_STEP))
    return H3_FRAME_BASE + H3_FRAME_STEP * n


def frame_timecode(frame: int, fps: int) -> str:
    """Format an absolute source-frame position as HH:MM:SS.mmm."""
    milliseconds = round(frame * 1000 / fps)
    hours, remainder = divmod(milliseconds, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    whole_seconds, millis = divmod(remainder, 1000)
    return f"{hours:02d}:{minutes:02d}:{whole_seconds:02d}.{millis:03d}"


def overlap_prompt_instruction(shot: dict[str, Any], index: int,
                               shot_count: int, fps: int) -> str:
    """Describe exact absolute shared source-time intervals for this shot."""
    lines = [
        f"Render this entire clip at exactly {fps} FPS. Use zero-based source frame indices "
        "and start-inclusive/end-exclusive time intervals."
    ]
    if index > 0:
        start = shot["startFrame"]
        end = start + OVERLAP_FRAMES
        lines.append(
            f"Incoming shared overlap: [{frame_timecode(start, fps)}, {frame_timecode(end, fps)}) "
            f"(source frames {start}–{end}, {OVERLAP_FRAMES} frames / {OVERLAP_SECONDS:.3f}s). "
            "This is exactly the same source-time interval as the previous clip's outgoing overlap. "
            "Continue the same action and audio phase; these first 12 frames are removed from this "
            "clip during final assembly."
        )
    else:
        lines.append("There is no incoming overlap; this first clip begins at source frame 0.")
    if index < shot_count - 1:
        end = shot["endFrame"]
        start = end - OVERLAP_FRAMES
        lines.append(
            f"Outgoing shared overlap: [{frame_timecode(start, fps)}, {frame_timecode(end, fps)}) "
            f"(source frames {start}–{end}, {OVERLAP_FRAMES} frames / {OVERLAP_SECONDS:.3f}s). "
            "The next clip must begin at this exact source frame interval. Preserve the same pose, "
            "action phase, gaze, prop state, environment, lighting, camera direction and audio phase. "
            "Keep these final 12 frames in this clip; the duplicate incoming copy is removed from "
            "the next clip."
        )
    else:
        lines.append(
            "There is no outgoing overlap; the final clip is trimmed at the confirmed song-end frame."
        )
    return " ".join(lines)


def normalize_shots(raw_shots: Any, fps: int, all_image_ids: list[str],
                    all_audio_ids: list[str], target_frames: int) -> list[dict[str, Any]]:
    if not isinstance(raw_shots, list) or not raw_shots:
        raise ValueError("'shots' must be a non-empty array.")
    result = []
    previous_end = 0
    for index, raw in enumerate(raw_shots, start=1):
        if not isinstance(raw, dict):
            raise ValueError(f"shots[{index - 1}] must be an object.")
        shot_id = str(raw.get("id") or f"S{index:02d}")
        if not re.fullmatch(r"[A-Za-z0-9_-]+", shot_id):
            raise ValueError(f"Invalid shot id {shot_id!r}; use letters, numbers, underscores, or hyphens.")
        prompt = str(raw.get("prompt") or raw.get("final_prompt") or raw.get("video_prompt") or "").strip()
        if not prompt:
            raise ValueError(f"{shot_id} has no final prompt.")
        if prompt.count("{{OVERLAP_HANDLE_INSTRUCTION}}") != 1:
            raise ValueError(
                f"{shot_id} prompt must contain {{OVERLAP_HANDLE_INSTRUCTION}} exactly once; "
                "the builder replaces it with exact absolute overlap timecodes and frame ranges."
            )

        if "startFrame" in raw:
            start_frame = int(raw["startFrame"])
        elif "start" in raw:
            start_frame = round(seconds(raw["start"]) * fps)
        else:
            start_frame = 0 if index == 1 else previous_end - OVERLAP_FRAMES

        if "duration" in raw:
            requested_frames = round(float(raw["duration"]) * fps)
        elif "endFrame" in raw:
            requested_frames = int(raw["endFrame"]) - start_frame
        elif "end" in raw:
            requested_frames = round(seconds(raw["end"]) * fps) - start_frame
        else:
            raise ValueError(f"{shot_id} needs 'end', 'duration', or startFrame/endFrame.")

        if index == len(raw_shots):
            requested_frames = max(requested_frames, target_frames - start_frame)
        generated_frames = aligned_h3_frames_at_least(requested_frames)
        if generated_frames < MIN_H3_SHOT_FRAMES or generated_frames > MAX_H3_SHOT_FRAMES:
            raise ValueError(
                f"{shot_id} aligns to {generated_frames} frames ({generated_frames / fps:.3f}s). "
                f"H3-valid clip lengths within the 4–15 second project limit are "
                f"{MIN_H3_SHOT_FRAMES}–{MAX_H3_SHOT_FRAMES} frames."
            )

        if start_frame < 0:
            raise ValueError(f"{shot_id} has a negative source start frame.")
        if index == 1 and start_frame != 0:
            raise ValueError("The first shot must start at source frame 0.")
        if index > 1:
            expected_start = previous_end - OVERLAP_FRAMES
            if start_frame != expected_start:
                actual_overlap = (previous_end - start_frame) / fps
                raise ValueError(
                    f"{shot_id} must start exactly {OVERLAP_SECONDS:.3f}s "
                    f"({OVERLAP_FRAMES} frames) before the previous generated clip ends. "
                    f"Expected frame {expected_start}, received {start_frame} "
                    f"(actual overlap {actual_overlap:.3f}s)."
                )

        image_ids = raw.get("image_ids", all_image_ids)
        audio_ids = raw.get("audio_ids", all_audio_ids)
        if not isinstance(image_ids, list) or not isinstance(audio_ids, list):
            raise ValueError(f"{shot_id}: image_ids and audio_ids must be arrays.")
        image_ids = [str(x) for x in image_ids]
        audio_ids = [str(x) for x in audio_ids]
        unknown_images = sorted(set(image_ids) - set(all_image_ids))
        unknown_audios = sorted(set(audio_ids) - set(all_audio_ids))
        if unknown_images or unknown_audios:
            raise ValueError(f"{shot_id} references unknown media ids: images={unknown_images}, audios={unknown_audios}.")
        if len(image_ids) > MAX_IMAGES_PER_SEGMENT:
            raise ValueError(f"{shot_id} assigns {len(image_ids)} images; TimelineDirector supports at most {MAX_IMAGES_PER_SEGMENT} per segment.")
        if len(audio_ids) > MAX_AUDIOS_PER_SEGMENT:
            raise ValueError(f"{shot_id} assigns {len(audio_ids)} audios; TimelineDirector supports at most {MAX_AUDIOS_PER_SEGMENT} per segment.")

        end_frame = start_frame + generated_frames
        result.append({
            "id": shot_id,
            "startFrame": start_frame,
            "endFrame": end_frame,
            "duration": generated_frames / fps,
            "generated_frames": generated_frames,
            "requested_frames": requested_frames,
            "overlap_with_previous_frames": OVERLAP_FRAMES if index > 1 else 0,
            "overlap_with_next_frames": OVERLAP_FRAMES if index < len(raw_shots) else 0,
            "prompt": prompt,
            "images": image_ids,
            "audios": audio_ids,
            "metadata": {
                key: value for key, value in raw.items()
                if key not in {
                    "id", "prompt", "final_prompt", "video_prompt",
                    "start", "end", "duration", "startFrame", "endFrame",
                    "image_ids", "audio_ids",
                }
            },
        })
        previous_end = end_frame
    for index, shot in enumerate(result):
        instruction = overlap_prompt_instruction(shot, index, len(result), fps)
        shot["prompt"] = shot["prompt"].replace("{{OVERLAP_HANDLE_INSTRUCTION}}", instruction)
        shot["incoming_overlap_start_frame"] = shot["startFrame"] if index > 0 else None
        shot["incoming_overlap_end_frame"] = shot["startFrame"] + OVERLAP_FRAMES if index > 0 else None
        shot["outgoing_overlap_start_frame"] = shot["endFrame"] - OVERLAP_FRAMES if index < len(result) - 1 else None
        shot["outgoing_overlap_end_frame"] = shot["endFrame"] if index < len(result) - 1 else None
    if previous_end < target_frames:
        raise ValueError(
            f"Generated clips cover {previous_end} frames, shorter than the requested "
            f"song duration of {target_frames} frames. Increase the final shot duration."
        )
    return result


def build_single_shot_workflow(template_workflow: dict[str, Any], shot: dict[str, Any],
                               images: list[dict[str, Any]],
                               audios: list[dict[str, Any]], fps: int) -> dict[str, Any]:
    """Create an independent H3 workflow for one shot, without native H3 overlap."""
    workflow = copy.deepcopy(template_workflow)
    planner = next((node for node in workflow.get("nodes", [])
                    if node.get("type") == "MiniMaxH3TimelinePlanner"), None)
    if planner is None:
        raise ValueError("The template does not contain a MiniMaxH3TimelinePlanner node.")
    widgets = planner.get("widgets_values")
    if not isinstance(widgets, list) or len(widgets) < 4:
        raise ValueError("Planner node widgets_values does not match the expected mv.json layout.")

    image_by_id = {asset["id"]: asset for asset in images}
    audio_by_id = {asset["id"]: asset for asset in audios}
    shot_images = [copy.deepcopy(image_by_id[key]) for key in shot["images"]]
    shot_audios = []
    for key in shot["audios"]:
        asset = copy.deepcopy(audio_by_id[key])
        asset["trimStart"] = float(asset.get("trimStart") or 0.0) + shot["startFrame"] / fps
        asset["duration"] = shot["duration"]
        shot_audios.append(asset)

    timeline = json.loads(widgets[3])
    timeline["fps"] = fps
    timeline["globalPrompt"] = shot["prompt"]
    timeline["images"] = shot_images
    timeline["audios"] = shot_audios
    timeline["selection"] = {"start": 0.0, "duration": shot["duration"]}
    timeline["segmentConfig"] = {
        **(timeline.get("segmentConfig") or {}),
        "count": 0,
        "mode": "timeline",
        "activeIndex": 0,
        "segments": [],
    }
    widgets[2] = shot["duration"]
    widgets[3] = json.dumps(timeline, ensure_ascii=False, separators=(",", ":"))
    planner["widgets_values"] = widgets
    named = planner.setdefault("widgets_values_named", {})
    named["generation_seconds"] = shot["duration"]
    named["timeline_data"] = widgets[3]
    return workflow


def main() -> int:
    parser = argparse.ArgumentParser(description="Build a ComfyUI H3 workflow and per-shot project documents.")
    parser.add_argument("--manifest", required=True, help="Storyboard/project manifest JSON.")
    parser.add_argument(
        "--template", default="",
        help="Workflow template: bundled standard (default), 'low-vram', or a path to a JSON template."
    )
    parser.add_argument("--out-root", default="projects", help="Output directory for project folders (default: ./projects).")
    parser.add_argument("--force", action="store_true", help="Replace an existing project folder.")
    args = parser.parse_args()

    manifest_path = Path(args.manifest).expanduser().resolve()
    if not manifest_path.is_file():
        raise FileNotFoundError(f"Manifest not found: {manifest_path}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    skill_root = Path(__file__).resolve().parents[1]
    bundled_templates = skill_root / "assets" / "templates"
    if not args.template or args.template == "standard":
        template_path = bundled_templates / "mv.json"
    elif args.template == "low-vram":
        template_path = bundled_templates / "mv_low_vram.json"
    else:
        template_path = Path(args.template).expanduser().resolve()
    if not template_path.is_file():
        raise FileNotFoundError(f"Workflow template not found: {template_path}")
    workflow = json.loads(template_path.read_text(encoding="utf-8"))

    project_name = str(manifest.get("project_name") or "").strip()
    if not project_name:
        raise ValueError("Manifest must contain 'project_name'.")
    fps = int(manifest.get("fps", FPS_DEFAULT))
    if fps != FPS_DEFAULT:
        raise ValueError(f"This MiniMax H3 template is configured for {FPS_DEFAULT} fps; received {fps}.")

    images = normalize_assets(manifest.get("images", []), "images")
    audios = normalize_assets(manifest.get("audios", []), "audios")
    audio_duration = manifest.get("audio_duration") or manifest.get("duration")
    if audio_duration is None:
        raise ValueError("Manifest must include audio_duration (seconds, MM:SS, or HH:MM:SS.mmm).")
    target_frames = round(seconds(audio_duration) * fps)
    if target_frames <= 0:
        raise ValueError("audio_duration must be greater than zero.")
    shots = normalize_shots(manifest.get("shots"), fps,
                            [x["id"] for x in images], [x["id"] for x in audios], target_frames)
    generated_output_frames = shots[-1]["endFrame"]
    final_tail_trim_frames = generated_output_frames - target_frames
    if len(shots) > 1:
        last_unique_frames = shots[-1]["generated_frames"] - OVERLAP_FRAMES - final_tail_trim_frames
        if last_unique_frames < MIN_H3_SHOT_FRAMES - OVERLAP_FRAMES:
            raise ValueError(
                "The final shot would retain less than 4 seconds of unique content after "
                "the 12-frame overlap and song-end trim. Merge its story beat into the previous shot."
            )
    expected_output_frames = target_frames



    out_root = Path(args.out_root).expanduser().resolve()
    project_dir = out_root / slugify(project_name)
    if project_dir.exists():
        if not args.force:
            raise FileExistsError(f"Project folder already exists: {project_dir}. Use --force to replace it.")
        shutil.rmtree(project_dir)

    shot_dir = project_dir / "shots"
    shot_dir.mkdir(parents=True, exist_ok=True)

    merge_plan = {
        "fps": FPS_DEFAULT,
        "overlap_seconds": OVERLAP_SECONDS,
        "overlap_frames": OVERLAP_FRAMES,
        "merge_policy": "Keep the first shot in full; trim exactly 12 leading frames from every subsequent shot; concatenate without crossfade or speed change.",
        "expected_output_frames": expected_output_frames,
        "expected_output_duration_seconds": expected_output_frames / FPS_DEFAULT,
        "generated_output_frames_before_final_trim": generated_output_frames,
        "final_tail_trim_frames": final_tail_trim_frames,
        "shots": [
            {
                "id": shot["id"],
                "generated_frames": shot["generated_frames"],
                "trim_start_frames": 0 if index == 0 else OVERLAP_FRAMES,
                "trim_end_frames": final_tail_trim_frames if index == len(shots) - 1 else 0,
                "kept_frames": shot["generated_frames"] - (0 if index == 0 else OVERLAP_FRAMES) - (final_tail_trim_frames if index == len(shots) - 1 else 0),
                "source_start_frame": shot["startFrame"],
                "source_end_frame_exclusive": shot["endFrame"],
            }
            for index, shot in enumerate(shots)
        ],
    }
    (project_dir / "merge_plan.json").write_text(
        json.dumps(merge_plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (project_dir / "project_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    merge_script_source = Path(__file__).resolve().parent / "merge_overlapped_shots.py"
    if not merge_script_source.is_file():
        raise FileNotFoundError(f"Merge helper script not found: {merge_script_source}")
    project_scripts_dir = project_dir / "scripts"
    project_scripts_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(merge_script_source, project_scripts_dir / merge_script_source.name)

    workflows_dir = project_dir / "workflows"
    workflows_dir.mkdir(parents=True, exist_ok=True)
    generated_workflows = []
    for shot in shots:
        shot_workflow = build_single_shot_workflow(workflow, shot, images, audios, fps)
        workflow_path = workflows_dir / f"{shot['id']}.json"
        workflow_path.write_text(
            json.dumps(shot_workflow, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        generated_workflows.append(shot_workflow)

    (project_dir / "workflow.json").write_text(
        json.dumps(generated_workflows[0], ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    for shot in shots:
        start = shot["startFrame"] / fps
        end = shot["endFrame"] / fps
        duration = shot["duration"]
        image_by_id = {asset["id"]: asset for asset in images}
        audio_by_id = {asset["id"]: asset for asset in audios}
        image_map = [
            f"- <Picture {i}>: {asset_id} ({image_by_id[asset_id].get('name') or image_by_id[asset_id]['file']})"
            for i, asset_id in enumerate(shot["images"], start=1)
        ]
        audio_map = [
            f"- <Audio {i}>: {asset_id} ({audio_by_id[asset_id].get('name') or audio_by_id[asset_id]['file']})"
            for i, asset_id in enumerate(shot["audios"], start=1)
        ]
        metadata_sections = []
        for key, value in shot["metadata"].items():
            heading = str(key).replace("_", " ").strip().title()
            body = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, indent=2)
            metadata_sections.append(f"## {heading}\n\n{body}\n")
        metadata_text = ("\n".join(metadata_sections) + "\n") if metadata_sections else ""
        doc = (
            f"# {shot['id']}\n\n"
            f"- Source audio start: {start:.3f}s (frame {shot['startFrame']})\n"
            f"- Generated clip end: {end:.3f}s (exclusive, source frame {shot['endFrame']})\n"
            f"- H3-aligned generated duration: {duration:.3f}s ({shot['generated_frames']} frames)\n"
            f"- Incoming overlap to trim: {shot['overlap_with_previous_frames']} frames"
            + (f" ({frame_timecode(shot['incoming_overlap_start_frame'], fps)}–{frame_timecode(shot['incoming_overlap_end_frame'], fps)}, "
               f"source frames [{shot['incoming_overlap_start_frame']}, {shot['incoming_overlap_end_frame']})"
               if shot["incoming_overlap_start_frame"] is not None else " (none; first clip)")
            + "\\n"
            + f"- Outgoing shared handle: {shot['overlap_with_next_frames']} frames"
            + (f" ({frame_timecode(shot['outgoing_overlap_start_frame'], fps)}–{frame_timecode(shot['outgoing_overlap_end_frame'], fps)}, "
               f"source frames [{shot['outgoing_overlap_start_frame']}, {shot['outgoing_overlap_end_frame']})"
               if shot["outgoing_overlap_start_frame"] is not None else " (none; last clip)")
            + "\\n"
            + f"- Workflow: workflows/{shot['id']}.json\\n\\n"
            "## Image reference mapping\n\n"
            f"{chr(10).join(image_map) if image_map else '- None'}\n\n"
            "## Audio reference mapping\n\n"
            f"{chr(10).join(audio_map) if audio_map else '- None'}\n\n"
            f"{metadata_text}"
            "## Final video-generation prompt\n\n"
            f"{shot['prompt']}\n"
        )
        (shot_dir / f"{shot['id']}.md").write_text(doc, encoding="utf-8")

    summary = [
        f"# {project_name}",
        "",
        f"- Shots: {len(shots)}",
        f"- Frame rate: {fps} fps (fixed)",
        f"- Adjacent-shot overlap: {OVERLAP_SECONDS:.3f}s ({OVERLAP_FRAMES} frames)",
        f"- Final merged duration: {expected_output_frames / fps:.3f}s",
        f"- Generated duration before final tail trim: {generated_output_frames / fps:.3f}s",
        f"- Final tail trim: {final_tail_trim_frames} frames",
        f"- Merge plan: merge_plan.json",
        f"- Images: {len(images)}",
        f"- Audios: {len(audios)}",
        "- First-shot workflow shortcut: workflow.json",
        "- Independent workflows: workflows/",
        "- Shot documents: shots/",
        "- Run from this project directory: python scripts/merge_overlapped_shots.py --plan merge_plan.json --clips <S01.mp4> <S02.mp4> ... --audio <full-song-audio.wav> --output final.mp4",
        "",
        "All referenced media files must exist under the ComfyUI input directory at the relative paths recorded in project_manifest.json.",
        "",
    ]
    (project_dir / "README.md").write_text("\n".join(summary), encoding="utf-8")
    print(f"Created project: {project_dir}")
    print(f"Workflow: {project_dir / 'workflow.json'}")
    print(f"Shot documents: {len(shots)}")
    print(f"Adjacent-shot overlap: {OVERLAP_SECONDS:.3f}s ({OVERLAP_FRAMES} frames)")
    print(f"Final merged duration: {expected_output_frames / fps:.3f}s")
    print(f"Merge plan: {project_dir / 'merge_plan.json'}")
    print(f"Associated references per shot by default: {len(images)} image(s), {len(audios)} audio(s)")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, FileNotFoundError, FileExistsError, KeyError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
