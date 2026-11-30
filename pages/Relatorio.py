import streamlit as st
from menu import exibir_menu

exibir_menu()

st.set_page_config(
    page_title="Tigela Roxa - Relatório",
    layout="centered",
    initial_sidebar_state="collapsed"
)