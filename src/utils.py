# utils.py
import json
import os
from typing import List

# --------------------------------
# FILE LOADING UTILITIES
# --------------------------------

def load_json(path: str) -> dict:
    """
    Safely load a JSON file.
    """
    if not os.path.exists(path):
        raise FileNotFoundError(f"JSON file not found: {path}")

    with open(path, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError as e:
            raise ValueError(f"Error decoding JSON file: {e}")


def clean_text(text: str) -> str:
    """
    Basic text cleanup for queries.
    """
    if not isinstance(text, str):
        return ""
    return text.strip().lower()


# --------------------------------
# KEYWORD → IPC MAPPING
# --------------------------------

KEYWORD_TO_IPC = {

    # ---------- CRIMES ----------
    "murder": "IPC_302",
    "kill": "IPC_302",
    "homicide": "IPC_304",
    "culpable homicide": "IPC_304",

    "theft": "IPC_378",
    "steal": "IPC_378",
    "stealing": "IPC_378",

    "cheating": "IPC_420",
    "fraud": "IPC_420",
    "scam": "IPC_420",

    "rape": "IPC_376",
    "sexual assault": "IPC_376",

    # ---------- GENERAL ----------
    "ipc": "IPC_1",
    "indian penal code": "IPC_1",

    # ---------- LEGAL DEFINITIONS ----------
    "offence": "IPC_40",
    "crime": "IPC_40",

    "injury": "IPC_44",
    "harm": "IPC_44",

    "death": "IPC_46",
    "life": "IPC_45",

    "good faith": "IPC_52",

    "judge": "IPC_19",
    "court": "IPC_20",
    "court of justice": "IPC_20",

    "public servant": "IPC_21",

    "movable property": "IPC_22",
    "property": "IPC_22",

    "wrongful gain": "IPC_23",
    "wrongful loss": "IPC_23",

    "dishonestly": "IPC_24",
    "dishonest": "IPC_24",

    "fraudulently": "IPC_25",
    "fraudulent": "IPC_25",

    "reason to believe": "IPC_26",

    "counterfeit": "IPC_28",
    "fake": "IPC_28",

    "document": "IPC_29",
    "electronic record": "IPC_29A",

    "valuable security": "IPC_30",

    "will": "IPC_31",

    # ---------- ACTIONS ----------
    "act": "IPC_33",
    "omission": "IPC_33",
    "act and omission": "IPC_32",

    "common intention": "IPC_34",
    "criminal intention": "IPC_35",

    "voluntarily": "IPC_39",

    # ---------- LAW TYPES ----------
    "special law": "IPC_41",
    "local law": "IPC_42",

    "illegal": "IPC_43",

    # ---------- OTHER ----------
    "animal": "IPC_47",
    "vessel": "IPC_48",
    "ship": "IPC_48",

    "year": "IPC_49",
    "month": "IPC_49",

    "section": "IPC_50",

    "oath": "IPC_51",

    "harbour": "IPC_52A",
}


# --------------------------------
# KEYWORD EXTRACTION FUNCTION
# --------------------------------

def extract_ipc_from_keywords(query: str) -> List[str]:
    """
    Map user query → IPC sections using keyword matching
    """
    query = clean_text(query)
    matched_sections = set()

    for keyword, ipc in KEYWORD_TO_IPC.items():
        if keyword in query:
            matched_sections.add(ipc)

    return list(matched_sections)