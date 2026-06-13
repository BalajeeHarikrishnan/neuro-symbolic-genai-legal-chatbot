# Neuro-Symbolic GenAI Project

This project combines **Knowledge Graphs** (for structured legal data) with **LLMs** (for natural language reasoning).

### Features
- Builds a knowledge graph from IPC data (Indian Penal Code).
- Supports BFS, DFS, shortest path, and cycle detection queries.
- Integrates with OpenAI LLM for natural language questions.
- Simple UI via Streamlit.

### Run
1. `pip install -r requirements.txt`
2. Create `.env` with `OPENAI_API_KEY=your_key`
3. `streamlit run src/main.py`
