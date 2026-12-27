"""Run with python3 -m unittest -v from this directory."""

import json
from pathlib import Path
import subprocess
import sys
import unittest

from gpu_fit import capacity


class CapacityTests(unittest.TestCase):
    def test_split_gpus_do_not_fit_one_large_pod(self):
        report = capacity({"a": 2, "b": 2}, 4, 1)
        self.assertEqual(report["status"], "FRAGMENTED")
        self.assertEqual(report["max_pods"], 0)
        self.assertEqual(report["unplaced_pods"], 1)

    def test_exact_fit_on_one_node(self):
        report = capacity({"a": 4, "b": 0}, 4, 1)
        self.assertEqual(report["status"], "FIT")
        self.assertEqual(report["slots_by_node"], {"a": 1, "b": 0})

    def test_remainders_cannot_be_pooled(self):
        result = capacity({"a": 5, "b": 3}, 4, 2)
        self.assertEqual(result["status"], "FRAGMENTED")
        self.assertEqual(result["unplaced_pods"], 1)

    def test_two_independent_pods(self):
        self.assertEqual(capacity({"a": 2, "b": 2}, 2, 2)["status"], "FIT")

    def test_total_shortage(self):
        self.assertEqual(capacity({"a": 2, "b": 1}, 4, 1)["status"], "SHORTAGE")

    def test_no_negative_unplaced_count(self):
        self.assertEqual(capacity({"a": 8, "b": 8}, 2, 1)["unplaced_pods"], 0)

    def test_invalid_parameters(self):
        for data in [({}, 1, 1), ({"a": -1}, 1, 1), ({"a": 1}, 0, 1),
                     ({"a": 1}, 1, -1), ({"a": 1.5}, 1, 1)]:
            with self.subTest(data=data), self.assertRaises(ValueError):
                capacity(*data)


class CommandTests(unittest.TestCase):
    def run_cli(self, *args):
        path = Path(__file__).with_name("gpu_fit.py")
        return subprocess.run([sys.executable, str(path), *args],
                              capture_output=True, text=True, check=False)

    def test_json_and_success_code(self):
        result = self.run_cli("--gpus", "4", "--json", "a=4")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout)["max_pods"], 1)

    def test_fragmentation_exit_code(self):
        result = self.run_cli("--gpus", "4", "a=2", "b=2")
        self.assertEqual(result.returncode, 1)
        self.assertIn("FRAGMENTED", result.stdout)

    def test_duplicate_or_malformed_node(self):
        for nodes in [("a=2", "a=3"), ("a=2.5",), ("a=-1",), ("a",)]:
            with self.subTest(nodes=nodes):
                self.assertEqual(self.run_cli("--gpus", "1", *nodes).returncode, 2)


if __name__ == "__main__":
    unittest.main()
