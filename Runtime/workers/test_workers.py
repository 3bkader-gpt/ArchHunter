"""Tests for the ArchHunter Python inference workers.

Run from this directory:

    python -m unittest test_workers -v

No gRPC server is started. The tests call Infer() directly with a synthetic
graph snapshot, the same shape the Go runtime sends over gRPC.
"""

import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from proto import graph_pb2 as graph  # noqa: E402
from proto import reasoning_pb2 as reasoning  # noqa: E402

from parser_worker import ParserWorker  # noqa: E402
from reasoning_worker import ArchHunterReasoningWorker  # noqa: E402


def make_task(nodes):
    snapshot = graph.GraphSnapshot(id="snap_test", session_id="session_test")
    for node in nodes:
        snapshot.nodes.add(**node)
    return reasoning.InferenceTask(
        task_id="task_test",
        session_id="session_test",
        sub_graph=snapshot,
    )


class WorkerInferenceTests(unittest.TestCase):
    def test_identity_node_produces_hypothesis(self):
        worker = ArchHunterReasoningWorker("test")
        task = make_task([
            {"id": "n1", "type": graph.INTERNAL_SERVICE, "layer": "physical",
             "properties": {"authorization": "Bearer redacted"}},
        ])
        result = worker.Infer(task, None)
        self.assertEqual(result.task_id, "task_test")
        self.assertTrue(result.hypotheses)
        self.assertIn("identity_bearing=1", result.reasoning_trace)
        self.assertIn("n1", list(result.hypotheses[0].path_node_ids))

    def test_internal_service_without_identity_still_returns_hypothesis(self):
        worker = ArchHunterReasoningWorker("test")
        task = make_task([
            {"id": "n2", "type": graph.INTERNAL_SERVICE, "layer": "physical"},
        ])
        result = worker.Infer(task, None)
        self.assertTrue(result.hypotheses)
        self.assertIn("internal_services=1", result.reasoning_trace)

    def test_empty_graph_returns_no_hypotheses(self):
        worker = ArchHunterReasoningWorker("test")
        result = worker.Infer(make_task([]), None)
        self.assertEqual(len(result.hypotheses), 0)
        self.assertIn("nodes=0", result.reasoning_trace)

    def test_analyze_topology_matches_infer(self):
        worker = ArchHunterReasoningWorker("test")
        task = make_task([
            {"id": "n3", "type": graph.INTERNAL_SERVICE, "layer": "physical",
             "properties": {"cookie": "session=redacted"}},
        ])
        self.assertEqual(len(worker.AnalyzeTopology(task, None).hypotheses),
                         len(worker.Infer(task, None).hypotheses))

    def test_parser_worker_flags_server_header(self):
        worker = ParserWorker("parser")
        task = make_task([
            {"id": "n4", "type": graph.GATEWAY, "layer": "physical",
             "properties": {"server": "nginx/1.21"}},
        ])
        result = worker.Infer(task, None)
        self.assertEqual(len(result.hypotheses), 1)
        self.assertEqual(result.hypotheses[0].path_node_ids[0], "n4")


if __name__ == "__main__":
    unittest.main()
