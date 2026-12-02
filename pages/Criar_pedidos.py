import streamlit as st
from datetime import date, timedelta
from menu import exibir_menu

# 1. Configuração da página sempre antes do menu
st.set_page_config(
    page_title="Tigela Roxa - Criar Pedido",
    layout="wide",
    initial_sidebar_state="collapsed"
)

exibir_menu()

# ==========================================================
# INICIALIZAÇÃO DOS DADOS NA MEMÓRIA (conecta com o Estoque)
# ==========================================================
if "estoque" not in st.session_state:
    # Mesma estrutura da página de Estoque (caso abra essa página primeiro)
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
    st.session_state.promocoes = [
        {
            "id": 1,
            "nome": "Combo Duplo Clássico",
            "tipo": "Combo Fechado",
            "descricao": "2x Açaí 500ml + Granola + Leite condensado",
            "itens_obrigatorios": ["Polpa de Açaí", "Granola", "Leite condensado"],
            "preco_promo": 34.90,
            "data_inicio": date.today(),
            "duracao_dias": 5,
        },
        {
            "id": 2,
            "nome": "Semana do Morango",
            "tipo": "Ingrediente",
            "ingrediente": "Morango",
            "preco_promo": 1.00,
            "data_inicio": date.today(),
            "duracao_dias": 5,
        },
    ]

if "carrinho_pedido" not in st.session_state:
    st.session_state.carrinho_pedido = []

if "pedidos" not in st.session_state:
    st.session_state.pedidos = []

# Tabela de tamanhos e preços base do açaí
TAMANHOS_ACAI = {
    "P (300ml)": {"preco": 14.00, "embalagem": "Copo P"},
    "M (500ml)": {"preco": 19.00, "embalagem": None},
    "G (700ml)": {"preco": 25.00, "embalagem": "Copo G"},
}

# ==========================================================
# FUNÇÕES AUXILIARES
# ==========================================================
def tem_no_estoque(nome_item):
    """Retorna True se o item existir no estoque com quantidade maior que 0."""
    for prod in st.session_state.estoque:
        if prod["item"] == nome_item:
            return prod["quant"] > 0
    return True

def promocao_ativa(promo):
    """Verifica se a promoção está valendo na data de hoje."""
    hoje = date.today()
    data_fim = promo["data_inicio"] + timedelta(days=promo["duracao_dias"] - 1)
    return promo["data_inicio"] <= hoje <= data_fim

def preco_atual_ingrediente(prod):
    """Retorna (preco_final, esta_em_promocao) considerando promoções ativas."""
    for p in st.session_state.promocoes:
        if p["tipo"] == "Ingrediente" and p["ingrediente"] == prod["item"] and promocao_ativa(p):
            return p["preco_promo"], True
    return prod["preco_adicional"], False

# ==========================================================
# CABEÇALHO E ABAS
# ==========================================================
st.title("Criar Pedido")

aba_pedido, aba_promos = st.tabs(["📝 Novo Pedido", "🏷️ Gerenciar Promoções"])

# ----------------------------------------------------------
# ABA 1: MONTAR E ENVIAR PEDIDO PARA A PRODUÇÃO
# ----------------------------------------------------------
with aba_pedido:
    col_montar, col_resumo = st.columns([1.6, 1])

    # LADO ESQUERDO: Montagem dos açaís e combos
    with col_montar:
        # Verifica se ainda há Polpa de Açaí no estoque
        polpa_disponivel = tem_no_estoque("Polpa de Açaí")
        if not polpa_disponivel:
            st.error("🚫 Polpa de Açaí esgotada no estoque! Novos pedidos estão travados.")

        # 1. Montar Açaí personalizado
        with st.container(border=True):
            st.subheader("Montar Açaí")

            c_tam, c_qtd = st.columns([2, 1])
            tamanho_sel = c_tam.selectbox("Tamanho do açaí", list(TAMANHOS_ACAI.keys()), disabled=not polpa_disponivel)
            qtd_acai = c_qtd.number_input("Quantidade", min_value=1, step=1, value=1, disabled=not polpa_disponivel)

            # Checa se a embalagem daquele tamanho está disponível
            emb_necessaria = TAMANHOS_ACAI[tamanho_sel]["embalagem"]
            emb_disponivel = tem_no_estoque(emb_necessaria) if emb_necessaria else True
            if not emb_disponivel:
                st.warning(f"⚠️ Embalagem **{emb_necessaria}** sem estoque.")

            st.markdown("**Complementos:**")
            complementos = [i for i in st.session_state.estoque if i["categoria"] == "Complemento"]
            complementos_escolhidos = []
            valor_adicionais = 0.0

            cols_comp = st.columns(2)
            for idx, comp in enumerate(complementos):
                disponivel = comp["quant"] > 0
                preco_final, em_promo = preco_atual_ingrediente(comp)

                # Monta o texto do checkbox
                if not disponivel:
                    label = f"{comp['item']} — Esgotado"
                elif em_promo:
                    label = f"{comp['item']} (+ R$ {preco_final:.2f} 🏷️ promo, era R$ {comp['preco_adicional']:.2f})"
                elif preco_final > 0:
                    label = f"{comp['item']} (+ R$ {preco_final:.2f})"
                else:
                    label = f"{comp['item']} (Incluso)"

                # disabled=not disponivel TRAVA o item quando o estoque está zerado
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
                st.rerun()

        # 2. Combos Fechados em Promoção
        combos_ativos = [
            p for p in st.session_state.promocoes
            if p["tipo"] == "Combo Fechado" and promocao_ativa(p)
        ]

        if combos_ativos:
            with st.container(border=True):
                st.subheader("🏷️ Combos em Promoção")
                for combo in combos_ativos:
                    # Verifica se algum ingrediente do combo está em falta
                    faltando = [ing for ing in combo.get("itens_obrigatorios", []) if not tem_no_estoque(ing)]
                    c1, c2 = st.columns([3, 1])
                    with c1:
                        st.markdown(f"**{combo['nome']}** — R$ {combo['preco_promo']:.2f}")
                        st.caption(combo["descricao"])
                        if faltando:
                            st.markdown(f":red[Indisponível — sem estoque de: {', '.join(faltando)}]")
                    with c2:
                        if st.button(
                            "Adicionar",
                            key=f"add_combo_{combo['id']}",
                            disabled=len(faltando) > 0,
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

    # LADO DIREITO: Resumo do pedido + Dados do cliente + Enviar para Produção
    with col_resumo:
        with st.container(border=True):
            st.subheader("Resumo do Pedido")

            nome_cliente = st.text_input("Nome do cliente", placeholder="Ex: Carlos Silva")
            telefone = st.text_input("Telefone / WhatsApp", placeholder="(11) 99999-9999")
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
                    if not nome_cliente.strip():
                        st.error("Informe o nome do cliente antes de enviar.")
                    else:
                        novo_pedido = {
                            "id": len(st.session_state.pedidos) + 1,
                            "cliente": nome_cliente.strip(),
                            "telefone": telefone.strip(),
                            "obs": obs_pedido.strip(),
                            "itens": list(st.session_state.carrinho_pedido),
                            "total": total_pedido,
                            "status": "Pendente",
                            "data": date.today(),
                        }
                        st.session_state.pedidos.append(novo_pedido)
                        st.session_state.carrinho_pedido = []
                        st.success(f"Pedido #{novo_pedido['id']} de {novo_pedido['cliente']} enviado para a produção!")
                        st.rerun()

        # Mostra os últimos pedidos enviados na sessão
        if st.session_state.pedidos:
            with st.container(border=True):
                st.markdown("**Últimos pedidos enviados:**")
                for ped in reversed(st.session_state.pedidos[-5:]):
                    st.write(f"#{ped['id']} — **{ped['cliente']}** | R$ {ped['total']:.2f} | _{ped['status']}_")

# ----------------------------------------------------------
# ABA 2: CRIAR, ALTERAR DURAÇÃO E REMOVER PROMOÇÕES
# ----------------------------------------------------------
with aba_promos:
    col_criar, col_lista = st.columns([1, 1.4])

    # Formulário para criar promoção
    with col_criar:
        with st.container(border=True):
            st.subheader("Nova Promoção")
            tipo_promo = st.radio("Tipo", ["Combo Fechado", "Ingrediente"], horizontal=True)

            with st.form("form_nova_promo", clear_on_submit=True):
                nome_promo = st.text_input("Nome da promoção", placeholder="Ex: Combo Família / Nutella em Dobro")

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

                preco_promo = st.number_input("Preço promocional (R$)", min_value=0.0, step=0.50, value=1.00)

                d1, d2 = st.columns(2)
                data_ini = d1.date_input("Data de início", value=date.today(), format="DD/MM/YYYY")
                duracao = d2.number_input("Duração (dias)", min_value=1, step=1, value=5)

                if st.form_submit_button("Criar promoção", type="primary"):
                    if not nome_promo.strip():
                        st.error("Digite o nome da promoção.")
                    else:
                        novo_id = max([p["id"] for p in st.session_state.promocoes], default=0) + 1
                        nova = {
                            "id": novo_id,
                            "nome": nome_promo.strip(),
                            "tipo": tipo_promo,
                            "preco_promo": preco_promo,
                            "data_inicio": data_ini,
                            "duracao_dias": int(duracao),
                        }
                        if tipo_promo == "Combo Fechado":
                            nova["descricao"] = desc_combo.strip()
                            nova["itens_obrigatorios"] = itens_combo
                        else:
                            nova["ingrediente"] = ing_escolhido

                        st.session_state.promocoes.append(nova)
                        st.success(f"Promoção '{nome_promo}' criada por {duracao} dias!")
                        st.rerun()

    # Lista de promoções existentes (alterar duração pra cima/baixo ou remover)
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

                    if p["tipo"] == "Combo Fechado":
                        st.caption(f"{p['descricao']} • **R$ {p['preco_promo']:.2f}**")
                    else:
                        st.caption(f"Ingrediente: **{p['ingrediente']}** • Novo preço: **R$ {p['preco_promo']:.2f}**")

                    st.write(
                        f"📅 De **{p['data_inicio'].strftime('%d/%m/%Y')}** até **{data_fim.strftime('%d/%m/%Y')}** "
                        f"({p['duracao_dias']} dias)"
                    )

                    # Botões rápidos para aumentar dias, diminuir dias ou remover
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