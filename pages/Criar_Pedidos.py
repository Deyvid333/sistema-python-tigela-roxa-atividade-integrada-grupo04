from collections import Counter
from datetime import date, timedelta
import importlib
import database as db
from menu import exibir_menu
import streamlit as st

importlib.reload(db)

st.set_page_config(
    page_title="Tigela Roxa - Criar Pedido",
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

# Busca os dados atualizados direto do banco SQLite
estoque = db.listar_estoque()
promocoes = db.listar_promocoes()
pedidos_salvos = db.listar_pedidos()

# Estados temporários de montagem de pedido e montagem de combo
if "carrinho_pedido" not in st.session_state:
  st.session_state.carrinho_pedido = []

if "copos_combo_temp" not in st.session_state:
  st.session_state.copos_combo_temp = []

# Zera os complementos do pedido ANTES de qualquer widget ser desenhado
if st.session_state.get("limpar_complementos", False):
  for item_est in estoque:
    if item_est["categoria"] == "Complemento":
      st.session_state[f"qtd_comp_{item_est['item']}"] = 0
  st.session_state.limpar_complementos = False

# Zera os complementos do combo ANTES de qualquer widget ser desenhado
if st.session_state.get("limpar_comp_combo", False):
  for item_est in estoque:
    if item_est["categoria"] == "Complemento":
      st.session_state[f"combo_comp_{item_est['item']}"] = 0
  st.session_state.limpar_comp_combo = False

# Zera os dados do cliente ANTES de desenhar os inputs na tela
if st.session_state.get("limpar_cliente", False):
  st.session_state["input_nome_cliente"] = ""
  st.session_state["input_telefone_cliente"] = ""
  st.session_state["input_endereco_cliente"] = ""
  st.session_state["input_forma_pagamento"] = "Pix"
  st.session_state["input_obs_pedido"] = ""
  st.session_state.limpar_cliente = False

# Zera o nome da promoção após criar com sucesso
if st.session_state.get("limpar_nome_promo", False):
  st.session_state["input_nome_promo"] = ""
  st.session_state.limpar_nome_promo = False

# Tabela oficial de tamanhos da Tigela Roxa (alinhada ao database.py)
TAMANHOS_ACAI = {
    "P (300g)": {"preco": 14.00, "embalagem": "Copo P", "max_comp": 3},
    "M (500g)": {"preco": 19.00, "embalagem": "Copo M", "max_comp": 4},
    "G (700g)": {"preco": 25.00, "embalagem": "Copo G", "max_comp": 5},
    "GG (1kg)": {"preco": 32.00, "embalagem": "Copo GG", "max_comp": 7},
}


def tem_no_estoque(nome_item):
  for prod in estoque:
    if prod["item"] == nome_item:
      return prod["quant"] > 0
  return True


def buscar_preco_ingrediente(nome_item):
  for prod in estoque:
    if prod["item"] == nome_item:
      return prod["preco_adicional"]
  return 0.0


def promocao_ativa(promo):
  if promo["duracao_dias"] <= 0:
    return False
  hoje = date.today()
  data_fim = promo["data_inicio"] + timedelta(days=promo["duracao_dias"] - 1)
  return promo["data_inicio"] <= hoje <= data_fim


def preco_atual_ingrediente(prod):
  for p in promocoes:
    if (
        p["tipo"] == "Ingrediente"
        and p["ingrediente"] == prod["item"]
        and promocao_ativa(p)
    ):
      return p["preco_promo"], True
  return prod["preco_adicional"], False


st.title("Criar Pedido")

aba_pedido, aba_promos = st.tabs(["📝 Novo Pedido", "🏷️ Gerenciar Promoções"])

# ----------------------------------------------------------
# ABA 1: MONTAR E ENVIAR PEDIDO
# ----------------------------------------------------------
with aba_pedido:
  col_montar, col_resumo = st.columns([1.6, 1])

  with col_montar:
    polpa_disponivel = tem_no_estoque("Polpa de Açaí")
    if not polpa_disponivel:
      st.error(
          "🚫 Polpa de Açaí esgotada no estoque! Novos pedidos estão travados."
      )

    with st.container(border=True):
      st.subheader("Montar Açaí")

      c_tam, c_qtd = st.columns([2, 1])
      tamanho_sel = c_tam.selectbox(
          "Tamanho do açaí",
          list(TAMANHOS_ACAI.keys()),
          disabled=not polpa_disponivel,
      )
      qtd_acai = c_qtd.number_input(
          "Quantidade",
          min_value=1,
          step=1,
          value=1,
          disabled=not polpa_disponivel,
      )

      emb_necessaria = TAMANHOS_ACAI[tamanho_sel]["embalagem"]
      emb_disponivel = tem_no_estoque(emb_necessaria) if emb_necessaria else True
      if not emb_disponivel:
        st.warning(f"⚠️ Embalagem **{emb_necessaria}** sem estoque.")

      max_comp = TAMANHOS_ACAI[tamanho_sel]["max_comp"]
      complementos = [i for i in estoque if i["categoria"] == "Complemento"]

      # Garante que nenhuma chave ultrapasse o limite do tamanho atual antes de renderizar os widgets
      soma_previa = 0
      for c in complementos:
        k = f"qtd_comp_{c['item']}"
        disp_c = c["quant"] > 0
        max_est_c = int(c["quant"]) if disp_c else 0
        val_c = min(st.session_state.get(k, 0), max_est_c)
        if soma_previa + val_c > max_comp:
          val_c = max(0, max_comp - soma_previa)
        if k in st.session_state and st.session_state[k] != val_c:
          st.session_state[k] = val_c
        soma_previa += val_c

      total_selecionado = soma_previa
      st.markdown(
          f"**Complementos** ({total_selecionado}/{max_comp} selecionados):"
      )

      complementos_escolhidos = []
      valor_adicionais = 0.0

      cols_comp = st.columns(2)
      for idx, comp in enumerate(complementos):
        disponivel = comp["quant"] > 0
        preco_final, em_promo = preco_atual_ingrediente(comp)

        if not disponivel:
          label = f"{comp['item']} — Esgotado"
        elif em_promo:
          label = (
              f"{comp['item']} (+ R$ {preco_final:.2f} 🏷️ promo, era R$"
              f" {comp['preco_adicional']:.2f})"
          )
        elif preco_final > 0:
          label = f"{comp['item']} (+ R$ {preco_final:.2f})"
        else:
          label = f"{comp['item']} (Incluso)"

        key_comp = f"qtd_comp_{comp['item']}"
        qtd_atual_item = st.session_state.get(key_comp, 0)

        restante_copo = max(0, max_comp - (total_selecionado - qtd_atual_item))
        limite_item = min(int(comp["quant"]), restante_copo) if disponivel else 0

        qtd_escolhida = cols_comp[idx % 2].number_input(
            label,
            min_value=0,
            max_value=limite_item,
            step=1,
            key=key_comp,
            disabled=(not disponivel)
            or (not polpa_disponivel)
            or (limite_item == 0),
        )

        if qtd_escolhida > 0 and disponivel:
          complementos_escolhidos.extend([comp["item"]] * int(qtd_escolhida))
          valor_adicionais += preco_final * qtd_escolhida

      preco_unitario = TAMANHOS_ACAI[tamanho_sel]["preco"] + valor_adicionais
      st.markdown(
          f"**Subtotal deste item:** R$ {preco_unitario * qtd_acai:.2f}"
      )

      limite_ok = len(complementos_escolhidos) <= max_comp
      pode_adicionar = polpa_disponivel and emb_disponivel and limite_ok

      if st.button(
          "➕ Adicionar Açaí ao Pedido",
          type="primary",
          disabled=not pode_adicionar,
      ):
        st.session_state.carrinho_pedido.append({
            "tamanho": tamanho_sel,
            "adicionais": complementos_escolhidos,
            "qtd": qtd_acai,
            "preco_unit": preco_unitario,
            "subtotal": preco_unitario * qtd_acai,
        })
        st.session_state.limpar_complementos = True
        st.rerun()

    # Combos em promoção
    combos_ativos = [
        p
        for p in promocoes
        if p["tipo"] == "Combo Fechado" and promocao_ativa(p)
    ]
    if combos_ativos:
      with st.container(border=True):
        st.subheader("🏷️ Combos em Promoção")
        for combo in combos_ativos:
          faltando = [
              ing
              for ing in combo["itens_obrigatorios"]
              if not tem_no_estoque(ing)
          ]
          c1, c2 = st.columns([3, 1])
          with c1:
            if combo.get("desconto_pct"):
              st.markdown(
                  f"**{combo['nome']}** — ~~R$ {combo['preco_original']:.2f}~~ "
                  f"**R$ {combo['preco_promo']:.2f}**"
                  f" :green[({combo['desconto_pct']}% OFF)]"
              )
            else:
              st.markdown(
                  f"**{combo['nome']}** — **R$ {combo['preco_promo']:.2f}**"
              )
            st.caption(combo["descricao"] or "")
            if faltando:
              st.markdown(
                  f":red[Indisponível — sem estoque de: {', '.join(faltando)}]"
              )
          with c2:
            if st.button(
                "Adicionar",
                key=f"add_combo_{combo['id']}",
                disabled=len(faltando) > 0,
                use_container_width=True,
            ):
              itens_baixa = [
                  i
                  for i in combo["itens_obrigatorios"]
                  if i != "Polpa de Açaí" and not i.startswith("Copo ")
              ]
              st.session_state.carrinho_pedido.append({
                  "tamanho": f"[COMBO] {combo['nome']}",
                  "adicionais": (
                      itens_baixa
                      if itens_baixa
                      else ([combo["descricao"]] if combo["descricao"] else [])
                  ),
                  "qtd": 1,
                  "preco_unit": combo["preco_promo"],
                  "subtotal": combo["preco_promo"],
              })
              st.rerun()

  # Resumo do Pedido (Lado Direito)
  with col_resumo:
    with st.container(border=True):
      st.subheader("Resumo do Pedido")

      nome_cliente = st.text_input(
          "Nome do cliente",
          placeholder="Ex: Carlos Silva",
          key="input_nome_cliente",
      )
      telefone = st.text_input(
          "Telefone / WhatsApp",
          placeholder="(11) 99999-9999",
          key="input_telefone_cliente",
      )
      endereco = st.text_input(
          "Endereço de entrega",
          placeholder="Ex: Rua das Flores, 123 (ou Retirada)",
          key="input_endereco_cliente",
      )
      forma_pagamento = st.selectbox(
          "Forma de pagamento",
          ["Pix", "Dinheiro", "Crédito", "Débito"],
          key="input_forma_pagamento",
      )
      obs_pedido = st.text_area(
          "Observações para a produção",
          placeholder="Ex: sem colher, entregar no portão...",
          key="input_obs_pedido",
      )

      st.divider()

      if not st.session_state.carrinho_pedido:
        st.info("Nenhum item adicionado ainda.")
      else:
        total_pedido = 0.0
        for idx, item in enumerate(st.session_state.carrinho_pedido):
          total_pedido += item["subtotal"]
          r1, r2 = st.columns([4, 1])
          with r1:
            st.markdown(
                f"**{item['qtd']}x {item['tamanho']}** — R$"
                f" {item['subtotal']:.2f}"
            )
            if item["adicionais"]:
              contagem = Counter(item["adicionais"])
              adic_txt = ", ".join(
                  f"{q}x {nome}" if q > 1 else nome
                  for nome, q in contagem.items()
              )
            else:
              adic_txt = "Sem adicionais"
            st.caption(adic_txt)
          with r2:
            if st.button("🗑️", key=f"rem_item_{idx}"):
              st.session_state.carrinho_pedido.pop(idx)
              st.rerun()

        st.divider()
        st.markdown(f"### Total: R$ {total_pedido:.2f}")

        if st.button(
            "✅ Enviar Pedido para Produção",
            type="primary",
            use_container_width=True,
        ):
          if not nome_cliente.strip():
            st.error("Informe o nome do cliente antes de enviar.")
          elif not endereco.strip():
            st.error("Informe o endereço de entrega (ou digite 'Retirada').")
          else:
            codigo_gerado = db.criar_pedido_completo(
                cliente=nome_cliente.strip(),
                telefone=telefone.strip(),
                endereco=endereco.strip(),
                obs=obs_pedido.strip(),
                carrinho=st.session_state.carrinho_pedido,
                total=total_pedido,
                pagamento=forma_pagamento,
            )
            st.session_state.carrinho_pedido = []
            st.session_state.limpar_cliente = True
            st.session_state.limpar_complementos = True
            st.toast(
                f"✅ Pedido {codigo_gerado} de {nome_cliente.strip()} salvo e"
                " enviado para a produção!"
            )
            st.rerun()

    if pedidos_salvos:
      with st.container(border=True):
        st.markdown("**Últimos pedidos no sistema:**")
        for ped in pedidos_salvos[:5]:
          st.write(
              f"{ped['codigo']} — **{ped['cliente']}** | R$ {ped['total']:.2f}"
              f" | _{ped['status']}_"
          )
          if ped.get("endereco"):
            st.caption(f"📍 {ped['endereco']}")

# ----------------------------------------------------------
# ABA 2: GERENCIAR PROMOÇÕES
# ----------------------------------------------------------
with aba_promos:
  col_criar, col_lista = st.columns([1.15, 1.25])

  with col_criar:
    with st.container(border=True):
      st.subheader("Nova Promoção")
      tipo_promo = st.radio(
          "Tipo", ["Combo Fechado", "Ingrediente"], horizontal=True
      )
      modo_desconto = st.radio(
          "Como definir o valor?",
          ["Porcentagem (%)", "Preço fixo (R$)"],
          horizontal=True,
      )

      nome_promo = st.text_input(
          "Nome da promoção",
          placeholder="Ex: Combo Casal / Morango 20% OFF",
          key="input_nome_promo",
      )

      # --- CONFIGURAÇÃO DE COMBO FECHADO (MÚLTIPLOS COPOS SEPARADOS) ---
      if tipo_promo == "Combo Fechado":
        st.markdown("**1. Monte os copos que fazem parte do combo:**")
        with st.container(border=True):
          tam_combo = st.selectbox(
              "Tamanho deste copo",
              list(TAMANHOS_ACAI.keys()),
              key="sel_tam_combo",
          )
          max_comp_combo = TAMANHOS_ACAI[tam_combo]["max_comp"]
          complementos_combo = [
              i for i in estoque if i["categoria"] == "Complemento"
          ]

          soma_prev_combo = 0
          for c in complementos_combo:
            kc = f"combo_comp_{c['item']}"
            vc = st.session_state.get(kc, 0)
            if soma_prev_combo + vc > max_comp_combo:
              vc = max(0, max_comp_combo - soma_prev_combo)
              st.session_state[kc] = vc
            soma_prev_combo += vc

          st.caption(
              f"Complementos deste copo ({soma_prev_combo}/{max_comp_combo}):"
          )
          cols_cc = st.columns(2)
          adic_copo_atual = []
          valor_adic_copo = 0.0

          for idx_c, comp_c in enumerate(complementos_combo):
            kc = f"combo_comp_{comp_c['item']}"
            qtd_atual_c = st.session_state.get(kc, 0)
            rest_c = max(0, max_comp_combo - (soma_prev_combo - qtd_atual_c))
            lbl_c = (
                f"{comp_c['item']} (+ R$ {comp_c['preco_adicional']:.2f})"
                if comp_c["preco_adicional"] > 0
                else f"{comp_c['item']} (Incluso)"
            )
            qtd_esc_c = cols_cc[idx_c % 2].number_input(
                lbl_c,
                min_value=0,
                max_value=rest_c,
                step=1,
                key=kc,
                disabled=(rest_c == 0 and qtd_atual_c == 0),
            )
            if qtd_esc_c > 0:
              adic_copo_atual.extend([comp_c["item"]] * int(qtd_esc_c))
              valor_adic_copo += comp_c["preco_adicional"] * qtd_esc_c

          preco_copo_atual = (
              TAMANHOS_ACAI[tam_combo]["preco"] + valor_adic_copo
          )
          st.caption(f"Valor normal deste copo: R$ {preco_copo_atual:.2f}")

          if st.button("➕ Adicionar Copo ao Combo", use_container_width=True):
            st.session_state.copos_combo_temp.append({
                "tamanho": tam_combo,
                "embalagem": TAMANHOS_ACAI[tam_combo]["embalagem"],
                "adicionais": adic_copo_atual,
                "preco": preco_copo_atual,
            })
            st.session_state.limpar_comp_combo = True
            st.rerun()

        if st.session_state.copos_combo_temp:
          st.markdown("**Copos adicionados ao combo:**")
          for idx_cp, cp in enumerate(st.session_state.copos_combo_temp):
            cc1, cc2 = st.columns([4, 1])
            cont_cp = Counter(cp["adicionais"])
            txt_cp = (
                ", ".join(
                    f"{q}x {n}" if q > 1 else n for n, q in cont_cp.items()
                )
                if cp["adicionais"]
                else "Sem adicionais"
            )
            cc1.write(
                f"• **Copo {idx_cp + 1}:** {cp['tamanho']} ({txt_cp}) — R$"
                f" {cp['preco']:.2f}"
            )
            if cc2.button("🗑️", key=f"rem_cp_combo_{idx_cp}"):
              st.session_state.copos_combo_temp.pop(idx_cp)
              st.rerun()

        preco_original = round(
            sum(cp["preco"] for cp in st.session_state.copos_combo_temp), 2
        )
        ing_escolhido = None
      else:
        comps = [i["item"] for i in estoque if i["categoria"] == "Complemento"]
        ing_escolhido = st.selectbox("Ingrediente em promoção", comps)
        preco_original = round(buscar_preco_ingrediente(ing_escolhido), 2)

      st.markdown(f"**Preço atual (sem desconto):** R$ {preco_original:.2f}")

      if modo_desconto == "Porcentagem (%)":
        desconto_pct = st.number_input(
            "Desconto (%)", min_value=1, max_value=99, step=5, value=20
        )
        preco_final_promo = round(preco_original * (1 - desconto_pct / 100), 2)
      else:
        desconto_pct = None
        valor_padrao_fixo = (
            max(0.0, round(preco_original - 1.0, 2))
            if preco_original > 0
            else 0.0
        )
        preco_final_promo = round(
            st.number_input(
                "Preço promocional (R$)",
                min_value=0.0,
                step=0.50,
                value=valor_padrao_fixo,
            ),
            2,
        )

      if preco_original > 0:
        st.caption(f"Valor final com promoção: **R$ {preco_final_promo:.2f}**")

      hoje = date.today()
      data_limite = hoje + timedelta(days=365)

      d1, d2 = st.columns(2)
      data_ini = d1.date_input(
          "Data de início",
          value=hoje,
          min_value=hoje,
          max_value=data_limite,
          format="DD/MM/YYYY",
      )
      duracao = d2.number_input("Duração (dias)", min_value=1, step=1, value=3)

      if st.button("Criar promoção", type="primary", use_container_width=True):
        if not nome_promo.strip():
          st.error("Digite o nome da promoção.")
        elif (
            tipo_promo == "Combo Fechado"
            and not st.session_state.copos_combo_temp
        ):
          st.error("Adicione pelo menos um copo ao combo antes de salvar.")
        elif preco_original <= 0:
          st.error(
              "Este item já é gratuito (R$ 0,00) e não pode receber promoção."
          )
        elif preco_final_promo >= preco_original:
          st.error(
              f"O preço promocional (R$ {preco_final_promo:.2f}) precisa ser"
              f" menor que o preço atual do produto (R$ {preco_original:.2f})."
          )
        elif data_ini < hoje:
          st.error(
              "A data de início da promoção não pode ser anterior a hoje."
          )
        elif data_ini > data_limite:
          st.error(
              "A promoção pode ser agendada para no máximo 1 ano a partir de"
              " hoje."
          )
        else:
          if tipo_promo == "Combo Fechado":
            partes_desc = []
            itens_obrig = {"Polpa de Açaí"}
            for idx_cp, cp in enumerate(st.session_state.copos_combo_temp):
              cont_cp = Counter(cp["adicionais"])
              txt_ad = (
                  ", ".join(
                      f"{q}x {n}" if q > 1 else n for n, q in cont_cp.items()
                  )
                  if cp["adicionais"]
                  else "Puro"
              )
              partes_desc.append(
                  f"Copo {idx_cp + 1}: {cp['tamanho']} ({txt_ad})"
              )
              if cp["embalagem"]:
                itens_obrig.add(cp["embalagem"])
              for ad in cp["adicionais"]:
                itens_obrig.add(ad)

            desc_final = " + ".join(partes_desc)
            lista_obrig_final = list(itens_obrig)
            st.session_state.copos_combo_temp = []
          else:
            desc_final = None
            lista_obrig_final = None

          db.criar_promocao(
              nome=nome_promo.strip(),
              tipo=tipo_promo,
              descricao=desc_final,
              itens_obrigatorios=lista_obrig_final,
              ingrediente=ing_escolhido,
              preco_original=preco_original,
              desconto_pct=int(desconto_pct) if desconto_pct else None,
              preco_promo=preco_final_promo,
              data_inicio=data_ini,
              duracao_dias=int(duracao),
          )
          st.session_state.limpar_nome_promo = True
          st.toast(
              f"✅ Promoção '{nome_promo.strip()}' salva! Valor: R$"
              f" {preco_final_promo:.2f}"
          )
          st.rerun()

  with col_lista:
    st.subheader("Promoções Cadastradas")
    if not promocoes:
      st.info("Nenhuma promoção cadastrada.")
    else:
      hoje = date.today()
      for p in promocoes:
        data_fim = p["data_inicio"] + timedelta(days=p["duracao_dias"] - 1)
        ativa = promocao_ativa(p)
        encerrada = p["duracao_dias"] <= 0 or data_fim < hoje

        with st.container(border=True):
          top1, top2 = st.columns([3, 1])
          top1.markdown(f"**{p['nome']}** ({p['tipo']})")
          if ativa:
            top2.markdown(":green[**Ativa**]")
          elif encerrada:
            top2.markdown(":red[**Encerrada**]")
          else:
            top2.markdown(":orange[**Agendada**]")

          if p.get("desconto_pct"):
            texto_preco = (
                f"De ~~R$ {p['preco_original']:.2f}~~ por **R$"
                f" {p['preco_promo']:.2f}** ({p['desconto_pct']}% OFF)"
            )
          else:
            texto_preco = (
                f"De ~~R$ {p['preco_original']:.2f}~~ por **R$"
                f" {p['preco_promo']:.2f}**"
            )

          if p["tipo"] == "Combo Fechado":
            st.markdown(f"{p['descricao'] or ''} • {texto_preco}")
          else:
            st.markdown(f"Ingrediente: **{p['ingrediente']}** • {texto_preco}")

          if p["duracao_dias"] <= 0:
            st.write(
                f"📅 Início previsto: **{p['data_inicio'].strftime('%d/%m/%Y')}**"
                " • _Encerrada manualmente_"
            )
          else:
            st.write(
                f"📅 De **{p['data_inicio'].strftime('%d/%m/%Y')}** até"
                f" **{data_fim.strftime('%d/%m/%Y')}** ({p['duracao_dias']}"
                " dias)"
            )

          b1, b2, b3, b4, b5 = st.columns(5)
          if b1.button(
              "➖ 1 dia",
              key=f"menos_{p['id']}",
              disabled=encerrada or p["duracao_dias"] <= 1,
              use_container_width=True,
          ):
            db.alterar_duracao_promocao(p["id"], p["duracao_dias"] - 1)
            st.rerun()

          if b2.button(
              "➕ 1 dia", key=f"mais_{p['id']}", use_container_width=True
          ):
            if encerrada:
              db.alterar_duracao_promocao(p["id"], 1, nova_data_inicio=hoje)
              st.toast(f"✅ '{p['nome']}' reativada por 1 dia a partir de hoje!")
            else:
              db.alterar_duracao_promocao(p["id"], p["duracao_dias"] + 1)
            st.rerun()

          if b3.button(
              "➕ 30 dias", key=f"mais30_{p['id']}", use_container_width=True
          ):
            if encerrada:
              db.alterar_duracao_promocao(p["id"], 30, nova_data_inicio=hoje)
              st.toast(
                  f"✅ '{p['nome']}' reativada por 30 dias a partir de hoje!"
              )
            else:
              db.alterar_duracao_promocao(p["id"], p["duracao_dias"] + 30)
            st.rerun()

          if b4.button(
              "⏹️ Encerrar",
              key=f"enc_{p['id']}",
              disabled=encerrada,
              use_container_width=True,
          ):
            nova_duracao = (hoje - p["data_inicio"]).days
            db.alterar_duracao_promocao(p["id"], max(0, nova_duracao))
            st.toast(
                f"⏹️ Promoção '{p['nome']}' encerrada e mantida no cadastro!"
            )
            st.rerun()

          if b5.button(
              "🗑️ Remover", key=f"del_{p['id']}", use_container_width=True
          ):
            db.remover_promocao(p["id"])
            st.rerun()