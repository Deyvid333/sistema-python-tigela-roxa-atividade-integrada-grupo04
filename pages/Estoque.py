import streamlit as st
from datetime import date
from menu import exibir_menu

# 1. set_page_config precisa vir sempre ANTES do exibir_menu()
st.set_page_config(
    page_title="Tigela Roxa - Estoques",
    layout="wide",
    initial_sidebar_state="collapsed"
)

exibir_menu()

# ==========================================================
# FUNÇÃO AUXILIAR: calcula o status automaticamente
# ==========================================================
def calcular_status(quant, critico, medio):
    if quant <= critico:
        return "Crítico", ":red[**Crítico**]"
    elif quant <= medio:
        return "Médio", ":orange[**Médio**]"
    else:
        return "Alto", ":green[**Alto**]"

# ==========================================================
# DADOS NA MEMÓRIA (st.session_state)
# Enquanto não liga no banco de dados, fica salvo na sessão
# ==========================================================
if "estoque" not in st.session_state:
    st.session_state.estoque = [
        {"item": "Polpa de Açaí",    "categoria": "Ingrediente", "quant": 30.0, "unidade": "kg",   "critico": 30.0, "medio": 50.0, "preco_adicional": 0.00},
        {"item": "Granola",          "categoria": "Complemento", "quant": 3.0,  "unidade": "kg",   "critico": 5.0,  "medio": 10.0, "preco_adicional": 1.50},
        {"item": "Morango",          "categoria": "Complemento", "quant": 12.0, "unidade": "kg",   "critico": 5.0,  "medio": 10.0, "preco_adicional": 2.00},
        {"item": "Leite condensado", "categoria": "Complemento", "quant": 12.0, "unidade": "lata", "critico": 6.0,  "medio": 15.0, "preco_adicional": 2.50},
        {"item": "Nutella",          "categoria": "Complemento", "quant": 1.0,  "unidade": "pote", "critico": 2.0,  "medio": 5.0,  "preco_adicional": 6.00},
        {"item": "Copo G",           "categoria": "Embalagem",   "quant": 45.0, "unidade": "unid", "critico": 30.0, "medio": 60.0, "preco_adicional": 0.00},
        {"item": "Copo P",           "categoria": "Embalagem",   "quant": 28.0, "unidade": "unid", "critico": 30.0, "medio": 60.0, "preco_adicional": 0.00},
    ]

if "historico_estoque" not in st.session_state:
    st.session_state.historico_estoque = [
        {"data": date.today(), "item": "Polpa de Açaí", "tipo": "Entrada",   "quant": 300.0, "unidade": "kg",   "motivo": "Entrega do caminhão"},
        {"data": date.today(), "item": "Polpa de Açaí", "tipo": "Devolução", "quant": 2.0,   "unidade": "kg",   "motivo": "Cancelamento reaproveitável"},
        {"data": date.today(), "item": "Nutella",       "tipo": "Saída",     "quant": 1.0,   "unidade": "pote", "motivo": "Uso na produção"},
    ]

if "cat_estoque" not in st.session_state:
    st.session_state.cat_estoque = "TODOS"

# ==========================================================
# CABEÇALHO E CARDS DE RESUMO (atualizam sozinhos)
# ==========================================================
st.title("Estoque")
st.write(f"{len(st.session_state.estoque)} itens cadastrados")

total_ing = sum(1 for i in st.session_state.estoque if i["categoria"] == "Ingrediente")
total_emb = sum(1 for i in st.session_state.estoque if i["categoria"] == "Embalagem")
total_comp = sum(1 for i in st.session_state.estoque if i["categoria"] == "Complemento")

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

# ==========================================================
# ABAS DA PÁGINA
# ==========================================================
aba_visao, aba_mov, aba_cadastro, aba_historico = st.tabs([
    "📦 Visão Geral",
    "🔄 Movimentar Estoque",
    "➕ Cadastrar / Editar",
    "📅 Histórico por Dia"
])

# ----------------------------------------------------------
# ABA 1: VISÃO GERAL (Sua tabela com filtros + preço + status)
# ----------------------------------------------------------
with aba_visao:
    mapa_categorias = {
        "TODOS": "TODOS",
        "INGREDIENTES": "Ingrediente",
        "EMBALAGENS": "Embalagem",
        "COMPLEMENTOS": "Complemento"
    }

    with st.container(border=True):
        botoes = ["TODOS", "INGREDIENTES", "EMBALAGENS", "COMPLEMENTOS"]
        cols_btn = st.columns(4, gap="small")

        for col, nome_btn in zip(cols_btn, botoes):
            tipo = "primary" if st.session_state.cat_estoque == nome_btn else "secondary"
            if col.button(nome_btn, key=f"filtro_{nome_btn}", type=tipo, use_container_width=True):
                st.session_state.cat_estoque = nome_btn
                st.rerun()

        filtro_atual = mapa_categorias[st.session_state.cat_estoque]
        itens_filtrados = [
            i for i in st.session_state.estoque
            if filtro_atual == "TODOS" or i["categoria"] == filtro_atual
        ]

        # Cabeçalho da tabela
        with st.container(border=True):
            h1, h2, h3, h4, h5, h6 = st.columns([2, 1.3, 1, 1.5, 1.2, 1])
            h1.markdown("**Item**")
            h2.markdown("**Categoria**")
            h3.markdown("**Quant.**")
            h4.markdown("**Limites (Crít. / Méd.)**")
            h5.markdown("**Adicional no Açaí**")
            h6.markdown("**STATUS**")

        # Linhas dos itens
        for prod in itens_filtrados:
            _, status_formatado = calcular_status(prod["quant"], prod["critico"], prod["medio"])
            with st.container(border=True):
                c1, c2, c3, c4, c5, c6 = st.columns([2, 1.3, 1, 1.5, 1.2, 1])
                c1.write(prod["item"])
                c2.write(prod["categoria"])
                c3.write(f"{prod['quant']:g} {prod['unidade']}")
                c4.write(f"≤ {prod['critico']:g} / ≤ {prod['medio']:g} {prod['unidade']}")
                c5.write(f"+ R$ {prod['preco_adicional']:.2f}" if prod["preco_adicional"] > 0 else "Incluso / N/A")
                c6.markdown(status_formatado)

# ----------------------------------------------------------
# ABA 2: MOVIMENTAÇÃO MANUAL (Entrada, Devolução ou Saída)
# ----------------------------------------------------------
with aba_mov:
    st.subheader("Registrar Entrada, Devolução ou Saída")

    nomes_itens = [i["item"] for i in st.session_state.estoque]

    with st.form("form_movimentacao", clear_on_submit=True):
        c1, c2 = st.columns(2)
        item_escolhido = c1.selectbox("Produto", nomes_itens)
        tipo_mov = c2.selectbox("Tipo de movimentação", [
            "Entrada (Fornecedor / Compra)",
            "Devolução (Cancelamento reaproveitável)",
            "Saída (Uso manual / Perda)"
        ])

        c3, c4 = st.columns(2)
        qtd_mov = c3.number_input("Quantidade", min_value=0.1, step=1.0, value=1.0)
        data_mov = c4.date_input("Data da movimentação", value=date.today(), format="DD/MM/YYYY")

        motivo = st.text_input("Motivo / Observação", placeholder="Ex: Caminhão chegou, cancelamento pedido #12...")

        if st.form_submit_button("Registrar movimentação", type="primary"):
            # Procura o produto na lista
            for prod in st.session_state.estoque:
                if prod["item"] == item_escolhido:
                    if tipo_mov.startswith("Saída"):
                        if qtd_mov > prod["quant"]:
                            st.error(f"Estoque insuficiente! Saldo atual: {prod['quant']:g} {prod['unidade']}.")
                            break
                        prod["quant"] -= qtd_mov
                        tipo_curto = "Saída"
                    elif tipo_mov.startswith("Devolução"):
                        prod["quant"] += qtd_mov
                        tipo_curto = "Devolução"
                    else:
                        prod["quant"] += qtd_mov
                        tipo_curto = "Entrada"

                    # Salva no histórico
                    st.session_state.historico_estoque.append({
                        "data": data_mov,
                        "item": prod["item"],
                        "tipo": tipo_curto,
                        "quant": qtd_mov,
                        "unidade": prod["unidade"],
                        "motivo": motivo if motivo else "-"
                    })
                    st.success(f"{tipo_curto} de {qtd_mov:g} {prod['unidade']} de {prod['item']} registrada!")
                    st.rerun()

# ----------------------------------------------------------
# ABA 3: CADASTRAR NOVO ITEM OU EDITAR LIMITES/PREÇOS
# ----------------------------------------------------------
with aba_cadastro:
    col_novo, col_editar = st.columns(2)

    # Criar novo ingrediente
    with col_novo:
        with st.container(border=True):
            st.subheader("Novo Item")
            with st.form("form_novo_item", clear_on_submit=True):
                nome = st.text_input("Nome do item", placeholder="Ex: Paçoca, Leite em pó...")
                cat = st.selectbox("Categoria", ["Ingrediente", "Complemento", "Embalagem"])

                a1, a2 = st.columns(2)
                qtd_inicial = a1.number_input("Quantidade inicial", min_value=0.0, step=1.0)
                unidade = a2.selectbox("Unidade", ["kg", "g", "unid", "lata", "pote", "L"])

                b1, b2 = st.columns(2)
                lim_critico = b1.number_input("Limite Crítico (até quanto é crítico)", min_value=0.0, value=10.0, step=0.50)
                lim_medio = b2.number_input("Limite Médio (acima disso é Alto)", min_value=0.0, value=30.0, step=0.50)

                preco_add = st.number_input("Preço adicional no açaí (R$)", min_value=0.0, step=0.50, value=0.0)

                if st.form_submit_button("Criar item", type="primary"):
                    if not nome.strip():
                        st.error("Digite o nome do item.")
                    elif lim_medio <= lim_critico:
                        st.error("O limite Médio precisa ser maior que o limite Crítico.")
                    else:
                        st.session_state.estoque.append({
                            "item": nome.strip(),
                            "categoria": cat,
                            "quant": qtd_inicial,
                            "unidade": unidade,
                            "critico": lim_critico,
                            "medio": lim_medio,
                            "preco_adicional": preco_add
                        })
                        st.success(f"Item '{nome}' adicionado ao estoque!")
                        st.rerun()

    # Editar limites e preço de um item que já existe
    with col_editar:
        with st.container(border=True):
            st.subheader("Editar Limites e Preço")
            nomes_edit = [i["item"] for i in st.session_state.estoque]
            item_sel = st.selectbox("Escolha o item para alterar", nomes_edit)

            # Pega os dados atuais do item selecionado
            prod_atual = next(i for i in st.session_state.estoque if i["item"] == item_sel)

            with st.form("form_editar_item"):
                e1, e2 = st.columns(2)
                novo_critico = e1.number_input(
                    f"Limite Crítico ({prod_atual['unidade']})",
                    min_value=0.0,
                    step=0.50,
                    value=float(prod_atual["critico"])
                )
                novo_medio = e2.number_input(
                    f"Limite Médio ({prod_atual['unidade']})",
                    min_value=0.0,
                    step=0.50,
                    value=float(prod_atual["medio"])
                )
                novo_preco = st.number_input(
                    "Preço adicional no açaí (R$)",
                    min_value=0.0,
                    step=0.50,
                    value=float(prod_atual["preco_adicional"])
                )

                if st.form_submit_button("Salvar alterações", type="primary"):
                    if novo_medio <= novo_critico:
                        st.error("O limite Médio precisa ser maior que o limite Crítico.")
                    else:
                        prod_atual["critico"] = novo_critico
                        prod_atual["medio"] = novo_medio
                        prod_atual["preco_adicional"] = novo_preco
                        st.success(f"Regras de '{item_sel}' atualizadas!")
                        st.rerun()

# ----------------------------------------------------------
# ABA 4: HISTÓRICO POR DIA (Entradas e Saídas na data)
# ----------------------------------------------------------
with aba_historico:
    st.subheader("Consultar movimentações por data")

    data_filtro = st.date_input("Selecione o dia, mês e ano", value=date.today(), format="DD/MM/YYYY")

    movs_do_dia = [m for m in st.session_state.historico_estoque if m["data"] == data_filtro]

    # Conta quantas entradas/devoluções e saídas aconteceram no dia
    qtd_entradas = sum(1 for m in movs_do_dia if m["tipo"] in ("Entrada", "Devolução"))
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