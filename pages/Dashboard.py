
# Importação da biblioteca Streamlit
import streamlit as st
from menu import exibir_menu

exibir_menu()
# Configuração da página do Dashboard
# O layout wide permite utilizar uma área maior da tela
# O menu lateral será iniciado expandido
st.set_page_config(
    page_title="Tigela Roxa - Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Exibe o título principal da página
st.title("Página Inicial")

# Cria quatro colunas para os indicadores
col1, col2, col3, col4 = st.columns([1,1.5,1.5,1])

# quantidade de pedidos
with col1:
    with st.container(border=True, height=135):
        st.metric(
            label="Pedidos hoje",
            value=5,
            delta="2 entregues"
        )

# receita do dia
with col2:
    with st.container(border=True, height=135):
        st.metric(
            label="Receita do dia",
            value="R$ 750,00",
            delta=""
        )

# receita do mês

with col3:
    with st.container(border=True, height=135):
        st.metric(
            label="Receita do mês",
            value="R$ 1.249,00",
            delta=""
        )

# estoque baixo
with col4:
    with st.container(border=True, height=135):
        st.metric(
            label="Estoque baixo",
            value="R$ 1.249,00",
            delta=""
        )

col15, col16 = st.columns(2)

with col15:
    # Aba de Pedidos recentes
    with st.container(border=True,width=550,height="content"):

        st.subheader("Pedidos recentes")
        with st.container(height=250, border=False):
            # Oculta a barra de rolagem do container de pedidos
            st.html("""
            <style>
                .st-key-pedidos_recentes * {
                    scrollbar-width: none;
                }

                .st-key-pedidos_recentes *::-webkit-scrollbar {
                    display: none;
                }
            </style>
            """)
                # lista de pedidos
            st.write("Josevaldo  Preparando - R$50,00")
            st.write("Closevaldo Preparando - R$37,50")
            st.write("Osvaldo    Pendente   - R$25,00")
            st.write("Jenivaldo  Pendente   - R$37,45")    
            st.write("Larivaldo  Pendente   - R$20,90")    
            st.write("Mariano    Pendente   - R$15,50")    
            st.write("Pedricio   Pendente   - R$60,34")    
            st.write("Mario      Pendente   - R$25,70")   

with col16:
    # Aba de Estoque Baixo
    with st.container(border=True,width=550):
        
        st.subheader("Estoque baixo")

        st.write("Açai     14kg / min. 16kg")
        st.write("Granola    6kg / min. 8kg")
        st.write("Morango    4kg / min. 6kg")
        st.write("nutela    4kg / min. 10kg")
        st.write()
        st.write()
        st.write()
        st.write()