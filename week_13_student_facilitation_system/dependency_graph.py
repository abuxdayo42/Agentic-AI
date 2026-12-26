"""Dependency graph (DAG) for the registration plan."""
import networkx as nx

EDGES = [
    ("identify_student", "retrieve_transcript"),
    ("retrieve_transcript", "check_prerequisites"),
    ("retrieve_course", "check_prerequisites"),
    ("retrieve_transcript", "check_restrictions"),
    ("retrieve_policy", "check_restrictions"),
    ("retrieve_course", "check_availability"),
    ("check_prerequisites", "determine_eligibility"),
    ("check_restrictions", "determine_eligibility"),
    ("check_availability", "determine_eligibility"),
    ("determine_eligibility", "generate_response"),
]


def build_graph():
    graph = nx.DiGraph()
    graph.add_edges_from(EDGES)
    return graph


def execution_order(graph):
    if nx.is_directed_acyclic_graph(graph):
        return list(nx.topological_sort(graph))
    return None


def independent_groups(graph):
    return [sorted(group) for group in nx.topological_generations(graph)]


if __name__ == "__main__":
    g = build_graph()

    print("1. DAG execution order")
    if nx.is_directed_acyclic_graph(g):
        print("Valid DAG")
        print("Execution order:", execution_order(g))

    print("\n2. Tasks that can run independently (same group)")
    for number, group in enumerate(independent_groups(g), start=1):
        print(f"Group {number}: {group}")

    print("\n3. Add an incorrect dependency that creates a cycle")
    bad_edge = ("generate_response", "identify_student")
    g.add_edge(*bad_edge)
    print("Added:", bad_edge)

    print("\n4. Detect the cycle")
    if not nx.is_directed_acyclic_graph(g):
        print("Invalid dependency graph: cycle detected")
        print("Cycle:", nx.find_cycle(g))

    print("\n5. Remove the incorrect dependency")
    g.remove_edge(*bad_edge)
    print("Valid DAG again:", nx.is_directed_acyclic_graph(g))
    print("Execution order:", execution_order(g))
