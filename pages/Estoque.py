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

estoque = [
    {"item": "Polpa de Açaí",    "categoria": "Ingrediente", "quant": "8kg",     "min": "15kg",    "status": "Crítico"},
    {"item": "Granola",          "categoria": "Complemento", "quant": "3kg",     "min": "5kg",     "status": "Crítico"},
    {"item": "Banana",           "categoria": "Complemento", "quant": "30 unid", "min": "20 unid", "status": "OK"},
    {"item": "Leite condensado", "categoria": "Complemento", "quant": "12 lata", "min": "6 latas", "status": "OK"},
    {"item": "Nutella",          "categoria": "Complemento", "quant": "1 pote",  "min": "2 potes", "status": "Crítico"},
    {"item": "G",                "categoria": "Embalagem",   "quant": "45 unid", "min": "30 unid", "status": "OK"},
    {"item": "P",                "categoria": "Embalagem",   "quant": "28 unid", "min": "30 unid", "status": "Crítico"},
]

# Guarda qual categoria está selecionada (começa em TODOS)
if "cat_estoque" not in st.session_state:
    st.session_state.cat_estoque = "TODOS"

# Mapeia o texto do botão para o nome da categoria nos itens
mapa_categorias = {
    "TODOS": "TODOS",
    "INGREDIENTES": "Ingrediente",
    "EMBALAGENS": "Embalagem",
    "COMPLEMENTOS": "Complemento"
}

# Moldura principal
with st.container(border=True):
    
    # 1. BARRA DE FILTROS NO TOPO (4 botões ocupando a largura toda)
    botoes = ["TODOS", "INGREDIENTES", "EMBALAGENS", "COMPLEMENTOS"]
    cols_btn = st.columns(4, gap="small")
    
    for col, nome_btn in zip(cols_btn, botoes):
        # Destaca o botão selecionado com type="primary" (igual ao "TODOS" mais escuro da imagem)
        tipo = "primary" if st.session_state.cat_estoque == nome_btn else "secondary"
        if col.button(nome_btn, key=f"filtro_{nome_btn}", type=tipo, use_container_width=True):
            st.session_state.cat_estoque = nome_btn
            st.rerun()

    # Filtra a lista de acordo com o botão clicado
    filtro_atual = mapa_categorias[st.session_state.cat_estoque]
    itens_filtrados = [
        i for i in estoque 
        if filtro_atual == "TODOS" or i["categoria"] == filtro_atual
    ]

    # 2. CABEÇALHO DA TABELA (Item | Categoria | Quant. | Min. | STATUS)
    with st.container(border=True):
        h1, h2, h3, h4, h5 = st.columns([2, 1.5, 1, 1, 1])
        h1.markdown("**Item**")
        h2.markdown("**Categoria**")
        h3.markdown("**Quant.**")
        h4.markdown("**Min.**")
        h5.markdown("**STATUS**")

    # 3. LINHAS DE ITENS (Cada item em sua própria caixa com borda)
    for prod in itens_filtrados:
        with st.container(border=True):
            c1, c2, c3, c4, c5 = st.columns([2, 1.5, 1, 1, 1])
            
            c1.write(prod["item"])
            c2.write(prod["categoria"])
            c3.write(prod["quant"])
            c4.write(prod["min"])
            
            # Destaque visual para o status Crítico vs OK
            if prod["status"] == "Crítico":
                c5.markdown(":red[**Crítico**]")
            else:
                c5.markdown(":green[**OK**]")