import streamlit as st
from datetime import date, timedelta
from menu import exibir_menu

# ==============================================================================
# 1. CONFIGURAÇÃO DA PÁGINA (SEMPRE EM PRIMEIRO LUGAR!)
# ==============================================================================
st.set_page_config(
    page_title="Tigela Roxa - Pedidos",
    layout="wide",
    initial_sidebar_state="collapsed"
)

exibir_menu()


# ==============================================================================
# 2. MEMÓRIA COMPARTILHADA (MESMA ESTRUTURA DA PÁGINA DE PRODUÇÃO)
# ==============================================================================
if "pedidos" not in st.session_state:
    hoje = date.today()
    st.session_state["pedidos"] = [
        {
            "id": "#3666",
            "data": hoje,
            "hora": "14:20",
            "status": "Aguardando",
            "cliente": "Marcel Silva",
            "telefone": "(11) 98765-4321",
            "endereco": "Rua das Flores, 120 - Centro",
            "itens": [
                {
                    "tamanho": "G (700g)",
                    "adicionais": ["Banana", "Leite Ninho", "Granola", "Paçoca"],
                    "preco": 28.00
                },
                {
                    "tamanho": "M (500g)",
                    "adicionais": ["Morango", "Leite Condensado"],
                    "preco": 22.00
                }
            ]
        },
        {
            "id": "#3665",
            "data": hoje,
            "hora": "13:45",
            "status": "Em preparo",
            "cliente": "Josevaldo Santos",
            "telefone": "(11) 99111-2233",
            "endereco": "Av. Brasil, 540 - Apto 12",
            "itens": [
                {"tamanho": "P (300g)", "adicionais": ["Granola"], "preco": 15.00},
                {"tamanho": "P (300g)", "adicionais": ["Paçoca", "Leite Condensado"], "preco": 16.50},
                {"tamanho": "GG (1kg)", "adicionais": ["Nutella", "Morango", "Kiwi"], "preco": 38.00}
            ]
        },
        {
            "id": "#3650",
            "data": hoje,
            "hora": "12:10",
            "status": "Pronto",
            "cliente": "João Pereira",
            "telefone": "(11) 97456-1230",
            "endereco": "Retirada no balcão",
            "itens": [
                {"tamanho": "P (300g)", "adicionais": [], "preco": 14.00}
            ]
        },
        {
            "id": "#3641",
            "data": hoje,
            "hora": "11:05",
            "status": "Entregue",
            "cliente": "Carla Mendes",
            "telefone": "(11) 96321-8899",
            "endereco": "Rua Vergueiro, 310 - Casa 2",
            "itens": [
                {"tamanho": "GG (1kg)", "adicionais": ["Kiwi", "Nutella", "Leite Ninho"], "preco": 39.00}
            ]
        },
        {
            "id": "#3630",
            "data": hoje - timedelta(days=1),  # Pedido de ontem (para você testar o filtro por dia!)
            "hora": "19:30",
            "status": "Entregue",
            "cliente": "Osvaldo Oliveira",
            "telefone": "(11) 96222-3344",
            "endereco": "Rua Augusta, 405",
            "itens": [
                {"tamanho": "M (500g)", "adicionais": ["Banana", "Mel"], "preco": 21.00}
            ]
        },
        {
            "id": "#3590",
            "data": hoje - timedelta(days=35),  # Pedido de 35 dias atrás (para testar o filtro por mês!)
            "hora": "18:30",
            "status": "Cancelado",
            "cliente": "Bruno Costa",
            "telefone": "(11) 95555-0011",
            "endereco": "Av. Paulista, 850",
            "itens": [
                {"tamanho": "M (500g)", "adicionais": ["Paçoca"], "preco": 20.90}
            ]
        }
    ]

if "filtro_status_pedidos" not in st.session_state:
    st.session_state["filtro_status_pedidos"] = "Todos"

pedidos = st.session_state["pedidos"]
hoje = date.today()


# ==============================================================================
# 3. FUNÇÕES AUXILIARES
# ==============================================================================
def calcular_total_pedido(pedido):
    """Soma o preço de todas as tigelas dentro de um pedido."""
    return sum(tigela["preco"] for tigela in pedido["itens"])


def formatar_reais(valor):
    """Transforma 50.0 em 'R$ 50,00' no padrão brasileiro."""
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def etiqueta_status(status):
    """Cria uma etiqueta colorida nativa do Streamlit (sem CSS)."""
    cores = {
        "Aguardando": "orange",
        "Em preparo": "blue",
        "Pronto": "green",
        "Entregue": "violet",
        "Cancelado": "red"
    }
    cor = cores.get(status, "gray")
    return f":{cor}-background[**{status}**]"


# ==============================================================================
# 4. CABEÇALHO E CARDS DE RESUMO NO TOPO
# ==============================================================================
st.title("Gerenciar Pedidos")
st.caption(f"{len(pedidos)} pedidos cadastrados no histórico")

qtd_aguardando = sum(1 for p in pedidos if p["status"] == "Aguardando")
qtd_em_preparo = sum(1 for p in pedidos if p["status"] == "Em preparo")
qtd_hoje = sum(1 for p in pedidos if p["data"] == hoje)
qtd_mes_atual = sum(
    1 for p in pedidos
    if p["data"].month == hoje.month and p["data"].year == hoje.year
)

col1, col2, col3, col4 = st.columns(4)

with col1:
    with st.container(border=True):
        st.metric(label="Aguardando", value=qtd_aguardando)

with col2:
    with st.container(border=True):
        st.metric(label="Em preparo", value=qtd_em_preparo)

with col3:
    with st.container(border=True):
        st.metric(label="Pedidos de hoje", value=qtd_hoje)

with col4:
    with st.container(border=True):
        st.metric(label="Pedidos neste mês", value=qtd_mes_atual)

st.divider()


# ==============================================================================
# 5. FILTROS: BUSCA + DATA (DIA / MÊS) + BOTÕES DE STATUS
# ==============================================================================
col_filtros_esq, col_botoes = st.columns([3, 2], vertical_alignment="top")

with col_filtros_esq:
    termo_busca = st.text_input(
        label="Buscar por cliente ou ID do pedido",
        placeholder="Digite o nome do cliente ou o ID (ex: #3666)..."
    )

    f_modo, f_detalhe = st.columns([1.3, 1.7])

    with f_modo:
        # ATENÇÃO: o texto exato escolhido aqui ("Escolher dia") precisa ser
        # IDÊNTICO ao texto usado nos 'if' logo abaixo!
        modo_data = st.selectbox(
            label="Filtrar por data",
            options=["Todas as datas", "Hoje", "Escolher dia", "Escolher mês"]
        )

    dia_escolhido = None
    mes_escolhido = None
    ano_escolhido = None

    with f_detalhe:
        # CORREÇÃO FEITA AQUI: antes estava "Escolher dia específico", por isso nunca abria o calendário
        if modo_data == "Escolher dia":
            dia_escolhido = st.date_input(
                label="Selecione o dia",
                value=hoje,
                format="DD/MM/YYYY"
            )

        elif modo_data == "Escolher mês":
            meses_nomes = {
                1: "Janeiro", 2: "Fevereiro", 3: "Março", 4: "Abril",
                5: "Maio", 6: "Junho", 7: "Julho", 8: "Agosto",
                9: "Setembro", 10: "Outubro", 11: "Novembro", 12: "Dezembro"
            }
            c_mes, c_ano = st.columns([2, 1])
            with c_mes:
                mes_escolhido = st.selectbox(
                    label="Mês",
                    options=list(meses_nomes.keys()),
                    index=hoje.month - 1,
                    format_func=lambda num: meses_nomes[num]
                )
            with c_ano:
                ano_escolhido = st.number_input(
                    label="Ano",
                    min_value=2024,
                    max_value=2030,
                    value=hoje.year,
                    step=1
                )

with col_botoes:
    st.markdown("**Filtrar por status:**")

    def criar_botao_status(coluna, nome_status):
        ativo = (st.session_state["filtro_status_pedidos"] == nome_status)
        tipo_botao = "primary" if ativo else "secondary"

        if coluna.button(
            nome_status,
            key=f"filtro_btn_{nome_status}",
            type=tipo_botao,
            use_container_width=True
        ):
            st.session_state["filtro_status_pedidos"] = nome_status
            st.rerun()

    # Linha 1
    b1, b2, b3 = st.columns(3)
    criar_botao_status(b1, "Todos")
    criar_botao_status(b2, "Pronto")
    criar_botao_status(b3, "Entregue")

    # Linha 2
    b4, b5, b6 = st.columns(3)
    criar_botao_status(b4, "Aguardando")
    criar_botao_status(b5, "Em preparo")
    criar_botao_status(b6, "Cancelado")


# ==============================================================================
# 6. APLICANDO OS FILTROS
# ==============================================================================
pedidos_filtrados = []
status_ativo = st.session_state["filtro_status_pedidos"]

for p in pedidos:
    if status_ativo != "Todos" and p["status"] != status_ativo:
        continue

    if termo_busca:
        busca_limpa = termo_busca.strip().lower()
        if busca_limpa not in p["cliente"].lower() and busca_limpa not in p["id"].lower():
            continue

    if modo_data == "Hoje" and p["data"] != hoje:
        continue
    # CORREÇÃO FEITA AQUI TAMBÉM: agora bate exatamente com "Escolher dia"
    elif modo_data == "Escolher dia" and p["data"] != dia_escolhido:
        continue
    elif modo_data == "Escolher mês":
        if p["data"].month != mes_escolhido or p["data"].year != ano_escolhido:
            continue

    pedidos_filtrados.append(p)

# Mais recentes primeiro
pedidos_filtrados.sort(key=lambda p: (p["data"], p["hora"]), reverse=True)


# ==============================================================================
# 7. LISTA DE PEDIDOS COM DETALHES EXPANSÍVEIS
# ==============================================================================
st.divider()

faturamento_filtrado = sum(calcular_total_pedido(p) for p in pedidos_filtrados)
st.markdown(
    f"Exibindo **{len(pedidos_filtrados)}** pedido(s) | "
    f"Status: **{status_ativo}** | "
    f"Total filtrado: **{formatar_reais(faturamento_filtrado)}**"
)

if len(pedidos_filtrados) == 0:
    st.info("Nenhum pedido encontrado com esses filtros.")

for p in pedidos_filtrados:
    qtd_tigelas = len(p["itens"])
    valor_total = calcular_total_pedido(p)
    data_br = p["data"].strftime("%d/%m/%Y")
    texto_tigelas = "1 tigela" if qtd_tigelas == 1 else f"{qtd_tigelas} tigelas"

    with st.container(border=True):
        # Linha principal do card
        c_id, c_data, c_qtd, c_status, c_valor = st.columns([2.2, 1.5, 1.2, 1.3, 1.2])

        with c_id:
            st.markdown(f"**{p['id']} — {p['cliente']}**")
        with c_data:
            st.markdown(f"📅 {data_br} às {p['hora']}")
        with c_qtd:
            st.markdown(f"🥣 {texto_tigelas}")
        with c_status:
            st.markdown(etiqueta_status(p["status"]))
        with c_valor:
            st.markdown(f"**{formatar_reais(valor_total)}**")

        # Detalhes completos ao abrir
        with st.expander("Ver dados do cliente e itens do pedido"):
            col_cli, col_itens = st.columns([1.3, 2])

            with col_cli:
                st.markdown("**Dados do Cliente**")
                st.markdown(f"• **Nome:** {p['cliente']}")
                st.markdown(f"• **Telefone:** {p['telefone']}")
                st.markdown(f"• **Endereço:** {p['endereco']}")

            with col_itens:
                st.markdown(f"**Tigelas deste pedido ({qtd_tigelas})**")
                for numero, tigela in enumerate(p["itens"], start=1):
                    adicionais_txt = ", ".join(tigela["adicionais"]) if tigela["adicionais"] else "Sem adicionais"
                    st.markdown(
                        f"**Tigela {numero}:** :violet-background[**{tigela['tamanho']}**] "
                        f"— Adicionais: {adicionais_txt} "
                        f"— **{formatar_reais(tigela['preco'])}**"
                    )