import streamlit as st
from datetime import date
from menu import exibir_menu
import database as db

st.set_page_config(
    page_title="Tigela Roxa - Produção",
    layout="wide",
    initial_sidebar_state="collapsed"
)

exibir_menu()

# Busca os pedidos atualizados direto do banco SQLite
pedidos = db.listar_pedidos()
hoje = date.today()


def contar_por_status(lista, status_procurado, apenas_hoje=False):
    total = 0
    for p in lista:
        if p["status"] == status_procurado:
            if apenas_hoje and p["data"] != hoje:
                continue
            total += 1
    return total


def montar_barra_etapas(status_atual):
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
        st.metric("Entregues (hoje)", contar_por_status(pedidos, "Entregue", apenas_hoje=True))
with c5:
    with st.container(border=True):
        st.metric("Cancelados", contar_por_status(pedidos, "Cancelado"))

st.divider()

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

if len(pedidos_filtrados) == 0:
    st.info(f"Nenhum pedido com o status '{filtro_escolhido}' no momento.")

for p in pedidos_filtrados:
    qtd_tigelas = len(p["itens"])
    texto_qtd = "1 tigela" if qtd_tigelas == 1 else f"{qtd_tigelas} tigelas"

    with st.container(border=True):
        topo_esq, topo_dir = st.columns([1.4, 3.6])

        with topo_esq:
            st.markdown(f"### Pedido {p['codigo']}  :gray[({texto_qtd})]")
        with topo_dir:
            st.markdown(montar_barra_etapas(p["status"]))

        st.divider()

        col_cliente, col_tigelas, col_acoes = st.columns([1.6, 2.4, 1.2])

        with col_cliente:
            st.markdown(f"**Cliente:** {p['cliente']}")
            st.markdown(f"**Telefone:** {p['telefone'] or '-'}")
            st.markdown(f"**Endereço:** {p['endereco'] or '-'}")
            if p.get("obs"):
                st.markdown(f":orange[**Obs:** {p['obs']}]")
            st.caption(f"Pedido feito em {p['data'].strftime('%d/%m/%Y')} às {p['hora']}")

        with col_tigelas:
            st.markdown(f"**Itens para produzir ({texto_qtd}):**")
            for num, tigela in enumerate(p["itens"], start=1):
                adicionais_txt = ", ".join(tigela["adicionais"]) if tigela["adicionais"] else ":gray[Sem adicionais]"
                st.markdown(f"**{num}.** :violet-background[**{tigela['tamanho']}**] — {adicionais_txt}")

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
                    # Grava a mudança direto no banco SQLite
                    db.atualizar_status_pedido(p["id"], proximo_status)
                    st.toast(f"Pedido {p['codigo']} atualizado para '{proximo_status}'!")
                    st.rerun()

                if st.button(
                    "Cancelar pedido",
                    key=f"prod_cancelar_{p['id']}",
                    use_container_width=True
                ):
                    db.atualizar_status_pedido(p["id"], "Cancelado")
                    st.toast(f"Pedido {p['codigo']} foi cancelado.")
                    st.rerun()

            elif p["status"] == "Entregue":
                st.success("Pedido finalizado")
            elif p["status"] == "Cancelado":
                st.error("Pedido cancelado")