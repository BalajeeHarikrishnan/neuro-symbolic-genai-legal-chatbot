# main.py
import os
import json
import re
import time
import streamlit as st

from graph_builder import build_graph
from llm_engine import explain_laws, fallback_response
from utils import extract_ipc_from_keywords

# ------------------- Paths -------------------
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))
SECTIONS_FILE = os.path.join(BASE_DIR, "ipc_sections.json")
RELATIONSHIPS_FILE = os.path.join(BASE_DIR, "ipc_relationships.csv")

# ------------------- Load IPC sections -------------------
if not os.path.exists(SECTIONS_FILE):
    st.error(f"⚠️ Could not find {SECTIONS_FILE}. Please check the file exists in data/")
    st.stop()

with open(SECTIONS_FILE, "r", encoding="utf-8") as f:
    ipc_data = json.load(f)

# ------------------- Build Knowledge Graph -------------------
G = build_graph(
    sections_file=SECTIONS_FILE,
    relationships_file=RELATIONSHIPS_FILE
)

# ------------------- Streamlit UI -------------------
st.set_page_config(page_title="Neuro-Symbolic Legal Reasoning System", layout="wide")
st.title("⚖️ Neuro-Symbolic Legal Reasoning System")
st.write("Ask legal questions in simple English. The system handles reasoning automatically.")

# ------------------- Natural Language Query -------------------
nl_query = st.text_input(
    "Enter your legal question:",
    placeholder="e.g., What punishment applies for murder?"
)

if st.button("Get Legal Explanation"):
    if not nl_query.strip():
        st.warning("Please enter a question.")
        st.stop()

    sections_found = re.findall(r'IPC[_ ]?\d{3}', nl_query.upper())
    sections_found = [sec.replace(" ", "_") for sec in sections_found]

  
    if not sections_found:
        sections_found = extract_ipc_from_keywords(nl_query)

  
    # NEW: FALLBACK INSTEAD OF HARD ERROR
   
    if not sections_found:
        st.subheader("🤖 General Legal Guidance")

        thinking_placeholder = st.empty()
        answer_placeholder = st.empty()

        # Thinking animation
        for _ in range(2):
            thinking_placeholder.markdown("⏳ **Thinking...**")
            time.sleep(0.4)

        # Call fallback LLM
        response = fallback_response(nl_query)

        thinking_placeholder.empty()

        # Typewriter effect
        typed_text = ""
        for char in response:
            typed_text += char
            answer_placeholder.markdown(typed_text)
            time.sleep(0.01)

        st.info("⚠️ No exact IPC section found in knowledge base. This is general legal guidance.")

        st.stop()


    primary_section = sections_found[0]

  
    st.subheader("🔍 Relevant IPC Section")
    st.write([primary_section])

   
    related_sections = set([primary_section])

    if primary_section in G:
        neighbors = list(G.neighbors(primary_section))
        related_sections.update(neighbors)

    st.subheader("🧩 Related Legal Sections (Context)")
    st.write(list(related_sections))

 
    if primary_section in ipc_data:
        st.subheader("🤖 Legal Explanation")

        thinking_placeholder = st.empty()
        answer_placeholder = st.empty()

       
        for _ in range(2):
            thinking_placeholder.markdown("⏳ **Thinking**")
            time.sleep(0.4)
            thinking_placeholder.markdown("⏳ **Thinking.**")
            time.sleep(0.4)
            thinking_placeholder.markdown("⏳ **Thinking..**")
            time.sleep(0.4)
            thinking_placeholder.markdown("⏳ **Thinking...**")
            time.sleep(0.4)

        explanation = explain_laws({
            primary_section: ipc_data[primary_section]
        })

        thinking_placeholder.empty()

        # Typewriter effect
        typed_text = ""
        for char in explanation:
            typed_text += char
            answer_placeholder.markdown(typed_text)
            time.sleep(0.01)

    else:
        st.warning("Section details not found in the knowledge base.")