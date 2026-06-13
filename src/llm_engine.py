# llm_engine.py
from typing import Dict
from llm_adapter import ask_llm


# ------------------------------------------------
# PRIMARY EXPLANATION (UNCHANGED BEHAVIOR)
# ------------------------------------------------
def explain_laws(laws_dict: Dict[str, Dict[str, str]]) -> str:
    """
    Explain IPC sections in a strictly legal, educational manner.
    """

    # Convert laws dict to readable text
    laws_text = ""
    for code, info in laws_dict.items():
        title = info.get("title", "")
        description = info.get("description", "")
        laws_text += f"{code} - {title}: {description}\n"

    # 🔐 SAFETY-AWARE SYSTEM PROMPT
    system_prompt = (
        "You are a legal education assistant. "
        "Your task is to explain Indian Penal Code (IPC) sections "
        "ONLY in terms of legal consequences and punishments. "
        "This is for academic and informational purposes only. "
        "Do NOT describe how crimes are committed. "
        "Do NOT give procedural or actionable details. "
        "Do NOT add new facts or sections. "
        "Only summarize the legal meaning and punishment in simple English."
    )

    prompt = f"""
Explain the following IPC section for law education purposes.

STRICT INSTRUCTIONS:
- Explain legal meaning in 3–4 sentences
- Explain punishment in detail
- List ALL punishments
- Add 1 short example (non-graphic, legal context only)
- Use clear bullet points
- Do NOT stop early
- Minimum length: 120 words

{laws_text}
"""

    try:
        return ask_llm(prompt, system_prompt=system_prompt)
    except Exception as e:
        return f"LLM Error: {e}"


# ------------------------------------------------
# FALLBACK RESPONSE (NEW - SAFE ADDITION)
# ------------------------------------------------
def fallback_response(user_query: str) -> str:
    """
    Provide general legal guidance when no IPC section is found.
    This does NOT replace KG logic — only used when mapping fails.
    """

    system_prompt = (
        "You are a legal awareness assistant. "
        "If an exact IPC section is not found, provide general legal guidance. "
        "Do NOT assume or invent specific IPC sections. "
        "Do NOT provide harmful or procedural instructions. "
        "Keep the response educational, safe, and high-level."
    )

    prompt = f"""
The system could not find an exact IPC section for the following query:

Query: {user_query}

Instructions:
- Explain the legal concept in simple terms
- Mention possible legal implications
- Do NOT mention specific IPC section numbers
- Clearly indicate that no exact IPC match was found
- Keep it informative and user-friendly
"""

    try:
        return ask_llm(prompt, system_prompt=system_prompt)
    except Exception as e:
        return f"LLM Error: {e}"