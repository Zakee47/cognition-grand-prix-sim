from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

from f1tenth_gym.envs.track import Track
from f1tenth_gym.envs.track.utils import find_track_dir
from simulation.grand_prix.circuits import EVENT_TRACKS, TRACKS_ROOT
from simulation.grand_prix.cli import load_driver, main
from simulation.grand_prix.policy import Action
from simulation.grand_prix.time_trial import TimeTrialConfig, load_track_assets, run_lap


class PracticeTests(unittest.TestCase):
    def test_installed_circuits(self):
        self.assertEqual(tuple(sorted(p.name for p in TRACKS_ROOT.iterdir())), tuple(sorted(EVENT_TRACKS)))
        for name in EVENT_TRACKS:
            with self.subTest(name=name):
                assets = load_track_assets(name.lower())
                self.assertEqual(assets.track.spec.name, name)
                self.assertEqual(assets.centerline_widths.shape[1], 4)
                self.assertGreater(assets.runoff.length, 0)
        with self.assertRaises(FileNotFoundError):
            find_track_dir("unknown")
        self.assertIsNotNone(Track.from_track_name("spielberg").centerline)

    def test_default_entry_point_loads_weights_and_reports_status(self):
        with TemporaryDirectory() as temporary:
            work = Path(temporary)
            (work / "driver.py").write_text(
                "class Drive:\n"
                "    def load(self, weights):\n"
                "        self.weights = weights\n"
                "    def drive(self, observation):\n"
                "        return 0.0, float(self.weights is not None)\n",
                encoding="utf-8",
            )
            with patch("sys.path", new=[]):
                act = load_driver(work, "driver:Drive", work)
            self.assertEqual(act(None), (0.0, 1.0))

        with patch("simulation.grand_prix.cli.load_driver", return_value=act), patch(
            "simulation.grand_prix.time_trial.run_lap", return_value={"valid": False}
        ):
            self.assertEqual(main(["lap", "--track", "spa", "--policy", "."]), 1)

    def test_stationary_policy_does_not_complete_a_lap(self):
        def drive(observation):
            self.assertEqual(observation.frame.shape, (120, 160, 3))
            self.assertEqual(observation.frame.dtype, np.uint8)
            self.assertEqual(observation.phase, "practice")
            if observation.tick:
                self.assertIsNotNone(observation.previous_frame)
            return Action(0.0, 0.0)

        result = run_lap(drive, TimeTrialConfig(), cutoff_s=0.15)
        self.assertFalse(result["valid"])
        self.assertIsNone(result["lap_time_s"])
        self.assertEqual(result["reason"], "cutoff")
        self.assertEqual(result["sim_time_s"], 0.15)
