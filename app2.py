import streamlit as st
import pandas as pd
import numpy as np

st.title("Hello world: This is my first streamlit app: Mr.Jirakit ponkan ID:683020565-4")
import duckdb
from pathlib import Path

st.markdown("""
<style>
h1 {
    color: #40E0D0 !important;
}
</style>
""", unsafe_allow_html=True)

ROOT = Path(__file__).resolve().parent
DB_PATH = Path(__file__).resolve().parent / "northwind_dw.duckdb"


@st.cache_resource
def get_connection():
    return duckdb.connect(str(DB_PATH), read_only=True)


def query(sql):
    return get_connection().execute(sql).df()

tables = query("""
    select table_schema as schema,
           table_name as "table",
           table_type as type
    from information_schema.tables
    where table_schema in ('raw', 'main_staging', 'main_warehouse')
    order by case table_schema
                 when 'raw' then 1
                 when 'main_staging' then 2
                 when 'main_warehouse' then 3
             end,
             table_name
""")

table_details = []
for row in tables.itertuples(index=False):
    full_name = f'{row.schema}."{row.table}"'
    row_count = get_connection().execute(f"SELECT COUNT(*) FROM {full_name}").fetchone()[0]
    column_count = get_connection().execute(
        f"SELECT COUNT(*) FROM information_schema.columns "
        f"WHERE table_schema = '{row.schema}' AND table_name = '{row.table}'"
    ).fetchone()[0]
    table_details.append({
        "schema": row.schema,
        "table": row.table,
        "type": row.type,
        "rows": row_count,
        "columns": column_count,
    })

tables = pd.DataFrame(table_details)
st.table(tables)