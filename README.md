# Práctica Individual — Ingeniería de Servicios (Curso 2026/2027)
## Plataforma de Gestión de Incidencias: ServiceDesk

* **Alumno:** Nicolás Iglesias García
* **Identificador UO:** `uo288336` (`uo288336@uniovi.es`)
* **Máquina Virtual:** `Ubuntu-IS` (`is-uo288336` / IP: `10.0.2.15`)
* **Repositorio GitHub:** [https://github.com/nicogarrr/servicedesk-is-uo288336](https://github.com/nicogarrr/servicedesk-is-uo288336)
* **Vídeo demostrativo (08:10):** [Ver Video_Final_UO288336.mp4 en OneDrive](https://unioviedo-my.sharepoint.com/:v:/r/personal/uo288336_uniovi_es/_layouts/15/stream.aspx?id=%2Fpersonal%2Fuo288336_uniovi_es%2FDocuments%2FVideo_Final_UO288336.mp4&share=cQqDNHRifXwfSqNyn9C4zta0EgUDbQJsKsbylBLltyJWTDfAkg&nav=eyJyZWZlcnJhbEluZm8iOnsicmVmZXJyYWxBcHAiOiJPbmVEcml2ZUZvckJ1c2luZXNzIiwicmVmZXJyYWxBcHBQbGF0Zm9ybSI6IldlYiIsInJlZmVycmFsTW9kZSI6InZpZXciLCJyZWZlcnJhbFZpZXciOiJNeUZpbGVzTGlua0NvcHkifX0)

---

## Estructura del Proyecto

```text
servicedesk-is-uo288336/
├── backend/                     # API REST en Python con FastAPI + Uvicorn
│   ├── app.py                   # Endpoints CRUD, /health y métricas Prometheus multiproceso
│   ├── database.py              # Pool/conexiones PostgreSQL con credenciales vía entorno
│   ├── schemas.py               # Modelos y validaciones estrictas (Pydantic Literal)
│   └── requirements.txt         # Dependencias del entorno virtual
├── database/                    # Persistencia relacional en PostgreSQL 18
│   ├── schema.sql               # DDL (users, incidents, comments e índices)
│   ├── seed.sql                 # Datos iniciales de prueba
│   └── setup_db.sh              # Script de inicialización (requiere DB_PASS por entorno)
├── frontend/                    # Interfaz web responsiva (HTML5, CSS3, JS)
│   ├── index.html               # Panel de incidencias, estadísticas y modales
│   ├── style.css                # Estilos y badges de prioridad/estado
│   └── app.js                   # Comunicación asíncrona con la API a través de Nginx
├── nginx/                       # Proxy inverso HTTPS y seguridad perimetral
│   └── servicedesk.conf         # TLS 1.2/1.3, HSTS, /grafana/ HTTPS y /metrics restringido
├── monitoring/                  # Pila de observabilidad y alerting
│   ├── prometheus.yml           # Scrape cada 5s (API, Node, Blackbox, Postgres, Nginx)
│   ├── alert_rules.yml          # 7 reglas de alerta verificadas con promtool
│   ├── alertmanager.yml         # Enrutamiento de alertas hacia receptor webhook
│   ├── blackbox.yml             # Sondas sintéticas HTTPS (/health)
│   ├── webhook_receiver.py      # Registro local + notificación push móvil (ntfy.sh)
│   ├── dashboard_servicedesk.json # Cuadro de Mando Integral en Grafana (16 paneles)
│   └── grafana_provisioning/    # Aprovisionamiento automático de datasource y dashboard
├── scripts/                     # Continuidad de negocio y verificación
│   ├── backup.sh                # pg_dump + verificación pg_restore --list + SHA-256 + rotación
│   ├── restore.sh               # Validación SHA-256 + pg_restore limpio sin advertencias
│   └── healthcheck.sh           # Comprobación integral del estado del servicio
├── systemd/                     # Unidades systemd endurecidas (usuario servicedesk)
│   ├── servicedesk-api.service
│   ├── servicedesk-webhook.service
│   ├── servicedesk-backup.service
│   └── servicedesk-backup.timer
├── capturas/                    # 8 figuras/diagramas y logs experimentales reales
├── memoria/                     # Memoria técnica final (PDF, DOCX y Markdown)
├── Ficha_Operativa_Runbook.md   # Runbook operativo para administradores
└── README.md
```

---

## Puntos de Entrada del Servicio

| Servicio | URL / Endpoint | Acceso / Descripción |
|---|---|---|
| **Portal Web de Incidencias** | `https://127.0.0.1:8443/` | Frontend HTTPS con gestión de incidencias y comentarios |
| **Documentación Swagger UI** | `https://127.0.0.1:8443/docs` | Especificación interactiva OpenAPI |
| **Endpoint de Health Check** | `https://127.0.0.1:8443/health` | Estado de API y PostgreSQL (HTTP 200 / 503) |
| **Cuadro de Mando Grafana** | `https://127.0.0.1:8443/grafana/` | Dashboard HTTPS con 16 paneles |
| **Métricas Prometheus (`/metrics`)** | `http://127.0.0.1:8000/metrics` | Restringido a `127.0.0.1` (HTTP 403 externo vía Nginx) |
| **Prometheus / Alertmanager** | `127.0.0.1:9090` / `127.0.0.1:9093` | Solo accesibles localmente o por túnel SSH |

---

## Resumen de Resultados Experimentales

* **Pruebas de carga (ApacheBench sobre HTTPS, 5.000 peticiones):**
  - Throughput pico sostenido: **72,76 req/s** en concurrencia `c=5` (CPU >99% en 2 vCPU, RAM estable en ~34–35%).
  - Tasa de error: **0,0%–0,1%**.
* **Continuidad de negocio (Backup y Restauración):**
  - **RPO:** 24 horas (copia automática diaria a las 02:00 UTC con verificación `pg_restore --list` y `sha256sum`).
  - **RTO objetivo:** 15 minutos | **RTO real medido:** **0,922 segundos** (`0,536 s` de `pg_restore`, 0 advertencias).
* **Simulación de incidentes (Prometheus + Alertmanager + push `ntfy.sh`):**
  - `ServiceDeskAPIDown`: MTTD 23 s / MTTR 38 s
  - `DatabaseDown`: MTTD 20 s / MTTR 36 s
  - `HighCPUUsage`: MTTD 36 s / MTTR 67 s
  - `DiskSpaceLow`: MTTD 36 s / MTTR 52 s
* **Resiliencia tras reinicio:** los 12 servicios/timers + `fail2ban` arrancan automáticamente tras `reboot`.
