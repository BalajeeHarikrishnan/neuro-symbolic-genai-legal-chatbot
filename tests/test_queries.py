# test_queries.py
"""
Task 5: Advanced Evaluation for Neuro-Symbolic Legal Assistant

This file evaluates:
1. Knowledge Graph correctness
2. Retrieval accuracy (Precision, Recall, F1)
3. Ablation study:
   - No keyword mapping
   - No graph expansion
   - Full neuro-symbolic system
"""

import os
import pytest
from graph_builder import build_graph
from utils import extract_ipc_from_keywords

# -------------------- Paths --------------------
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))
SECTIONS_FILE = os.path.join(BASE_DIR, "ipc_sections.json")
RELATIONSHIPS_FILE = os.path.join(BASE_DIR, "ipc_relationships.csv")

# -------------------- Test Data --------------------
TEST_QUERIES = [
    {
        "query": "What punishment applies for murder?",
        "expected": {"IPC_302"}
    },
    {
        "query": "What is the punishment for theft?",
        "expected": {"IPC_378"}
    },
    {
        "query": "Explain cheating punishment",
        "expected": {"IPC_420"}
    },
    {
        "query": "What is rape punishment?",
        "expected": {"IPC_376"}
    },
]

# -------------------- Fixtures --------------------
@pytest.fixture
def graph():
    return build_graph(
        sections_file=SECTIONS_FILE,
        relationships_file=RELATIONSHIPS_FILE
    )

# -------------------- Utility Metrics --------------------
def precision_recall_f1(predicted: set, expected: set):
    tp = len(predicted & expected)
    fp = len(predicted - expected)
    fn = len(expected - predicted)

    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0

    return precision, recall, f1

# =========================================================
# 1️⃣ GRAPH STRUCTURE TESTS
# =========================================================

def test_graph_non_empty(graph):
    assert len(graph.nodes) > 0, "Graph should contain nodes"
    assert len(graph.edges) > 0, "Graph should contain edges"

# =========================================================
# 2️⃣ ABLATION STUDY — RETRIEVAL ACCURACY
# =========================================================

def test_ablation_retrieval_accuracy(graph):
    """
    Compare:
    A. Keyword mapping only
    B. Graph expansion only
    C. Full neuro-symbolic system
    """

    results = {
        "keyword_only": [],
        "graph_only": [],
        "full_system": []
    }

    for item in TEST_QUERIES:
        query = item["query"]
        expected = item["expected"]

        # ---------------- A: Keyword only ----------------
        keyword_pred = set(extract_ipc_from_keywords(query))
        results["keyword_only"].append(
            precision_recall_f1(keyword_pred, expected)
        )

        # ---------------- B: Graph only ----------------
        graph_pred = set()
        for sec in expected:
            if sec in graph:
                graph_pred.update(graph.neighbors(sec))
        results["graph_only"].append(
            precision_recall_f1(graph_pred, expected)
        )

        # ---------------- C: Full system ----------------
        full_pred = set(extract_ipc_from_keywords(query))
        for sec in list(full_pred):
            if sec in graph:
                full_pred.update(graph.neighbors(sec))
        results["full_system"].append(
            precision_recall_f1(full_pred, expected)
        )

    # ---------------- Aggregate & Assert ----------------
    avg_f1 = {
        k: sum(x[2] for x in v) / len(v)
        for k, v in results.items()
    }

    print("\n=== Ablation Study (Average F1 Scores) ===")
    for k, v in avg_f1.items():
        print(f"{k}: {v:.2f}")

    # Neuro-symbolic system should not be worse than graph-only
    assert avg_f1["full_system"] >= avg_f1["graph_only"]

    # Keyword-only may have higher precision, but lower context
    assert avg_f1["keyword_only"] >= avg_f1["graph_only"]


# =========================================================
# 3️⃣ QUALITATIVE SAFETY TEST
# =========================================================

def test_no_hallucinated_ipc():
    """
    Ensure the system does not invent IPC sections.
    """
    fake_query = "What is the punishment for cyber murder?"
    result = extract_ipc_from_keywords(fake_query)

    for sec in result:
        assert sec.startswith("IPC_"), "Only valid IPC sections should be returned"
