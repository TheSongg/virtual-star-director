#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Unit tests for fixed-24-FPS H3 overlap planning."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

import build_h3_workflow as builder  # noqa: E402


PROMPT = "detailed_description: {{OVERLAP_HANDLE_INSTRUCTION}}"


class OverlapPlanningTests(unittest.TestCase):
    def test_h3_alignment_uses_5_plus_17_frame_grid(self) -> None:
        self.assertEqual(builder.aligned_h3_frames_at_least(156), 158)
        self.assertEqual(builder.aligned_h3_frames_at_least(142), 158)

    def test_adjacent_shots_share_exactly_five_h3_aligned_source_frames(self) -> None:
        shots = builder.normalize_shots(
            [
                {"id": "S01", "end": "00:06.500", "prompt": PROMPT},
                {"id": "S02", "start": "00:06.375", "end": "00:12.000", "prompt": PROMPT},
            ],
            fps=24,
            all_image_ids=[],
            all_audio_ids=[],
            target_frames=288,
        )

        first, second = shots
        self.assertEqual(first["startFrame"], 0)
        self.assertEqual(first["endFrame"], 158)
        self.assertEqual(second["startFrame"], 153)
        self.assertEqual(second["endFrame"], 294)
        self.assertEqual(first["endFrame"] - second["startFrame"], 5)
        self.assertEqual(first["outgoing_overlap_start_frame"], 153)
        self.assertEqual(first["outgoing_overlap_end_frame"], 158)
        self.assertEqual(second["incoming_overlap_start_frame"], 153)
        self.assertEqual(second["incoming_overlap_end_frame"], 158)
        self.assertEqual(first["outgoing_shared_overlap_frames"], 5)
        self.assertEqual(second["incoming_shared_overlap_frames"], 5)
        self.assertIn("[00:00:06.375, 00:00:06.583)", first["prompt"])
        self.assertIn("[00:00:06.375, 00:00:06.583)", second["prompt"])
        self.assertIn("ComfyUI controls the final retained range", second["prompt"])
        self.assertNotIn("removed from this clip", second["prompt"])
        self.assertNotIn("these first 12 frames are removed", second["prompt"].lower())
        self.assertIn("does not specify the crop", first["prompt"])
        self.assertNotIn("{{OVERLAP_HANDLE_INSTRUCTION}}", first["prompt"])
        self.assertNotIn("{{OVERLAP_HANDLE_INSTRUCTION}}", second["prompt"])

    def test_rejects_non_five_frame_overlap(self) -> None:
        with self.assertRaisesRegex(ValueError, "must start exactly 0.208s"):
            builder.normalize_shots(
                [
                    {"id": "S01", "end": "00:06.500", "prompt": PROMPT},
                    {"id": "S02", "start": "00:06.000", "end": "00:12.000", "prompt": PROMPT},
                ],
                fps=24,
                all_image_ids=[],
                all_audio_ids=[],
                target_frames=288,
            )

    def test_rejects_prompt_without_overlap_placeholder(self) -> None:
        with self.assertRaisesRegex(ValueError, "must contain"):
            builder.normalize_shots(
                [{"id": "S01", "end": "00:05.000", "prompt": "no overlap marker"}],
                fps=24,
                all_image_ids=[],
                all_audio_ids=[],
                target_frames=120,
            )

    def test_single_shot_has_no_incoming_or_outgoing_overlap(self) -> None:
        shots = builder.normalize_shots(
            [{"id": "S01", "end": "00:05.000", "prompt": PROMPT}],
            fps=24,
            all_image_ids=[],
            all_audio_ids=[],
            target_frames=120,
        )
        shot = shots[0]
        self.assertIsNone(shot["incoming_overlap_start_frame"])
        self.assertIsNone(shot["outgoing_overlap_start_frame"])
        self.assertIn("no incoming overlap", shot["prompt"])
        self.assertIn("no outgoing shared handle", shot["prompt"])
        self.assertIn("ComfyUI controls the final retained end", shot["prompt"])


class SingleWorkflowTests(unittest.TestCase):
    def _template(self):
        timeline = {
            "fps": 24,
            "globalPrompt": "",
            "selection": {"start": 0, "duration": 1},
            "images": [],
            "audios": [],
            "segmentConfig": {"count": 0, "mode": "timeline", "activeIndex": 0, "segments": []},
        }
        return {
            "nodes": [{
                "id": 7,
                "type": "MiniMaxH3TimelinePlanner",
                "widgets_values": [1088, 1920, 1.0, json.dumps(timeline)],
                "widgets_values_named": {},
            }]
        }

    def test_one_workflow_contains_all_shots_in_original_order(self):
        shots = builder.normalize_shots(
            [
                {"id": "S01", "end": "00:06.500", "prompt": PROMPT, "image_ids": [], "audio_ids": []},
                {"id": "S02", "start": "00:06.375", "end": "00:12.000", "prompt": PROMPT, "image_ids": [], "audio_ids": []},
            ],
            fps=24, all_image_ids=[], all_audio_ids=[], target_frames=288,
        )
        workflow = builder.build_full_workflow(self._template(), shots, [], [], 24, 12.0)
        planner_nodes = [n for n in workflow["nodes"] if n["type"] == "MiniMaxH3TimelinePlanner"]
        self.assertEqual(len(planner_nodes), 1)
        timeline = json.loads(planner_nodes[0]["widgets_values"][3])
        segments = timeline["segmentConfig"]["segments"]
        self.assertEqual(timeline["segmentConfig"]["count"], 2)
        self.assertEqual([x["prompt"] for x in segments], [x["prompt"] for x in shots])
        self.assertEqual([x["startFrame"] for x in segments], [0, 153])
        self.assertEqual([x["endFrame"] for x in segments], [158, 294])
        self.assertEqual(timeline["selection"], {"start": 0.0, "duration": 12.0})

if __name__ == "__main__":
    unittest.main()
