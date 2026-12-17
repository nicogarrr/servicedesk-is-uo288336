# coding: utf-8
"""
Módulo de conexión y persistencia con PostgreSQL para ServiceDesk
Asignatura: Ingeniería de Servicios (Práctica Individual 2026-2027)
Alumno: Nicolás Iglesias García (uo288336)
"""

import os
import psycopg2
from psycopg2.extras import RealDictCursor
from contextlib import contextmanager
import logging

DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_PORT = int(os.environ.get("DB_PORT", 5432))
DB_NAME = os.environ.get("DB_NAME", "servicedesk")
DB_USER = os.environ.get("DB_USER", "servicedesk_user")
DB_PASS = os.environ.get("DB_PASS", "")

@contextmanager
def get_db_connection():
    """Context manager para obtener y cerrar conexiones a PostgreSQL de forma segura."""
    conn = None
    try:
        conn = psycopg2.connect(
            host=DB_HOST,
            port=DB_PORT,
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASS,
            connect_timeout=3
        )
        yield conn
    finally:
        if conn and not conn.closed:
            conn.close()

def check_db_health() -> bool:
    """Verifica si la base de datos está disponible ejecutando una consulta simple."""
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1;")
                res = cur.fetchone()
                return res is not None and res[0] == 1
    except Exception as e:
        logging.error("Fallo de conectividad con PostgreSQL: %s", e)
        return False
