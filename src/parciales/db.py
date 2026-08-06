import os

import psycopg2
import psycopg2.extras
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    """Abre una conexion nueva a Postgres usando DATABASE_URL (.env).

    Pensado para Neon: la connection string que te da Neon ya incluye
    usuario, contraseña, host y el modo SSL (sslmode=require), asi que
    alcanza con pasarla tal cual.
    """
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise RuntimeError(
            "Falta DATABASE_URL en el archivo .env. Copia .env.example a .env "
            "y pega ahi la connection string que te da Neon."
        )
    return psycopg2.connect(database_url, cursor_factory=psycopg2.extras.RealDictCursor)


def init_db(schema_path="db/schema.sql"):
    """Ejecuta el schema.sql para crear las tablas si no existen."""
    with open(schema_path, "r", encoding="utf-8") as f:
        schema_sql = f.read()

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(schema_sql)
        conn.commit()
    finally:
        conn.close()
