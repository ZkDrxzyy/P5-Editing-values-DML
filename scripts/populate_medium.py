#!/usr/bin/env python3
"""
Nivel 2 – Poblado moderado (Pre-producción)

• 5,000–10,000 registros en tablas principales
• 50,000–150,000 registros en tablas secundarias
• Batch inserts
• Desactivación temporal de FK
• Control de memoria
• Monitoreo de progreso y tiempo
"""

import argparse
import random
import string
import time
import mysql.connector


# =========================
# Utilidades
# =========================

def rand_str(n=8):
    return ''.join(random.choices(string.ascii_letters, k=n))


def connect(cfg):
    return mysql.connector.connect(
        host=cfg.host,
        user=cfg.user,
        password=cfg.password,
        database=cfg.database,
        autocommit=False
    )


def batch_insert(cur, table, cols, rows, chunk=1000):
    placeholders = '(' + ','.join(['%s'] * len(cols)) + ')'
    base_sql = f"INSERT INTO {table} ({','.join(cols)}) VALUES "

    for i in range(0, len(rows), chunk):
        block = rows[i:i+chunk]
        values_sql = ','.join([placeholders] * len(block))
        flat_values = [v for row in block for v in row]
        cur.execute(base_sql + values_sql, flat_values)


# =========================
# Generadores
# =========================

def generate_client_rows(n):
    rows = []
    for _ in range(n):
        nombre = f"Cliente_{rand_str(6)}"
        direccion = f"Calle {random.randint(1, 9999)}"
        correo = f"{nombre.lower()}@example.com"
        rows.append((nombre, direccion, correo))
    return rows


def generate_articulo_rows(n):
    rows = []
    for _ in range(n):
        nombre = f"Articulo_{rand_str(6)}"
        total = random.randint(10, 300)
        disponible = random.randint(0, total)
        costo = round(random.uniform(50, 500), 2)
        rows.append((nombre, 'Disponible', total, disponible, 0, 0, costo))
    return rows


# =========================
# MAIN
# =========================

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--host', default='db')
    parser.add_argument('--user', default='root')
    parser.add_argument('--password', default='123')
    parser.add_argument('--database', default='sillas')
    parser.add_argument('--clientes', type=int, default=8000)
    parser.add_argument('--articulos', type=int, default=7000)
    parser.add_argument('--batch', type=int, default=1000)
    args = parser.parse_args()

    cnx = connect(args)
    cur = cnx.cursor()

    start_global = time.time()

    try:
        print("🔧 Desactivando FOREIGN_KEY_CHECKS")
        cur.execute("SET FOREIGN_KEY_CHECKS=0;")

        # =========================
        # CLIENTES
        # =========================
        print(f"👥 Insertando {args.clientes} clientes...")
        t0 = time.time()
        clients = generate_client_rows(args.clientes)
        batch_insert(cur, 'Cliente', ('nombre', 'direccion', 'correo'), clients, args.batch)
        cnx.commit()
        print(f"   ✔ Clientes listos en {time.time() - t0:.2f}s")

        # =========================
        # ARTICULOS
        # =========================
        print(f"📦 Insertando {args.articulos} artículos...")
        t0 = time.time()
        articulos = generate_articulo_rows(args.articulos)
        batch_insert(
            cur,
            'Articulo',
            ('nombre', 'estado', 'cantidadTotal', 'cantidadDisponible',
             'cantidadEnUso', 'cantidadDanada', 'costoRenta'),
            articulos,
            args.batch
        )
        cnx.commit()
        print(f"   ✔ Artículos listos en {time.time() - t0:.2f}s")

        # =========================
        # TELEFONOS (SECUNDARIA MASIVA)
        # =========================
        print("📞 Insertando teléfonos (50k–100k)...")
        t0 = time.time()

        cur.execute("SELECT idCliente FROM Cliente")
        clientes_ids = [r[0] for r in cur.fetchall()]

        total_insertados = 0
        buffer = []

        for cid in clientes_ids:
            for _ in range(random.randint(6, 12)):  # volumen real
                buffer.append((cid, f"55{random.randint(10000000, 99999999)}"))

                if len(buffer) >= args.batch:
                    batch_insert(cur, 'Telefono', ('idCliente', 'numero'), buffer, args.batch)
                    cnx.commit()
                    total_insertados += len(buffer)
                    buffer.clear()

                    if total_insertados % 10000 == 0:
                        print(f"   → {total_insertados} teléfonos insertados")

        if buffer:
            batch_insert(cur, 'Telefono', ('idCliente', 'numero'), buffer, args.batch)
            cnx.commit()
            total_insertados += len(buffer)

        print(f"   ✔ Teléfonos totales: {total_insertados} en {time.time() - t0:.2f}s")

        # =========================
        # FINAL
        # =========================
        print("🔧 Reactivando FOREIGN_KEY_CHECKS")
        cur.execute("SET FOREIGN_KEY_CHECKS=1;")
        cnx.commit()

        print("✅ Poblado Nivel 2 terminado")
        print(f"⏱ Tiempo total: {time.time() - start_global:.2f}s")

    finally:
        cur.close()
        cnx.close()


if __name__ == '__main__':
    main()
