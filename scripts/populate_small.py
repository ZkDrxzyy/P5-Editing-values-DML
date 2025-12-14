#!/usr/bin/env python3
"""
Poblado leve: 50-100 registros en tablas principales, 100-1000 en secundarias.

Uso en Docker:
  docker compose run --rm populator python scripts/populate_small.py

Uso local (opcional):
  python populate_small.py --host localhost --user root --password 123 --database sillas
"""

import argparse
import os
import random
import string
import time
import mysql.connector


# ---------- utilidades ----------

def rand_str(n=8):
    return ''.join(random.choices(string.ascii_letters, k=n))


def connect(cfg):
    return mysql.connector.connect(
        host=cfg.host,
        user=cfg.user,
        password=cfg.password,
        database=cfg.database,
        autocommit=False,
        allow_local_infile=True
    )


# ---------- inserts ----------

def insert_clientes(cnx, count):
    cur = cnx.cursor()
    sql = "INSERT INTO Cliente (nombre, direccion, correo) VALUES (%s,%s,%s)"
    for _ in range(count):
        nombre = f"Cliente_{rand_str(6)}"
        direccion = f"Calle {random.randint(1,999)}"
        correo = f"{nombre.lower()}@example.com"
        cur.execute(sql, (nombre, direccion, correo))
    cnx.commit()
    cur.close()


def insert_telefonos(cnx, clientes_count, phones_per=2):
    cur = cnx.cursor()
    cur.execute("SELECT idCliente FROM Cliente LIMIT %s", (clientes_count,))
    ids = [r[0] for r in cur.fetchall()]
    sql = "INSERT INTO Telefono (idCliente, numero) VALUES (%s,%s)"
    for cid in ids:
        for _ in range(random.randint(1, phones_per)):
            numero = f"55{random.randint(10000000,99999999)}"
            cur.execute(sql, (cid, numero))
    cnx.commit()
    cur.close()


def insert_articulos(cnx, count):
    cur = cnx.cursor()
    sql = """
        INSERT INTO Articulo (nombre, cantidadTotal, cantidadDisponible, costoRenta)
        VALUES (%s,%s,%s,%s)
    """
    for _ in range(count):
        nombre = f"Articulo_{rand_str(6)}"
        total = random.randint(1, 50)
        disponible = random.randint(0, total)
        costo = round(random.uniform(10, 200), 2)
        cur.execute(sql, (nombre, total, disponible, costo))
    cnx.commit()
    cur.close()


def insert_pedidos_y_detalles(cnx, pedidos_count, max_items=5):
    cur = cnx.cursor()

    cur.execute("SELECT idCliente FROM Cliente")
    clientes = [r[0] for r in cur.fetchall()]

    cur.execute("SELECT idArticulo FROM Articulo")
    articulos = [r[0] for r in cur.fetchall()]

    sql_pedido = """
        INSERT INTO Pedido (idCliente, fechaPedido, fechaEvento, montoTotal)
        VALUES (%s,%s,%s,%s)
    """

    sql_detalle = """
        INSERT INTO DetallePedido (idPedido, idArticulo, cantidad)
        VALUES (%s,%s,%s)
    """

    import datetime

    for _ in range(pedidos_count):
        cid = random.choice(clientes)
        fecha = datetime.date.today()

        cur.execute(sql_pedido, (cid, fecha, fecha, 0))
        pid = cur.lastrowid

        # 🔑 ARTÍCULOS ÚNICOS POR PEDIDO
        num_items = random.randint(1, min(max_items, len(articulos)))
        articulos_pedido = random.sample(articulos, num_items)

        for aid in articulos_pedido:
            qty = random.randint(1, 5)
            cur.execute(sql_detalle, (pid, aid, qty))

    cnx.commit()
    cur.close()



# ---------- main ----------

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--host', default=os.getenv("DB_HOST", "db"))
    parser.add_argument('--user', default=os.getenv("DB_USER", "root"))
    parser.add_argument('--password', default=os.getenv("DB_PASSWORD", "123"))
    parser.add_argument('--database', default=os.getenv("DB_NAME", "sillas"))
    parser.add_argument('--clientes', type=int, default=80)
    parser.add_argument('--articulos', type=int, default=120)
    parser.add_argument('--pedidos', type=int, default=200)
    args = parser.parse_args()

    print(f"Conectando a MySQL en {args.host} como {args.user}...")
    start = time.time()
    cnx = connect(args)

    try:
        print(f"👥 Insertando {args.clientes} clientes...")
        insert_clientes(cnx, args.clientes)

        print("📞 Insertando teléfonos...")
        insert_telefonos(cnx, args.clientes)

        print(f"📦 Insertando {args.articulos} artículos...")
        insert_articulos(cnx, args.articulos)

        print(f"🔧Insertando {args.pedidos} pedidos y detalles...")
        insert_pedidos_y_detalles(cnx, args.pedidos)

        print("✅ Poblado completado en %.2f s" % (time.time() - start))

    finally:
        cnx.close()


if __name__ == '__main__':
    main()
