# evaluation/run_adatest.py
import adatest
import json
import os
import sys

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

try:
    from src.query_engine import query_knowledge_graph
    from src.graph_builder import build_graph
    from evaluation.evaluate_accuracy import load_sections
except ImportError as e:
    print(f"Error importing src modules: {e}")
    sys.exit(1)

def main():
    print("Initializing Adatest runner...")
    
    # 1. Load Data/Graph
    sections_path = os.path.join("data", "ipc_sections.json")
    relationships_path = os.path.join("data", "ipc_relationships.csv")
    if not os.path.exists(sections_path):
        print(f"File not found: {sections_path}")
        return

    # sections = load_sections(sections_path) # Not needed if build_graph takes paths
    graph = build_graph(sections_file=sections_path, relationships_file=relationships_path)

    # 2. Define the Model Wrapper
    # Adatest expects a function that takes a list of strings and returns a list of outputs
    def model_wrapper(prompts):
        results = []
        for question in prompts:
            # We use the graph_query function from the project
            # This returns a set or dict, we want to serialize it to string for adatest comparison
            try:
                # We assume standard NL query implies BFS or context retrieval context usually, 
                # but the query_knowledge_graph function handles NL queries internally if natural_language_query is passed
                # However, looking at usage, we likely want to just pass the question.
                # But query_knowledge_graph requires query_type?
                # Check implementation: if natural_language_query provided, it extracts IPC. 
                # But then it continues to check query_type for BFS/DFS.
                # Wait, if I look at main.py lines 65-70, it does BFS manually after extracting.
                # query_knowledge_graph seems to be a hybrid helper.
                # If I pass query_type="BFS" and natural_language_query=question, it uses extraction then BFS.
                
                resp = query_knowledge_graph(
                    G=graph,
                    query_type="BFS", 
                    natural_language_query=question
                )
                
                if isinstance(resp, (list, tuple, set)):
                    # Sort for deterministic output
                    res_str = ", ".join(sorted(list(resp)))
                elif isinstance(resp, dict) and "sections" in resp:
                    res_str = ", ".join(sorted(resp["sections"]))
                else:
                    res_str = str(resp)
            except Exception as e:
                res_str = f"ERROR: {str(e)}"
            
            results.append(res_str)
        return results

    # 3. Load or Initialize Test Tree
    # We will use a local CSV file to store tests
    test_file = os.path.join("evaluation", "adatest_tests.csv")
    
    # If we have the legacy json, we might want to import it once, 
    # but for now let's assume we start fresh or load existing csv
    tree = adatest.TestTree(test_file)
    
    if len(tree) == 0:
        print("No tests found in adatest_tests.csv. Importing legacy tests...")
        legacy_path = os.path.join("evaluation", "test_queries.json")
        if os.path.exists(legacy_path):
            with open(legacy_path, 'r') as f:
                legacy_data = json.load(f)
            
            for item in legacy_data:
                # Add to the tree: question -> expected_sections (as comma joined string)
                expected = ", ".join(sorted(item["expected_sections"]))
                tree[item["question"]] = expected
            print(f"Imported {len(legacy_data)} legacy tests.")

    # 4. Run Tests
    print("Running tests...")
    # Adatest runner
    scorer = adatest.Scorers.Exact() # Simple exact match for now
    
    # We can also use a custom LLM scorer if we want semantic equivalence, 
    # but for IPC codes, exact match or set match is better. 
    # Since our output is sorted string, exact match works 'okay' for "IPC_302", etc.
    
    results = adatest.run(tree, model_wrapper, scorer=scorer)
    
    # 5. Report
    print(results)
    
    # Save back to CSV if we made changes (though run doesn't usually modify tree)
    tree.save(test_file)
    print(f"Tests completed. Results saved to {test_file}")

if __name__ == "__main__":
    main()
