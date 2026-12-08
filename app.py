import streamlit as st
st.set_page_config(page_title="Valuation Lab — DCF", page_icon="📈", layout="wide")
st.markdown("<style>div.block-container{padding-top:3.2rem;max-width:1200px}</style>", unsafe_allow_html=True)
from specs import SPECS
from ui import render

# Società da mostrare: ?company=enel | ferrari nell'indirizzo (default Enel, come l'embed già presente nel sito).
NAMES = {"enel": "Enel", "ferrari": "Ferrari"}
if "company" not in st.session_state:
    q = st.query_params.get("company", "enel")
    st.session_state["company"] = q if q in SPECS else "enel"
st.radio("company", list(NAMES), format_func=NAMES.get, horizontal=True, key="company",
         label_visibility="collapsed")
render(st.session_state["company"])
