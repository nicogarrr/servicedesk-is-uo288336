# coding: utf-8
"""
API REST de ServiceDesk - Plataforma de Gestión de Incidencias
Asignatura: Ingeniería de Servicios (Práctica Individual 2026-2027)
Alumno: Nicolás Iglesias García (uo288336)
"""

import os
import time
import logging
from datetime import datetime, timezone
from typing import Optional, List
from fastapi import FastAPI, HTTPException, Request, Response, status, Query
from psycopg2.extras import RealDictCursor
from prometheus_client import (Counter, Histogram, Gauge, CollectorRegistry,
                               generate_latest, CONTENT_TYPE_LATEST, multiprocess)

from database import get_db_connection, check_db_health
from schemas import IncidentCreate, IncidentUpdate, IncidentResponse, CommentCreate, CommentResponse

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("servicedesk")

APP_VERSION = "1.1.0"
START_TIME = time.time()

app = FastAPI(
    title="ServiceDesk API",
    description=(
        "API REST para la gestión de incidencias de la plataforma ServiceDesk.\n\n"
        "Todas las rutas se publican a través de Nginx sobre HTTPS (`https://<IP_VM>/api/...`). "
        "Los errores de validación devuelven **422**, los recursos inexistentes **404** y los "
        "fallos de la base de datos **500/503**."
    ),
    version=APP_VERSION,
    contact={
        "name": "Nicolás Iglesias García",
        "email": "uo288336@uniovi.es"
    }
)

# Nota: no se añade CORSMiddleware. El frontend se sirve desde el mismo origen
# (Nginx) que la API, por lo que no hace falta abrir CORS a otros dominios.

# ==================== MÉTRICAS PROMETHEUS ====================
# Uvicorn se ejecuta con varios workers (procesos). Para que Prometheus vea
# los contadores agregados de todos ellos se usa el modo multiproceso de
# prometheus_client (PROMETHEUS_MULTIPROC_DIR, definido en la unidad systemd).
MULTIPROC = bool(os.environ.get("PROMETHEUS_MULTIPROC_DIR"))

HTTP_REQUESTS_TOTAL = Counter(
    "servicedesk_http_requests_total",
    "Número total de peticiones HTTP procesadas por la API",
    ["method", "endpoint", "status"]
)

HTTP_REQUEST_DURATION_SECONDS = Histogram(
    "servicedesk_http_request_duration_seconds",
    "Latencia de las peticiones HTTP en segundos",
    ["method", "endpoint"],
    buckets=[0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0]
)

DB_CONNECTED_GAUGE = Gauge(
    "servicedesk_db_connected",
    "Estado de la conexión a la base de datos PostgreSQL (1=conectada, 0=desconectada)",
    multiprocess_mode="mostrecent"
)

ACTIVE_INCIDENTS_GAUGE = Gauge(
    "servicedesk_active_incidents",
    "Número actual de incidencias activas (Abierta o En progreso)",
    multiprocess_mode="mostrecent"
)

TOTAL_INCIDENTS_GAUGE = Gauge(
    "servicedesk_incidents_total",
    "Número total de incidencias almacenadas en la base de datos",
    multiprocess_mode="mostrecent"
)

APP_INFO = Gauge(
    "servicedesk_app_info",
    "Información de la versión de la API (valor constante 1)",
    ["version"],
    multiprocess_mode="max"
)
APP_INFO.labels(version=APP_VERSION).set(1)

APP_START_TIME = Gauge(
    "servicedesk_app_start_time_seconds",
    "Marca de tiempo (epoch) del arranque del proceso de la API",
    multiprocess_mode="min"
)
APP_START_TIME.set(START_TIME)


@app.on_event("startup")
def on_startup():
    logger.info("ServiceDesk API v%s iniciada (pid=%s)", APP_VERSION, os.getpid())


@app.on_event("shutdown")
def on_shutdown():
    logger.info("ServiceDesk API detenida (pid=%s)", os.getpid())


# Middleware para instrumentación de métricas
@app.middleware("http")
async def prometheus_metrics_middleware(request: Request, call_next):
    start_time = time.perf_counter()
    method = request.method
    status_code = "500"

    try:
        response = await call_next(request)
        status_code = str(response.status_code)
        return response
    finally:
        duration = time.perf_counter() - start_time
        # Se usa la plantilla de la ruta (p.ej. /api/incidents/{incident_id}) para
        # no generar una serie temporal por cada id. Las rutas desconocidas se
        # agrupan en "other" para limitar la cardinalidad.
        route = request.scope.get("route")
        endpoint = getattr(route, "path", None) or "other"
        if endpoint != "/metrics":
            HTTP_REQUESTS_TOTAL.labels(method=method, endpoint=endpoint, status=status_code).inc()
            HTTP_REQUEST_DURATION_SECONDS.labels(method=method, endpoint=endpoint).observe(duration)


# ==================== OBSERVABILIDAD Y SALUD ====================
@app.get("/health", tags=["Observabilidad"],
         responses={200: {"description": "API y base de datos operativas"},
                    503: {"description": "API operativa pero base de datos no disponible"}})
def health_check():
    """Comprobación de salud: API en ejecución + PostgreSQL disponible (`SELECT 1`)."""
    t0 = time.perf_counter()
    db_ok = check_db_health()
    db_ms = round((time.perf_counter() - t0) * 1000, 2)
    DB_CONNECTED_GAUGE.set(1 if db_ok else 0)

    body = {
        "status": "ok" if db_ok else "degraded",
        "api": "ok",
        "database": "ok" if db_ok else "down",
        "database_latency_ms": db_ms,
        "service": "servicedesk-api",
        "version": APP_VERSION,
        "uptime_seconds": int(time.time() - START_TIME),
        "timestamp": datetime.now(timezone.utc).isoformat()
    }
    if not db_ok:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=body)
    return body


@app.get("/metrics", tags=["Observabilidad"], include_in_schema=False)
def metrics():
    """Endpoint para scraping de métricas por Prometheus (solo accesible en localhost)."""
    db_ok = check_db_health()
    DB_CONNECTED_GAUGE.set(1 if db_ok else 0)
    if db_ok:
        try:
            with get_db_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute("SELECT count(*) FILTER (WHERE status IN ('Abierta', 'En progreso')), "
                                "count(*) FROM incidents;")
                    active, total = cur.fetchone()
                    ACTIVE_INCIDENTS_GAUGE.set(active)
                    TOTAL_INCIDENTS_GAUGE.set(total)
        except Exception as exc:
            logger.warning("No se pudieron calcular las métricas de negocio: %s", exc)

    if MULTIPROC:
        registry = CollectorRegistry()
        multiprocess.MultiProcessCollector(registry)
        data = generate_latest(registry)
    else:
        data = generate_latest()
    return Response(content=data, media_type=CONTENT_TYPE_LATEST)

# ==================== ENDPOINTS CRUD INCIDENCIAS ====================
@app.get("/api/incidents", response_model=List[IncidentResponse], tags=["Incidencias"])
def list_incidents(
    status_filter: Optional[str] = Query(None, alias="status", description="Filtrar por estado"),
    priority_filter: Optional[str] = Query(None, alias="priority", description="Filtrar por prioridad")
):
    """Consulta la lista de incidencias registradas con opción de filtrado."""
    query = """
        SELECT i.id, i.title, i.description, i.priority, i.status, i.created_at, i.updated_at,
               count(c.id) as comments_count
        FROM incidents i
        LEFT JOIN comments c ON i.id = c.incident_id
    """
    conditions = []
    params = []
    if status_filter:
        conditions.append("i.status = %s")
        params.append(status_filter)
    if priority_filter:
        conditions.append("i.priority = %s")
        params.append(priority_filter)

    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    query += " GROUP BY i.id ORDER BY i.id DESC;"

    try:
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(query, params)
                incidents = cur.fetchall()
                return incidents
    except Exception as e:
        logging.error("Error al listar incidencias: %s", e)
        raise HTTPException(status_code=500, detail="Error interno al acceder a la base de datos.")

@app.get("/api/incidents/{incident_id}", response_model=IncidentResponse, tags=["Incidencias"])
def get_incident(incident_id: int):
    """Consulta el detalle de una incidencia específica incluyendo sus comentarios."""
    try:
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("SELECT * FROM incidents WHERE id = %s;", (incident_id,))
                incident = cur.fetchone()
                if not incident:
                    raise HTTPException(status_code=404, detail=f"Incidencia #{incident_id} no encontrada.")

                # Obtener comentarios asociados
                cur.execute("""
                    SELECT c.id, c.incident_id, c.user_id, c.comment, c.created_at,
                           COALESCE(u.name, 'Anónimo') as user_name
                    FROM comments c
                    LEFT JOIN users u ON c.user_id = u.id
                    WHERE c.incident_id = %s
                    ORDER BY c.created_at ASC;
                """, (incident_id,))
                comments = cur.fetchall()
                incident["comments"] = comments
                incident["comments_count"] = len(comments)
                return incident
    except HTTPException:
        raise
    except Exception as e:
        logging.error("Error al obtener incidencia %s: %s", incident_id, e)
        raise HTTPException(status_code=500, detail="Error interno del servidor.")

@app.post("/api/incidents", response_model=IncidentResponse, status_code=status.HTTP_201_CREATED, tags=["Incidencias"])
def create_incident(data: IncidentCreate):
    """Crea una nueva incidencia en la plataforma.

    Ejemplo: `curl -k -X POST https://<IP_VM>/api/incidents -H 'Content-Type: application/json'
    -d '{"title":"Impresora sin conexión","description":"No imprime desde las 10:00","priority":"Alta"}'`
    """
    try:
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("""
                    INSERT INTO incidents (title, description, priority, status)
                    VALUES (%s, %s, %s, %s)
                    RETURNING *;
                """, (data.title, data.description, data.priority, data.status))
                new_incident = cur.fetchone()
                conn.commit()
                new_incident["comments"] = []
                new_incident["comments_count"] = 0
                return new_incident
    except Exception as e:
        logging.error("Error al crear incidencia: %s", e)
        raise HTTPException(status_code=500, detail="Error al persistir la incidencia.")

@app.put("/api/incidents/{incident_id}", response_model=IncidentResponse, tags=["Incidencias"])
def update_incident(incident_id: int, data: IncidentUpdate):
    """Modifica una incidencia existente."""
    fields = []
    params = []
    if data.title is not None:
        fields.append("title = %s")
        params.append(data.title)
    if data.description is not None:
        fields.append("description = %s")
        params.append(data.description)
    if data.priority is not None:
        fields.append("priority = %s")
        params.append(data.priority)
    if data.status is not None:
        fields.append("status = %s")
        params.append(data.status)

    if not fields:
        raise HTTPException(status_code=400, detail="No se proporcionaron campos para actualizar.")

    fields.append("updated_at = CURRENT_TIMESTAMP")
    params.append(incident_id)

    query = f"UPDATE incidents SET {', '.join(fields)} WHERE id = %s RETURNING *;"

    try:
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(query, params)
                updated = cur.fetchone()
                if not updated:
                    raise HTTPException(status_code=404, detail=f"Incidencia #{incident_id} no encontrada.")
                conn.commit()
                return updated
    except HTTPException:
        raise
    except Exception as e:
        logging.error("Error al actualizar incidencia %s: %s", incident_id, e)
        raise HTTPException(status_code=500, detail="Error interno al actualizar la incidencia.")

@app.delete("/api/incidents/{incident_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Incidencias"])
def delete_incident(incident_id: int):
    """Elimina una incidencia del sistema."""
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM incidents WHERE id = %s RETURNING id;", (incident_id,))
                deleted = cur.fetchone()
                if not deleted:
                    raise HTTPException(status_code=404, detail=f"Incidencia #{incident_id} no encontrada.")
                conn.commit()
                return None
    except HTTPException:
        raise
    except Exception as e:
        logging.error("Error al eliminar incidencia %s: %s", incident_id, e)
        raise HTTPException(status_code=500, detail="Error al eliminar la incidencia.")

# ==================== ENDPOINTS COMENTARIOS ====================
@app.get("/api/incidents/{incident_id}/comments", response_model=List[CommentResponse], tags=["Comentarios"])
def list_comments(incident_id: int):
    """Lista todos los comentarios asociados a una incidencia."""
    try:
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                # Comprobar que la incidencia existe
                cur.execute("SELECT id FROM incidents WHERE id = %s;", (incident_id,))
                if not cur.fetchone():
                    raise HTTPException(status_code=404, detail=f"Incidencia #{incident_id} no encontrada.")

                cur.execute("""
                    SELECT c.id, c.incident_id, c.user_id, c.comment, c.created_at,
                           COALESCE(u.name, 'Anónimo') as user_name
                    FROM comments c
                    LEFT JOIN users u ON c.user_id = u.id
                    WHERE c.incident_id = %s
                    ORDER BY c.created_at ASC;
                """, (incident_id,))
                return cur.fetchall()
    except HTTPException:
        raise
    except Exception as e:
        logging.error("Error al obtener comentarios: %s", e)
        raise HTTPException(status_code=500, detail="Error al recuperar comentarios.")

@app.post("/api/incidents/{incident_id}/comments", response_model=CommentResponse, status_code=status.HTTP_201_CREATED, tags=["Comentarios"])
def add_comment(incident_id: int, data: CommentCreate):
    """Añade un nuevo comentario a una incidencia."""
    try:
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                # Comprobar que la incidencia existe
                cur.execute("SELECT id FROM incidents WHERE id = %s;", (incident_id,))
                if not cur.fetchone():
                    raise HTTPException(status_code=404, detail=f"Incidencia #{incident_id} no encontrada.")

                cur.execute("""
                    INSERT INTO comments (incident_id, user_id, comment)
                    VALUES (%s, %s, %s)
                    RETURNING *;
                """, (incident_id, data.user_id, data.comment))
                new_comment = cur.fetchone()
                conn.commit()

                # Obtener nombre de usuario
                user_name = "Anónimo"
                if data.user_id:
                    cur.execute("SELECT name FROM users WHERE id = %s;", (data.user_id,))
                    u = cur.fetchone()
                    if u:
                        user_name = u["name"]

                new_comment["user_name"] = user_name
                return new_comment
    except HTTPException:
        raise
    except Exception as e:
        logging.error("Error al insertar comentario: %s", e)
        raise HTTPException(status_code=500, detail="Error al registrar el comentario.")
