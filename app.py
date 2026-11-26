import streamlit as st

# st.title("🍇 Tigela Roxa - Teste")

# # 1. Cria um campo de texto e guarda o que o usuário digitou na variável 'cliente'
# cliente = st.text_input("Nome do cliente:")

# # 2. Cria um menu suspenso e guarda a escolha na variável 'tamanho'
# tamanho = st.selectbox("Escolha o tamanho:", ["P (300g)", "M (500g)", "G (1kg)", "GG (1,5kg)"])

# # 3. Cria um botão. O código dentro do 'if' só roda quando o botão for clicado!
# if st.button("Registrar Pedido"):
#     if cliente == "":
#         st.error("Digite o nome do cliente primeiro!")
#     else:
#         st.success(f"Pedido de {cliente} ({tamanho}) registrado com sucesso!")



if "pagina" not in st.session_state:
    st.session_state.pagina = "Dashboard"



with st.sidebar:

    with st.container():
            col_foto, col_titulo = st.columns([1,2], vertical_alignment="center")
            with col_foto:
                 st.image("assets/imagens/logo.png")

            with col_titulo:
                 st.title("Tigela Roxa")



    with st.container():
            
            esq, meio, dir = st.columns([1,4,1])
              
            with meio:
                st.button("dashboard", use_container_width=True)
                st.button("pedido", use_container_width=True)
                st.button("produção", use_container_width=True)
                st.button("estoque", use_container_width=True)
                st.button("relatorio", use_container_width=True)

with st.container:
     
     with st.container():
          card1, card2, car3 ,car4 = st.columns([4], vertical_alignment="center", layout="wide")

        # with card1:
        #     st.button("relatorio", use_container_width=True)
            # st.title("Tigela Roxa") = st.columns([1,2], vertical_alignment="center")

        # with st.container():