import streamlit as st
from pathlib import Path

# Monta o caminho até a imagem da logo a partir da pasta onde o menu.py está
logo = Path(__file__).parent / "assets" / "imagens" / "logo.png"


def exibir_menu():
    # Abre a barra lateral (sem parênteses!)
    with st.sidebar:

        # Criamos um container invisível (border=False) DENTRO da sidebar.
        # É o st.container quem aceita horizontal_alignment="center" para
        # centralizar tudo que ficar dentro dele (como a imagem da logo).
        with st.container(border=False, horizontal_alignment="center"):
            if logo.exists():
                st.image(str(logo), width=60)

        # Para o título, text_alignment="center" centraliza o texto na largura toda da barra
        st.subheader("Tigela Roxa", text_alignment="center")

        # Espacinho visual antes dos botões
        st.divider()

        # Colunas [1, 4, 1] criam margens iguais na esquerda e na direita,
        # deixando os botões centralizados e do mesmo tamanho
        esq, meio, dir = st.columns([1, 4, 1])

        with meio:
            if st.button("Dashboard", use_container_width=True):
                st.switch_page("pages/Dashboard.py")

            if st.button("Criar Pedido", use_container_width=True):
                st.switch_page("pages/Criar_pedidos.py")

            if st.button("Pedidos", use_container_width=True):
                st.switch_page("pages/Gerenciador_Pedidos.py")

            if st.button("Produção", use_container_width=True):
                st.switch_page("pages/Painel_Producao.py")

            if st.button("Estoque", use_container_width=True):
                st.switch_page("pages/Estoque.py")

            if st.button("Relatório", use_container_width=True):
                st.switch_page("pages/Relatorio.py")