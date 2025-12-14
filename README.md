# Práctica 5.- Edición de valores de una base de datos relacional empleando DML
# Base de Datos: Sillas y Mesas Hernández
## **Autores:** 
- González González Erick Emiliano
- De La Rosa Hernández Tania
<br></br>
Curso: Bases de Datos — Práctica 5
<br></br>
Fecha: Diciembre 2025
--------------------------------------------------------------------

Este repositorio contiene la **implementación completa del sistema de base de datos** para la empresa ficticia *Sillas y Mesas Hernández*, incluyendo:

* Poblado de datos en **tres niveles de carga**
* Uso de **Docker + MySQL** para entornos reproducibles
* Scripts de **poblado masivo optimizado**
* Scripts de **operaciones DML avanzadas** (SELECT, INSERT, UPDATE, DELETE y Transacciones)

---

## 🧱 Estructura del proyecto
```bash
Práctica5/
├── data/
│   └── sql/
│       ├── ddl/
│       │    └── database.sql				    # Script DDL base de datos relacional
│       ├── dml/
│       │	   └── operacionesDML.sql			# Script DML con operaciones avanzadas
│       └── seed/
│	           └── seed_dml.sql			    	# Script DML con poblado de apoyo
├── scripts/
│       ├── entrypoint.sh
│       ├── populate_large.py			 # Script de poblado masivo
│       ├── populate_medium.py		     # Script de poblado medio
│       └── populate_small.py			 # Script de poblado pequeño
│
├── .env
├── .env.example
├── docker-compose.yml
├── Dockerfile
└── README.md

```
---

## 🐳 Uso con Docker (recomendado)

El proyecto utiliza **Docker Compose** para garantizar un entorno reproducible con MySQL.

### 1️⃣ Configuración inicial

Copiar el archivo de variables de entorno:

```bash
cp .env.example .env
```

Editar `.env` y definir al menos:

```env
MYSQL_ROOT_PASSWORD=tu_password
MYSQL_DATABASE=sillas
```

---

### 2️⃣ Levantar los contenedores

```bash
docker compose up -d
```

Esto realiza automáticamente:

* Creación del contenedor MySQL
* Inicialización de la base de datos `sillas`
* Ejecución automática de `sql/database.sql`

> ⚠️ Nota: El script SQL solo se ejecuta **la primera vez** que se crea el volumen.

---

### 3️⃣ Detener y limpiar el entorno

```bash
docker compose down -v
```

---

## Poblado de la Base de Datos

Se implementaron **tres niveles de poblado**, cada uno enfocado a un escenario distinto.

---

### 🟢 Nivel 1 — Poblado Leve

* 50–100 registros por tabla principal
* Inserciones simples
* Ideal para pruebas rápidas

```bash
docker compose run --rm populator \
python scripts/populate_small.py \
  --host db --user root --password $MYSQL_ROOT_PASSWORD \
  --database sillas --clientes 80 --articulos 120
```

⏱ Tiempo aproximado: **0.37 s**

---

### 🟡 Nivel 2 — Poblado Intermedio

* Miles de registros
* Batch inserts
* Desactivación temporal de checks

```bash
docker compose run --rm populator \
python scripts/populate_medium.py \
  --host db --user root --password $MYSQL_ROOT_PASSWORD \
  --database sillas --clientes 8000 --articulos 7000
```

⏱ Tiempo aproximado: **1.29 s**

---

### 🔴 Nivel 3 — Poblado Masivo (Producción)

* Cientos de miles a millones de registros
* Generación de archivos CSV
* `LOAD DATA LOCAL INFILE`
* Carga paralela

Requisitos previos:

```sql
SET GLOBAL local_infile = 1;
```

Ejecución:

```bash
docker compose run --rm populator \
python scripts/populate_large.py \
  --host db --user root --password $MYSQL_ROOT_PASSWORD \
  --database sillas --outdir tmp_csv --workers 4
```

⏱ Tiempo aproximado: **27.22 s**

---

## Técnicas de Optimización Utilizadas

* `FOREIGN_KEY_CHECKS = 0` durante cargas masivas
* Inserciones por lotes
* `LOAD DATA LOCAL INFILE`
* Separación de cargas secuenciales y paralelas
* Uso de CSV intermedios

---

## Operaciones DML Avanzadas

El archivo `scripts/dml_advanced.sql` contiene:

### 🔹 SELECT avanzados

* JOINs múltiples (3+ tablas)
* Subconsultas correlacionadas
* GROUP BY y HAVING
* Window Functions (`RANK`, `ROW_NUMBER`)

### 🔹 INSERT

* INSERT con subconsultas
* INSERT múltiple
* INSERT con valores calculados

### 🔹 UPDATE

* UPDATE con JOIN
* UPDATE con CASE
* UPDATE masivo

### 🔹 DELETE

* DELETE con subconsultas
* DELETE con JOIN
* Soft delete (marcado lógico)

### 🔹 TRANSACCIONES

* BEGIN / COMMIT / ROLLBACK
* SAVEPOINT
* Manejo de errores

---

## 🧾 Requisitos

* Docker y Docker Compose
* (Opcional) Python 3.8+ si se ejecuta sin contenedor

---


*Proyecto académico — 2026-1 3CV5 Bases de datos*
