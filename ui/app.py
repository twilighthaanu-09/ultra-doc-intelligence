import streamlit as st
import requests

API = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Ultra Doc Intelligence",
    layout="wide"
)

# ---------- THEME ----------
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg,#0b1026,#141b4d);
    color: #e6e9f2;
}
section[data-testid="stSidebar"] {
    background: #070b1f;
}
[data-testid="stMetric"] {
    background: rgba(99,102,241,0.18);
    padding: 14px;
    border-radius: 14px;
}
.stButton>button {
    background: linear-gradient(90deg,#5b6cff,#7c3aed);
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 600;
    height: 3em;
}
</style>
""", unsafe_allow_html=True)


# ---------- SIDEBAR ----------
st.sidebar.title("Ultra Doc Intelligence")
st.sidebar.success("System Active")


# ---------- HEADER ----------
st.title("Ultra Doc Intelligence")
st.caption("AI system for semantic understanding of logistics documents")


# ---------- UPLOAD ----------
st.markdown("### Upload Document")

uploaded = st.file_uploader(
    "Upload PDF",
    type=["pdf"]
)

if uploaded:

    with st.spinner("Indexing document..."):

        response = requests.post(
            f"{API}/upload",
            files={"file": uploaded.getvalue()}
        )

        # ⭐ CRITICAL SAFETY
        if response.status_code != 200:
            st.error("Backend crashed. Check FastAPI terminal.")
            st.write(response.text)
            st.stop()

        res = response.json()

    st.success("Document indexed successfully.")

    col1, col2 = st.columns(2)

    col1.metric("Chunks Created", res["chunks_created"])
    col2.metric("Ingestion Time", res["ingestion_time_sec"])


# ---------- QUERY ----------
st.markdown("---")
st.markdown("### Query Document")

question = st.text_input("Enter your question")

if st.button("Run Query"):

    if not question.strip():
        st.warning("Please enter a question.")
        st.stop()

    with st.spinner("Searching..."):

        response = requests.post(
            f"{API}/ask",
            params={"q": question}
        )

        if response.status_code != 200:
            st.error("Backend crashed.")
            st.write(response.text)
            st.stop()

        res = response.json()

    st.info(res["answer"])

    col1, col2, col3 = st.columns(3)

    col1.metric("Confidence", res["confidence"])
    col2.metric("Chunks Retrieved", res["chunks_retrieved"])
    col3.metric("Latency", res["latency_sec"])

    with st.expander("Sources"):
        for s in res["sources"]:
            st.write(s)


# ---------- EXTRACTION ----------
st.markdown("---")

if st.button("Extract Structured Data"):

    response = requests.post(f"{API}/extract")

    if response.status_code != 200:
        st.error("Extraction failed.")
        st.write(response.text)
        st.stop()

    st.code(response.json(), language="json")
