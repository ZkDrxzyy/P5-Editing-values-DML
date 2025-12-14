#!/usr/bin/env python3
"""
Nivel 3 – Poblado Masivo (Producción)

• 100k–1M registros en tablas principales
• 1M+ en tablas secundarias
• LOAD DATA LOCAL INFILE
• Carga secuencial (padres) + paralela (hijas)
• Métricas de tiempo y salida amigable
"""

import argparse
import csv
import os
import random
import string
import time
from multiprocessing import Pool

import mysql.connector


# ==================================================
# Utilidades de consola
# ==================================================

def log_step(msg):
    print(f"\n{msg}")


def timed(label, func):
    t0 = time.time()
    result = func()
    dt = time.time() - t0
    print(f"   ✔ {label} — {dt:.2f} s")
    return result


# ==================================================
# Utilidades generales
# ==================================================

def rand_str(n=8):
    return ''.join(random.choices(string.ascii_letters, k=n))


def ensure_dir(path):
    os.makedirs(path, exist_ok=True)


# ==================================================
# Generación de CSVs
# ==================================================

def write_csv_clientes(path, n):
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['nombre', 'direccion', 'correo'])
        for _ in range(n):
            nombre = f"Cliente_{rand_str(8)}"
            direccion = f"Dir {random.randint(1, 99999)}"
            correo = f"{nombre.lower()}@example.com"
            w.writerow([nombre, direccion, correo])


def write_csv_articulos(path, n):
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow([
            'nombre', 'estado', 'cantidadTotal',
            'cantidadDisponible', 'cantidadEnUso',
            'cantidadDanada', 'costoRenta'
        ])
        for _ in range(n):
            total = random.randint(1, 200)
            disponible = random.randint(0, total)
            w.writerow([
                f"Articulo_{rand_str(8)}",
                'Disponible',
                total,
                disponible,
                0,
                0,
                round(random.uniform(5, 400), 2)
            ])


def write_csv_telefonos(path, clientes, max_tel=3):
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['idCliente', 'numero'])
        for cid in clientes:
            for _ in range(random.randint(1, max_tel)):
                w.writerow((cid, f"55{random.randint(10000000,99999999)}"))


# ==================================================
# Worker LOAD DATA
# ==================================================

def load_csv_worker(args):
    cfg, table, csv_path = args
    conn = mysql.connector.connect(
        host=cfg['host'],
        user=cfg['user'],
        password=cfg['password'],
        database=cfg['database'],
        allow_local_infile=True
    )
    cur = conn.cursor()
    try:
        escaped = csv_path.replace('\\', '\\\\')
        sql = f"""
        LOAD DATA LOCAL INFILE '{escaped}'
        INTO TABLE {table}
        FIELDS TERMINATED BY ',' ENCLOSED BY '"'
        IGNORE 1 LINES
        """
        cur.execute(sql)
        conn.commit()
        return (table, "OK")
    except Exception as e:
        return (table, str(e))
    finally:
        cur.close()
        conn.close()


# ==================================================
# Main
# ==================================================

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--host', default='db')
    parser.add_argument('--user', default='root')
    parser.add_argument('--password', default='123')
    parser.add_argument('--database', default='sillas')
    parser.add_argument('--outdir', default='tmp_csv')
    parser.add_argument('--clientes', type=int, default=200000)
    parser.add_argument('--articulos', type=int, default=200000)
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()

    print("\n🚀 Nivel 3 – Poblado Masivo (Producción)")
    t_global = time.time()

    ensure_dir(args.outdir)

    clientes_csv = os.path.join(args.outdir, 'clientes.csv')
    articulos_csv = os.path.join(args.outdir, 'articulos.csv')
    telefonos_csv = os.path.join(args.outdir, 'telefonos.csv')

    # --------------------------------------------------
    # Generación de CSVs
    # --------------------------------------------------
    log_step("🧾 Generando CSVs...")

    timed(
        f"clientes.csv ({args.clientes} filas)",
        lambda: write_csv_clientes(clientes_csv, args.clientes)
    )

    timed(
        f"articulos.csv ({args.articulos} filas)",
        lambda: write_csv_articulos(articulos_csv, args.articulos)
    )

    # --------------------------------------------------
    # Preparar DB
    # --------------------------------------------------
    log_step("🗄️ Preparando base de datos...")

    cfg = {
        'host': args.host,
        'user': args.user,
        'password': args.password,
        'database': args.database
    }

    conn = mysql.connector.connect(**cfg)
    cur = conn.cursor()

    cur.execute("SET FOREIGN_KEY_CHECKS=0;")
    cur.execute("SET UNIQUE_CHECKS=0;")
    cur.execute("SET AUTOCOMMIT=0;")
    conn.commit()

    print("   ✔ FOREIGN_KEY_CHECKS=0")
    print("   ✔ UNIQUE_CHECKS=0")

    # --------------------------------------------------
    # Cliente (SECUENCIAL)
    # --------------------------------------------------
    log_step("👤 Cargando Cliente (secuencial)...")

    t0 = time.time()
    res = load_csv_worker((cfg, 'Cliente', clientes_csv))
    print(f"   ✔ Cliente cargado — {time.time() - t0:.2f} s")

    # IDs para teléfonos
    cur.execute("SELECT idCliente FROM Cliente")
    clientes_ids = [r[0] for r in cur.fetchall()]

    timed(
        f"telefonos.csv ({len(clientes_ids)} clientes)",
        lambda: write_csv_telefonos(telefonos_csv, clientes_ids)
    )

    # --------------------------------------------------
    # Paralelo
    # --------------------------------------------------
    log_step(f"📦 Cargando tablas secundarias ({args.workers} workers)...")

    tasks = [
        (cfg, 'Articulo', articulos_csv),
        (cfg, 'Telefono', telefonos_csv)
    ]

    t0 = time.time()
    with Pool(processes=args.workers) as pool:
        results = pool.map(load_csv_worker, tasks)

    for table, status in results:
        print(f"   ✔ {table} — {status}")

    print(f"   ⏱️ Paralelo total — {time.time() - t0:.2f} s")

    # --------------------------------------------------
    # Restaurar checks
    # --------------------------------------------------
    log_step("🔒 Restaurando integridad...")

    cur.execute("COMMIT;")
    cur.execute("SET FOREIGN_KEY_CHECKS=1;")
    cur.execute("SET UNIQUE_CHECKS=1;")
    conn.commit()

    print("   ✔ FOREIGN_KEY_CHECKS=1")
    print("   ✔ UNIQUE_CHECKS=1")

    cur.close()
    conn.close()

    print("\n🏁 Proceso finalizado")
    print(f"⏱️ Tiempo total: {time.time() - t_global:.2f} s\n")


if __name__ == '__main__':
    main()
