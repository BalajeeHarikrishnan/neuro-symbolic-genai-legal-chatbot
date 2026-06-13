# evaluation/evaluate_accuracy.py
"""
Evaluation harness for the Neuro-Symbolic legal assistant.

Run this file from project root:
    python evaluation/evaluate_accuracy.py

This script:
 - loads ipc_sections.json
 - loads test_queries.json
 - runs symbolic retrieval + optional LLM evaluation
 - generates accuracy_results.json and accuracy_report.html
"""

import json
import os
from difflib import SequenceMatcher

# --------------------------------------
# CONFIGURATION
# --------------------------------------
IPC_SECTIONS_PATH = os.path.join("data", "ipc_sections.json")
TEST_QUERY_PATH = os.path.join("evaluation", "test_queries.json")
RESULTS_DIR = os.path.join("evaluation", "results")

USE_LLM = os.environ.get("USE_LOCAL_MODEL", "false").lower() == "true"

# Try importing graph builder and query engine
try:
    from src.graph_builder import build_graph
except:
    build_graph = None

try:
    from src.query_engine import graph_query
except:
    graph_query = None

try:
    from src.llm_adapter import OpenAIAdapter, ModelAdapter
except:
    OpenAIAdapter = None
    ModelAdapter = None


# --------------------------------------
# Helper functions
# --------------------------------------

def precision_recall_f1(pred_set, gold_set):
    if not pred_set and not gold_set:
        return 1.0, 1.0, 1.0

    if not pred_set:
        return 0.0, 0.0, 0.0

    tp = len(pred_set & gold_set)
    precision = tp / len(pred_set) if pred_set else 0.0
    recall = tp / len(gold_set) if gold_set else 0.0

    if precision + recall == 0:
        f1 = 0.0
    else:
        f1 = 2 * precision * recall / (precision + recall)

    return precision, recall, f1


def load_sections(path):
    with open(path, "r", encoding="utf8") as f:
        data = json.load(f)

    sections = {}
    for sid, info in data.items():
        title = info.get("title", "")
        text = info.get("description", "")
        sections[sid] = {"title": title, "text": text}

    return sections


def naive_retrieve(query, sections, top_k=3):
    scores = []
    q = query.lower()

    for sid, info in sections.items():
        combined = (info["title"] + " " + info["text"]).lower()

        if q in combined:
            score = 1.0
        else:
            score = SequenceMatcher(None, q, combined).ratio()

        scores.append((score, sid))

    scores.sort(reverse=True)
    return [sid for _, sid in scores[:top_k]]


def ensure_results_dir():
    os.makedirs(RESULTS_DIR, exist_ok=True)


def make_html_report(summary, results, outpath):
    html = []
    html.append("<html><head><meta charset='utf-8'><title>Accuracy Report</title></head><body>")
    html.append("<h1>Evaluation Report</h1>")

    html.append("<h2>Summary</h2><ul>")
    for k, v in summary.items():
        html.append(f"<li><b>{k}</b>: {v}</li>")
    html.append("</ul>")

    html.append("<h2>Per-question Results</h2>")
    html.append("<table border='1' cellpadding='6'>")
    html.append("<tr><th>#</th><th>Question</th><th>Expected</th><th>Predicted</th><th>P</th><th>R</th><th>F1</th></tr>")

    for i, r in enumerate(results, start=1):
        html.append("<tr>")
        html.append(f"<td>{i}</td>")
        html.append(f"<td>{r['question']}</td>")
        html.append(f"<td>{', '.join(r['expected'])}</td>")
        html.append(f"<td>{', '.join(r['predicted'])}</td>")
        html.append(f"<td>{r['precision']:.2f}</td>")
        html.append(f"<td>{r['recall']:.2f}</td>")
        html.append(f"<td>{r['f1']:.2f}</td>")
        html.append("</tr>")

    html.append("</table></body></html>")

    with open(outpath, "w", encoding="utf8") as f:
        f.write("\n".join(html))


# --------------------------------------
# MAIN EVALUATION LOGIC
# --------------------------------------

def main():
    ensure_results_dir()

    # Load evaluation queries
    if not os.path.exists(TEST_QUERY_PATH):
        print("ERROR: test_queries.json not found!")
        return

    tests = json.load(open(TEST_QUERY_PATH, "r", encoding="utf8"))

    # Load IPC sections
    sections = load_sections(IPC_SECTIONS_PATH)

    # Build graph if available
    graph = None
    if build_graph:
        try:
            graph = build_graph(sections)
        except:
            graph = None

    results = []
    p_sum = r_sum = f1_sum = 0
    exact_matches = 0
    total = len(tests)

    for item in tests:
        question = item["question"]
        gold = set(item["expected_sections"])

        # Try graph query
        predicted = []
        if graph and graph_query:
            try:
                resp = graph_query(question, graph)
                if isinstance(resp, (list, tuple, set)):
                    predicted = list(resp)
                elif isinstance(resp, dict) and "sections" in resp:
                    predicted = resp["sections"]
            except:
                predicted = []

        # Fallback if graph_query fails
        if not predicted:
            predicted = naive_retrieve(question, sections)

        p, r, f1 = precision_recall_f1(set(predicted), gold)
        p_sum += p
        r_sum += r
        f1_sum += f1

        if f1 == 1.0:
            exact_matches += 1

        results.append({
            "question": question,
            "expected": list(gold),
            "predicted": predicted,
            "precision": p,
            "recall": r,
            "f1": f1
        })

    summary = {
        "total_questions": total,
        "avg_precision": round(p_sum / total, 4),
        "avg_recall": round(r_sum / total, 4),
        "avg_f1_score": round(f1_sum / total, 4),
        "exact_match_accuracy": round(exact_matches / total, 4)
    }

    json.dump(
        {"summary": summary, "results": results},
        open(os.path.join(RESULTS_DIR, "accuracy_results.json"), "w", encoding="utf8"),
        indent=2
    )

    make_html_report(
        summary,
        results,
        os.path.join(RESULTS_DIR, "accuracy_report.html")
    )

    print("=== ACCURACY SUMMARY ===")
    for k, v in summary.items():
        print(f"{k}: {v}")
    print("=========================")
    print("Output saved to evaluation/results/")
    print("Open accuracy_report.html in your browser.")


if __name__ == "__main__":
    main()
