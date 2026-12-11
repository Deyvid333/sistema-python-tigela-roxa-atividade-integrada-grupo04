from datetime import date, datetime, timedelta
import json
from pathlib import Path
import sqlite3

# Caminho onde o arquivo do banco de dados vai ser criado automaticamente
CAMINHO_BANCO = Path(__file__).parent / "tigela_roxa.db"


def conectar():
  """
    Abre uma conexão com o arquivo tigela_roxa.db.
    O 'row_factory = sqlite3.Row' faz cada linha do banco funcionar como um
    dicionário do Python (ex: linha['cliente'] em vez de linha[5]).
    """
  conn = sqlite3.connect(CAMINHO_BANCO)
  conn.row_factory = sqlite3.Row
  return conn


def inicializar_banco():
  """
    Cria as 5 tabelas do sistema se elas ainda não existirem e coloca
    alguns dados iniciais de exemplo apenas na primeira vez que o sistema rodar.
    """
  conn = conectar()
  cur = conn.cursor()

  # 1. Tabela de Estoque
  cur.execute("""
        CREATE TABLE IF NOT EXISTS estoque (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item TEXT UNIQUE NOT NULL,
            categoria TEXT NOT NULL,
            quant REAL NOT NULL,
            unidade TEXT NOT NULL,
            critico REAL NOT NULL,
            medio REAL NOT NULL,
            preco_adicional REAL NOT NULL
        )
    """)

  # 2. Tabela de Histórico de Movimentações do Estoque
  cur.execute("""
        CREATE TABLE IF NOT EXISTS historico_estoque (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data TEXT NOT NULL,
            item TEXT NOT NULL,
            tipo TEXT NOT NULL,
            quant REAL NOT NULL,
            unidade TEXT NOT NULL,
            motivo TEXT NOT NULL
        )
    """)

  # 3. Tabela de Promoções (Combos e Ingredientes)
  cur.execute("""
        CREATE TABLE IF NOT EXISTS promocoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            tipo TEXT NOT NULL,
            descricao TEXT,
            itens_obrigatorios TEXT,
            ingrediente TEXT,
            preco_original REAL NOT NULL,
            desconto_pct INTEGER,
            preco_promo REAL NOT NULL,
            data_inicio TEXT NOT NULL,
            duracao_dias INTEGER NOT NULL
        )
    """)

  # 4. Tabela de Pedidos (dados gerais de cada pedido)
  cur.execute("""
        CREATE TABLE IF NOT EXISTS pedidos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo TEXT NOT NULL,
            data TEXT NOT NULL,
            hora TEXT NOT NULL,
            status TEXT NOT NULL,
            cliente TEXT NOT NULL,
            telefone TEXT,
            endereco TEXT,
            pagamento TEXT DEFAULT 'Pix',
            obs TEXT,
            total REAL NOT NULL
        )
    """)

  # Migração automática caso o banco já exista sem a coluna 'pagamento'
  colunas_pedidos = [
      row["name"] for row in cur.execute("PRAGMA table_info(pedidos)").fetchall()
  ]
  if "pagamento" not in colunas_pedidos:
    cur.execute("ALTER TABLE pedidos ADD COLUMN pagamento TEXT DEFAULT 'Pix'")

  # 5. Tabela de Itens do Pedido (cada tigela dentro de um pedido)
  cur.execute("""
        CREATE TABLE IF NOT EXISTS pedido_itens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pedido_id INTEGER NOT NULL,
            tamanho TEXT NOT NULL,
            adicionais TEXT NOT NULL,
            qtd INTEGER NOT NULL,
            preco_unit REAL NOT NULL,
            subtotal REAL NOT NULL,
            FOREIGN KEY (pedido_id) REFERENCES pedidos(id)
        )
    """)

  # --- DADOS INICIAIS (só insere se o estoque estiver vazio) ---
  cur.execute("SELECT COUNT(*) FROM estoque")
  if cur.fetchone()[0] == 0:
    itens_iniciais = [
        ("Polpa de Açaí", "Ingrediente", 30.0, "kg", 30.0, 50.0, 0.00),
        ("Granola", "Complemento", 3.0, "kg", 5.0, 10.0, 1.50),
        ("Morango", "Complemento", 12.0, "kg", 5.0, 10.0, 2.00),
        ("Banana", "Complemento", 25.0, "kg", 15.0, 30.0, 1.50),
        ("Leite condensado", "Complemento", 12.0, "kg", 6.0, 15.0, 2.50),
        ("Leite Ninho", "Complemento", 8.0, "kg", 3.0, 6.0, 2.50),
        ("Paçoca", "Complemento", 15.0, "unid", 10.0, 20.0, 1.50),
        ("Nutella", "Complemento", 0.0, "kg", 2.0, 5.0, 6.00),
        ("Copo P", "Embalagem", 28.0, "unid", 30.0, 60.0, 0.00),
        ("Copo M", "Embalagem", 50.0, "unid", 30.0, 60.0, 0.00),
        ("Copo G", "Embalagem", 45.0, "unid", 30.0, 60.0, 0.00),
        ("Copo GG", "Embalagem", 20.0, "unid", 15.0, 30.0, 0.00),
    ]
    cur.executemany(
        """
            INSERT INTO estoque (item, categoria, quant, unidade, critico, medio, preco_adicional)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        itens_iniciais,
    )

    hoje_str = date.today().isoformat()
    cur.executemany(
        """
            INSERT INTO historico_estoque (data, item, tipo, quant, unidade, motivo)
            VALUES (?, ?, ?, ?, ?, ?)
        """,
        [
            (
                hoje_str,
                "Polpa de Açaí",
                "Entrada",
                300.0,
                "kg",
                "Entrega do caminhão",
            ),
            (
                hoje_str,
                "Polpa de Açaí",
                "Devolução",
                2.0,
                "kg",
                "Cancelamento reaproveitável",
            ),
            (hoje_str, "Nutella", "Saída", 1.0, "kg", "Uso na produção"),
        ],
    )

  # --- PROMOÇÕES INICIAIS (só insere se não houver nenhuma) ---
  cur.execute("SELECT COUNT(*) FROM promocoes")
  if cur.fetchone()[0] == 0:
    hoje_str = date.today().isoformat()
    cur.executemany(
        """
            INSERT INTO promocoes (nome, tipo, descricao, itens_obrigatorios, ingrediente, preco_original, desconto_pct, preco_promo, data_inicio, duracao_dias)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        [
            (
                "Combo Duplo Clássico",
                "Combo Fechado",
                "2x Açaí M (500g) + Granola + Leite condensado",
                json.dumps(["Polpa de Açaí", "Granola", "Leite condensado"]),
                None,
                45.00,
                20,
                36.00,
                hoje_str,
                3,
            ),
            (
                "Semana do Morango",
                "Ingrediente",
                None,
                None,
                "Morango",
                2.00,
                50,
                1.00,
                hoje_str,
                5,
            ),
        ],
    )

  # --- PEDIDOS INICIAIS (só insere se não houver nenhum) ---
  cur.execute("SELECT COUNT(*) FROM pedidos")
  if cur.fetchone()[0] == 0:
    hoje = date.today()
    ontem = hoje - timedelta(days=1)

    pedidos_seed = [
        (
            "#3666",
            hoje.isoformat(),
            "14:20",
            "Aguardando",
            "Marcel Silva",
            "(11) 98765-4321",
            "Rua das Flores, 120 - Centro",
            "Pix",
            "Sem colher",
            50.00,
            [
                (
                    "G (700g)",
                    ["Banana", "Leite Ninho", "Granola", "Paçoca"],
                    1,
                    28.00,
                    28.00,
                ),
                ("M (500g)", ["Morango", "Leite condensado"], 1, 22.00, 22.00),
            ],
        ),
        (
            "#3665",
            hoje.isoformat(),
            "13:45",
            "Em preparo",
            "Josevaldo Santos",
            "(11) 99111-2233",
            "Av. Brasil, 540 - Apto 12",
            "Crédito",
            "",
            69.50,
            [
                ("P (300g)", ["Granola"], 1, 15.50, 15.50),
                ("P (300g)", ["Paçoca", "Leite condensado"], 1, 18.00, 18.00),
                ("GG (1kg)", ["Morango", "Leite Ninho"], 1, 36.00, 36.00),
            ],
        ),
        (
            "#3650",
            hoje.isoformat(),
            "12:10",
            "Pronto",
            "João Pereira",
            "(11) 97456-1230",
            "Retirada no balcão",
            "Dinheiro",
            "",
            14.00,
            [
                ("P (300g)", [], 1, 14.00, 14.00),
            ],
        ),
        (
            "#3641",
            hoje.isoformat(),
            "11:05",
            "Entregue",
            "Carla Mendes",
            "(11) 96321-8899",
            "Rua Vergueiro, 310 - Casa 2",
            "Débito",
            "",
            39.00,
            [
                ("GG (1kg)", ["Morango", "Leite Ninho"], 1, 39.00, 39.00),
            ],
        ),
        (
            "#3630",
            ontem.isoformat(),
            "19:30",
            "Entregue",
            "Osvaldo Oliveira",
            "(11) 96222-3344",
            "Rua Augusta, 405",
            "Pix",
            "",
            21.00,
            [
                ("M (500g)", ["Banana", "Granola"], 1, 21.00, 21.00),
            ],
        ),
    ]

    for cod, dt, hr, st_ped, cli, tel, end, pag, obs, tot, itens in pedidos_seed:
      cur.execute(
          """
                INSERT INTO pedidos (codigo, data, hora, status, cliente, telefone, endereco, pagamento, obs, total)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
          (cod, dt, hr, st_ped, cli, tel, end, pag, obs, tot),
      )
      ped_id = cur.lastrowid

      for tam, adic, qtd, p_unit, sub in itens:
        cur.execute(
            """
                    INSERT INTO pedido_itens (pedido_id, tamanho, adicionais, qtd, preco_unit, subtotal)
                    VALUES (?, ?, ?, ?, ?, ?)
                """,
            (ped_id, tam, json.dumps(adic, ensure_ascii=False), qtd, p_unit, sub),
        )

  conn.commit()
  conn.close()


# ==============================================================================
# FUNÇÕES DO ESTOQUE
# ==============================================================================
def listar_estoque():
  """Retorna todos os itens do estoque como uma lista de dicionários."""
  inicializar_banco()
  conn = conectar()
  rows = conn.execute(
      "SELECT * FROM estoque ORDER BY categoria, item"
  ).fetchall()
  conn.close()
  return [dict(r) for r in rows]


def criar_item_estoque(
    item, categoria, quant, unidade, critico, medio, preco_adicional
):
  """Cadastra um novo item no estoque. Retorna False se o nome já existir."""
  inicializar_banco()
  conn = conectar()
  try:
    conn.execute(
        """
            INSERT INTO estoque (item, categoria, quant, unidade, critico, medio, preco_adicional)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (item, categoria, quant, unidade, critico, medio, preco_adicional),
    )
    conn.commit()
    return True
  except sqlite3.IntegrityError:
    return False
  finally:
    conn.close()


def atualizar_regras_estoque(
    item_nome, unidade, critico, medio, preco_adicional
):
  """Atualiza a unidade, os limites e o preço adicional de um item."""
  conn = conectar()
  conn.execute(
      """
        UPDATE estoque
        SET unidade = ?, critico = ?, medio = ?, preco_adicional = ?
        WHERE item = ?
    """,
      (unidade, critico, medio, preco_adicional, item_nome),
  )
  conn.commit()
  conn.close()


def remover_item_estoque(item_nome):
  """Remove permanentemente um item cadastrado no estoque."""
  conn = conectar()
  conn.execute("DELETE FROM estoque WHERE item = ?", (item_nome,))
  conn.commit()
  conn.close()


def registrar_movimentacao_estoque(
    item_nome, tipo_curto, qtd_mov, data_mov, motivo
):
  """
    Atualiza a quantidade no estoque (soma na Entrada/Devolução, subtrai na Saída)
    e grava a linha no histórico. Retorna (sucesso, mensagem).
    """
  conn = conectar()
  cur = conn.cursor()
  prod = cur.execute(
      "SELECT * FROM estoque WHERE item = ?", (item_nome,)
  ).fetchone()

  if not prod:
    conn.close()
    return False, "Item não encontrado."

  nova_qtd = prod["quant"]
  if tipo_curto == "Saída":
    if qtd_mov > prod["quant"]:
      conn.close()
      return (
          False,
          f"Estoque insuficiente! Saldo atual: {prod['quant']:g}"
          f" {prod['unidade']}.",
      )
    nova_qtd -= qtd_mov
  else:
    nova_qtd += qtd_mov

  cur.execute(
      "UPDATE estoque SET quant = ? WHERE id = ?",
      (round(nova_qtd, 3), prod["id"]),
  )
  cur.execute(
      """
        INSERT INTO historico_estoque (data, item, tipo, quant, unidade, motivo)
        VALUES (?, ?, ?, ?, ?, ?)
    """,
      (
          data_mov.isoformat(),
          item_nome,
          tipo_curto,
          qtd_mov,
          prod["unidade"],
          motivo,
      ),
  )

  conn.commit()
  conn.close()
  return (
      True,
      f"{tipo_curto} de {qtd_mov:g} {prod['unidade']} de {item_nome}"
      " registrada!",
  )


def listar_historico_estoque(data_filtro):
  """Busca todas as movimentações registradas em uma data específica."""
  inicializar_banco()
  conn = conectar()
  rows = conn.execute(
      "SELECT * FROM historico_estoque WHERE data = ? ORDER BY id DESC",
      (data_filtro.isoformat(),),
  ).fetchall()
  conn.close()
  return [dict(r) for r in rows]


# ==============================================================================
# FUNÇÕES DE PROMOÇÕES
# ==============================================================================
def listar_promocoes():
  """Retorna todas as promoções cadastradas já convertendo data e listas."""
  inicializar_banco()
  conn = conectar()
  rows = conn.execute("SELECT * FROM promocoes ORDER BY id DESC").fetchall()
  conn.close()

  resultado = []
  for r in rows:
    d = dict(r)
    d["data_inicio"] = date.fromisoformat(d["data_inicio"])
    d["itens_obrigatorios"] = (
        json.loads(d["itens_obrigatorios"]) if d["itens_obrigatorios"] else []
    )
    resultado.append(d)
  return resultado


def criar_promocao(
    nome,
    tipo,
    descricao,
    itens_obrigatorios,
    ingrediente,
    preco_original,
    desconto_pct,
    preco_promo,
    data_inicio,
    duracao_dias,
):
  conn = conectar()
  conn.execute(
      """
        INSERT INTO promocoes (nome, tipo, descricao, itens_obrigatorios, ingrediente, preco_original, desconto_pct, preco_promo, data_inicio, duracao_dias)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """,
      (
          nome,
          tipo,
          descricao,
          json.dumps(itens_obrigatorios, ensure_ascii=False)
          if itens_obrigatorios
          else None,
          ingrediente,
          preco_original,
          desconto_pct,
          preco_promo,
          data_inicio.isoformat(),
          duracao_dias,
      ),
  )
  conn.commit()
  conn.close()


def alterar_duracao_promocao(promo_id, nova_duracao, nova_data_inicio=None):
  conn = conectar()
  if nova_data_inicio is not None:
    conn.execute(
        "UPDATE promocoes SET data_inicio = ?, duracao_dias = ? WHERE id = ?",
        (nova_data_inicio.isoformat(), nova_duracao, promo_id),
    )
  else:
    conn.execute(
        "UPDATE promocoes SET duracao_dias = ? WHERE id = ?",
        (nova_duracao, promo_id),
    )
  conn.commit()
  conn.close()


def remover_promocao(promo_id):
  conn = conectar()
  conn.execute("DELETE FROM promocoes WHERE id = ?", (promo_id,))
  conn.commit()
  conn.close()


# ==============================================================================
# FUNÇÕES DE PEDIDOS (INTEGRA CRIAR PEDIDO + PRODUÇÃO + PEDIDOS + ESTOQUE)
# ==============================================================================
def listar_pedidos():
  """
    Busca todos os pedidos do banco junto com suas respectivas tigelas.
    Retorna cada pedido pronto para usar em qualquer tela do sistema.
    """
  inicializar_banco()
  conn = conectar()
  pedidos_rows = conn.execute(
      "SELECT * FROM pedidos ORDER BY id DESC"
  ).fetchall()

  lista_completa = []
  for p in pedidos_rows:
    ped_dict = dict(p)
    ped_dict["data"] = date.fromisoformat(ped_dict["data"])
    if not ped_dict.get("pagamento"):
      ped_dict["pagamento"] = "Pix"

    itens_rows = conn.execute(
        "SELECT * FROM pedido_itens WHERE pedido_id = ? ORDER BY id",
        (ped_dict["id"],),
    ).fetchall()

    tigelas = []
    for it in itens_rows:
      lista_adic = json.loads(it["adicionais"])
      for _ in range(it["qtd"]):
        tigelas.append({
            "tamanho": it["tamanho"],
            "adicionais": lista_adic,
            "preco": it["preco_unit"],
        })

    ped_dict["itens"] = tigelas
    lista_completa.append(ped_dict)

  conn.close()
  return lista_completa


def criar_pedido_completo(
    cliente, telefone, endereco, obs, carrinho, total, pagamento="Pix"
):
  """
    1. Grava o pedido com status 'Aguardando'
    2. Grava todas as tigelas do carrinho
    3. Dá baixa automática no estoque (polpa de açaí, copo e complementos)
    """
  inicializar_banco()
  conn = conectar()
  cur = conn.cursor()

  ultimo = cur.execute("SELECT MAX(id) FROM pedidos").fetchone()[0] or 0
  codigo = f"#{3667 + ultimo}"
  hoje_str = date.today().isoformat()
  hora_str = datetime.now().strftime("%H:%M")

  cur.execute(
      """
        INSERT INTO pedidos (codigo, data, hora, status, cliente, telefone, endereco, pagamento, obs, total)
        VALUES (?, ?, ?, 'Aguardando', ?, ?, ?, ?, ?, ?)
    """,
      (
          codigo,
          hoje_str,
          hora_str,
          cliente,
          telefone,
          endereco,
          pagamento,
          obs,
          total,
      ),
  )

  pedido_id = cur.lastrowid

  consumo_tamanho = {
      "P (300g)": (0.30, "Copo P"),
      "M (500g)": (0.50, "Copo M"),
      "G (700g)": (0.70, "Copo G"),
      "GG (1kg)": (1.00, "Copo GG"),
  }

  for item in carrinho:
    cur.execute(
        """
            INSERT INTO pedido_itens (pedido_id, tamanho, adicionais, qtd, preco_unit, subtotal)
            VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            pedido_id,
            item["tamanho"],
            json.dumps(item["adicionais"], ensure_ascii=False),
            item["qtd"],
            item["preco_unit"],
            item["subtotal"],
        ),
    )

    kg_polpa, nome_copo = consumo_tamanho.get(item["tamanho"], (0.50, None))
    qtd_tigelas = item["qtd"]

    cur.execute(
        "UPDATE estoque SET quant = MAX(0, ROUND(quant - ?, 3)) WHERE item ="
        " 'Polpa de Açaí'",
        (kg_polpa * qtd_tigelas,),
    )

    if nome_copo:
      cur.execute(
          "UPDATE estoque SET quant = MAX(0, ROUND(quant - ?, 3)) WHERE item ="
          " ?",
          (qtd_tigelas, nome_copo),
      )

    for adic in item["adicionais"]:
      prod = cur.execute(
          "SELECT * FROM estoque WHERE item = ?", (adic,)
      ).fetchone()
      if prod:
        gasto = (
            1.0
            if prod["unidade"] == "unid"
            else (0.05 if prod["unidade"] == "kg" else 0.1)
        )
        cur.execute(
            "UPDATE estoque SET quant = MAX(0, ROUND(quant - ?, 3)) WHERE id ="
            " ?",
            (gasto * qtd_tigelas, prod["id"]),
        )

  cur.execute(
      """
        INSERT INTO historico_estoque (data, item, tipo, quant, unidade, motivo)
        VALUES (?, ?, 'Saída', ?, 'pedido', ?)
    """,
      (
          hoje_str,
          f"Pedido {codigo}",
          len(carrinho),
          f"Baixa automática ({cliente})",
      ),
  )

  conn.commit()
  conn.close()
  return codigo


def atualizar_status_pedido(pedido_id, novo_status):
  """Atualiza o status do pedido no banco (Aguardando -> Em preparo -> Pronto -> Entregue / Cancelado)."""
  conn = conectar()
  conn.execute(
      "UPDATE pedidos SET status = ? WHERE id = ?", (novo_status, pedido_id)
  )
  conn.commit()
  conn.close()