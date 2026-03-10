import json
import re

import numpy as np
import pandas as pd


# ===============================
# SAFE JSON LOAD (LLM OUTPUT)
# ===============================
def safe_json_load(text: str):
    """
    Safely parse JSON returned by an LLM.
    Handles markdown fences and partial JSON.
    """

    if not text or not text.strip():
        raise ValueError("Empty LLM response")

    clean = text.strip()

    # Remove markdown fences like ```json ... ```
    if clean.startswith("```"):
        clean = re.sub(
            r"^```(?:json)?|```$",
            "",
            clean,
            flags=re.IGNORECASE | re.MULTILINE,
        ).strip()

    try:
        return json.loads(clean)

    except json.JSONDecodeError:
        # Fallback: extract first JSON object/array found
        match = re.search(
            r"(\{.*\}|\[.*\])",
            clean,
            re.DOTALL
        )
        if match:
            return json.loads(match.group(1))

    raise ValueError("Invalid JSON from LLM")


# ===============================
# CLEAN DATAFRAME FOR JSON
# ===============================
def clean_df_for_json(df: pd.DataFrame) -> pd.DataFrame:
    """
    Replace NaN / inf / -inf with None so FastAPI can serialize JSON safely.
    """

    df = df.replace([np.inf, -np.inf], None)
    df = df.where(pd.notnull(df), None)
    return df
