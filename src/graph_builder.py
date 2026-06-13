import networkx as nx
import csv
import json


def build_graph(sections_file=None, relationships_file=None):
    """
    Build an expanded knowledge graph from IPC sections and relationships.

    Enhancements:
    - Original relationships from CSV
    - Sequential section links
    - Same-category (chapter-range) links
    - Severity-based legal variations

    Args:
        sections_file (str): Path to ipc_sections.json
        relationships_file (str): Path to ipc_relationships.csv
    """
    G = nx.DiGraph()

    # -------------------------------
    # LOAD IPC SECTIONS AS NODES
    # -------------------------------
    sections = {}
    if sections_file:
        with open(sections_file, "r", encoding="utf-8") as f:
            sections = json.load(f)

        for code, info in sections.items():
            G.add_node(
                code,
                title=info.get("title"),
                description=info.get("description")
            )

    # -------------------------------
    # LOAD EXPLICIT RELATIONSHIPS (CSV)
    # -------------------------------
    if relationships_file:
        with open(relationships_file, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                src = row.get("source")
                tgt = row.get("target")
                rel = row.get("relation")

                if src in G and tgt in G and rel:
                    G.add_edge(src, tgt, relation=rel)

    # -------------------------------
    # AUTO-EXPANSION: SYMBOLIC RULES
    # -------------------------------

    # Extract numeric section numbers
    section_numbers = {}
    for code in G.nodes:
        try:
            section_numbers[code] = int(code.split("_")[1])
        except Exception:
            continue

    # ---- Rule 1: Sequential Sections ----
    for sec_a, num_a in section_numbers.items():
        for sec_b, num_b in section_numbers.items():
            if abs(num_a - num_b) == 1:
                G.add_edge(
                    sec_a,
                    sec_b,
                    relation="sequential_section"
                )

    # ---- Rule 2: Same Category (Chapter Range) ----
    # Example: 300–309 → Homicide-related
    category_ranges = {
        "homicide_related": range(300, 310),
        "theft_related": range(378, 380),
        "cheating_related": range(415, 421),
        "sexual_offence_related": range(375, 377),
    }

    for category, num_range in category_ranges.items():
        members = [
            sec for sec, num in section_numbers.items()
            if num in num_range
        ]

        for i in range(len(members)):
            for j in range(i + 1, len(members)):
                G.add_edge(
                    members[i],
                    members[j],
                    relation=f"same_category:{category}"
                )

    # ---- Rule 3: Severity-Based Legal Variations ----
    severity_links = [
        ("IPC_302", "IPC_304"),  # Murder → Culpable Homicide
        ("IPC_304", "IPC_299"),  # Culpable Homicide → Definition
    ]

    for high, low in severity_links:
        if high in G and low in G:
            G.add_edge(
                high,
                low,
                relation="severity_variation"
            )

    return G


# ------------------------------------------------
# TRAVERSAL UTILITIES (UNCHANGED)
# ------------------------------------------------

def bfs(graph, start_node):
    """Perform BFS traversal"""
    if start_node not in graph:
        return f"Node {start_node} not found in graph."

    visited = []
    queue = [start_node]

    while queue:
        node = queue.pop(0)
        if node not in visited:
            visited.append(node)
            queue.extend(list(graph.neighbors(node)))
    return visited


def dfs(graph, start_node, visited=None):
    """Perform DFS traversal"""
    if start_node not in graph:
        return f"Node {start_node} not found in graph."

    if visited is None:
        visited = []
    visited.append(start_node)

    for neighbor in graph.neighbors(start_node):
        if neighbor not in visited:
            dfs(graph, neighbor, visited)
    return visited


def shortest_path(graph, start_node, end_node):
    """Find the shortest path between two nodes"""
    try:
        return nx.shortest_path(graph, source=start_node, target=end_node)
    except nx.NetworkXNoPath:
        return f"No path found between {start_node} and {end_node}"
    except nx.NodeNotFound:
        return "One or both nodes not found in graph."
