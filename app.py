import streamlit as st
from pathlib import Path

# Configuração inicial da página
st.set_page_config(
    page_title="Tigela Roxa",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# ==================================
# TELA INICIAL
# ==================================

# Container principal
with st.container():

    # Centraliza o conteúdo
    esq, meio, dir = st.columns([1, 9, 1])

    with meio:
        st.space("xxlarge")
        st.space("xxlarge")
        # Título do sistema
        st.title("🍇 Tigela Roxa")

        # Espaçamento vertical
        st.space("xsmall")

        # Botão de entrada
        if st.button("Entrar", use_container_width=True):
            st.switch_page("pages/Dashboard.py")


