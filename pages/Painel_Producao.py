import streamlit as st
from datetime import date, timedelta
from menu import exibir_menu

# ==============================================================================
# 1. CONFIGURAÇÃO DA PÁGINA (SEMPRE O PRIMEIRO COMANDO STREAMLIT)
# ==============================================================================
st.set_page_config(
    page_title="Tigela Roxa - Produção",
    layout="wide",
    initial_sidebar_state="collapsed"
)

exibir_menu()


# ==============================================================================
# 2. MEMÓRIA COMPARTILHADA ENTRE AS PÁGINAS (st.session_state)
# ==============================================================================
# O st.session_state é compartilhado entre todas as páginas do Streamlit!
# Colocamos esse "if" nas duas páginas para garantir que, independente de qual
# página você abrir primeiro, os pedidos de teste já existam com o MESMO formato.
# Depois, quando fizerem o banco SQLite, esse bloco sai e entra a busca do banco.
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
            # "itens" é uma LISTA: cada dicionário lá dentro é 1 tigela do pedido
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
            "data": hoje - timedelta(days=1),  # Pedido de ontem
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
            "data": hoje - timedelta(days=35),  # Pedido do mês passado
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

pedidos = st.session_state["pedidos"]
hoje = date.today()


# ==============================================================================
# 3. FUNÇÕES AUXILIARES
# ==============================================================================
def contar_por_status(lista, status_procurado, apenas_hoje=False):
    """Conta quantos pedidos têm um certo status (opcionalmente só os de hoje)."""
    total = 0
    for p in lista:
        if p["status"] == status_procurado:
            if apenas_hoje and p["data"] != hoje:
                continue  # Pula se não for de hoje
            total += 1
    return total


def montar_barra_etapas(status_atual):
    """
    Desenha a barra com todas as etapas do pedido usando cores nativas do Streamlit
    (zero CSS). A etapa em que o pedido está fica destacada com fundo colorido.
    """
    etapas_fluxo = [
        ("Aguardando", "orange"),
        ("Em preparo", "blue"),
        ("Pronto", "green"),
        ("Entregue", "violet")
    ]

    blocos = []
    for nome_etapa, cor in etapas_fluxo:
        if status_atual == nome_etapa:
            blocos.append(f":{cor}-background[**● {nome_etapa}**]")
        else:
            blocos.append(f":gray[{nome_etapa}]")

    linha = "  :gray[→]  ".join(blocos)

    if status_atual == "Cancelado":
        linha += "   :gray[|]   :red-background[**✖ Cancelado**]"
    else:
        linha += "   :gray[|]   :gray[Cancelado]"

    return linha


# ==============================================================================
# 4. CABEÇALHO E MÉTRICAS NO TOPO
# ==============================================================================
st.title("Painel de Produção")
st.caption(f"Total de pedidos registrados: {len(pedidos)}")

c1, c2, c3, c4, c5 = st.columns(5)

with c1:
    with st.container(border=True):
        st.metric("Aguardando", contar_por_status(pedidos, "Aguardando"))

with c2:
    with st.container(border=True):
        st.metric("Em preparo", contar_por_status(pedidos, "Em preparo"))

with c3:
    with st.container(border=True):
        st.metric("Prontos", contar_por_status(pedidos, "Pronto"))

with c4:
    with st.container(border=True):
        # Passamos apenas_hoje=True para contar somente os entregues na data de hoje
        st.metric("Entregues (hoje)", contar_por_status(pedidos, "Entregue", apenas_hoje=True))

with c5:
    with st.container(border=True):
        st.metric("Cancelados", contar_por_status(pedidos, "Cancelado"))

st.divider()


# ==============================================================================
# 5. FILTRO DE ETAPA
# ==============================================================================
opcoes_filtro = ["Todos", "Aguardando", "Em preparo", "Pronto", "Entregue", "Cancelado"]

filtro_escolhido = st.radio(
    label="Filtrar pedidos por etapa:",
    options=opcoes_filtro,
    horizontal=True
)

if filtro_escolhido == "Todos":
    pedidos_filtrados = pedidos
else:
    pedidos_filtrados = [p for p in pedidos if p["status"] == filtro_escolhido]

st.write(f"Exibindo **{len(pedidos_filtrados)}** pedido(s)")


# ==============================================================================
# 6. CARDS HORIZONTAIS EM COLUNA ÚNICA (COM SUPORTE A VÁRIAS TIGELAS)
# ==============================================================================
if len(pedidos_filtrados) == 0:
    st.info(f"Nenhum pedido com o status '{filtro_escolhido}' no momento.")

for p in pedidos_filtrados:
    qtd_tigelas = len(p["itens"])
    texto_qtd = "1 tigela" if qtd_tigelas == 1 else f"{qtd_tigelas} tigelas"

    with st.container(border=True):

        # --- TOPO DO CARD: ID + Quantidade de tigelas | Barra de Etapas ---
        topo_esq, topo_dir = st.columns([1.4, 3.6])

        with topo_esq:
            st.markdown(f"### Pedido {p['id']}  :gray[({texto_qtd})]")

        with topo_dir:
            st.markdown(montar_barra_etapas(p["status"]))

        st.divider()

        # --- CORPO DO CARD EM 3 COLUNAS (RETÂNGULO DEITADO) ---
        col_cliente, col_tigelas, col_acoes = st.columns([1.6, 2.4, 1.2])

        # COLUNA 1: DADOS DO CLIENTE E HORÁRIO
        with col_cliente:
            st.markdown(f"**Cliente:** {p['cliente']}")
            st.markdown(f"**Telefone:** {p['telefone']}")
            st.markdown(f"**Endereço:** {p['endereco']}")
            st.caption(f"Pedido feito em {p['data'].strftime('%d/%m/%Y')} às {p['hora']}")

        # COLUNA 2: TODAS AS TIGELAS QUE FAZEM PARTE DESTE PEDIDO
        with col_tigelas:
            st.markdown(f"**Itens para produzir ({texto_qtd}):**")

            # Percorre cada tigela dentro da lista p["itens"] e numera (1, 2, 3...)
            for num, tigela in enumerate(p["itens"], start=1):
                if len(tigela["adicionais"]) > 0:
                    adicionais_txt = ", ".join(tigela["adicionais"])
                else:
                    adicionais_txt = ":gray[Sem adicionais]"

                st.markdown(
                    f"**{num}.** :violet-background[**{tigela['tamanho']}**] — {adicionais_txt}"
                )

        # COLUNA 3: BOTÕES DE CONTROLE DA PRODUÇÃO
        with col_acoes:
            proximas_etapas = {
                "Aguardando": ("Iniciar preparo", "Em preparo"),
                "Em preparo": ("Marcar como pronto", "Pronto"),
                "Pronto": ("Marcar como entregue", "Entregue")
            }

            if p["status"] in proximas_etapas:
                texto_botao, proximo_status = proximas_etapas[p["status"]]

                if st.button(
                    texto_botao,
                    key=f"prod_avancar_{p['id']}",
                    type="primary",
                    use_container_width=True
                ):
                    p["status"] = proximo_status
                    st.toast(f"Pedido {p['id']} atualizado para '{proximo_status}'!")
                    st.rerun()

                if st.button(
                    "Cancelar pedido",
                    key=f"prod_cancelar_{p['id']}",
                    use_container_width=True
                ):
                    p["status"] = "Cancelado"
                    st.toast(f"Pedido {p['id']} foi cancelado.")
                    st.rerun()

            elif p["status"] == "Entregue":
                st.success("Pedido finalizado")
            elif p["status"] == "Cancelado":
                st.error("Pedido cancelado")