from datetime import date
import importlib
import database as db
from menu import exibir_menu
import streamlit as st

importlib.reload(db)

st.set_page_config(
    page_title="Tigela Roxa - Estoques",
    layout="wide",
    initial_sidebar_state="collapsed",
)

exibir_menu()

# Esconde o texto "Press Enter to submit form" nos formulários
st.markdown(
    """
    <style>
    [data-testid="InputInstructions"],
    div[data-baseweb="input"] + div {
        display: none !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def calcular_status(quant, critico, medio):
  if quant <= critico:
    return "Crítico", ":red[**Crítico**]"
  elif quant <= medio:
    return "Médio", ":orange[**Médio**]"
  else:
    return "Alto", ":green[**Alto**]"


# Carrega o estoque atualizado do banco SQLite
estoque = db.listar_estoque()

if "cat_estoque" not in st.session_state:
  st.session_state.cat_estoque = "TODOS"

# Limpa os campos de movimentação após registrar com sucesso
if st.session_state.get("limpar_mov_estoque", False):
  st.session_state["input_qtd_mov"] = 1.0
  st.session_state["input_motivo_mov"] = ""
  st.session_state.limpar_mov_estoque = False

st.title("Estoque")
st.write(f"{len(estoque)} itens cadastrados")

total_ing = sum(1 for i in estoque if i["categoria"] == "Ingrediente")
total_emb = sum(1 for i in estoque if i["categoria"] == "Embalagem")
total_comp = sum(1 for i in estoque if i["categoria"] == "Complemento")

col1, col2, col3 = st.columns(3)
with col1:
  with st.container(border=True):
    st.metric(label="Ingredientes", value=total_ing)
with col2:
  with st.container(border=True):
    st.metric(label="Embalagens", value=total_emb)
with col3:
  with st.container(border=True):
    st.metric(label="Complementos", value=total_comp)

aba_visao, aba_mov, aba_cadastro, aba_historico = st.tabs([
    "📦 Visão Geral",
    "🔄 Movimentar Estoque",
    "➕ Cadastrar / Editar",
    "📅 Histórico por Dia",
])

# ABA 1: VISÃO GERAL
with aba_visao:
  mapa_categorias = {
      "TODOS": "TODOS",
      "INGREDIENTES": "Ingrediente",
      "EMBALAGENS": "Embalagem",
      "COMPLEMENTOS": "Complemento",
  }

  with st.container(border=True):
    botoes = ["TODOS", "INGREDIENTES", "EMBALAGENS", "COMPLEMENTOS"]
    cols_btn = st.columns(4, gap="small")

    for col, nome_btn in zip(cols_btn, botoes):
      tipo = (
          "primary" if st.session_state.cat_estoque == nome_btn else "secondary"
      )
      if col.button(
          nome_btn,
          key=f"filtro_{nome_btn}",
          type=tipo,
          use_container_width=True,
      ):
        st.session_state.cat_estoque = nome_btn
        st.rerun()

    filtro_atual = mapa_categorias[st.session_state.cat_estoque]
    itens_filtrados = [
        i
        for i in estoque
        if filtro_atual == "TODOS" or i["categoria"] == filtro_atual
    ]

    with st.container(border=True):
      h1, h2, h3, h4, h5, h6 = st.columns([2, 1.3, 1, 1.5, 1.2, 1])
      h1.markdown("**Item**")
      h2.markdown("**Categoria**")
      h3.markdown("**Quant.**")
      h4.markdown("**Limites (Crít. / Méd.)**")
      h5.markdown("**Adicional no Açaí**")
      h6.markdown("**STATUS**")

    for prod in itens_filtrados:
      _, status_formatado = calcular_status(
          prod["quant"], prod["critico"], prod["medio"]
      )
      with st.container(border=True):
        c1, c2, c3, c4, c5, c6 = st.columns([2, 1.3, 1, 1.5, 1.2, 1])
        c1.write(prod["item"])
        c2.write(prod["categoria"])
        c3.write(f"{prod['quant']:g} {prod['unidade']}")
        c4.write(
            f"≤ {prod['critico']:g} / ≤ {prod['medio']:g} {prod['unidade']}"
        )
        c5.write(
            f"+ R$ {prod['preco_adicional']:.2f}"
            if prod["preco_adicional"] > 0
            else "Incluso / N/A"
        )
        c6.markdown(status_formatado)

# ABA 2: MOVIMENTAR ESTOQUE
with aba_mov:
  st.subheader("Registrar Entrada, Devolução ou Saída")
  nomes_itens = [i["item"] for i in estoque]

  if not nomes_itens:
    st.info("Nenhum item cadastrado no estoque.")
  else:
    with st.container(border=True):
      c1, c2 = st.columns(2)
      item_escolhido = c1.selectbox(
          "Produto", nomes_itens, key="sel_prod_movimentacao"
      )
      prod_mov = next(i for i in estoque if i["item"] == item_escolhido)
      unidade_atual = prod_mov["unidade"]

      tipo_mov = c2.selectbox(
          "Tipo de movimentação",
          [
              "Entrada (Fornecedor / Compra)",
              "Devolução (Cancelamento reaproveitável)",
              "Saída (Uso manual / Perda)",
          ],
          key="sel_tipo_movimentacao",
      )

      c3, c4 = st.columns(2)
      with c3:
        col_num, col_unid = st.columns([4, 1], vertical_alignment="bottom")
        qtd_mov = col_num.number_input(
            f"Quantidade ({unidade_atual}) — Saldo atual:"
            f" {prod_mov['quant']:g} {unidade_atual}",
            min_value=0.1,
            step=1.0,
            value=1.0,
            key="input_qtd_mov",
        )
        col_unid.markdown(f"**{unidade_atual}**")

      data_mov = c4.date_input(
          "Data da movimentação",
          value=date.today(),
          format="DD/MM/YYYY",
          key="input_data_mov",
      )

      motivo = st.text_input(
          "Motivo / Observação",
          placeholder="Ex: Caminhão chegou, cancelamento pedido #3666...",
          key="input_motivo_mov",
      )

      if st.button("Registrar movimentação", type="primary"):
        if tipo_mov.startswith("Saída"):
          tipo_curto = "Saída"
        elif tipo_mov.startswith("Devolução"):
          tipo_curto = "Devolução"
        else:
          tipo_curto = "Entrada"

        ok, msg = db.registrar_movimentacao_estoque(
            item_nome=item_escolhido,
            tipo_curto=tipo_curto,
            qtd_mov=qtd_mov,
            data_mov=data_mov,
            motivo=motivo.strip() if motivo.strip() else "-",
        )
        if ok:
          st.session_state.limpar_mov_estoque = True
          st.toast(f"✅ {msg}")
          st.rerun()
        else:
          st.error(msg)

# ABA 3: CADASTRAR OU EDITAR
with aba_cadastro:
  col_novo, col_editar = st.columns(2)
  opcoes_unidades = ["kg", "unid", "L"]

  with col_novo:
    with st.container(border=True):
      st.subheader("Novo Item")
      with st.form("form_novo_item", clear_on_submit=True):
        nome = st.text_input("Nome do item", placeholder="Ex: Kiwi, Mel...")
        cat = st.selectbox(
            "Categoria", ["Ingrediente", "Complemento", "Embalagem"]
        )

        a1, a2 = st.columns(2)
        qtd_inicial = a1.number_input(
            "Quantidade inicial", min_value=0.0, step=1.0
        )
        unidade = a2.selectbox("Unidade", opcoes_unidades)

        b1, b2 = st.columns(2)
        lim_critico = b1.number_input(
            "Limite Crítico", min_value=0.0, value=10.0, step=1.0
        )
        lim_medio = b2.number_input(
            "Limite Médio", min_value=0.0, value=30.0, step=1.0
        )

        preco_add = st.number_input(
            "Preço adicional no açaí (R$)", min_value=0.0, step=0.50, value=0.0
        )

        if st.form_submit_button("Criar item", type="primary"):
          if not nome.strip():
            st.error("Digite o nome do item.")
          elif lim_medio <= lim_critico:
            st.error("O limite Médio precisa ser maior que o limite Crítico.")
          else:
            criou = db.criar_item_estoque(
                nome.strip(),
                cat,
                qtd_inicial,
                unidade,
                lim_critico,
                lim_medio,
                preco_add,
            )
            if criou:
              st.success(f"Item '{nome}' cadastrado no banco!")
              st.rerun()
            else:
              st.error("Já existe um item com esse nome no estoque.")

  with col_editar:
    with st.container(border=True):
      st.subheader("Editar ou Excluir Item")
      nomes_edit = [i["item"] for i in estoque]

      if not nomes_edit:
        st.info("Nenhum item disponível para editar.")
      else:
        item_sel = st.selectbox("Escolha o item para alterar", nomes_edit)
        prod_atual = next(i for i in estoque if i["item"] == item_sel)

        idx_unid = (
            opcoes_unidades.index(prod_atual["unidade"])
            if prod_atual["unidade"] in opcoes_unidades
            else 0
        )

        with st.form("form_editar_item"):
          u1, u2 = st.columns(2)
          nova_unidade = u1.selectbox(
              "Unidade de medida", opcoes_unidades, index=idx_unid
          )
          novo_preco = u2.number_input(
              "Preço adicional no açaí (R$)",
              min_value=0.0,
              step=0.50,
              value=float(prod_atual["preco_adicional"]),
          )

          e1, e2 = st.columns(2)
          novo_critico = e1.number_input(
              f"Limite Crítico ({nova_unidade})",
              min_value=0.0,
              value=float(prod_atual["critico"]),
          )
          novo_medio = e2.number_input(
              f"Limite Médio ({nova_unidade})",
              min_value=0.0,
              value=float(prod_atual["medio"]),
          )

          b_salvar, b_apagar = st.columns(2)
          salvar_clicado = b_salvar.form_submit_button(
              "Salvar alterações", type="primary", use_container_width=True
          )
          apagar_clicado = b_apagar.form_submit_button(
              "🗑️ Apagar item", use_container_width=True
          )

          if salvar_clicado:
            if novo_medio <= novo_critico:
              st.error("O limite Médio precisa ser maior que o limite Crítico.")
            else:
              db.atualizar_regras_estoque(
                  item_sel, nova_unidade, novo_critico, novo_medio, novo_preco
              )
              st.success(f"Item '{item_sel}' atualizado no banco!")
              st.rerun()

          if apagar_clicado:
            if item_sel == "Polpa de Açaí":
              st.error(
                  "A Polpa de Açaí é o item base do sistema e não pode ser"
                  " removida."
              )
            else:
              db.remover_item_estoque(item_sel)
              st.toast(f"🗑️ Item '{item_sel}' removido do estoque!")
              st.rerun()

# ABA 4: HISTÓRICO POR DIA
with aba_historico:
  st.subheader("Consultar movimentações por data")
  data_filtro = st.date_input(
      "Selecione o dia, mês e ano", value=date.today(), format="DD/MM/YYYY"
  )

  movs_do_dia = db.listar_historico_estoque(data_filtro)
  qtd_entradas = sum(
      1 for m in movs_do_dia if m["tipo"] in ("Entrada", "Devolução")
  )
  qtd_saidas = sum(1 for m in movs_do_dia if m["tipo"] == "Saída")

  m1, m2 = st.columns(2)
  with m1:
    with st.container(border=True):
      st.metric("Entradas / Devoluções no dia", qtd_entradas)
  with m2:
    with st.container(border=True):
      st.metric("Saídas no dia", qtd_saidas)

  if not movs_do_dia:
    st.info("Nenhuma movimentação registrada nessa data.")
  else:
    for m in movs_do_dia:
      with st.container(border=True):
        d1, d2, d3, d4 = st.columns([2, 1.2, 1.2, 2.5])
        d1.write(f"**{m['item']}**")
        if m["tipo"] == "Saída":
          d2.markdown(":red[**Saída**]")
          d3.write(f"- {m['quant']:g} {m['unidade']}")
        elif m["tipo"] == "Devolução":
          d2.markdown(":blue[**Devolução**]")
          d3.write(f"+ {m['quant']:g} {m['unidade']}")
        else:
          d2.markdown(":green[**Entrada**]")
          d3.write(f"+ {m['quant']:g} {m['unidade']}")
        d4.write(m["motivo"])