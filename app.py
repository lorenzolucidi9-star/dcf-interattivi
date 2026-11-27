import streamlit as st
st.set_page_config(page_title="Enel — DCF", page_icon="📈", layout="wide")
st.markdown("<style>div.block-container{padding-top:3.2rem;max-width:1200px}</style>", unsafe_allow_html=True)
from ui import render
render("enel")
