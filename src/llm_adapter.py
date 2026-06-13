import os
import requests
from typing import Optional
from dotenv import load_dotenv

# -------------------------
# ENV SETUP
# -------------------------
load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# -------------------------
# BACKWARD-COMPATIBLE API
# -------------------------

def ask_llm(prompt: str, system_prompt: Optional[str] = None) -> str:
    """
    Existing function — DO NOT REMOVE
    Other files depend on this.
    Priority:
    1. Local Ollama
    2. OpenAI fallback (if key exists)
    """
    context = {"system_prompt": system_prompt}

    # Try LOCAL LLM first
    try:
        adapter = OllamaAdapter()
        return adapter.answer(prompt, context)
    except Exception as e:
        print(f"⚠️ Ollama unavailable, falling back to OpenAI: {e}")

    # Fallback to OpenAI
    if OPENAI_API_KEY:
        adapter = OpenAIAdapter()
        return adapter.answer(prompt, context)

    return "LLM Error: No local LLM or OpenAI API key available."


# -------------------------
# MODEL ADAPTER BASE CLASS
# -------------------------

class ModelAdapter:
    """Base adapter interface"""
    def answer(self, prompt: str, context: dict) -> str:
        raise NotImplementedError


# -------------------------
# OLLAMA (LOCAL LLM) ADAPTER
# -------------------------

class OllamaAdapter(ModelAdapter):
    """Local LLM adapter using Ollama"""

    def __init__(self, model: str = "llama3.1:8b", host: str = "http://localhost:11434"):
        self.model = model
        self.host = host

    def answer(self, prompt: str, context: dict) -> str:
        system_prompt = context.get("system_prompt", "")

        full_prompt = prompt
        if system_prompt:
            full_prompt = f"{system_prompt}\n\n{prompt}"

        payload = {
            "model": self.model,
            "prompt": full_prompt,
            "stream": False,
            "options": {
                "num_predict": 300,     # ⬅️ allows longer output
                "temperature": 0.2,     # stable, legal-safe
                "top_p": 0.9
            }
        }

        response = requests.post(
            f"{self.host}/api/generate",
            json=payload,
            timeout=120
        )

        if response.status_code != 200:
            raise RuntimeError(response.text)

        return response.json().get("response", "").strip()


# -------------------------
# OPENAI ADAPTER (FALLBACK)
# -------------------------

class OpenAIAdapter(ModelAdapter):
    """Cloud LLM adapter (optional fallback)"""

    def answer(self, prompt: str, context: dict) -> str:
        try:
            import openai
            openai.api_key = OPENAI_API_KEY

            messages = []
            system_prompt = context.get("system_prompt")

            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})

            messages.append({"role": "user", "content": prompt})

            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=messages
            )

            return response.choices[0].message.content

        except Exception as e:
            return f"LLM Error (OpenAI): {e}"
