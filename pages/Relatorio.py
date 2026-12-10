import calendar
from datetime import date
import database as db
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

MESES_PT = {
    1: ("Janeiro", "Jan"),
    2: ("Fevereiro", "Fev"),
    3: ("Março", "Mar"),
    4: ("Abril", "Abr"),
    5: ("Maio", "Mai"),
    6: ("Junho", "Jun"),
    7: ("Julho", "Jul"),
    8: ("Agosto", "Ago"),
    9: ("Setembro", "Set"),
    10: ("Outubro", "Out"),
    11: ("Novembro", "Nov"),
    12: ("Dezembro", "Dez"),
}


def formatar_moeda(valor: float) -> str:
  """Formata valores numéricos para Real (R$)."""
  return (
      f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
  )


def gerar_ultimos_12_meses(data_ref: date) -> list[dict]:
  """Gera a lista cronológica dos últimos 12 meses até a data de referência."""
  lista = []
  ano, mes = data_ref.year, data_ref.month
  for _ in range(12):
    nome_longo, nome_curto = MESES_PT[mes]
    lista.append({
        "ano": ano,
        "mes": mes,
        "nome": f"{nome_longo} {ano}",
        "curto": f"{nome_curto}/{str(ano)[-2:]}",
    })
    mes -= 1
    if mes == 0:
      mes = 12
      ano -= 1
  lista.reverse()
  return lista


# Busca os pedidos reais do banco SQLite
pedidos = db.listar_pedidos()
pedidos_validos = [p for p in pedidos if p["status"] != "Cancelado"]
hoje = date.today()

# Cálculos reais dos 4 cards superiores (Resumo do dia e mês atual)
pedidos_hoje = [p for p in pedidos if p["data"] == hoje]
entregues_hoje = sum(1 for p in pedidos_hoje if p["status"] == "Entregue")
receita_diaria = sum(
    p["total"] for p in pedidos_hoje if p["status"] != "Cancelado"
)
receita_mensal = sum(
    p["total"]
    for p in pedidos_validos
    if p["data"].month == hoje.month and p["data"].year == hoje.year
)

# 4. Cabeçalho
st.title("Relatório")
st.caption("Resumo do dia")

# 5. Cards superiores conectados ao banco
cards = [
    ("Total de pedidos", str(len(pedidos_hoje))),
    ("Pedidos entregues", str(entregues_hoje)),
    ("Receita diária", formatar_moeda(receita_diaria)),
    ("Receita mensal", formatar_moeda(receita_mensal)),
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

meses_disponiveis = gerar_ultimos_12_meses(hoje)

# Estados de navegação
if "indice_mes" not in st.session_state:
  st.session_state.indice_mes = len(meses_disponiveis) - 1

if "periodo_rapido" not in st.session_state:
  st.session_state.periodo_rapido = "mes"  # "mes", "6m", "1a"

# 6. Área funcional do gráfico de Receita mensal
with st.container(border=True):
  topo_esq, topo_dir = st.columns([3, 1])

  with topo_esq:
    st.subheader("Receita mensal")
    subtitulos = {
        "mes": "Acompanhamento diário por mês",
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

  # Monta os dados reais conforme o filtro selecionado
  if st.session_state.periodo_rapido == "mes":
    mes_atual = meses_disponiveis[st.session_state.indice_mes]
    qtd_dias = calendar.monthrange(mes_atual["ano"], mes_atual["mes"])[1]

    soma_por_dia = {d: 0.0 for d in range(1, qtd_dias + 1)}
    for p in pedidos_validos:
      if (
          p["data"].year == mes_atual["ano"]
          and p["data"].month == mes_atual["mes"]
      ):
        soma_por_dia[p["data"].day] += p["total"]

    df_filtrado = pd.DataFrame({
        "Dia": [f"Dia {d:02d}" for d in range(1, qtd_dias + 1)],
        "Receita (R$)": [soma_por_dia[d] for d in range(1, qtd_dias + 1)],
    })
    eixo_x = "Dia"
    label_media = "Média diária"
  else:
    qtd_meses = {"6m": 6, "1a": 12}[st.session_state.periodo_rapido]
    recorte_meses = meses_disponiveis[-qtd_meses:]

    valores_meses = []
    for m in recorte_meses:
      total_m = sum(
          p["total"]
          for p in pedidos_validos
          if p["data"].year == m["ano"] and p["data"].month == m["mes"]
      )
      valores_meses.append(total_m)

    ordem_meses = [m["curto"] for m in recorte_meses]
    df_filtrado = pd.DataFrame({
        "Mês": pd.Categorical(
            ordem_meses, categories=ordem_meses, ordered=True
        ),
        "Receita (R$)": valores_meses,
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