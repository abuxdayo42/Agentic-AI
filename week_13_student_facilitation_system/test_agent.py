import unittest
import networkx as nx
from main import registration_agent
from dependency_graph import build_graph, execution_order


class AgentTests(unittest.TestCase):
    def test_eligible(self):
        self.assertIn("eligible for registration",
                      registration_agent("S101", "CS401", False))

    def test_missing_prerequisite(self):
        self.assertIn("Missing prerequisites",
                      registration_agent("S102", "CS401", False))

    def test_hold(self):
        self.assertIn("administrative hold",
                      registration_agent("S103", "CS401", False))

    def test_unavailable(self):
        self.assertIn("Course unavailable",
                      registration_agent("S101", "CS402", False))

    def test_low_cgpa(self):
        self.assertIn("CGPA", registration_agent("S104", "CS401", False))

    def test_unknown_student(self):
        self.assertEqual(registration_agent(
            "S999", "CS401", False), "Student record not found.")


class GraphTests(unittest.TestCase):
    def test_graph_is_dag(self):
        self.assertTrue(nx.is_directed_acyclic_graph(build_graph()))

    def test_cycle_detected(self):
        g = build_graph()
        g.add_edge("generate_response", "identify_student")
        self.assertIsNone(execution_order(g))


if __name__ == "__main__":
    unittest.main(verbosity=2)
