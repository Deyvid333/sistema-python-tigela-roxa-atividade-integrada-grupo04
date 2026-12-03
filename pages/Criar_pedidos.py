import streamlit as st
from datetime import date, timedelta
from menu import exibir_menu

# ==========================================================
# CONFIGURAÇÃO INICIAL DA PÁGINA
# ==========================================================
# set_page_config precisa ser SEMPRE o primeiro comando do Streamlit no arquivo.
st.set_page_config(
    page_title="Tigela Roxa - Criar Pedido",
    layout="wide",
    initial_sidebar_state="collapsed"
)

exibir_menu()

# ==========================================================
# MEMÓRIA DO SITE (st.session_state)
# ==========================================================
# No Streamlit, toda vez que você clica em um botão, o código inteiro roda de novo
# de cima pra baixo. O st.session_state funciona como uma "mochila" que guarda os
# dados entre um clique e outro (e também compartilha dados entre as páginas do site).

if "estoque" not in st.session_state:
    st.session_state.estoque = [
        {"item": "Polpa de Açaí",    "categoria": "Ingrediente", "quant": 30.0, "unidade": "kg",   "critico": 30.0, "medio": 50.0, "preco_adicional": 0.00},
        {"item": "Granola",          "categoria": "Complemento", "quant": 3.0,  "unidade": "kg",   "critico": 5.0,  "medio": 10.0, "preco_adicional": 1.50},
        {"item": "Morango",          "categoria": "Complemento", "quant": 12.0, "unidade": "kg",   "critico": 5.0,  "medio": 10.0, "preco_adicional": 2.00},
        {"item": "Leite condensado", "categoria": "Complemento", "quant": 12.0, "unidade": "lata", "critico": 6.0,  "medio": 15.0, "preco_adicional": 2.50},
        {"item": "Nutella",          "categoria": "Complemento", "quant": 0.0,  "unidade": "pote", "critico": 2.0,  "medio": 5.0,  "preco_adicional": 6.00},
        {"item": "Copo G",           "categoria": "Embalagem",   "quant": 45.0, "unidade": "unid", "critico": 30.0, "medio": 60.0, "preco_adicional": 0.00},
        {"item": "Copo P",           "categoria": "Embalagem",   "quant": 28.0, "unidade": "unid", "critico": 30.0, "medio": 60.0, "preco_adicional": 0.00},
    ]

if "promocoes" not in st.session_state:
    # Cada promoção é um dicionário. Agora guardamos também "preco_original"
    # e "desconto_pct" para conseguir exibir "De R$ 45 por R$ 36 (20% OFF)".
    st.session_state.promocoes = [
        {
            "id": 1,
            "nome": "Combo Duplo Clássico",
            "tipo": "Combo Fechado",
            "descricao": "2x Açaí 500ml + Granola + Leite condensado",
            "itens_obrigatorios": ["Polpa de Açaí", "Granola", "Leite condensado"],
            "preco_original": 45.00,
            "desconto_pct": 20,          # 20% de desconto
            "preco_promo": 36.00,        # 45 * (1 - 20/100) = 36.00
            "data_inicio": date.today(),
            "duracao_dias": 3,
        },
        {
            "id": 2,
            "nome": "Semana do Morango",
            "tipo": "Ingrediente",
            "ingrediente": "Morango",
            "preco_original": 2.00,
            "desconto_pct": 50,
            "preco_promo": 1.00,
            "data_inicio": date.today(),
            "duracao_dias": 5,
        },
    ]

if "carrinho_pedido" not in st.session_state:
    st.session_state.carrinho_pedido = []

if "pedidos" not in st.session_state:
    st.session_state.pedidos = []

# Dicionário fixo com os tamanhos, preço base e qual embalagem cada tamanho consome
TAMANHOS_ACAI = {
    "P (300ml)": {"preco": 14.00, "embalagem": "Copo P"},
    "M (500ml)": {"preco": 19.00, "embalagem": None},
    "G (700ml)": {"preco": 25.00, "embalagem": "Copo G"},
}

# ==========================================================
# FUNÇÕES AUXILIARES (regras de negócio)
# ==========================================================
def tem_no_estoque(nome_item):
    """Procura o item no estoque e retorna True se tiver mais de 0 unidades."""
    for prod in st.session_state.estoque:
        if prod["item"] == nome_item:
            return prod["quant"] > 0
    return True

def buscar_preco_ingrediente(nome_item):
    """Retorna o preço normal (sem promoção) de um ingrediente do estoque."""
    for prod in st.session_state.estoque:
        if prod["item"] == nome_item:
            return prod["preco_adicional"]
    return 0.0

def promocao_ativa(promo):
    """
    Calcula a data final da promoção e verifica se HOJE está dentro do prazo.
    Usamos (duracao_dias - 1) porque se começa hoje e dura 1 dia, acaba hoje mesmo.
    """
    hoje = date.today()
    data_fim = promo["data_inicio"] + timedelta(days=promo["duracao_dias"] - 1)
    return promo["data_inicio"] <= hoje <= data_fim

def preco_atual_ingrediente(prod):
    """
    Checa se existe alguma promoção ATIVA para aquele ingrediente.
    Retorna dois valores juntos (tupla): (preco_final, esta_em_promocao).
    """
    for p in st.session_state.promocoes:
        if p["tipo"] == "Ingrediente" and p["ingrediente"] == prod["item"] and promocao_ativa(p):
            return p["preco_promo"], True
    return prod["preco_adicional"], False

# ==========================================================
# INTERFACE: TÍTULO E ABAS
# ==========================================================
st.title("Criar Pedido")

aba_pedido, aba_promos = st.tabs(["📝 Novo Pedido", "🏷️ Gerenciar Promoções"])

# ----------------------------------------------------------
# ABA 1: MONTAR E ENVIAR PEDIDO PARA A PRODUÇÃO
# ----------------------------------------------------------
with aba_pedido:
    # Divide a tela em 2 colunas: esquerda maior (1.6) para montar, direita (1) para resumo
    col_montar, col_resumo = st.columns([1.6, 1])

    with col_montar:
        polpa_disponivel = tem_no_estoque("Polpa de Açaí")
        if not polpa_disponivel:
            st.error("🚫 Polpa de Açaí esgotada no estoque! Novos pedidos estão travados.")

        # --- BLOCO 1: Montar Açaí personalizado ---
        with st.container(border=True):
            st.subheader("Montar Açaí")

            c_tam, c_qtd = st.columns([2, 1])
            tamanho_sel = c_tam.selectbox("Tamanho do açaí", list(TAMANHOS_ACAI.keys()), disabled=not polpa_disponivel)
            qtd_acai = c_qtd.number_input("Quantidade", min_value=1, step=1, value=1, disabled=not polpa_disponivel)

            emb_necessaria = TAMANHOS_ACAI[tamanho_sel]["embalagem"]
            emb_disponivel = tem_no_estoque(emb_necessaria) if emb_necessaria else True
            if not emb_disponivel:
                st.warning(f"⚠️ Embalagem **{emb_necessaria}** sem estoque.")

            st.markdown("**Complementos:**")
            # Filtra na lista de estoque só o que tem categoria == "Complemento"
            complementos = [i for i in st.session_state.estoque if i["categoria"] == "Complemento"]
            complementos_escolhidos = []
            valor_adicionais = 0.0

            cols_comp = st.columns(2)
            for idx, comp in enumerate(complementos):
                disponivel = comp["quant"] > 0
                preco_final, em_promo = preco_atual_ingrediente(comp)

                if not disponivel:
                    label = f"{comp['item']} — Esgotado"
                elif em_promo:
                    label = f"{comp['item']} (+ R$ {preco_final:.2f} 🏷️ promo, era R$ {comp['preco_adicional']:.2f})"
                elif preco_final > 0:
                    label = f"{comp['item']} (+ R$ {preco_final:.2f})"
                else:
                    label = f"{comp['item']} (Incluso)"

                # idx % 2 alterna entre coluna 0 (esquerda) e coluna 1 (direita).
                # disabled=... trava o checkbox quando o item está zerado no estoque.
                marcado = cols_comp[idx % 2].checkbox(
                    label,
                    key=f"comp_{comp['item']}",
                    disabled=(not disponivel) or (not polpa_disponivel)
                )

                if marcado and disponivel:
                    complementos_escolhidos.append(comp["item"])
                    valor_adicionais += preco_final

            preco_unitario = TAMANHOS_ACAI[tamanho_sel]["preco"] + valor_adicionais
            st.markdown(f"**Subtotal deste item:** R$ {preco_unitario * qtd_acai:.2f}")

            pode_adicionar = polpa_disponivel and emb_disponivel
            if st.button("➕ Adicionar Açaí ao Pedido", type="primary", disabled=not pode_adicionar):
                st.session_state.carrinho_pedido.append({
                    "descricao": f"Açaí {tamanho_sel}",
                    "complementos": complementos_escolhidos if complementos_escolhidos else ["Sem adicionais"],
                    "qtd": qtd_acai,
                    "preco_unit": preco_unitario,
                    "subtotal": preco_unitario * qtd_acai,
                })
                # st.rerun() recarrega a página na hora para o item já aparecer no Resumo à direita
                st.rerun()

        # --- BLOCO 2: Combos Fechados em Promoção ---
        combos_ativos = [
            p for p in st.session_state.promocoes
            if p["tipo"] == "Combo Fechado" and promocao_ativa(p)
        ]

        if combos_ativos:
            with st.container(border=True):
                st.subheader("🏷️ Combos em Promoção")
                for combo in combos_ativos:
                    # Cria uma lista só com os ingredientes do combo que estão faltando no estoque
                    faltando = [ing for ing in combo.get("itens_obrigatorios", []) if not tem_no_estoque(ing)]
                    c1, c2 = st.columns([3, 1])
                    with c1:
                        # Se a promoção foi feita com porcentagem, mostra o preço antigo riscado e o % OFF
                        if combo.get("desconto_pct"):
                            st.markdown(
                                f"**{combo['nome']}** — ~~R$ {combo['preco_original']:.2f}~~ "
                                f"**R$ {combo['preco_promo']:.2f}** :green[({combo['desconto_pct']}% OFF)]"
                            )
                        else:
                            st.markdown(f"**{combo['nome']}** — **R$ {combo['preco_promo']:.2f}**")

                        st.caption(combo["descricao"])
                        if faltando:
                            st.markdown(f":red[Indisponível — sem estoque de: {', '.join(faltando)}]")
                    with c2:
                        if st.button(
                            "Adicionar",
                            key=f"add_combo_{combo['id']}",
                            disabled=len(faltando) > 0,  # Trava o botão se faltar ingrediente
                            use_container_width=True
                        ):
                            st.session_state.carrinho_pedido.append({
                                "descricao": f"[COMBO] {combo['nome']}",
                                "complementos": [combo["descricao"]],
                                "qtd": 1,
                                "preco_unit": combo["preco_promo"],
                                "subtotal": combo["preco_promo"],
                            })
                            st.rerun()

    # --- LADO DIREITO: Resumo do pedido + Dados do cliente + Endereço ---
    with col_resumo:
        with st.container(border=True):
            st.subheader("Resumo do Pedido")

            nome_cliente = st.text_input("Nome do cliente", placeholder="Ex: Carlos Silva")
            telefone = st.text_input("Telefone / WhatsApp", placeholder="(11) 99999-9999")
            # NOVO CAMPO: Endereço do cliente
            endereco = st.text_input(
                "Endereço de entrega",
                placeholder="Ex: Rua das Flores, 123 - Centro (ou Retirada)"
            )
            obs_pedido = st.text_area("Observações para a produção", placeholder="Ex: sem colher, entregar no portão...")

            st.divider()

            if not st.session_state.carrinho_pedido:
                st.info("Nenhum item adicionado ainda.")
            else:
                total_pedido = 0.0
                for idx, item in enumerate(st.session_state.carrinho_pedido):
                    total_pedido += item["subtotal"]
                    r1, r2 = st.columns([4, 1])
                    with r1:
                        st.markdown(f"**{item['qtd']}x {item['descricao']}** — R$ {item['subtotal']:.2f}")
                        st.caption(", ".join(item["complementos"]))
                    with r2:
                        if st.button("🗑️", key=f"rem_item_{idx}"):
                            st.session_state.carrinho_pedido.pop(idx)
                            st.rerun()

                st.divider()
                st.markdown(f"### Total: R$ {total_pedido:.2f}")

                if st.button("✅ Enviar Pedido para Produção", type="primary", use_container_width=True):
                    # .strip() remove espaços vazios antes/depois para evitar cadastro em branco
                    if not nome_cliente.strip():
                        st.error("Informe o nome do cliente antes de enviar.")
                    elif not endereco.strip():
                        st.error("Informe o endereço de entrega (ou digite 'Retirada').")
                    else:
                        novo_pedido = {
                            "id": len(st.session_state.pedidos) + 1,
                            "cliente": nome_cliente.strip(),
                            "telefone": telefone.strip(),
                            "endereco": endereco.strip(),       # Salva o endereço no pedido
                            "obs": obs_pedido.strip(),
                            "itens": list(st.session_state.carrinho_pedido),
                            "total": total_pedido,
                            "status": "Pendente",
                            "data": date.today(),               # Salva como objeto 'date' (facilita filtrar por dia!)
                        }
                        st.session_state.pedidos.append(novo_pedido)
                        st.session_state.carrinho_pedido = []   # Limpa o carrinho para o próximo cliente
                        st.success(f"Pedido #{novo_pedido['id']} de {novo_pedido['cliente']} enviado para a produção!")
                        st.rerun()

        if st.session_state.pedidos:
            with st.container(border=True):
                st.markdown("**Últimos pedidos enviados:**")
                for ped in reversed(st.session_state.pedidos[-5:]):
                    st.write(f"#{ped['id']} — **{ped['cliente']}** | R$ {ped['total']:.2f} | _{ped['status']}_")
                    if ped.get("endereco"):
                        st.caption(f"📍 {ped['endereco']}")

# ----------------------------------------------------------
# ABA 2: CRIAR, ALTERAR DURAÇÃO E REMOVER PROMOÇÕES
# ----------------------------------------------------------
with aba_promos:
    col_criar, col_lista = st.columns([1, 1.4])

    with col_criar:
        with st.container(border=True):
            st.subheader("Nova Promoção")

            # ATENÇÃO (conceito importante do Streamlit):
            # Esses dois st.radio ficam FORA do st.form de propósito!
            # Tudo que fica DENTRO de um st.form só atualiza a tela quando você clica
            # no botão de enviar. Deixando fora, assim que você clica em "Porcentagem (%)"
            # ou "Preço fixo (R$)", os campos abaixo mudam na hora.
            tipo_promo = st.radio("Tipo", ["Combo Fechado", "Ingrediente"], horizontal=True)
            modo_desconto = st.radio("Como definir o valor?", ["Porcentagem (%)", "Preço fixo (R$)"], horizontal=True)

            with st.form("form_nova_promo", clear_on_submit=True):
                nome_promo = st.text_input("Nome da promoção", placeholder="Ex: Combo Família / Morango 20% OFF")

                if tipo_promo == "Combo Fechado":
                    desc_combo = st.text_input("Descrição do combo", placeholder="Ex: 2x Açaí 500ml + Morango + Granola")
                    todos_itens = [i["item"] for i in st.session_state.estoque]
                    itens_combo = st.multiselect("Ingredientes usados no combo (para checar estoque)", todos_itens)
                    ing_escolhido = None
                else:
                    comps = [i["item"] for i in st.session_state.estoque if i["categoria"] == "Complemento"]
                    ing_escolhido = st.selectbox("Ingrediente em promoção", comps)
                    desc_combo = ""
                    itens_combo = []

                # --- CÁLCULO DO PREÇO (PORCENTAGEM OU FIXO) ---
                if modo_desconto == "Porcentagem (%)":
                    if tipo_promo == "Combo Fechado":
                        # Para combo, o funcionário informa o preço normal (ex: 45.00) e o % de desconto (ex: 20%)
                        p1, p2 = st.columns(2)
                        preco_base_input = p1.number_input("Preço s/desconto", min_value=1.0, step=1.0, value=45.0)
                        desconto_pct = p2.number_input("Desconto (%)", min_value=1, max_value=99, step=5, value=20)
                    else:
                        # Para ingrediente, o preço normal já vem automático do estoque
                        preco_base_input = None
                        desconto_pct = st.number_input("Desconto (%)", min_value=1, max_value=99, step=5, value=20)
                    preco_fixo_input = None
                else:
                    # Modo antigo: funcionário digita direto o preço promocional em reais
                    preco_fixo_input = st.number_input("Preço promocional (R$)", min_value=0.0, step=0.50, value=1.00)
                    preco_base_input = None
                    desconto_pct = None

                d1, d2 = st.columns(2)
                data_ini = d1.date_input("Data de início", value=date.today(), format="DD/MM/YYYY")
                duracao = d2.number_input("Duração (dias)", min_value=1, step=1, value=3)

                if st.form_submit_button("Criar promoção", type="primary"):
                    if not nome_promo.strip():
                        st.error("Digite o nome da promoção.")
                    else:
                        # Descobre qual é o preço original (antes do desconto)
                        if tipo_promo == "Combo Fechado":
                            preco_original = preco_base_input if preco_base_input is not None else preco_fixo_input
                        else:
                            preco_original = buscar_preco_ingrediente(ing_escolhido)

                        # Aplica a fórmula da porcentagem:
                        # Exemplo: R$ 45 com 20% OFF -> 45 * (1 - 20/100) -> 45 * 0.80 = R$ 36.00
                        # round(..., 2) arredonda para 2 casas decimais (centavos).
                        if modo_desconto == "Porcentagem (%)":
                            preco_final_promo = round(preco_original * (1 - desconto_pct / 100), 2)
                        else:
                            preco_final_promo = round(preco_fixo_input, 2)

                        novo_id = max([p["id"] for p in st.session_state.promocoes], default=0) + 1
                        nova = {
                            "id": novo_id,
                            "nome": nome_promo.strip(),
                            "tipo": tipo_promo,
                            "preco_original": preco_original,
                            "desconto_pct": int(desconto_pct) if desconto_pct else None,
                            "preco_promo": preco_final_promo,
                            "data_inicio": data_ini,
                            "duracao_dias": int(duracao),
                        }
                        if tipo_promo == "Combo Fechado":
                            nova["descricao"] = desc_combo.strip()
                            nova["itens_obrigatorios"] = itens_combo
                        else:
                            nova["ingrediente"] = ing_escolhido

                        st.session_state.promocoes.append(nova)
                        st.success(f"Promoção '{nome_promo}' criada! Novo valor: R$ {preco_final_promo:.2f}")
                        st.rerun()

    # Lista de promoções cadastradas
    with col_lista:
        st.subheader("Promoções Cadastradas")

        if not st.session_state.promocoes:
            st.info("Nenhuma promoção cadastrada.")
        else:
            for idx, p in enumerate(st.session_state.promocoes):
                data_fim = p["data_inicio"] + timedelta(days=p["duracao_dias"] - 1)
                ativa = promocao_ativa(p)

                with st.container(border=True):
                    top1, top2 = st.columns([3, 1])
                    top1.markdown(f"**{p['nome']}** ({p['tipo']})")
                    top2.markdown(":green[**Ativa**]" if ativa else ":gray[**Encerrada / Agendada**]")

                    # Mostra o valor original e a porcentagem se a promoção foi criada por %
                    if p.get("desconto_pct"):
                        texto_preco = f"De ~~R$ {p['preco_original']:.2f}~~ por **R$ {p['preco_promo']:.2f}** ({p['desconto_pct']}% OFF)"
                    else:
                        texto_preco = f"Valor promocional: **R$ {p['preco_promo']:.2f}**"

                    if p["tipo"] == "Combo Fechado":
                        st.markdown(f"{p['descricao']} • {texto_preco}")
                    else:
                        st.markdown(f"Ingrediente: **{p['ingrediente']}** • {texto_preco}")

                    st.write(
                        f"📅 De **{p['data_inicio'].strftime('%d/%m/%Y')}** até **{data_fim.strftime('%d/%m/%Y')}** "
                        f"({p['duracao_dias']} dias)"
                    )

                    b1, b2, b3 = st.columns(3)
                    if b1.button("➖ 1 dia", key=f"menos_{p['id']}", disabled=p["duracao_dias"] <= 1, use_container_width=True):
                        p["duracao_dias"] -= 1
                        st.rerun()

                    if b2.button("➕ 1 dia", key=f"mais_{p['id']}", use_container_width=True):
                        p["duracao_dias"] += 1
                        st.rerun()

                    if b3.button("🗑️ Remover", key=f"del_{p['id']}", use_container_width=True):
                        st.session_state.promocoes.pop(idx)
                        st.rerun()