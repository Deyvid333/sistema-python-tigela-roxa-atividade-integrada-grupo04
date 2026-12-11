from collections import Counter
from datetime import date
import importlib
import database as db
from menu import exibir_menu
import streamlit as st

importlib.reload(db)

st.set_page_config(
    page_title="Tigela Roxa - Gerenciar Pedidos",
    layout="wide",
    initial_sidebar_state="collapsed",
)

exibir_menu()

# Carrega os pedidos reais direto do banco SQLite
pedidos = db.listar_pedidos()

if "filtro_pedido" not in st.session_state:
  st.session_state.filtro_pedido = "TODOS"

st.title("Gerenciar Pedidos")
st.write(f"{len(pedidos)} pedidos registrados no sistema")

# Métricas superiores (com borda, seguindo o padrão visual do sistema)
aguardando = sum(1 for p in pedidos if p["status"] == "Aguardando")
preparo = sum(1 for p in pedidos if p["status"] == "Em preparo")
pronto = sum(1 for p in pedidos if p["status"] == "Pronto")
entregue = sum(1 for p in pedidos if p["status"] == "Entregue")
cancelado = sum(1 for p in pedidos if p["status"] == "Cancelado")

m1, m2, m3, m4, m5 = st.columns(5)
with m1:
  with st.container(border=True):
    st.metric("Aguardando", aguardando)
with m2:
  with st.container(border=True):
    st.metric("Em preparo", preparo)
with m3:
  with st.container(border=True):
    st.metric("Pronto", pronto)
with m4:
  with st.container(border=True):
    st.metric("Entregue", entregue)
with m5:
  with st.container(border=True):
    st.metric("Cancelado", cancelado)

with st.container(border=True):
  f_col1, f_col2 = st.columns([2, 1])
  busca_cliente = f_col1.text_input(
      "Buscar por cliente ou código", placeholder="Ex: Marcel ou #3666..."
  )
  filtrar_por_data = f_col2.checkbox("Filtrar por data específica", value=False)
  data_escolhida = None
  if filtrar_por_data:
    data_escolhida = f_col2.date_input(
        "Data", value=date.today(), format="DD/MM/YYYY"
    )

  botoes_status = [
      "TODOS",
      "Aguardando",
      "Em preparo",
      "Pronto",
      "Entregue",
      "Cancelado",
  ]
  cols_status = st.columns(len(botoes_status), gap="small")

  for col, st_nome in zip(cols_status, botoes_status):
    tipo = "primary" if st.session_state.filtro_pedido == st_nome else "secondary"
    if col.button(
        st_nome, key=f"st_{st_nome}", type=tipo, use_container_width=True
    ):
      st.session_state.filtro_pedido = st_nome
      st.rerun()

pedidos_filtrados = []
for p in pedidos:
  if (
      st.session_state.filtro_pedido != "TODOS"
      and p["status"] != st.session_state.filtro_pedido
  ):
    continue
  if busca_cliente.strip():
    termo = busca_cliente.strip().lower()
    if termo not in p["cliente"].lower() and termo not in p["codigo"].lower():
      continue
  if data_escolhida and p["data"] != data_escolhida:
    continue
  pedidos_filtrados.append(p)

st.write(f"Exibindo **{len(pedidos_filtrados)}** pedido(s)")

cores_status = {
    "Aguardando": ":orange[**Aguardando**]",
    "Em preparo": ":blue[**Em preparo**]",
    "Pronto": ":violet[**Pronto**]",
    "Entregue": ":green[**Entregue**]",
    "Cancelado": ":red[**Cancelado**]",
}

if not pedidos_filtrados:
  st.info("Nenhum pedido encontrado com os filtros selecionados.")
else:
  for ped in pedidos_filtrados:
    with st.container(border=True):
      c1, c2, c3, c4 = st.columns([1.4, 2.2, 2.4, 1.4])

      with c1:
        st.markdown(f"### {ped['codigo']}")
        st.caption(f"📅 {ped['data'].strftime('%d/%m/%Y')} às {ped['hora']}")
        st.markdown(cores_status.get(ped["status"], ped["status"]))

      with c2:
        st.markdown(f"**Cliente:** {ped['cliente']}")
        if ped.get("telefone"):
          st.write(f"📞 {ped['telefone']}")
        if ped.get("endereco"):
          st.write(f"📍 {ped['endereco']}")
        st.write(f"💳 **Pagamento:** {ped.get('pagamento') or 'Pix'}")
        if ped.get("obs"):
          st.caption(f"📝 Obs: {ped['obs']}")

      with c3:
        st.markdown("**Itens do pedido:**")
        for idx_it, it in enumerate(ped["itens"], start=1):
          if it["adicionais"]:
            cont = Counter(it["adicionais"])
            adic_str = ", ".join(
                f"{q}x {n}" if q > 1 else n for n, q in cont.items()
            )
          else:
            adic_str = "Sem adicionais"
          st.write(
              f"• {idx_it}. **{it['tamanho']}** ({adic_str}) — R$"
              f" {it['preco']:.2f}"
          )

      with c4:
        st.markdown(f"### R$ {ped['total']:.2f}")

        if ped["status"] == "Aguardando":
          if st.button(
              "▶️ Iniciar preparo",
              key=f"prep_{ped['id']}",
              type="primary",
              use_container_width=True,
          ):
            db.atualizar_status_pedido(ped["id"], "Em preparo")
            st.rerun()

        elif ped["status"] == "Em preparo":
          if st.button(
              "✅ Marcar pronto",
              key=f"pronto_{ped['id']}",
              type="primary",
              use_container_width=True,
          ):
            db.atualizar_status_pedido(ped["id"], "Pronto")
            st.rerun()

        elif ped["status"] == "Pronto":
          if st.button(
              "🛵 Saiu / Entregue",
              key=f"ent_{ped['id']}",
              type="primary",
              use_container_width=True,
          ):
            db.atualizar_status_pedido(ped["id"], "Entregue")
            st.rerun()

        if ped["status"] not in ("Entregue", "Cancelado"):
          if st.button(
              "❌ Cancelar", key=f"canc_{ped['id']}", use_container_width=True
          ):
            db.atualizar_status_pedido(ped["id"], "Cancelado")
            st.rerun()