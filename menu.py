# Importação das bibliotecas
import streamlit as st
from pathlib import Path


logo = Path(__file__).parent / "assets" / "imagens" / "logo.png"

# Função responsável por criar o menu lateral
def exibir_menu():

    
    with st.sidebar:
        if logo.exists():
            st.image(str(logo), width=50)

        st.subheader("Tigela Roxa")

      
        esq, meio, dir = st.columns([1, 4, 1])

        with meio:

            if st.button("Dashboard", use_container_width=True):
                st.switch_page("pages/Dashboard.py")

            if st.button("Criar Pedido", use_container_width=True):
                st.switch_page("pages/Criar_Pedidos.py")

            
            if st.button("Pedidos", use_container_width=True):
                st.switch_page("pages/Gerenciador_Pedidos.py")

            
            if st.button("Produção", use_container_width=True):
                st.switch_page("pages/Painel_Producao.py")

            
            if st.button("Estoque", use_container_width=True):
                st.switch_page("pages/Estoque.py")

            
            if st.button("Relatório", use_container_width=True):
                st.switch_page("pages/Relatorio.py")