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
        padding-top: 2.5rem !important;
    }
    h1 {
        padding-top: 0px !important;
        margin-top: 0px !important;
    }
    .card-relatorio {
        background-color: var(--background-color);
        border: 1px solid #e5e7eb;
        border-radius: 12px;
        padding: 18px;
    }
    .card-relatorio-valor {
        font-size: 26px;
        font-weight: 700;
        color: var(--text-color);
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

# Lista de meses para navegação (você pode expandir ou puxar do banco depois)
meses_disponiveis = [
    {"nome": "Janeiro 2026", "curto": "Jan/26", "fator": 2.1},
    {"nome": "Fevereiro 2026", "curto": "Fev/26", "fator": 1.7},
    {"nome": "Março 2026", "curto": "Mar/26", "fator": 1.3},
    {"nome": "Abril 2026", "curto": "Abr/26", "fator": 1.1},
    {"nome": "Maio 2026", "curto": "Mai/26", "fator": 1.0},
    {"nome": "Junho 2026", "curto": "Jun/26", "fator": 0.95},
    {"nome": "Julho 2026", "curto": "Jul/26", "fator": 1.0},
    {"nome": "Agosto 2026", "curto": "Ago/26", "fator": 0.75},
    {"nome": "Setembro 2026", "curto": "Set/26", "fator": 0.85},
    {"nome": "Outubro 2026", "curto": "Out/26", "fator": 0.92},
    {"nome": "Novembro 2026", "curto": "Nov/26", "fator": 1.10},
    {"nome": "Dezembro 2026", "curto": "Dez/26", "fator": 1.00},
]

# Estados de navegação
if "indice_mes" not in st.session_state:
  st.session_state.indice_mes = len(meses_disponiveis) - 1

if "periodo_rapido" not in st.session_state:
  st.session_state.periodo_rapido = "mes"  # "mes", "3m", "6m", "1a"

# 6. Área funcional do gráfico de Receita mensal
with st.container(border=True):
  topo_esq, topo_dir = st.columns([3, 1])

  with topo_esq:
    st.subheader("Receita mensal")
    subtitulos = {
        "mes": "Acompanhamento diário por mês",
        "3m": "Consolidado dos últimos 3 meses",
        "6m": "Consolidado dos últimos 6 meses",
        "1a": "Consolidado do último ano (12 meses)",
    }
    st.caption(subtitulos[st.session_state.periodo_rapido])

  with topo_dir:
    tipo_grafico = st.selectbox(
        "Tipo de gráfico",
        ["Barras", "Linha"],
        label_visibility="collapsed",
    )

  base_df = carregar_receita_mensal()

  # Monta os dados conforme o filtro selecionado (mês único ou períodos acumulados)
  if st.session_state.periodo_rapido == "mes":
    mes_atual = meses_disponiveis[st.session_state.indice_mes]
    df_filtrado = base_df.copy()
    df_filtrado["Receita (R$)"] = df_filtrado["Receita (R$)"] * mes_atual["fator"]
    eixo_x = "Dia"
    label_media = "Média diária"
  else:
    qtd_meses = {"3m": 3, "6m": 6, "1a": 12}[st.session_state.periodo_rapido]
    recorte_meses = meses_disponiveis[-qtd_meses:]
    soma_base = base_df["Receita (R$)"].sum()

    ordem_meses = [m["curto"] for m in recorte_meses]
    df_filtrado = pd.DataFrame({
      "Mês": pd.Categorical(
        ordem_meses, categories=ordem_meses, ordered=True
      ),
      "Receita (R$)": [soma_base * m["fator"] for m in recorte_meses],
    })
    eixo_x = "Mês"
    label_media = "Média mensal"

  total_periodo = df_filtrado["Receita (R$)"].sum()
  media_periodo = df_filtrado["Receita (R$)"].mean()

  m1, m2, _ = st.columns([1, 1, 2])
  m1.metric("Total no período", formatar_moeda(total_periodo))
  m2.metric(label_media, formatar_moeda(media_periodo))

  # Renderiza o gráfico
  if tipo_grafico == "Barras":
    st.bar_chart(
        df_filtrado,
        x=eixo_x,
        y="Receita (R$)",
        color="#7e22ce",
        use_container_width=True,
    )
  else:
    st.line_chart(
        df_filtrado,
        x=eixo_x,
        y="Receita (R$)",
        color="#7e22ce",
        use_container_width=True,
    )

  # 7. BARRA DE NAVEGAÇÃO (SELEÇÃO DE MÊS CENTRALIZADA + 6M E 1 ANO À DIREITA)
  _, col_ant, col_mes, col_prox, col_espaco_dir, col_6m, col_1a = st.columns(
      [3.3, 0.4, 1.5, 0.4, 0.7, 1.4, 1.2]
  )

  with col_ant:
    if st.button(
        "◀",
        key="btn_mes_anterior",
        disabled=(
            st.session_state.periodo_rapido != "mes"
            or st.session_state.indice_mes == 0
        ),
        use_container_width=True,
    ):
      st.session_state.indice_mes -= 1
      st.rerun()

  with col_mes:
    if st.session_state.periodo_rapido == "mes":
      label_popover = meses_disponiveis[st.session_state.indice_mes]["nome"]
    else:
      label_popover = {
          "6m": "Últimos 6 meses",
          "1a": "Último ano",
      }[st.session_state.periodo_rapido]

    with st.popover(label_popover, use_container_width=True):
      for i, m in enumerate(meses_disponiveis):
        is_atual = (
            st.session_state.periodo_rapido == "mes"
            and i == st.session_state.indice_mes
        )
        if st.button(
            m["nome"],
            key=f"opt_mes_{i}",
            use_container_width=True,
            type="primary" if is_atual else "secondary",
        ):
          st.session_state.periodo_rapido = "mes"
          st.session_state.indice_mes = i
          st.rerun()

  with col_prox:
    if st.button(
        "▶",
        key="btn_mes_proximo",
        disabled=(
            st.session_state.periodo_rapido != "mes"
            or st.session_state.indice_mes == len(meses_disponiveis) - 1
        ),
        use_container_width=True,
    ):
      st.session_state.indice_mes += 1
      st.rerun()

  with col_6m:
    if st.button(
        "Últimos 6 meses",
        key="btn_6m",
        type="primary" if st.session_state.periodo_rapido == "6m" else "secondary",
        use_container_width=True,
    ):
      st.session_state.periodo_rapido = (
          "mes" if st.session_state.periodo_rapido == "6m" else "6m"
      )
      st.rerun()

  with col_1a:
    if st.button(
        "Último ano",
        key="btn_1a",
        type="primary" if st.session_state.periodo_rapido == "1a" else "secondary",
        use_container_width=True,
    ):
      st.session_state.periodo_rapido = (
          "mes" if st.session_state.periodo_rapido == "1a" else "1a"
      )
      st.rerun()
