import streamlit as st


def exibir_menu():
  st.markdown(
      """
        <style>
        [data-testid="stSidebar"] {
            background-color: #f3eaf7;
        }
        [data-testid="stSidebar"] button {
            min-width: 165px !important;
            white-space: nowrap !important;
        }
        </style>
        """,
      unsafe_allow_html=True,
  )

  with st.sidebar:
    st.markdown(
        """
            <div style="text-align: center; padding: 10px 0 5px 0;">
                <div style="width: 62px; height: 62px; border-radius: 50%; background-color: #6a1b9a; margin: 0 auto 12px auto; display: flex; align-items: center; justify-content: center;">
                    <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                        <path d="M4 11h16a1 1 0 0 1 1 1v.5a7.5 7.5 0 0 1-15 0V12a1 1 0 0 1 1-1z"/>
                        <path d="M9 6c0-1 .8-1.5.8-2.5"/>
                        <path d="M14 6c0-1 .8-1.5.8-2.5"/>
                    </svg>
                </div>
                <h3 style="margin: 0; color: #1e1e1e; font-weight: 700;">Tigela Roxa</h3>
            </div>
            <hr style="margin: 16px 0 22px 0; border-color: #d8c8e0;">
            """,
        unsafe_allow_html=True,
    )

    _, col_centro, _ = st.columns([0.15, 0.7, 0.15])
    with col_centro:
      if st.button(
          "Dashboard", key="menu_btn_dashboard", use_container_width=True
      ):
        st.switch_page("pages/Dashboard.py")

      if st.button(
          "Criar Pedido", key="menu_btn_criar_pedido", use_container_width=True
      ):
        st.switch_page("pages/Criar_pedidos.py")

      if st.button(
          "Gerenciar Pedidos",
          key="menu_btn_gerenciar_pedidos",
          use_container_width=True,
      ):
        st.switch_page("pages/Gerenciador_Pedidos.py")

      if st.button(
          "Produção", key="menu_btn_producao", use_container_width=True
      ):
        st.switch_page("pages/Painel_Producao.py")

      if st.button("Estoque", key="menu_btn_estoque", use_container_width=True):
        st.switch_page("pages/Estoque.py")

      if st.button(
          "Relatório", key="menu_btn_relatorio", use_container_width=True
      ):
        st.switch_page("pages/Relatorio.py")