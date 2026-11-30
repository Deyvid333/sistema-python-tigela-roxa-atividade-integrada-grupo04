import streamlit as st
from menu import exibir_menu

exibir_menu()

st.set_page_config(
    page_title="Tigela Roxa - Estoques",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.title("Estoque")
st.write("42 Pedidos")

col1, col2, col3 = st.columns([1,1,1],width=600)

with col1:
    with st.container(border=True):
        st.metric(
            label="Igredientes",
            value=35,
            delta=""
        )
with col2:
    with st.container(border=True):
        st.metric(
            label="Embalagens",
            value=67,
            delta=""
        )
with col3:
    with st.container(border=True):
        st.metric(
            label="Complementos",
            value=76,
            delta=""
        )

with st.container(border=True):
    st.button("Todos")