# query_engine.py
import networkx as nx
from typing import List, Optional, Union
from utils import extract_ipc_from_keywords


def query_knowledge_graph(
    G: nx.Graph,
    query_type: str,
    start_node: Optional[str] = None,
    end_node: Optional[str] = None,
    natural_language_query: Optional[str] = None
) -> Union[List[str], str]:
    """
    Handles different types of queries on the knowledge graph.

    Supports:
    - Explicit IPC section queries
    - Natural language queries via symbolic keyword → IPC mapping

    Args:
        G (nx.Graph): The knowledge graph.
        query_type (str): "BFS", "DFS", or "Shortest Path".
        start_node (str, optional): Starting IPC section.
        end_node (str, optional): End IPC section (only for shortest path).
        natural_language_query (str, optional): User question in plain English.

    Returns:
        list of str: Node sequence for BFS, DFS, or shortest path.
        str: Error message if something goes wrong.
    """
    try:
        # --------------------------------
        # SYMBOLIC NLP → IPC MAPPING
        # --------------------------------
        if not start_node and natural_language_query:
            ipc_matches = extract_ipc_from_keywords(natural_language_query)

            if not ipc_matches:
                return "No valid IPC section found in the query."

            # Use first matched IPC as start node
            start_node = ipc_matches[0]

        # --------------------------------
        # GRAPH QUERIES (UNCHANGED LOGIC)
        # --------------------------------
        if query_type == "BFS":
            if not start_node:
                return "Please provide a starting IPC section."
            return list(nx.bfs_tree(G, source=start_node).nodes())

        elif query_type == "DFS":
            if not start_node:
                return "Please provide a starting IPC section."
            return list(nx.dfs_tree(G, source=start_node).nodes())

        elif query_type == "Shortest Path":
            if not start_node or not end_node:
                return "Please provide both start and end IPC sections."
            return nx.shortest_path(G, source=start_node, target=end_node)

        else:
            return "Invalid query type. Choose BFS, DFS, or Shortest Path."

    except nx.NetworkXNoPath:
        return f"No path exists between {start_node} and {end_node}."
    except nx.NodeNotFound as e:
        return f"Node not found in graph: {str(e)}"
    except Exception as e:
        return f"Error in {query_type} query: {str(e)}"
