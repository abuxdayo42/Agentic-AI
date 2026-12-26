import unittest
from main import registration_agent
from dependency_graph import build_graph, execution_order
import networkx as nx


class AgentTests(unittest.TestCase):
    def test_eligible(self):
        self.assertIn("eligible for registration", registration_agent("S101", "CS401", False))

    def test_missing_prerequisite(self):
        self.assertIn("Missing prerequisites", registration_agent("S102", "CS401", False))

    def test_hold(self):
        self.assertIn("administrative hold", registration_agent("S103", "CS401", False))

    def test_unavailable(self):
        self.assertIn("Course unavailable", registration_agent("S101", "CS402", False))

    def test_low_cgpa(self):
        self.assertIn("CGPA", registration_agent("S104", "CS401", False))

    def test_unknown_student(self):
        self.assertEqual(registration_agent("S999", "CS401", False), "Student record not found.")


class GraphTests(unittest.TestCase):
    def test_graph_is_dag(self):
        self.assertTrue(nx.is_directed_acyclic_graph(build_graph()))

    def test_cycle_detected(self):
        g = build_graph()
        g.add_edge("generate_response", "identify_student")
        self.assertIsNone(execution_order(g))



from planner import backward_plan
from dependency_graph import backward_order, tasks_needed_for
from replanner import replan_after_failure
from environment import get_student_record


class BackwardAndReplanTests(unittest.TestCase):
    def test_backward_plan_has_all_tasks_in_valid_order(self):
        from main import plan_is_valid
        plan = backward_plan("response", verbose=False)
        self.assertEqual(len(plan), 9)
        self.assertTrue(plan_is_valid(plan))

    def test_backward_small_goal_needs_only_two_tasks(self):
        self.assertEqual(backward_plan("availability_result", verbose=False),
                         ["retrieve_course", "check_availability"])

    def test_backward_order_starts_at_goal(self):
        order = backward_order(build_graph(), "generate_response")
        self.assertEqual(order[0], "generate_response")

    def test_replan_missing_prereq_suggests_retake(self):
        advice = replan_after_failure("check_prerequisites", "missing_prerequisites",
                                      get_student_record("S102"), "CS401")
        self.assertIn("CS301", advice["advice"])

    def test_replan_low_cgpa_gives_lower_level_course(self):
        advice = replan_after_failure("check_restrictions", "low_cgpa",
                                      get_student_record("S104"), "CS401")
        self.assertEqual(advice["alternatives"], ["CS302"])

    def test_hold_escalates(self):
        advice = replan_after_failure("check_restrictions", "registration_hold",
                                      get_student_record("S103"), "CS401")
        self.assertEqual(advice["strategy"], "escalate")


if __name__ == "__main__":
    unittest.main(verbosity=2)
