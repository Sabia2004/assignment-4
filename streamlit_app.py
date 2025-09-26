import os
import streamlit as st
import pandas as pd
from supabase import create_client
from dotenv import load_dotenv
import json
import plotly.express as px

# Load environment variables
load_dotenv()
SUPA_URL = os.getenv("SUPABASE_URL")
SUPA_KEY = os.getenv("SUPABASE_KEY")
TABLE = os.getenv("SUPABASE_TABLE", "documents")

if not SUPA_URL or not SUPA_KEY:
    st.error("Missing SUPABASE_URL or SUPABASE_KEY environment variables")
    st.stop()

# Supabase client
supabase = create_client(SUPA_URL, SUPA_KEY)

st.set_page_config(page_title="PDF Collector UI", layout="wide")
st.title("PDF Collector — Skin Care Routine")

# Fetch latest records
@st.cache_data(ttl=300)
def fetch_latest(limit=50):
    try:
        res = supabase.from_(TABLE).select("*").order("updated_at", desc=True).limit(limit).execute()
        return pd.DataFrame(res.data or [])
    except Exception as e:
        st.error(f"Error fetching data: {e}")
        return pd.DataFrame()

df = fetch_latest(50)

if df.empty:
    st.write("No records found.")
else:
    st.subheader("Latest entries")
    st.dataframe(df[["id", "title", "section", "summary", "extracted_at", "updated_at"]])

    st.subheader("Record detail")
    id_choice = st.selectbox("Choose id:", options=df["id"].tolist())
    rec = df[df["id"] == id_choice].iloc[0]

    st.write("**Title:**", rec["title"])
    st.write("**Section:**", rec["section"])
    st.write("**Summary:**", rec["summary"])

    try:
        kp = json.loads(rec.get("key_points") or "[]")
    except json.JSONDecodeError:
        kp = []
    st.write("**Key points:**")
    for k in kp:
        st.write("-", k)

    st.subheader("Summary word counts")
    df["summary_word_count"] = df["summary"].fillna("").apply(lambda s: len(s.split()))
    st.bar_chart(df.set_index("id")["summary_word_count"])

    st.subheader("Section distribution")
    section_counts = df["section"].fillna("None").value_counts()
    fig = px.pie(values=section_counts.values, names=section_counts.index, title="Section distribution")
    st.plotly_chart(fig)

    csv = df.to_csv(index=False)
    st.download_button("Download CSV", csv, "latest_records.csv")
