from menu import exibir_menu
import pandas as pd
import streamlit as st

# 1. Configuração da página sempre antes de qualquer comando do Streamlit
st.set_page_config(
    page_title="Relatório - Tigela Roxa",
    layout="wide",
    initial_sidebar_state="expanded",
)

# 2. Menu lateral compartilhado
exibir_menu()

# 3. CSS seguindo o padrão visual da Página Inicial
st.markdown(
    """
    <style>
    .block-container {
        padding-top: 16px !important;
    }
    h1 {
        padding-top: 0px !important;
        margin-top: -16px !important;
    }
    .card-relatorio {
        background-color: #ffffff;
        border: 1px solid #e5e7eb;
        border-radius: 12px;
        padding: 18px;
    }
    .card-relatorio-valor {
        font-size: 26px;
        font-weight: 700;
        color: #111827;
        line-height: 1.2;
    }
    .card-relatorio-titulo {
        font-size: 13px;
        color: #6b7280;
        margin-top: 6px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def formatar_moeda(valor: float) -> str:
  """Formata valores numéricos para Real (R$)."""
  return (
      f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
  )


def carregar_receita_mensal() -> pd.DataFrame:
  """Retorna os dados diários de receita do mês.

  Quando database.py estiver implementado, basta buscar os dados reais aqui.
  """
  valores = [
      45.0,
      78.0,
      52.0,
      61.0,
      39.0,
      84.0,
      48.0,
      33.0,
      67.0,
      96.0,
      54.0,
      71.0,
      49.0,
      82.0,
      37.0,
      66.0,
      44.0,
      75.0,
      58.0,
      95.0,
      42.0,
      73.0,
      55.0,
      69.0,
      36.0,
      74.0,
      62.0,
      47.0,
      68.0,
      94.0,
  ]
  return pd.DataFrame({
      "Dia": [f"Dia {d:02d}" for d in range(1, len(valores) + 1)],
      "Receita (R$)": valores,
  })


# 4. Cabeçalho
st.title("Relatório")
st.caption("Resumo do dia")

# 5. Cards superiores (valores iniciais enquanto database.py está vazio)
cards = [
    ("Total de pedidos", "5"),
    ("Pedidos entregues", "2"),
    ("Receita diária", "R$ 67,67"),
    ("Receita mensal", "R$ 1.067,67"),
]

cols = st.columns(4)
for col, (titulo, valor) in zip(cols, cards):
  with col:
    st.markdown(
        f"""
            <div class="card-relatorio">
                <div class="card-relatorio-valor">{valor}</div>
                <div class="card-relatorio-titulo">{titulo}</div>
            </div>
            """,
        unsafe_allow_html=True,
    )

st.write("")

# 6. Área funcional do gráfico de Receita mensal
with st.container(border=True):
  topo_esq, topo_dir = st.columns([2, 2])

  with topo_esq:
    st.subheader("Receita mensal")
    st.caption("Acompanhamento diário com filtro interativo")

  with topo_dir:
    col_filtro, col_tipo = st.columns(2)
    with col_filtro:
      periodo = st.selectbox(
          "Período",
          ["Mês inteiro", "Últimos 15 dias", "Últimos 7 dias"],
          label_visibility="collapsed",
      )
    with col_tipo:
      tipo_grafico = st.selectbox(
          "Tipo de gráfico",
          ["Barras", "Linha"],
          label_visibility="collapsed",
      )

  df_base = carregar_receita_mensal()

  if periodo == "Últimos 15 dias":
    df_filtrado = df_base.tail(15)
  elif periodo == "Últimos 7 dias":
    df_filtrado = df_base.tail(7)
  else:
    df_filtrado = df_base

  total_periodo = df_filtrado["Receita (R$)"].sum()
  media_periodo = df_filtrado["Receita (R$)"].mean()

  m1, m2, _ = st.columns([1, 1, 2])
  m1.metric("Total no período", formatar_moeda(total_periodo))
  m2.metric("Média diária", formatar_moeda(media_periodo))

  if tipo_grafico == "Barras":
    st.bar_chart(
        df_filtrado,
        x="Dia",
        y="Receita (R$)",
        color="#7e22ce",
        use_container_width=True,
    )
  else:
    st.line_chart(
        df_filtrado,
        x="Dia",
        y="Receita (R$)",
        color="#7e22ce",
        use_container_width=True,
    )
