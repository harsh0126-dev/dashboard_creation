import os
import traceback

import pandas as pd
from sqlalchemy import text
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .db import engine
from .brd_parser import extract_brd_text
from .llm_engine import call_gemini
from .prompts import build_intent_prompt, build_sql_prompt
from .sql_engine import run_sql
from .utils import safe_json_load, clean_df_for_json


# -----------------------------
# Safety limits for charts
# -----------------------------
MAX_POINTS_SCATTER = 5000
MAX_POINTS_OTHER = 10000


app = FastAPI(title="BRD Dashboard Engine")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/analyze")
async def analyze_brd(
    brd: UploadFile = File(...),
    table_name: str = Form(...)
):
    try:
        # -----------------------------
        # Save BRD
        # -----------------------------
        os.makedirs("uploads", exist_ok=True)
        brd_path = f"uploads/{brd.filename}"

        with open(brd_path, "wb") as f:
            f.write(await brd.read())

        # -----------------------------
        # Extract BRD text
        # -----------------------------
        brd_text = extract_brd_text(brd_path)

        # -----------------------------
        # Load table for schema context
        # -----------------------------
        df = pd.read_sql(
            text(f'SELECT * FROM "{table_name}"'),
            engine
        )

        columns = list(df.columns)
        dtypes = df.dtypes.astype(str).to_dict()
        sample_rows = df.head(5).to_dict(orient="records")

        # -----------------------------
        # LLM: Intent extraction
        # -----------------------------
        intent_prompt = build_intent_prompt(
            brd_text,
            columns,
            dtypes,
            sample_rows
        )

        intent = safe_json_load(
            call_gemini(intent_prompt)
        )

        # -----------------------------
        # LLM: SQL generation
        # -----------------------------
        sql_prompt = build_sql_prompt(
            intent,
            table_name,
            columns
        )

        plan = safe_json_load(
            call_gemini(sql_prompt)
        )

        charts = []

        # -----------------------------
        # Execute charts independently
        # -----------------------------
        for item in plan:
            try:
                result_df = run_sql(engine, item["sql"])

                # ---- Data volume protection ----
                chart_type = item["chart_type"].lower()

                if chart_type == "scatter" and len(result_df) > MAX_POINTS_SCATTER:
                    result_df = result_df.sample(
                        n=MAX_POINTS_SCATTER,
                        random_state=42
                    )
                elif len(result_df) > MAX_POINTS_OTHER:
                    result_df = result_df.head(MAX_POINTS_OTHER)

                # ---- JSON safety ----
                result_df = clean_df_for_json(result_df)

                charts.append({
                    "title": item["title"],
                    "sql": item["sql"],
                    "chart_type": item["chart_type"],
                    "status": "success",
                    "rows_used": len(result_df),
                    "data": result_df.to_dict(orient="records"),
                })

            except Exception as chart_error:
                # 🔥 IMPORTANT: DO NOT FAIL WHOLE DASHBOARD
                charts.append({
                    "title": item.get("title", "Unknown Chart"),
                    "sql": item.get("sql", ""),
                    "chart_type": item.get("chart_type", ""),
                    "status": "error",
                    "error": str(chart_error),
                    "data": [],
                })

        # -----------------------------
        # Always return partial results
        # -----------------------------
        return {
            "kpis": intent.get("kpis", []),
            "charts": charts,
        }

    except Exception as e:
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
