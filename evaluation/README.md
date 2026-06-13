# Evaluation System for Neuro-Symbolic Legal Assistant

This folder contains the accuracy evaluation pipeline for the project.

## Files

### 1. `evaluate_accuracy.py`
Main script that:
- loads IPC sections from `data/ipc_sections.json`
- loads test queries from `evaluation/test_queries.json`
- runs symbolic + fallback retrieval
- computes accuracy metrics:
  - precision
  - recall
  - F1 score
  - exact match accuracy
- generates:
  - `evaluation/results/accuracy_results.json`
  - `evaluation/results/accuracy_report.html`

### 2. `test_queries.json`
Ground-truth evaluation dataset.

You can add:
- definition questions  
- comparison questions  
- scenario-based legal mapping  
- keyword-based classification  

### 3. `results/`
Generated automatically after running the script.

Contains:
- `accuracy_results.json` (all metrics)
- `accuracy_report.html` (clean table for presentation)

## How to Run

From project root:

