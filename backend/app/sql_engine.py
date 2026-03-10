import pandas as pd
from sqlalchemy import text


def run_sql(engine, sql: str) -> pd.DataFrame:
    """
    Execute a SQL query and return the result as a Pandas DataFrame.
    """

    with engine.connect() as conn:
        return pd.read_sql(
            text(sql),
            conn
        )
