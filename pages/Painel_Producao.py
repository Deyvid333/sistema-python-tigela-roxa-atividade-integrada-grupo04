import streamlit as st
from menu import exibir_menu

# ==============================================================================
# 1. CONFIGURAÇÃO INICIAL DA PÁGINA
# ==============================================================================
# Regra de ouro do Streamlit: st.set_page_config() precisa ser SEMPRE o primeiro
# comando do st executado no arquivo.
# - layout="wide" faz a página ocupar a tela inteira de ponta a ponta (essencial
#   para os cards ficarem como retângulos deitados).
st.set_page_config(
    page_title="Tigela Roxa - Produção",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Exibe a barra de navegação criada pela sua equipe no arquivo menu.py
exibir_menu()


# ==============================================================================
# 2. MEMÓRIA DA PÁGINA (st.session_state)
# ==============================================================================
# MUITO IMPORTANTE PARA ENTENDER O STREAMLIT:
# Toda vez que você clica em um botão ou muda um filtro, o Streamlit lê e executa
# este arquivo inteiro de cima até embaixo novamente.
# Se deixássemos a lista de pedidos numa variável comum, qualquer mudança de status
# (ex: de "Aguardando" para "Em preparo") sumiria no clique seguinte.
#
# O "st.session_state" funciona como uma memória temporária que sobrevive aos cliques.
# Só criamos os pedidos de exemplo se a chave "pedidos" ainda não existir na memória.
# (Depois, quando ligarem no SQLite, essa parte vai buscar os dados do banco).
if "pedidos" not in st.session_state:
    st.session_state["pedidos"] = [
        {
            "id": "#3666",
            "status": "Aguardando",
            "cliente": "Marcel Silva",
            "telefone": "(11) 98765-4321",
            "endereco": "Rua das Flores, 120 - Centro",
            "tamanho": "G (700g)",
            "adicionais": ["Banana", "Maçã", "Leite Ninho", "Granola", "Paçoca"]
        },
        {
            "id": "#0133",
            "status": "Em preparo",
            "cliente": "Leonid Souza",
            "telefone": "(11) 99123-4567",
            "endereco": "Av. Paulista, 850 - Apto 42",
            "tamanho": "M (500g)",
            "adicionais": ["Morango", "Leite Condensado"]
        },
        {
            "id": "#0670",
            "status": "Pronto",
            "cliente": "João Pereira",
            "telefone": "(11) 97456-1230",
            "endereco": "Retirada no balcão",
            "tamanho": "P (300g)",
            "adicionais": []
        },
        {
            "id": "#0512",
            "status": "Entregue",
            "cliente": "Carla Mendes",
            "telefone": "(11) 96321-8899",
            "endereco": "Rua Vergueiro, 310 - Casa 2",
            "tamanho": "GG (1kg)",
            "adicionais": ["Kiwi", "Nutella", "Leite Ninho"]
        },
        {
            "id": "#0498",
            "status": "Cancelado",
            "cliente": "Bruno Costa",
            "telefone": "(11) 95555-0011",
            "endereco": "Rua Augusta, 405",
            "tamanho": "M (500g)",
            "adicionais": ["Paçoca"]
        }
    ]

# Criamos um apelido curto "pedidos" para não precisar escrever st.session_state["pedidos"] toda hora
pedidos = st.session_state["pedidos"]


# ==============================================================================
# 3. FUNÇÕES AUXILIARES (PARA DEIXAR O CÓDIGO ORGANIZADO)
# ==============================================================================
def contar_por_status(lista_pedidos, status_procurado):
    """Conta quantos pedidos na lista estão com um determinado status."""
    quantidade = 0
    for pedido in lista_pedidos:
        if pedido["status"] == status_procurado:
            quantidade += 1
    return quantidade


def montar_barra_etapas(status_atual):
    """
    Cria o texto visual com todas as etapas do pedido SEM USAR CSS.
    O Streamlit permite colorir texto e fundo usando a sintaxe:
      :cor-background[texto]  -> cria um destaque colorido (tipo uma etiqueta)
      :gray[texto]            -> deixa o texto cinza apagadinho
    """
    # Lista com a ordem normal da produção e a cor de destaque de cada etapa
    etapas_fluxo = [
        ("Aguardando", "orange"),
        ("Em preparo", "blue"),
        ("Pronto", "green"),
        ("Entregue", "violet")
    ]

    blocos = []
    for nome_etapa, cor in etapas_fluxo:
        if status_atual == nome_etapa:
            # Etapa atual ganha fundo colorido e texto em negrito (**texto**)
            blocos.append(f":{cor}-background[**● {nome_etapa}**]")
        else:
            # Etapas inativas ficam em cinza discreto
            blocos.append(f":gray[{nome_etapa}]")

    # Junta todas as etapas normais com uma setinha cinza entre elas
    linha_etapas = "  :gray[→]  ".join(blocos)

    # Adiciona a etapa "Cancelado" separada no final da barra
    if status_atual == "Cancelado":
        linha_etapas += "   :gray[|]   :red-background[**✖ Cancelado**]"
    else:
        linha_etapas += "   :gray[|]   :gray[Cancelado]"

    return linha_etapas


# ==============================================================================
# 4. CABEÇALHO E CARDS DE RESUMO (MÉTRICAS NO TOPO)
# ==============================================================================
st.title("Painel de Produção")
st.caption(f"Total geral na fila hoje: {len(pedidos)} pedidos")

# st.columns(5) divide a largura da tela em 5 espaços iguais lado a lado
c1, c2, c3, c4, c5 = st.columns(5)

# Cada st.container(border=True) desenha uma caixinha com borda automaticamente (sem CSS!)
# E o st.metric mostra um título pequeno em cima e um número grande embaixo.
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
        st.metric("Entregues (hoje)", contar_por_status(pedidos, "Entregue"))

with c5:
    with st.container(border=True):
        st.metric("Cancelados", contar_por_status(pedidos, "Cancelado"))


# ==============================================================================
# 5. FILTRO DE STATUS DOS PEDIDOS
# ==============================================================================
# st.divider() desenha uma linha horizontal sutil para separar seções
st.divider()

opcoes_filtro = ["Todos", "Aguardando", "Em preparo", "Pronto", "Entregue", "Cancelado"]

# st.radio com horizontal=True cria botões de seleção um ao lado do outro.
# O valor que o usuário clicar fica salvo na variável "filtro_escolhido".
filtro_escolhido = st.radio(
    label="Filtrar pedidos por etapa:",
    options=opcoes_filtro,
    horizontal=True
)

# Montamos uma nova lista contendo apenas os pedidos que batem com o filtro escolhido
if filtro_escolhido == "Todos":
    pedidos_filtrados = pedidos
else:
    pedidos_filtrados = [p for p in pedidos if p["status"] == filtro_escolhido]

# Mostra quantos pedidos sobraram após aplicar o filtro
st.write(f"Exibindo **{len(pedidos_filtrados)}** pedido(s)")


# ==============================================================================
# 6. LISTA DE CARDS HORIZONTAIS (COLUNA ÚNICA)
# ==============================================================================
# Se o filtro não encontrar nenhum pedido (ex: 0 cancelados), avisamos o usuário
if len(pedidos_filtrados) == 0:
    st.info(f"Nenhum pedido com o status '{filtro_escolhido}' no momento.")

# Como queremos 1 card por linha (em vez de 2), fazemos um loop simples:
# cada volta do "for" cria um retângulo largo que ocupa 100% da tela.
for p in pedidos_filtrados:

    # Container com borda = o retângulo deitado do pedido
    with st.container(border=True):

        # --- PARTE SUPERIOR DO CARD: ID na esquerda + Barra de Etapas na direita ---
        # Passar uma lista [1, 4] diz ao Streamlit: a coluna da direita tem 4x a largura da esquerda
        topo_esq, topo_dir = st.columns([1, 4])

        with topo_esq:
            st.markdown(f"### Pedido {p['id']}")

        with topo_dir:
            # Chama a função lá de cima que destaca a etapa atual sem usar CSS
            st.markdown(montar_barra_etapas(p["status"]))

        st.divider()

        # --- CORPO DO CARD: 3 colunas lado a lado para o card ficar largo e baixinho ---
        # Coluna 1 (peso 2): Dados do cliente
        # Coluna 2 (peso 2): Dados do açaí (tamanho e adicionais)
        # Coluna 3 (peso 1.2): Botões de ação para mudar o status
        col_cliente, col_pedido, col_acoes = st.columns([2, 2, 1.2])

        # COLUNA 1: DADOS DO CLIENTE
        with col_cliente:
            st.markdown(f"**Cliente:** {p['cliente']}")
            st.markdown(f"**Telefone:** {p['telefone']}")
            st.markdown(f"**Endereço:** {p['endereco']}")

        # COLUNA 2: TAMANHO DO AÇAÍ E ADICIONAIS
        with col_pedido:
            # st.markdown com fundo roxo (:violet-background) combina com "Tigela Roxa"
            st.markdown(f"**Tamanho do Açaí:** :violet-background[**{p['tamanho']}**]")

            # Se a lista de adicionais tiver itens, junta tudo numa linha separada por vírgula
            # (usar ", ".join evita que o card fique muito alto/comprido para baixo)
            if len(p["adicionais"]) > 0:
                texto_adicionais = ", ".join(p["adicionais"])
                st.markdown(f"**Adicionais ({len(p['adicionais'])}):** {texto_adicionais}")
            else:
                st.markdown("**Adicionais:** :gray[Sem adicionais]")

        # COLUNA 3: BOTÕES PARA AVANÇAR OU CANCELAR O PEDIDO
        with col_acoes:
            # Dicionário que diz: "se está no status X, qual o texto do botão e qual o próximo status?"
            proximas_etapas = {
                "Aguardando": ("Iniciar preparo", "Em preparo"),
                "Em preparo": ("Marcar como pronto", "Pronto"),
                "Pronto": ("Marcar como entregue", "Entregue")
            }

            # Se o pedido ainda pode avançar (Aguardando, Em preparo ou Pronto):
            if p["status"] in proximas_etapas:
                texto_botao, proximo_status = proximas_etapas[p["status"]]

                # IMPORTANTE: Todo botão dentro de um loop "for" PRECISA de uma "key" única,
                # senão o Streamlit dá erro porque acha que existem dois botões idênticos.
                # type="primary" deixa o botão principal destacado.
                if st.button(
                    texto_botao,
                    key=f"avancar_{p['id']}",
                    type="primary",
                    use_container_width=True
                ):
                    p["status"] = proximo_status
                    st.toast(f"Pedido {p['id']} atualizado para '{proximo_status}'!")
                    # st.rerun() força a página a recarregar na hora para atualizar
                    # os números lá em cima e a cor da etapa no card.
                    st.rerun()

                # Botão secundário para cancelar o pedido
                if st.button(
                    "Cancelar pedido",
                    key=f"cancelar_{p['id']}",
                    use_container_width=True
                ):
                    p["status"] = "Cancelado"
                    st.toast(f"Pedido {p['id']} foi cancelado.")
                    st.rerun()

            # Se já terminou o fluxo, mostramos apenas um aviso visual no lugar dos botões
            elif p["status"] == "Entregue":
                st.success("Pedido finalizado")
            elif p["status"] == "Cancelado":
                st.error("Pedido cancelado")