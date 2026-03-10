# =============================
# PROMPT 1: BRD + DATA CONTEXT
# =============================

def build_intent_prompt(brd_text, columns, dtypes, sample_rows):
    return f"""
You are an analytics expert.

You MUST use the dataset context below to ground your analysis.
Do NOT invent columns.
Choose metrics ONLY from the provided columns.

Your tasks:
1. Extract KPIs relevant to the BRD
2. Identify required analyses
3. If chart types are explicitly mentioned in BRD, use them
4. If NOT mentioned, infer the most appropriate chart type

Chart type options:
bar, line, histogram, scatter, box, pie, area

Return ONLY valid JSON.

Format:
{{
  "kpis": ["..."],
  "charts": [
    {{
      "title": "...",
      "analysis_goal": "...",
      "metric": "...",
      "dimension": "...",
      "chart_type": "...",
      "inferred": true | false
    }}
  ]
}}

DATASET COLUMNS:
{columns}

DATA TYPES:
{dtypes}

SAMPLE ROWS:
{sample_rows}

BRD:
{brd_text}
"""

# =============================
# PROMPT 2: CHART → SQL
# =============================

def build_sql_prompt(intent, table_name, columns):
    quoted_columns = ", ".join([f'"{c}"' for c in columns])

    return f"""
You are a **PostgreSQL SQL expert**.

DATABASE ENGINE:
- PostgreSQL (STRICT GROUP BY semantics)

CRITICAL SQL RULES (MUST FOLLOW EXACTLY):
1. PostgreSQL requires EVERY non-aggregated field in SELECT or ORDER BY
   to appear in GROUP BY.
2. If you need to bucket numeric values using CASE expressions:
   - ALWAYS compute the bucket in a SUBQUERY
   - NEVER reference raw columns in ORDER BY
   - GROUP ONLY by the bucket alias in the outer query
3. NEVER mix raw columns with aggregated results in the same query level.

IDENTIFIER RULES:
- ALWAYS double-quote table names
- ALWAYS double-quote column names
- NEVER use unquoted identifiers
- Use ONLY these columns:
  {quoted_columns}

QUERY STRUCTURE RULES:
- Perform row-level transformations (bucketing, classification) in a subquery
- Perform aggregation ONLY in the outer query
- ORDER BY only derived or grouped fields

OUTPUT REQUIREMENTS:
- Return ONLY a valid JSON array
- Each item MUST contain:
  - title
  - sql
  - chart_type

TABLE NAME (MUST BE DOUBLE-QUOTED):
"{table_name}"

CHART INTENT:
{intent}
"""
