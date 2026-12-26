"""Dependency graph (DAG), forward order and backward analysis."""
import networkx as nx
from planner import TASKS, PRODUCER


def build_graph():
    graph = nx.DiGraph()
    graph.add_nodes_from(TASKS)
    for task, info in TASKS.items():
        for fact in info["needs"]:
            graph.add_edge(PRODUCER[fact], task)   # producer -> consumer
    return graph


def execution_order(graph):
    """Forward order: start to goal. None if there is a cycle."""
    if nx.is_directed_acyclic_graph(graph):
        return list(nx.topological_sort(graph))
    return None


def independent_groups(graph):
    """Tasks in the same group do not depend on each other."""
    return [sorted(g) for g in nx.topological_generations(graph)]


def tasks_needed_for(graph, goal_task):
    """Backward: only the tasks that the goal task depends on."""
    needed = nx.ancestors(graph, goal_task) | {goal_task}
    return list(nx.topological_sort(graph.subgraph(needed)))


def backward_order(graph, goal_task):
    """Backward order: from the goal back to the first task."""
    return list(reversed(tasks_needed_for(graph, goal_task)))


if __name__ == "__main__":
    g = build_graph()

    print("1. DAG execution order (forward)")
    if nx.is_directed_acyclic_graph(g):
        print("Valid DAG")
        print("Execution order:", execution_order(g))

    print("\n2. Tasks that can run independently (same group)")
    for number, group in enumerate(independent_groups(g), start=1):
        print(f"Group {number}: {group}")

    print("\n3. Backward analysis from the goal 'generate_response'")
    print("Backward order (goal to start):", backward_order(g, "generate_response"))

    print("\n4. Backward analysis from 'check_availability'")
    needed = tasks_needed_for(g, "check_availability")
    print("Tasks needed:", needed)
    print("Tasks that can be skipped:", sorted(set(TASKS) - set(needed)))

    print("\n5. Add an incorrect dependency that creates a cycle")
    bad_edge = ("generate_response", "identify_student")
    g.add_edge(*bad_edge)
    print("Added:", bad_edge)

    print("\n6. Detect the cycle")
    if not nx.is_directed_acyclic_graph(g):
        print("Invalid dependency graph: cycle detected")
        print("Cycle:", nx.find_cycle(g))

    print("\n7. Remove the incorrect dependency")
    g.remove_edge(*bad_edge)
    print("Valid DAG again:", nx.is_directed_acyclic_graph(g))
    print("Execution order:", execution_order(g))
