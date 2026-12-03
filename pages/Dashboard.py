import streamlit as st
from datetime import date
from menu import exibir_menu
import database as db

# 1. Configuração da página sempre antes do menu
st.set_page_config(
    page_title="Tigela Roxa - Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

exibir_menu()


def formatar_reais(valor):
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


# Busca os dados reais do banco SQLite
pedidos = db.listar_pedidos()
estoque = db.listar_estoque()
hoje = date.today()

# ==========================================================
# CÁLCULOS DOS 4 INDICADORES DO TOPO
# ==========================================================
pedidos_hoje = [p for p in pedidos if p["data"] == hoje]
entregues_hoje = sum(1 for p in pedidos_hoje if p["status"] == "Entregue")

# Receita soma apenas pedidos que NÃO foram cancelados
receita_dia = sum(p["total"] for p in pedidos_hoje if p["status"] != "Cancelado")
receita_mes = sum(
    p["total"] for p in pedidos
    if p["data"].month == hoje.month and p["data"].year == hoje.year and p["status"] != "Cancelado"
)

# Filtra os itens que estão com quantidade menor ou igual ao limite crítico
itens_criticos = [i for i in estoque if i["quant"] <= i["critico"]]

st.title("Dashboard")

# Mantém os 4 cards centralizados usando texto nativo (sem CSS extra)
col1, col2, col3, col4 = st.columns(4)

with col1:
    with st.container(border=True, height=140, vertical_alignment="center"):
        st.markdown("Pedidos hoje", text_alignment="center")
        st.markdown(f"## {len(pedidos_hoje)}", text_alignment="center")
        # st.markdown(f":green[{entregues_hoje} entregue(s)]", text_alignment="center")

with col2:
    with st.container(border=True, height=140, vertical_alignment="center"):
        st.markdown("Receita do dia", text_alignment="center")
        st.markdown(f"## {formatar_reais(receita_dia)}", text_alignment="center")

with col3:
    with st.container(border=True, height=140, vertical_alignment="center"):
        st.markdown("Receita do mês", text_alignment="center")
        st.markdown(f"## {formatar_reais(receita_mes)}", text_alignment="center")

with col4:
    with st.container(border=True, height=140, vertical_alignment="center"):
        st.markdown("Estoque crítico", text_alignment="center")
        cor_critico = ":red" if len(itens_criticos) > 0 else ":green"
        st.markdown(f"## {cor_critico}[{len(itens_criticos)}]", text_alignment="center")

st.divider()

# ==========================================================
# DUAS COLUNAS INFERIORES: PEDIDOS RECENTES E ESTOQUE BAIXO
# ==========================================================
col_esq, col_dir = st.columns(2)

with col_esq:
    with st.container(border=True, height=450):
        st.subheader("Pedidos recentes")

        if not pedidos:
            st.info("Nenhum pedido cadastrado ainda.")
        else:
            for p in pedidos[:8]:
                c1, c2, c3 = st.columns([2.2, 1.3, 1.2])
                c1.write(f"**{p['codigo']}** — {p['cliente']}")
                c2.write(p["status"])
                c3.write(formatar_reais(p["total"]))

with col_dir:
    with st.container(border=True, height=450):
        st.subheader("Estoque baixo (Crítico)")

        if not itens_criticos:
            st.success("Nenhum item em nível crítico no momento!")
        else:
            for item in itens_criticos:
                e1, e2 = st.columns([2, 2])
                e1.markdown(f":red[**{item['item']}**]")
                e2.write(f"{item['quant']:g} {item['unidade']} / mín. {item['critico']:g} {item['unidade']}")