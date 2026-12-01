import streamlit as st
from menu import exibir_menu

# 1. SEMPRE primeiro comando Streamlit da página!
st.set_page_config(
    page_title="Tigela Roxa - Produção",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# 2. CSS para remover o espaço vazio extra no topo e no final da página
st.markdown(
    """
    <style>
        .block-container {
            padding-top: 2rem !important;
            padding-bottom: 1rem !important;
        }
    </style>
    """,
    unsafe_allow_html=True
)

exibir_menu()

st.title("Painel de Produção")
st.write("X pedidos")

col1, col2, _ = st.columns([1, 1, 3], gap="small")

with col1:
    with st.container(border=True):
        st.metric(
            label="Pedidos pendentes",
            value=7
        )

with col2:
    with st.container(border=True):
        st.metric(
            label="Pedidos em andamento",
            value=5
        )
pedidos = [
    {
        "id": "#3666", 
        "status": "Pendente", 
        "cliente": "Marcel", 
        "item": "Tamanho do Açaí", 
        "adicionais": ["Banana", 
                       "Maçã", 
                       "Leite Ninho", 
                       "Granola", 
                       "Paçoca"], # <-- Lista com colchetes!
        "botao": "Marcar como pronto"
    },
    {
        "id": "#0133", 
        "status": "Pendente", 
        "cliente": "Leonid", 
        "item": "Tamanho do Açaí", 
        "adicionais": ["Morango"], # <-- Mesmo com 1 item, deixe entre colchetes
        "botao": "Iniciar sessão"
    },
    {
        "id": "#0670", 
        "status": "", 
        "cliente": "João", 
        "item": "Tamanho do Açaí", 
        "adicionais": [], # <-- Se não tiver adicionais, deixe lista vazia
        "botao": "Iniciar sessão"
    },
]
# 4. Removido o height=650 fixo para não criar espaço sobrando no final
with st.container(border=True):
    
    for i in range(0, len(pedidos), 2):
        col_esq, col_dir = st.columns(2, gap="medium")
        
        pares = [(col_esq, pedidos[i])]
        if i + 1 < len(pedidos):
            pares.append((col_dir, pedidos[i + 1]))
            
        for coluna, p in pares:
            with coluna:
                with st.container(border=True):
                    
                    # 1. CABEÇALHO COMPACTO (Confira o 'f' antes das aspas e o recuo!)
                    st.markdown(
                        f"""
                        <div style="
                            display: flex; 
                            justify-content: space-between; 
                            align-items: center; 
                            border-bottom: 1px solid #E6E9EF; 
                            padding-bottom: 6px; 
                            margin-bottom: 10px;
                        ">
                            <span style="font-weight: bold; color: #31333F;">{p['id']}</span>
                            <span style="color: #555555; font-size: 14px;">{p['status']}</span>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                    
                    # 2. NOME DO CLIENTE
                    st.subheader(p['cliente'], anchor=False)
                    
                    # 3. ITEM E ADICIONAIS LADO A LADO
                    c_item, c_adic = st.columns(2)
                    
                    with c_item:
                        st.info(p['item'])
                        
                    with c_adic:
                        with st.container(border=True):
                            if p['adicionais']:
                                st.markdown(f"**Adicionais ({len(p['adicionais'])}):**")
                                for item in p['adicionais']:
                                    st.markdown(f"• {item}")
                            else:
                                st.markdown("Sem adicionais")

                    # 4. BOTÃO CENTRALIZADO EM BAIXO
                    _, col_btn, _ = st.columns([1, 2, 1])
                    with col_btn:
                        if st.button(p['botao'], key=f"btn_{p['id']}", use_container_width=True):
                            st.toast(f"Ação executada no pedido {p['id']}!")