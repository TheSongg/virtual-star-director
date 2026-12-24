# -*- coding: utf-8 -*-
"""Legacy beat-to-prompt utility (not yet migrated to the official Ref2VA schema).

The bundled prompt templates now require the official six-section Ref2VA structure.
This legacy cast/beats schema cannot populate all Ref2VA reference and retention fields.
It therefore refuses to emit incomplete prompts rather than leaving unresolved placeholders.

用法：
  python gen_mv_prompts.py --cast cast.json --beats beats.json --out ../prompts
  python gen_mv_prompts.py --cast cast.json --beats beats.json \
      --segments segments.json --template template.txt --prefix mv_prompt
  python gen_mv_prompts.py --cast cast.json --beats beats.json \
      --relay-part 4 --relay-total 4          # 接力续拍：注入 CONTINUITY 条款

规则：
- 段长优先取 beats.json 里的 duration，其次取 segments.json 的真实时长，最后用各拍 dur 之和。
- beats 的 dur 之和与段长不一致时，按比例缩放，最后一拍精确收在段长上。
- 第 2 拍起自动加 HARD CUT.；vocals=false 自动注入 no_vocal 条款。
- cast 里 mic_law=false 才不注入 MIC LAW（默认注入）；没有 references 正文时自动删掉空段。
"""
import argparse
import json
import re
from pathlib import Path

NO_VOCAL = """no_vocal:
THIS SEGMENT CARRIES NO SINGING AT ALL. {singer} never sings here and never mouths anything: her lips stay
softly closed and pressed together, her jaw stays still, no teeth are shown, there is no lip-sync, no word
shaping and no parted lips in any single frame of this segment. She only listens, breathes quietly and stays
still, the handheld microphone held low and unused.
"""

MIC_LAW = """MIC LAW: she sings into a hand-held microphone the whole segment — the mic is always gripped in her own hand with its head one hand-width from her mouth, angled toward her lips every time she sings. There is no microphone stand, no boom arm, no clip and no floating mic anywhere in frame; the mic is never set down, never passed to anyone, never lying on the floor or on an instrument, and it stays in the same hand in every shot."""

CONTINUITY_FIRST = """CONTINUITY: this is part 1 of {total} of ONE continuous live take, the opening of the relay. The take starts already inside the performance: no establishment, no arrival, no walk-on, no time jump, and the band is already playing when the first frame appears."""

CONTINUITY_NEXT = """CONTINUITY: this is part {part} of {total} of ONE continuous live take, generated right after part {prev}. The first frame continues part {prev}'s last frame — same subject, same wardrobe, same venue, same beam direction and same haze, and she is already singing when the first frame appears. No reset, no re-introduction, no new establishing shot, no time jump."""

STORYBOARD = """STORYBOARD REFERENCE: a 2x2 storyboard layout is used ONLY as a shot plan. Read its four panels as four shots in the order top-left, top-right, bottom-left, bottom-right, and follow the time slots below exactly. Use it only for shot size, subject and pose: ignore and override any venue, stage structure, {screen}, crowd or instrument that appears in it. Never render the grid, the white border, the gutters or any multi-panel collage: every shot is one full-frame single image, no split screen, no panel edges."""

DEFAULTS = {
    "LEAD_POSITION": "center stage",
    "SCREEN_OBJECT": "LED wall",
    "FIRST_FRAME_FRAMING": "a chest-up close-up of the singer's face",
    "SOUNDSCAPE": "Live band instrumental ambience, big-room reverb.",
    "MUSIC_NOTE": "Club four-on-the-floor groove under the vocal.",
    "SUBJECT_IN_FRAME": "the singer",
    "POSITION_MAP": "guitar camera-left, bass camera-right, drums behind, singer center",
    "LIGHTING_NOTE": "Hard rock arena lighting with DJ-club strobe hits on the downbeat.",
}


def band_defs(cast):
    return "\n".join(f"<{m['id']}> is the {m['role']}: {m['desc']}" for m in cast.get("band", []))


def position_map(cast):
    parts = [m["position"] for m in cast.get("band", []) if m.get("position")]
    parts.append(f"{cast['lead'].get('role', 'singer')} center")
    return ", ".join(parts)


def reference_rules(cast):
    refs = cast.get("references", {})
    return "\n".join(refs[k].strip() for k in ("lead", "band", "venue", "storyboard") if refs.get(k))


def retention_lines(cast):
    keep = cast.get("retention") or [f"{m['id']}: fully_preserved - {m.get('keep', 'face, hair, wardrobe')}"
                                     for m in [cast["lead"]] + cast.get("band", [])]
    return "\n".join(keep)


def segment_duration(seg, seg_meta):
    if seg.get("duration"):
        return float(seg["duration"])
    if seg_meta:
        return float(seg_meta)
    return sum(float(b.get("dur", 0)) for b in seg["beats"])


def build_beats(seg, total):
    beats = seg["beats"]
    raw = sum(float(b.get("dur", 0)) for b in beats) or total
    scale = total / raw
    lines, t = [], 0.0
    for i, b in enumerate(beats):
        dur = float(b.get("dur", 0)) * scale
        a, z = t, (total if i == len(beats) - 1 else t + dur)
        text = b["text"].strip()
        lead = "" if i == 0 else "HARD CUT. "
        a_str = "00.00" if i == 0 else f"{a:.2f}"
        lines.append(f"[{a_str}-{z:.2f}] {lead}{text}")
        t += dur
    return "\n".join(lines)


def validate_segment_duration(seg, seg_meta=None):
    """Each generated clip/storyboard shot must be between 4 and 15 seconds."""
    total = segment_duration(seg, seg_meta)
    if not 4.0 <= total <= 15.0:
        raise ValueError(
            f"segment index={seg.get('index')} duration={total:.2f}s is outside "
            "the allowed 4–15 second range"
        )
    if not seg.get("beats"):
        raise ValueError(f"segment index={seg.get('index')} has no beats")
    for beat_index, beat in enumerate(seg["beats"], start=1):
        dur = float(beat.get("dur", 0))
        if dur <= 0:
            raise ValueError(
                f"segment index={seg.get('index')} beat {beat_index} "
                "must have a positive dur"
            )


def render(tpl, cast, seg, seg_meta, args):
    lead = cast["lead"]
    singer_id = f"<{lead['id']}>"
    band_ids = ", ".join(f"<{m['id']}>" for m in cast.get("band", [])) or "no one else"
    vocals = seg.get("vocals", True)
    total = segment_duration(seg, seg_meta)

    continuity = ""
    if args.relay_part and args.relay_total:
        if args.relay_part == 1:
            continuity = CONTINUITY_FIRST.format(total=args.relay_total)
        else:
            continuity = CONTINUITY_NEXT.format(part=args.relay_part, total=args.relay_total,
                                                prev=args.relay_part - 1)

    storyboard = ""
    if cast.get("references", {}).get("storyboard"):
        storyboard = STORYBOARD.format(screen=DEFAULTS["SCREEN_OBJECT"])

    vals = dict(DEFAULTS)
    vals.update({
        "LEAD_DESC": lead["desc"],
        "LEAD_POSITION": lead.get("position", DEFAULTS["LEAD_POSITION"]),
        "BAND_DEFS": band_defs(cast),
        "VENUE_DESC": cast["venue"]["desc"],
        "SEG_TYPE": seg.get("type", "LEAD VOCAL SEGMENT"),
        "SEG_SUMMARY": seg.get("summary", ""),
        "REFERENCE_RULES": reference_rules(cast),
        "RETENTION_LINES": retention_lines(cast),
        "SINGER_ID": singer_id,
        "BAND_IDS": band_ids,
        "POSITION_MAP": position_map(cast),
        "NO_VOCAL_BLOCK": "" if vocals else NO_VOCAL.format(singer=lead["id"]),
        "CONTINUITY": continuity,
        "MIC_LAW": MIC_LAW if (cast.get("mic_law", True) and vocals) else "",
        "LIGHTING_NOTE": cast.get("lighting") or DEFAULTS["LIGHTING_NOTE"],
        "SCREEN_OBJECT": cast.get("screen_object", DEFAULTS["SCREEN_OBJECT"]),
        "SUBJECT_IN_FRAME": cast.get("subject_in_frame", DEFAULTS["SUBJECT_IN_FRAME"]),
        "FIRST_FRAME_FRAMING": seg.get("first_frame") or cast.get("first_frame") or DEFAULTS["FIRST_FRAME_FRAMING"],
        "SOUNDSCAPE": seg.get("soundscape") or DEFAULTS["SOUNDSCAPE"],
        "MUSIC_NOTE": seg.get("music") or DEFAULTS["MUSIC_NOTE"],
        "STORYBOARD_LINE": storyboard,
        "BEATS": build_beats(seg, total),
    })

    out = tpl
    for k, v in vals.items():
        out = out.replace("{{%s}}" % k, str(v))
    unresolved = sorted(set(re.findall(r"\{\{([A-Z0-9_]+)\}\}", out)))
    if unresolved:
        raise ValueError(
            "This legacy generator is not compatible with the official Ref2VA prompt templates. "
            "Unfilled fields: " + ", ".join(unresolved) + ". "
            "Use the virtual-star-director Skill workflow to compose and validate Ref2VA prompts; "
            "do not use this script to export incomplete H3 prompts."
        )
    out = re.sub(r"\n{3,}", "\n\n", out)
    return out.strip() + "\n"


def main():
    ap = argparse.ArgumentParser(description="演唱会 MV 提示词生成器（H3）")
    ap.add_argument("--cast", required=True, help="人物/场景/参考图口径")
    ap.add_argument("--beats", required=True, help="分段与每拍描述")
    ap.add_argument("--segments", default="", help="音频分段 json（可选，提供真实段长）")
    here = Path(__file__).resolve().parent.parent
    ap.add_argument("--template", default=str(here / "assets" / "mv_prompt_template.txt"))
    ap.add_argument("--out", required=True)
    ap.add_argument("--prefix", default="mv_prompt")
    ap.add_argument("--relay-part", type=int, default=0, help="接力第几段（1 起）")
    ap.add_argument("--relay-total", type=int, default=0, help="接力总段数")
    a = ap.parse_args()

    cast = json.loads(Path(a.cast).read_text(encoding="utf-8"))
    beats = json.loads(Path(a.beats).read_text(encoding="utf-8"))["segments"]
    seg_meta = {}
    if a.segments:
        seg_meta = {c["index"]: c["duration_sec"]
                    for c in json.loads(Path(a.segments).read_text(encoding="utf-8"))["clips"]}
    tpl = Path(a.template).read_text(encoding="utf-8")

    out_dir = Path(a.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    for seg in beats:
        idx = int(seg["index"])
        validate_segment_duration(seg, seg_meta.get(idx))
        text = render(tpl, cast, seg, seg_meta.get(idx), a)
        p = out_dir / f"{a.prefix}_{idx:02d}.txt"
        p.write_text(text, encoding="utf-8")
        beats_n = len(seg["beats"])
        total = segment_duration(seg, seg_meta.get(idx))
        print(f"written {p.name}  beats={beats_n}  dur={total:.2f}s  vocals={seg.get('vocals', True)}")


if __name__ == "__main__":
    main()
