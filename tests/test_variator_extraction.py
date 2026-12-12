"""Variator 提取的最小回归测试。

运行：
    python -m unittest discover -s tests -v
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import log_parser as lp
from variator_overlay import HIDDEN_VARIATORS
from variator_strategies import strategy_for

FIXTURES = Path(__file__).resolve().parent / "fixtures"


class VariatorExtractionTests(unittest.TestCase):
    def snapshot(self, name: str) -> lp.LogSnapshot:
        path = FIXTURES / name
        with patch("log_parser.find_latest_log", return_value=path):
            return lp.read_log_snapshot()

    def test_rebirth_uses_pre(self) -> None:
        snapshot = self.snapshot("rebirth.log")
        result = strategy_for(snapshot.program_id).extract(snapshot)
        self.assertTrue(result.complete)
        self.assertEqual(
            result.variators,
            [
                "RebirthVariator",
                "MirrorWorld",
                "Bleeding",
                "RebirthMysteryVariator",
            ],
        )

    def test_activity_uses_mid(self) -> None:
        snapshot = self.snapshot("activity.log")
        self.assertEqual(snapshot.program_id, "programCoreOR")
        result = strategy_for(snapshot.program_id).extract(snapshot)
        self.assertEqual(
            result.variators,
            [
                "Bundle_NPC2",
                "HighDoorVariators",
                "Bundle_Traps2",
                "LimitedItems2",
                "NoPlaceToHide2",
                "Insane1",
                "ExtractEscapePlan",
            ],
        )

    def test_chain_uses_post(self) -> None:
        snapshot = self.snapshot("chain.log")
        self.assertEqual(snapshot.program_id, "programCHAIN")
        result = strategy_for(snapshot.program_id).extract(snapshot)
        self.assertTrue(result.complete)
        self.assertIn("FindTheRadio", result.variators)
        self.assertIn("ExtractEscapePlan", result.variators)

    def test_chain_without_stage_ready_is_empty(self) -> None:
        snapshot = self.snapshot("chain_no_ready.log")
        result = strategy_for(snapshot.program_id).extract(snapshot)
        self.assertEqual(result.variators, [])
        self.assertFalse(result.complete)

    def test_hidden_names(self) -> None:
        for name in (
            "Escalation",
            "RebirthVariator",
            "Ultimate3",
            "RebirthMysteryVariator",
            "Invasion_Global",
            "DualRandomSecondaryObjective",
        ):
            self.assertIn(name, HIDDEN_VARIATORS)


if __name__ == "__main__":
    unittest.main()
