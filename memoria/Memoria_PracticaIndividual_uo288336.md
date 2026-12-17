# MEMORIA TÉCNICA - PRÁCTICA INDIVIDUAL
## INGENIERÍA DE SERVICIOS (CURSO ACADÉMICO 2026/2027)
### Diseño, Despliegue, Operación y Resiliencia de una Plataforma de Servicios Distribuida

---

**Datos del Estudiante y Entorno:**
* **Estudiante:** Nicolás Iglesias García
* **Identificador de Usuario (UO):** `uo288336`
* **Correo Electrónico:** `uo288336@uniovi.es`
* **Institución:** Escuela de Ingeniería Informática — Universidad de Oviedo
* **Máquina Virtual de Prácticas:** `Ubuntu-IS` (VirtualBox, Hostname: `is-uo288336`)
* **Dirección IP del Servicio:** `10.0.2.15` (NAT Host: `127.0.0.1`, puertos `2222`, `8080`, `8443`)
* **Vídeo Demostrativo (OneDrive):** [Video_Final_UO288336.mp4](https://unioviedo-my.sharepoint.com/:v:/r/personal/uo288336_uniovi_es/_layouts/15/stream.aspx?id=%2Fpersonal%2Fuo288336_uniovi_es%2FDocuments%2FVideo_Final_UO288336.mp4&share=cQqDNHRifXwfSqNyn9C4zta0EgUDbQJsKsbylBLltyJWTDfAkg&nav=eyJyZWZlcnJhbEluZm8iOnsicmVmZXJyYWxBcHAiOiJPbmVEcml2ZUZvckJ1c2luZXNzIiwicmVmZXJyYWxBcHBQbGF0Zm9ybSI6IldlYiIsInJlZmVycmFsTW9kZSI6InZpZXciLCJyZWZlcnJhbFZpZXciOiJNeUZpbGVzTGlua0NvcHkifX0)
* **Repositorio de Código (GitHub):** [https://github.com/nicogarrr/servicedesk-is-uo288336](https://github.com/nicogarrr/servicedesk-is-uo288336)

---

# ÍNDICE GENERAL
1. [PARTE 1: DISEÑO Y DESPLIEGUE DE LA PLATAFORMA DE SERVICIOS](#parte-1-diseño-y-despliegue-de-la-plataforma-de-servicios)
   - [1.0 Arquitectura General: Diagrama de Componentes y Flujo de Comunicaciones](#10-arquitectura-general-diagrama-de-componentes-y-flujo-de-comunicaciones)
   - [1.1 Fase 1: Preparación de la Máquina Virtual y Seguridad Perimetral](#11-fase-1-preparación-de-la-máquina-virtual-y-seguridad-perimetral)
   - [1.2 Fase 2: Servicio de Base de Datos Relacional (PostgreSQL 18)](#12-fase-2-servicio-de-base-de-datos-relacional-postgresql-18)
   - [1.3 Fase 3: API REST Empresarial (Python + FastAPI + Uvicorn)](#13-fase-3-api-rest-empresarial-python--fastapi--uvicorn)
   - [1.4 Fase 4: Documentación Interactiva y Contrato de API (Swagger UI & OpenAPI)](#14-fase-4-documentación-interactiva-y-contrato-de-api-swagger-ui--openapi)
   - [1.5 Fase 5: Interfaz Web Moderna y Responsiva](#15-fase-5-interfaz-web-moderna-y-responsiva)
   - [1.6 Fase 6: Nginx como Reverse Proxy](#16-fase-6-nginx-como-reverse-proxy)
   - [1.7 Fase 7: Cifrado en Tránsito y Terminación HTTPS (TLSv1.2/1.3)](#17-fase-7-cifrado-en-tránsito-y-terminación-https-tlsv1213)
   - [1.8 Fase 8: Gestión del Ciclo de Vida del Servicio mediante systemd](#18-fase-8-gestión-del-ciclo-de-vida-del-servicio-mediante-systemd)
   - [1.9 Fase 9: Estrategia de Registro y Auditoría de Logs](#19-fase-9-estrategia-de-registro-y-auditoría-de-logs)
   - [1.10 Fase 10: Medidas de Seguridad y Hardening en Profundidad](#110-fase-10-medidas-de-seguridad-y-hardening-en-profundidad)
   - [1.11 Fase 11: Pruebas Funcionales, de Integración, Recuperación y Seguridad](#111-fase-11-pruebas-funcionales-de-integración-recuperación-y-seguridad)
2. [PARTE 2: OPERACIÓN, OBSERVABILIDAD Y RESILIENCIA](#parte-2-operación-observabilidad-y-resiliencia)
   - [2.1 Fase 1: Definición y Justificación de Indicadores Clave (KPIs / SLIs)](#21-fase-1-definición-y-justificación-de-indicadores-clave-kpis--slis)
   - [2.2 Fase 2: Monitorización de Infraestructura (Prometheus & Exporters)](#22-fase-2-monitorización-de-infraestructura-prometheus--exporters)
   - [2.3 Fase 3: Instrumentación y Monitorización de la Aplicación](#23-fase-3-instrumentación-y-monitorización-de-la-aplicación)
   - [2.4 Fase 4: Health Check (/health) y Taxonomía de Observabilidad](#24-fase-4-health-check-health-y-taxonomía-de-observabilidad)
   - [2.5 Fase 5: Cuadro de Mando Integral en Grafana (Dashboard de 16 Paneles)](#25-fase-5-cuadro-de-mando-integral-en-grafana-dashboard-de-16-paneles)
   - [2.6 Fase 6: Definición Técnica y Justificación de Umbrales](#26-fase-6-definición-técnica-y-justificación-de-umbrales)
   - [2.7 Fase 7: Sistema de Detección de Anomalías y Reglas de Alerta](#27-fase-7-sistema-de-detección-de-anomalías-y-reglas-de-alerta)
   - [2.8 Fase 8: Enrutamiento y Notificaciones (Alertmanager + Webhook + Push Móvil)](#28-fase-8-enrutamiento-y-notificaciones-alertmanager--webhook--push-móvil)
   - [2.9 Fase 9: Pruebas de Carga y Estrés con ApacheBench (ab)](#29-fase-9-pruebas-de-carga-y-estrés-con-apachebench-ab)
   - [2.10 Fase 10: Análisis de Rendimiento, Cuellos de Botella y Capacidad](#210-fase-10-análisis-de-rendimiento-cuellos-de-botella-y-capacidad)
   - [2.11 Fase 11: Política de Copias de Seguridad Automatizadas y Verificación](#211-fase-11-política-de-copias-de-seguridad-automatizadas-y-verificación)
   - [2.12 Fase 12: Plan de Continuidad y Simulacro de Desastre Controlado](#212-fase-12-plan-de-continuidad-y-simulacro-de-desastre-controlado)
   - [2.13 Fase 13: Definición y Medición Experimental de RPO y RTO](#213-fase-13-definición-y-medición-experimental-de-rpo-y-rto)
   - [2.14 Fase 14: Simulación y Resolución de los 4 Incidentes Operativos](#214-fase-14-simulación-y-resolución-de-los-4-incidentes-operativos)
   - [2.15 Fase 15: Comprobación de Resiliencia y Autoarranque tras Reinicio de la VM](#215-fase-15-comprobación-de-resiliencia-y-autoarranque-tras-reinicio-de-la-vm)
   - [2.16 Fase 16: Ficha Operativa (Runbook) y Mejoras Implementadas](#216-fase-16-ficha-operativa-runbook-y-mejoras-implementadas)
   - [2.17 Problemas Encontrados y Solución Adoptada](#217-problemas-encontrados-y-solución-adoptada)
3. [CONCLUSIONES, LIMITACIONES Y TRABAJO FUTURO](#3-conclusiones-limitaciones-y-trabajo-futuro)

---

# PARTE 1: DISEÑO Y DESPLIEGUE DE LA PLATAFORMA DE SERVICIOS

## 1.0 Arquitectura General: Diagrama de Componentes y Flujo de Comunicaciones
La plataforma **ServiceDesk** sigue una arquitectura multicapa desacoplada dentro de la máquina virtual `Ubuntu-IS`, separando la capa de exposición perimetral (Nginx con terminación TLS), la capa de lógica de negocio (API REST FastAPI sobre Uvicorn), la capa de persistencia (PostgreSQL 18) y el plano de observabilidad y resiliencia (Prometheus, Node/Postgres/Nginx/Blackbox Exporters, Alertmanager, receptor Webhook + push móvil `ntfy.sh` y Grafana bajo HTTPS).

![Diagrama de Componentes y Despliegue de ServiceDesk](../capturas/04_diagrama_componentes.png)

![Diagrama de Flujo de Comunicaciones y Protocolos](../capturas/05_diagrama_comunicaciones.png)

---

## 1.1 Fase 1: Preparación de la Máquina Virtual y Seguridad Perimetral

### Características de la Máquina Virtual
La infraestructura se ha desplegado sobre una máquina virtual VirtualBox (`Ubuntu-IS`) configurada en modo NAT con reenvío de puertos hacia el anfitrión (`2222->22`, `8080->80`, `8443->443`) para reproducir de forma fiel un servidor Linux aislado:

| Parámetro | Valor Verificado (`hostnamectl` / `lscpu` / `free -h` / `df -h`) |
|---|---|
| **Sistema Operativo** | Ubuntu 26.04.1 LTS (Kernel `Linux 7.0.0-43-generic x86_64`) |
| **Hostname** | `is-uo288336` |
| **Procesador** | 2 vCPU (`AMD Ryzen 5 4600H with Radeon Graphics`) |
| **Memoria RAM / Swap** | 2,6 GiB RAM + 2,0 GiB Swap |
| **Almacenamiento** | 25 GiB ext4 (`/dev/sda2`, ~18 GiB usados / 6,1 GiB libres) |
| **Interfaz de Red** | `enp0s3` — IP interna `10.0.2.15/24` |

### Preparación Base del Sistema
1. **Actualización de paquetes:** `sudo apt update && sudo apt upgrade -y`.
2. **Hostname y resolución local:** `sudo hostnamectl set-hostname is-uo288336`.
3. **Usuarios del sistema:**
   - Usuario de administración (`uo288336`, perteneciente al grupo `sudo`, acceso SSH exclusivo mediante clave pública).
   - Usuario de sistema sin privilegios ni shell interactiva para ejecutar el servicio (`sudo useradd -r -s /usr/sbin/nologin -d /opt/servicedesk -M servicedesk`).
4. **Endurecimiento de SSH (`/etc/ssh/sshd_config.d/99-servicedesk-hardening.conf`):**
   Se deshabilitó el acceso de `root` y la autenticación por contraseña, permitiendo únicamente clave pública para `uo288336`:
   ```text
   PermitRootLogin no
   PasswordAuthentication no
   PubkeyAuthentication yes
   X11Forwarding no
   MaxAuthTries 4
   AllowUsers uo288336
   ```
5. **Cortafuegos Perimetral (UFW):**
   Se aplicó política de denegación por defecto (*default deny*) permitiendo exclusivamente los tres puertos estrictamente necesarios hacia el exterior:
   ```bash
   sudo ufw default deny incoming
   sudo ufw default allow outgoing
   sudo ufw allow 22/tcp    # SSH administrativo (clave pública)
   sudo ufw allow 80/tcp    # HTTP (únicamente redirección 301 a HTTPS)
   sudo ufw allow 443/tcp   # HTTPS (punto único de entrada: Web, API, Swagger y Grafana)
   sudo ufw enable
   ```
   **Verificación (`sudo ufw status verbose`):**
   ```text
   Status: active
   Logging: on (low)
   Default: deny (incoming), allow (outgoing), deny (routed)

   To                         Action      From
   --                         ------      ----
   22/tcp                     ALLOW IN    Anywhere
   80/tcp                     ALLOW IN    Anywhere
   443/tcp                    ALLOW IN    Anywhere
   ```
   Servicios internos como PostgreSQL (`5432`), Uvicorn (`8000`), Grafana (`3000`), Webhook (`5001`) y los exporters (`9113`, `9115`, `9187`) escuchan exclusivamente en `127.0.0.1` y quedan bloqueados desde la red externa.

---

## 1.2 Fase 2: Servicio de Base de Datos Relacional (PostgreSQL 18)
Se seleccionó **PostgreSQL 18** como SGBD relacional para garantizar consistencia ACID, integridad referencial y control de concurrencia MVCC.

### Modelo Entidad-Relación y Esquema DDL (`database/schema.sql`)
![Diagrama Entidad-Relación de la Base de Datos ServiceDesk](../capturas/08_diagrama_er_bd.png)

La base de datos `servicedesk` consta de tres tablas relacionadas con restricciones `CHECK`, claves foráneas e índices sobre los campos de filtrado más frecuentes:

```sql
-- 1. Tabla de Usuarios
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 2. Tabla de Incidencias
CREATE TABLE IF NOT EXISTS incidents (
    id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,
    priority VARCHAR(20) NOT NULL DEFAULT 'Media'
        CHECK (priority IN ('Baja', 'Media', 'Alta', 'Critica')),
    status VARCHAR(20) NOT NULL DEFAULT 'Abierta'
        CHECK (status IN ('Abierta', 'En progreso', 'Resuelta', 'Cerrada')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 3. Tabla de Comentarios
CREATE TABLE IF NOT EXISTS comments (
    id SERIAL PRIMARY KEY,
    incident_id INT NOT NULL REFERENCES incidents(id) ON DELETE CASCADE,
    user_id INT REFERENCES users(id) ON DELETE SET NULL,
    comment TEXT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_incidents_status ON incidents(status);
CREATE INDEX IF NOT EXISTS idx_incidents_priority ON incidents(priority);
CREATE INDEX IF NOT EXISTS idx_comments_incident_id ON comments(incident_id);
```

### Usuario Dedicado de Base de Datos (Mínimo Privilegio)
La aplicación no utiliza el superusuario `postgres`, sino la cuenta dedicada `servicedesk_user` con permisos limitados al esquema `public` de `servicedesk` (`GRANT SELECT, INSERT, UPDATE, DELETE` sobre tablas y `USAGE, SELECT` sobre secuencias). Las credenciales no se almacenan en el código fuente, sino en ficheros protegidos (`chmod 600` en `/etc/servicedesk/api.env` y `/etc/servicedesk/pgpass`). Además, en `/etc/postgresql/18/main/postgresql.conf` se mantiene `listen_addresses = 'localhost'`.

---

## 1.3 Fase 3: API REST Empresarial (Python + FastAPI + Uvicorn)
La API REST (`v1.1.0`) se ha implementado en Python utilizando **FastAPI** y el servidor ASGI **Uvicorn** con 2 procesos *worker* en `127.0.0.1:8000`:
- `backend/database.py`: Gestor de conexiones mediante *context manager* (`psycopg2`) y función `check_db_health()` (`SELECT 1;`). Las credenciales se leen de variables de entorno sin contraseñas codificadas.
- `backend/schemas.py`: Validación estricta con **Pydantic** (`Literal["Baja","Media","Alta","Critica"]`, `Literal["Abierta","En progreso","Resuelta","Cerrada"]`, longitudes mínimas/máximas y ejemplos OpenAPI), devolviendo `HTTP 422` ante entradas inválidas.
- `backend/app.py`: Endpoints CRUD, manejo de comentarios, `/health`, `/metrics` (con soporte multiproceso `PROMETHEUS_MULTIPROC_DIR`) y middleware de instrumentación.

### Catálogo de Endpoints Implementados
| Método | Endpoint | Descripción | Códigos HTTP |
|---|---|---|---|
| `GET` | `/api/incidents` | Listar incidencias (filtros opcionales `?status=` y `?priority=`) | `200`, `500` |
| `POST` | `/api/incidents` | Crear una nueva incidencia | `201`, `422`, `500` |
| `GET` | `/api/incidents/{id}` | Detalle de una incidencia con sus comentarios asociados | `200`, `404`, `500` |
| `PUT` | `/api/incidents/{id}` | Modificar título, descripción, prioridad o estado | `200`, `400`, `404`, `422` |
| `DELETE` | `/api/incidents/{id}` | Eliminar incidencia y sus comentarios en cascada | `204`, `404`, `500` |
| `GET` | `/api/incidents/{id}/comments` | Consultar comentarios de una incidencia | `200`, `404`, `500` |
| `POST` | `/api/incidents/{id}/comments` | Añadir un comentario a una incidencia | `201`, `404`, `422` |
| `GET` | `/health` | Comprobación de salud (API + PostgreSQL + latencia) | `200`, `503` |
| `GET` | `/metrics` | Exportador Prometheus (solo accesible desde `127.0.0.1`) | `200` (`403` externo) |
| `GET` | `/docs` / `/redoc` | Documentación interactiva Swagger UI / ReDoc | `200` |

---

## 1.4 Fase 4: Documentación Interactiva y Contrato de API (Swagger UI & OpenAPI)
FastAPI genera automáticamente la especificación **OpenAPI 3.1** (`/openapi.json`) y las interfaces **Swagger UI (`/docs`)** y **ReDoc (`/redoc`)**, accesibles de forma segura a través de Nginx en `https://10.0.2.15/docs` (o `https://127.0.0.1:8443/docs`).

![Documentación Interactiva Swagger UI de ServiceDesk](../capturas/02_swagger_api_docs_https.png)

### Ejemplos de Utilización con `curl`
```bash
# 1. Crear una incidencia (HTTP 201)
curl -sk -X POST https://127.0.0.1/api/incidents \
  -H 'Content-Type: application/json' \
  -d '{"title":"Corte de red en planta 2","description":"Sin enlace en switch SW-02","priority":"Alta"}'
# Respuesta: {"id":38,"title":"Corte de red en planta 2",...,"status":"Abierta"}

# 2. Actualizar estado a Resuelta (HTTP 200)
curl -sk -X PUT https://127.0.0.1/api/incidents/38 \
  -H 'Content-Type: application/json' \
  -d '{"status":"Resuelta"}'

# 3. Añadir comentario (HTTP 201)
curl -sk -X POST https://127.0.0.1/api/incidents/38/comments \
  -H 'Content-Type: application/json' \
  -d '{"comment":"Sustituido latiguillo UTP en boca 12."}'

# 4. Eliminar incidencia (HTTP 204)
curl -sk -X DELETE https://127.0.0.1/api/incidents/38
```

---

## 1.5 Fase 5: Interfaz Web Moderna y Responsiva
Se implementó un frontend SPA (*Single Page Application*) estático servido por Nginx desde `/var/www/servicedesk` (HTML5, CSS3 y JavaScript ES6+ con `fetch` asíncrono sobre rutas relativas `/api/...` y `/health`, sin acceso directo a la base de datos):
- **Panel de resumen en vivo:** contadores de incidencias abiertas, en progreso, resueltas y críticas.
- **Filtrado interactivo** por estado y prioridad.
- **Operaciones completas:** creación, consulta detallada, cambio de estado y comentarios en hilo.

![Interfaz de Usuario Web de ServiceDesk sobre HTTPS](../capturas/01_servicedesk_web_frontend_https.png)

---

## 1.6 Fase 6: Nginx como Reverse Proxy
Un **reverse proxy** (proxy inverso) es un servidor intermediario situado delante de los servicios internos que recibe todas las peticiones de los clientes, aplica políticas de seguridad y cifrado, y las reenvía internamente al backend adecuado según la ruta solicitada.

**¿Por qué se utiliza?**
1. **Punto único de entrada y ocultación de topología:** los clientes solo ven los puertos 80/443; la API (`8000`), la base de datos (`5432`) y Grafana (`3000`) permanecen ocultos en `127.0.0.1`.
2. **Terminación TLS centralizada:** Nginx gestiona HTTPS una sola vez, descargando a los backends de la sobrecarga criptográfica.
3. **Control de acceso por ruta y cabeceras de seguridad:** permite servir contenido estático (`/var/www/servicedesk`), proxyear `/api/`, `/health`, `/docs` y `/grafana/`, y bloquear el acceso externo a `/metrics` (`allow 127.0.0.1; deny all;`).

### Configuración Completa de Nginx (`nginx/servicedesk.conf`)
```nginx
server {
    listen 80;
    listen [::]:80;
    server_name _;
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl;
    listen [::]:443 ssl;
    server_name _;

    ssl_certificate     /etc/ssl/certs/servicedesk.crt;
    ssl_certificate_key /etc/ssl/private/servicedesk.key;
    ssl_protocols       TLSv1.2 TLSv1.3;
    ssl_ciphers         HIGH:!aNULL:!MD5;

    add_header X-Frame-Options SAMEORIGIN always;
    add_header X-Content-Type-Options nosniff always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header Referrer-Policy "strict-origin-when-cross-origin" always;

    root /var/www/servicedesk;
    index index.html;

    location / { try_files $uri $uri/ /index.html; }
    location /api/ { proxy_pass http://127.0.0.1:8000/api/; proxy_set_header Host $host; }
    location /health { proxy_pass http://127.0.0.1:8000/health; }
    location /docs { proxy_pass http://127.0.0.1:8000/docs; }
    location /metrics { allow 127.0.0.1; allow ::1; deny all; proxy_pass http://127.0.0.1:8000/metrics; }
    location /grafana/ {
        proxy_pass http://127.0.0.1:3000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $http_host;
    }
    access_log /var/log/nginx/servicedesk_access.log;
    error_log  /var/log/nginx/servicedesk_error.log;
}
```

### Matriz de Exposición de Servicios
| Servicio | Puerto | Acceso Externo | Acceso Local (`127.0.0.1`) | Mecanismo de Protección |
|---|---|---|---|---|
| **Nginx HTTPS** | `443/tcp` | **Sí** (público) | Sí | TLSv1.2/1.3 + cabeceras seguridad |
| **Nginx HTTP** | `80/tcp` | **Sí** (solo `301` a HTTPS) | Sí | Redirección inmediata a `https://` |
| **SSH** | `22/tcp` | **Sí** (administración) | Sí | Solo clave pública + `fail2ban` + `AllowUsers` |
| **FastAPI / Uvicorn** | `8000/tcp` | **No** (UFW + loopback) | Sí (solo Nginx/Prometheus) | `--host 127.0.0.1` + UFW |
| **PostgreSQL** | `5432/tcp` | **No** (UFW + loopback) | Sí (solo API/backup) | `listen_addresses='localhost'` + UFW |
| **Grafana** | `3000/tcp` | **No** (puerto 3000 cerrado) | Sí (proxied en `/grafana/`) | `http_addr=127.0.0.1` + HTTPS Nginx |
| **Webhook / Exporters** | `5001, 9113, 9115, 9187` | **No** | Sí | Bind a `127.0.0.1` + UFW |
| **Prometheus / Alertmgr / NodeExp** | `9090, 9093, 9100` | **No** (UFW bloquea) | Sí | UFW `default deny incoming` |

---

## 1.7 Fase 7: Cifrado en Tránsito y Terminación HTTPS (TLSv1.2/1.3)
### Papel del Certificado y del Cifrado TLS
- **Certificado X.509 (`/etc/ssl/certs/servicedesk.crt`):** acredita la identidad del servidor y distribuye su clave pública. Al ser autofirmado para prácticas (`CN=10.0.2.15`, RSA 2048 bits, SHA-256, validez 1 año), los navegadores muestran una advertencia porque no lo firma una Autoridad Certificadora (CA) pública; en producción se sustituiría por **Let's Encrypt** o una CA corporativa interna.
- **Cifrado TLS (`TLSv1.2` y `TLSv1.3`):** garantiza **confidencialidad** (nadie en la red puede leer las peticiones ni credenciales mediante cifrado simétrico negociado por *handshake*) e **integridad** (cualquier alteración en tránsito es detectada por los códigos de autenticación AEAD).

### Verificación Experimental
- **Redirección HTTP -> HTTPS:**
  ```text
  $ curl -sI http://127.0.0.1 | head -n 4
  HTTP/1.1 301 Moved Permanently
  Server: nginx/1.28.3 (Ubuntu)
  ```
- **Inspección del Certificado TLS:**
  ```text
  $ echo | openssl s_client -connect 127.0.0.1:443 2>/dev/null | openssl x509 -noout -subject -issuer -dates
  subject=C=ES, ST=Asturias, L=Oviedo, O=Universidad de Oviedo, OU=Ingenieria de Servicios, CN=10.0.2.15
  issuer=C=ES, ST=Asturias, L=Oviedo, O=Universidad de Oviedo, OU=Ingenieria de Servicios, CN=10.0.2.15
  notBefore=Nov 17 19:00:37 2026 GMT
  notAfter=Nov 17 19:00:37 2027 GMT
  ```

---

## 1.8 Fase 8: Gestión del Ciclo de Vida del Servicio mediante systemd
La API REST se gestiona como un servicio del sistema (`/etc/systemd/system/servicedesk-api.service`) bajo el usuario sin privilegios `servicedesk`, con carga externa de secretos (`EnvironmentFile`), directorio temporal de métricas multiproceso (`RuntimeDirectory`) y endurecimiento de permisos:

```ini
[Unit]
Description=ServiceDesk REST API Backend (FastAPI + Uvicorn)
Documentation=https://github.com/nicogarrr/servicedesk-is-uo288336
After=network.target postgresql.service
Wants=postgresql.service

[Service]
Type=simple
User=servicedesk
Group=servicedesk
WorkingDirectory=/opt/servicedesk/backend
EnvironmentFile=/etc/servicedesk/api.env
RuntimeDirectory=servicedesk-prom
RuntimeDirectoryMode=0750

ExecStart=/opt/servicedesk/venv/bin/uvicorn app:app --host 127.0.0.1 --port 8000 --workers 2

Restart=always
RestartSec=5
KillSignal=SIGTERM
TimeoutStopSec=15

NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths=/run/servicedesk-prom

StandardOutput=journal
StandardError=journal
SyslogIdentifier=servicedesk-api

[Install]
WantedBy=multi-user.target
```

---

## 1.9 Fase 9: Estrategia de Registro y Auditoría de Logs
Cada capa genera registros estructurados para diagnóstico cruzado:
- **Nginx:** `/var/log/nginx/servicedesk_access.log` (peticiones, códigos HTTP, origen) y `/var/log/nginx/servicedesk_error.log` (fallos de *upstream* o reglas `403`).
- **API FastAPI (Uvicorn):** gestionado por **systemd/journald** (`SyslogIdentifier=servicedesk-api`), consultable con `journalctl -u servicedesk-api`.
- **PostgreSQL:** `/var/log/postgresql/postgresql-18-main.log` (arranque, paradas, errores de conexión/SQL).
- **systemd:** registro binario centralizado en `journald` para todos los servicios (`journalctl -u <servicio>`).
- **Operación:** `/var/log/servicedesk_alerts.log` (alertas + envíos `ntfy.sh`), `/var/log/servicedesk_backup.log` y `/var/log/servicedesk_restore.log`.

### Respuesta a las Preguntas de Auditoría mediante Logs Reales
1. **¿Qué peticiones ha recibido el servidor?**
   `tail -n 3 /var/log/nginx/servicedesk_access.log` → muestra método, ruta, código y cliente (`"POST /api/incidents HTTP/1.1" 201`).
2. **¿Se ha producido algún error HTTP?**
   `awk '$9 >= 400' /var/log/nginx/servicedesk_access.log` → filtra respuestas `4xx`/`5xx` (p. ej. `502` al caer la API o `403` al intentar acceder externamente a `/metrics`).
3. **¿Cuándo se inició la aplicación?**
   `systemctl show -p ActiveEnterTimestamp servicedesk-api` y `journalctl -u servicedesk-api -g "ServiceDesk API .* iniciada"`.
4. **¿Cuándo se produjo un error?**
   `journalctl -u servicedesk-api -p err --since today` → muestra fecha/hora exacta del fallo (p. ej. `21:42:19 [ERROR] Fallo de conectividad con PostgreSQL: Connection refused`).
5. **¿Qué componente produjo el error?**
   Comparando `servicedesk_error.log` (`connect() failed (111: Connection refused) while connecting to upstream`), `journalctl -u servicedesk-api` y `postgresql-18-main.log` (`database system is shut down`) se aísla el origen exacto.

---

## 1.10 Fase 10: Medidas de Seguridad y Hardening en Profundidad
1. **Cortafuegos UFW (`default deny incoming`):** solo `22/tcp`, `80/tcp` y `443/tcp` abiertos.
2. **Principio de mínimo privilegio:** servicios propios ejecutados como usuario sin login `servicedesk`; PostgreSQL usa el rol restringido `servicedesk_user`.
3. **Endurecimiento de unidades systemd:** `NoNewPrivileges=true`, `PrivateTmp=true`, `ProtectSystem=strict`, `ProtectHome=true`.
4. **Gestión segura de secretos:** contraseñas fuera del código fuente y de las unidades systemd (`/etc/servicedesk/api.env` y `/etc/servicedesk/pgpass` con permisos `600`).
5. **Aislamiento en interfaz local (`127.0.0.1`):** PostgreSQL (`5432`), API (`8000`), Grafana (`3000`), Webhook (`5001`) y exporters (`9113`, `9115`, `9187`) no escuchan en `0.0.0.0`.
6. **Endurecimiento de SSH y `fail2ban`:** autenticación por contraseña deshabilitada, `PermitRootLogin no`, `AllowUsers uo288336` y protección activa contra fuerza bruta con `fail2ban` (jail `sshd`).
7. **Deshabilitación de servicios innecesarios:** se deshabilitaron `ModemManager.service`, `inetutils-inetd.service` y `apport.service` para reducir la superficie de ataque.
8. **Cifrado TLS y cabeceras HTTP:** TLSv1.2/1.3 obligatorio, `X-Frame-Options: SAMEORIGIN`, `X-Content-Type-Options: nosniff`, `Referrer-Policy`, bloqueo externo de `/metrics` (`HTTP 403`) y eliminación de `CORS allow_origins=["*"]` al servirse frontend y API bajo el mismo origen.

---

## 1.11 Fase 11: Pruebas Funcionales, de Integración, Recuperación y Seguridad
Se ejecutó una batería completa de verificación sobre HTTPS (`https://127.0.0.1` / `https://127.0.0.1:8443`):
1. **Pruebas funcionales y de integración (`Web -> Nginx HTTPS -> FastAPI -> PostgreSQL`):**
   - `GET /` -> `HTTP 200 OK` (frontend SPA).
   - `POST /api/incidents` -> `HTTP 201 Created`.
   - `GET /api/incidents/{id}` -> `HTTP 200 OK`.
   - `PUT /api/incidents/{id}` -> `HTTP 200 OK`.
   - `POST /api/incidents/{id}/comments` -> `HTTP 201 Created`.
   - `DELETE /api/incidents/{id}` -> `HTTP 204 No Content`.
2. **Pruebas de recuperación:** reinicio controlado de `servicedesk-api` y reinicio completo de la VM (`VBoxManage controlvm "Ubuntu-IS" reset`) verificando que los 12 servicios/timers arrancan automáticamente y `/health` responde `HTTP 200`.
3. **Pruebas de seguridad:**
   - Acceso externo directo a `5432` (PostgreSQL) y `8000` (API): bloqueados (`TimeoutError` por UFW + bind `127.0.0.1`).
   - Acceso externo a `https://10.0.2.15/metrics`: bloqueado por Nginx con `HTTP 403 Forbidden`.
   - Redirección `http://127.0.0.1` -> `HTTP 301` hacia `https://`.

![Evidencias de Seguridad, CRUD HTTPS y Logs Reales](../capturas/06_seguridad_y_logs_reales.png)

---

# PARTE 2: OPERACIÓN, OBSERVABILIDAD Y RESILIENCIA

## 2.1 Fase 1: Definición y Justificación de Indicadores Clave (KPIs / SLIs)
Siguiendo los cuatro *Golden Signals* de SRE (Latencia, Tráfico, Errores y Saturación), se definieron indicadores en tres dimensiones:

| Dimensión | Indicador / Métrica | Fuente | Justificación Técnica |
|---|---|---|---|
| **Infraestructura** | Uso de CPU (%) | Node Exporter | Detecta saturación de cómputo y bucles fuera de control. |
| **Infraestructura** | Uso de Memoria RAM (%) | Node Exporter | Previene agotamiento de memoria e invocación del OOM Killer. |
| **Infraestructura** | Espacio Libre en Disco Raíz (%) | Node Exporter | Evita caídas de PostgreSQL y logs por disco lleno. |
| **Infraestructura** | Tráfico de Red RX/TX (Bytes/s) | Node Exporter | Controla la saturación de interfaz y anomalías de tráfico. |
| **Servicio** | Tráfico HTTP por endpoint (req/s) | FastAPI Metrics | Mide carga de trabajo y patrones de uso por ruta. |
| **Servicio** | Tasa de Errores HTTP (4xx / 5xx) | FastAPI Metrics | Detecta fallos de aplicación o peticiones malformadas. |
| **Servicio** | Latencia Media y Percentil 95 (s) | FastAPI Metrics | Evalúa degradación de respuesta antes de la caída total. |
| **Servicio** | Disponibilidad API y Sonda HTTPS | Prometheus + Blackbox | Comprueba tanto el proceso local (`up`) como el acceso HTTPS real. |
| **Base de Datos** | Conexión (`servicedesk_db_connected`), sesiones y tx/s | FastAPI + Postgres Exporter | Supervisa disponibilidad y actividad transaccional en PostgreSQL. |
| **Proxy Web** | Peticiones/s y conexiones activas | Nginx Exporter | Monitoriza el punto único de entrada (`stub_status`). |

---

## 2.2 Fase 2: Monitorización de Infraestructura (Prometheus & Exporters)
Se desplegó **Prometheus 2.53** (intervalo de raspado y evaluación de **5 segundos** en `/etc/prometheus/prometheus.yml`) junto con cuatro exportadores:
- **Node Exporter (`:9100`):** métricas de CPU, RAM, disco, red y *load average*.
- **Postgres Exporter (`:9187`):** conexiones activas, transacciones y tamaño de `servicedesk`.
- **Nginx Exporter (`:9113`):** métricas del reverse proxy vía `http://127.0.0.1:8088/stub_status`.
- **Blackbox Exporter (`:9115`):** sondas sintéticas HTTPS contra `https://127.0.0.1/health` y `https://127.0.0.1/`, monitorizando códigos HTTP y fecha de caducidad del certificado TLS.

### Configuración de Raspado (`monitoring/prometheus.yml`)
```yaml
global:
  scrape_interval: 5s
  evaluation_interval: 5s
  scrape_timeout: 4s

rule_files:
  - "/etc/prometheus/alert_rules.yml"

alerting:
  alertmanagers:
    - static_configs:
        - targets: ["localhost:9093"]

scrape_configs:
  - job_name: "servicedesk-api"
    static_configs: [{ targets: ["localhost:8000"] }]
  - job_name: "node"
    static_configs: [{ targets: ["localhost:9100"] }]
  - job_name: "postgres"
    static_configs: [{ targets: ["localhost:9187"] }]
  - job_name: "nginx"
    static_configs: [{ targets: ["localhost:9113"] }]
  - job_name: "blackbox-https"
    metrics_path: "/probe"
    params: { module: [http_2xx_insecure] }
    static_configs:
      - targets: ["https://127.0.0.1/health", "https://127.0.0.1/"]
```

---

## 2.3 Fase 3: Instrumentación y Monitorización de la Aplicación
La API FastAPI expone métricas propias en `/metrics` mediante `prometheus-client` en modo multiproceso (`PROMETHEUS_MULTIPROC_DIR=/run/servicedesk-prom`) para agregar correctamente los datos de los 2 workers de Uvicorn:
- `servicedesk_http_requests_total` (`Counter` con etiquetas `method`, `endpoint`, `status`).
- `servicedesk_http_request_duration_seconds` (`Histogram` con 10 *buckets* de `5ms` a `5s`).
- `servicedesk_db_connected` (`Gauge`: `1` conectada, `0` caída).
- `servicedesk_active_incidents` y `servicedesk_incidents_total` (`Gauge` de negocio).
- `servicedesk_app_info` y `servicedesk_app_start_time_seconds`.

---

## 2.4 Fase 4: Health Check (`/health`) y Taxonomía de Observabilidad
El endpoint `/health` ejecuta en tiempo real una consulta `SELECT 1;` sobre PostgreSQL y devuelve `HTTP 200` si todo está operativo o `HTTP 503 Service Unavailable` si la base de datos falla:
```json
{"status":"ok","api":"ok","database":"ok","database_latency_ms":18.57,"service":"servicedesk-api","version":"1.1.0","uptime_seconds":286,"timestamp":"2026-12-17T22:06:32.567663+00:00"}
```

### Diferencia entre Métrica, Health Check, Log y Alerta
| Concepto | Qué es | Para qué sirve | Ejemplo en ServiceDesk |
|---|---|---|---|
| **Métrica** | Serie temporal numérica agregable en el tiempo. | Medir tendencias, consumo, latencia y capacidad. | `servicedesk_http_request_duration_seconds` |
| **Health Check** | Comprobación activa y binaria (sano/degradado) en un instante dado. | Decidir si una instancia puede recibir tráfico (Nginx/balanceador). | `GET /health` -> `200 OK` o `503` |
| **Log** | Registro textual discreto de un evento concreto con *timestamp*. | Depurar la causa raíz (*root cause*) de un fallo específico. | `[ERROR] Connection refused` en `journalctl` |
| **Alerta** | Regla evaluada sobre métricas que dispara una notificación ante un umbral superado. | Avisar al operador de forma proactiva o reactiva. | `DatabaseDown` (`FIRING` -> Webhook + `ntfy.sh`) |

---

## 2.5 Fase 5: Cuadro de Mando Integral en Grafana (Dashboard de 16 Paneles)
En **Grafana 13.3**, servida de forma segura bajo HTTPS en `https://10.0.2.15/grafana/` (y aprovisionada automáticamente mediante YAML en `/etc/grafana/provisioning/`), se construyó el dashboard **"ServiceDesk - Cuadro de Mando Integral"** (`monitoring/dashboard_servicedesk.json`) con **16 paneles** en 4 filas:
1. **Fila 1 — Estado General (6 paneles Stat):** Estado API (`up`), Base de Datos (`servicedesk_db_connected`), Sonda HTTPS `/health` (`probe_success`), Total Incidencias en BD, Tráfico Global (`req/s`) y Disponibilidad API en 1h (`avg_over_time`).
2. **Fila 2 — Infraestructura (4 paneles Timeseries):** Uso de CPU Host (%), Uso de Memoria RAM (%), Espacio Disponible en Disco Raíz (%) y **Tráfico de Red RX/TX (Bytes/s)**.
3. **Fila 3 — Aplicación (3 paneles Timeseries):** Peticiones HTTP por Endpoint, Códigos de Estado HTTP (`2xx`/`4xx`/`5xx`) y Latencia Media y Percentil 95 (`histogram_quantile(0.95, ...)`).
4. **Fila 4 — Base de Datos, Reverse Proxy y Alertas (3 paneles):** Conexiones y Transacciones/s en PostgreSQL, Peticiones/s y Conexiones Activas en Nginx, y contador de Alertas Activas (`FIRING`).

![Cuadro de Mando Integral en Grafana (16 Paneles)](../capturas/03_grafana_dashboard_integral.png)

---

## 2.6 Fase 6: Definición Técnica y Justificación de Umbrales
Los umbrales equilibran detección rápida y prevención de *alert fatigue*. Las duraciones `for:` (`15s`–`30s`) se calibraron para validar su disparo y resolución de forma reproducible en el entorno de prácticas; en producción multi-nodo podrían ampliarse a `2m–5m` para absorber picos transitorios:
- **`ServiceDeskAPIDown` (`up == 0` durante `20s`, `critical`):** tolera hasta 4 ciclos fallidos de *scrape* (5s) antes de declarar caída real.
- **`DatabaseDown` (`servicedesk_db_connected == 0` durante `15s`, `critical`):** impide cualquier operación de escritura/lectura en ServiceDesk.
- **`HighCPUUsage` (`CPU > 80%` durante `30s`, `warning`):** deja un margen del 20% antes de la saturación total (`100%`) sin disparar por picos puntuales de 1–2s.
- **`HighErrorRate` (`5xx > 5%` durante `20s`, `critical`):** detecta errores internos continuados percibidos por los usuarios.
- **`DiskSpaceLow` (`espacio libre < 15%` durante `30s`, `warning`):** margen operativo suficiente para purgar logs o ampliar volumen antes de bloquear PostgreSQL.
- **`HTTPSProbeFailed` (`probe_success == 0` durante `20s`, `critical`)** y **`SSLCertExpiringSoon` (`< 30 días`, `warning`)**: supervisan el plano perimetral TLS de extremo a extremo.

---

## 2.7 Fase 7: Sistema de Detección de Anomalías y Reglas de Alerta
Las 7 reglas definidas en `monitoring/alert_rules.yml` fueron validadas sintácticamente con `promtool check config /etc/prometheus/prometheus.yml` (`SUCCESS: 7 rules found`). Cada regla incluye nombre, expresión PromQL, duración mínima `for:`, severidad (`critical`/`warning`), servicio afectado y anotaciones descriptivas con el valor instantáneo (`{{ $value }}`):

```yaml
groups:
  - name: servicedesk_alerts
    rules:
      - alert: ServiceDeskAPIDown
        expr: up{job="servicedesk-api"} == 0
        for: 20s
        labels: { severity: critical, service: servicedesk-api }
      - alert: DatabaseDown
        expr: servicedesk_db_connected == 0
        for: 15s
        labels: { severity: critical, service: postgresql }
      - alert: HighCPUUsage
        expr: (100 - (avg by (instance) (rate(node_cpu_seconds_total{mode="idle"}[1m])) * 100)) > 80
        for: 30s
        labels: { severity: warning, service: system }
      - alert: HighErrorRate
        expr: (sum(rate(servicedesk_http_requests_total{status=~"5.."}[1m])) / sum(rate(servicedesk_http_requests_total[1m]))) * 100 > 5
        for: 20s
        labels: { severity: critical, service: servicedesk-api }
      - alert: DiskSpaceLow
        expr: ((node_filesystem_avail_bytes{mountpoint="/"} * 100) / node_filesystem_size_bytes{mountpoint="/"}) < 15
        for: 30s
        labels: { severity: warning, service: system }
      - alert: HTTPSProbeFailed
        expr: probe_success{job="blackbox-https"} == 0
        for: 20s
        labels: { severity: critical, service: nginx-https }
      - alert: SSLCertExpiringSoon
        expr: (probe_ssl_earliest_cert_expiry{job="blackbox-https"} - time()) / 86400 < 30
        for: 1m
        labels: { severity: warning, service: tls }
```

---

## 2.8 Fase 8: Enrutamiento y Notificaciones (Alertmanager + Webhook + Push Móvil)
**Alertmanager 0.28** (`monitoring/alertmanager.yml`, validado con `amtool check-config`) enruta las alertas al receptor `servicedesk-webhook` (`http://127.0.0.1:5001/webhook`) con `send_resolved: true`. El servicio `servicedesk-webhook.service` (`monitoring/webhook_receiver.py`) realiza dos acciones en tiempo real:
1. Registra cada evento `[FIRING]` y `[RESOLVED]` en `/var/log/servicedesk_alerts.log`.
2. Envía una **notificación push instantánea al móvil** mediante HTTPS POST al canal **`https://ntfy.sh/servicedesk-uo288336-alerts`** (prioridad `urgent` en alertas críticas), permitiendo recibir avisos en la app **ntfy** (Android/iOS).

### Evidencia Real de Entrega (`FIRING`, Push `ntfy.sh` `HTTP 200` y `RESOLVED`)
```text
2026-12-17 21:42:02,850 [INFO] NOTIFICACION ALERTMANAGER: [FIRING] ServiceDeskAPIDown | SEVERIDAD=CRITICAL | SERVICIO=servicedesk-api | RESUMEN='El servicio ServiceDesk API no responde'
2026-12-17 21:42:03,488 [INFO] NTFY PUSH OK (200) -> https://ntfy.sh/servicedesk-uo288336-alerts [[FIRING] ServiceDeskAPIDown (CRITICAL)]
2026-12-17 21:42:12,802 [INFO] NOTIFICACION ALERTMANAGER: [RESOLVED] ServiceDeskAPIDown | SEVERIDAD=CRITICAL | SERVICIO=servicedesk-api | RESUMEN='El servicio ServiceDesk API no responde'
2026-12-17 21:42:13,136 [INFO] NTFY PUSH OK (200) -> https://ntfy.sh/servicedesk-uo288336-alerts [[RESOLVED] ServiceDeskAPIDown (CRITICAL)]
```

---

## 2.9 Fase 9: Pruebas de Carga y Estrés con ApacheBench (`ab`)
Se sometió el endpoint HTTPS `https://127.0.0.1/api/incidents` a **5.000 peticiones** totales (1.000 por escalón) con concurrencia creciente $c \in \{1, 5, 10, 25, 50\}$, correlacionando cada prueba con el pico de CPU y el uso de RAM registrados en Prometheus (`capturas/load_test_results.txt`):

```bash
ab -n 1000 -c <C> -k https://127.0.0.1/api/incidents
```

| Concurrencia ($c$) | Peticiones ($n$) | Throughput (req/s) | Latencia Media (ms) | Percentil 95 (ms) | Fallos | CPU Pico (Prometheus) | RAM Usada (Prometheus) |
|---|---|---|---|---|---|---|---|
| **1** | 1.000 | **30,97** | 32,29 ms | 44 ms | 0 (0,0%) | **69,43%** | 33,81% |
| **5** | 1.000 | **72,76** | 68,72 ms | 120 ms | 0 (0,0%) | **99,10%** | 34,19% |
| **10** | 1.000 | **60,18** | 166,17 ms | 229 ms | 1 (0,1%) | **99,75%** | 34,92% |
| **25** | 1.000 | **70,62** | 354,00 ms | 532 ms | 0 (0,0%) | **99,90%** | 34,77% |
| **50** | 1.000 | **66,23** | 754,96 ms | 1.091 ms | 0 (0,0%) | **99,95%** | 34,69% |

![Gráfica de Rendimiento, Latencia y Saturación de CPU](../capturas/07_grafica_rendimiento_carga.png)

---

## 2.10 Fase 10: Análisis de Rendimiento, Cuellos de Botella y Capacidad
1. **Punto de saturación:** el sistema alcanza su techo de rendimiento en torno a **70–73 req/s** a partir de una concurrencia $c=5$, donde la CPU pasa del **69,43%** ($c=1$) al **99,10%** ($c=5$) y permanece saturada (>99%) en $c=10, 25, 50$.
2. **Recurso limitante demostrado:** la correlación con Prometheus confirma que el cuello de botella es **exclusivamente la CPU** (2 vCPU compartidas entre los 2 *workers* de Uvicorn, Nginx con TLS 1.3 y PostgreSQL), mientras que la **memoria RAM se mantiene estable entre el 33,8% y el 34,9%** sin necesidad de *swap*.
3. **Evolución de la latencia:** una vez saturada la CPU ($c \ge 5$), aumentar la concurrencia no incrementa el *throughput*, sino que encola las peticiones haciendo crecer la latencia de forma casi lineal con $c$ (de 68,7 ms en $c=5$ a 755 ms de media y 1.091 ms en p95 con $c=50$).

---

## 2.11 Fase 11: Política de Copias de Seguridad Automatizadas y Verificación
- **Qué se copia:** volcado lógico consistente de la base de datos `servicedesk` mediante `pg_dump -Fc` (formato binario comprimido).
- **Cuándo:** ejecución diaria automática a las **02:00 UTC** mediante `servicedesk-backup.timer` (`Persistent=true`).
- **Dónde se almacena:** `/var/backups/servicedesk/servicedesk_YYYYMMDD_HHMMSS.dump` (en producción se replicaría además a almacenamiento externo/remoto mediante `rsync` o S3 para protegerse ante fallo físico del disco).
- **Retención:** rotación automática conservando los últimos **7 días** (`find ... -mtime +7 -delete`).
- **Verificación de validez (`scripts/backup.sh`):** tras generar el `.dump`, el script valida la integridad estructural con `pg_restore --list` y calcula su huella `sha256sum` (`.dump.sha256`), comprobada automáticamente antes de restaurar en `scripts/restore.sh`.

---

## 2.12 Fase 12: Plan de Continuidad y Simulacro de Desastre Controlado
Se ejecutó un simulacro documentado (`capturas/backup_restore_drill_log.txt`):
1. Inserción de incidencia testigo vía HTTPS (`id=38`, `"INCIDENCIA TESTIGO PRE-BACKUP (CONTROL INTEGRIDAD)"`).
2. Ejecución de `backup.sh` como usuario `servicedesk` -> archivo de 22 KB verificado (`pg_restore --list` OK y `SHA256`).
3. Simulación de desastre: `TRUNCATE TABLE comments, incidents CASCADE;` -> `GET /api/incidents` devuelve `0` registros.
4. Restauración mediante `restore.sh` (`--clean --if-exists --no-owner --no-privileges`, sin errores ni advertencias).
5. Comprobación funcional: `GET /health` devuelve `HTTP 200` y `GET /api/incidents` vuelve a mostrar las 9 incidencias íntegras, incluida la testigo.

---

## 2.13 Fase 13: Definición y Medición Experimental de RPO y RTO
- **RPO (Recovery Point Objective):** pérdida máxima de datos admisible. Con copias diarias a las 02:00 UTC, el **RPO nominal es de 24 horas** (reducible a segundos/minutos activando archivado continuo de WAL).
- **RTO (Recovery Time Objective):** tiempo máximo admisible para restablecer el servicio operativo.

$$\text{RTO Objetivo} = 15\text{ minutos} \quad vs \quad \text{RTO Conseguido (extremo a extremo)} = \mathbf{0,922\text{ segundos}}$$

| Métrica de Recuperación | Valor Objetivo | Valor Medido Experimentalmente |
|---|---|---|
| **Ejecución `pg_restore`** | < 1 min | **0,536 s** (536 ms) |
| **RTO Total (detección + `restore.sh` + verificación `/health` y API)** | **15 min** | **0,922 s** (922 ms) |

---

## 2.14 Fase 14: Simulación y Resolución de los 4 Incidentes Operativos
Todos los incidentes fueron provocados de forma controlada y medidos desde $T_0$ hasta la recepción del estado `FIRING`, la notificación `ntfy.sh` (`HTTP 200`) y la recuperación final (`RESOLVED`) en `capturas/incidents_simulation_log.txt`:

| Incidente | Regla de Alerta | MTTD (Detección) | MTTR (Resolución Total) | Notificación Webhook + `ntfy.sh` |
|---|---|---|---|---|
| **1. API caída** | `ServiceDeskAPIDown` (`critical`) | **23 s** | **38 s** | `FIRING` (21:42:02) -> `RESOLVED` (21:42:12) |
| **2. Base de datos parada** | `DatabaseDown` (`critical`) | **20 s** | **36 s** | `FIRING` (21:42:37) -> `RESOLVED` (21:42:47) |
| **3. Consumo elevado de CPU** | `HighCPUUsage` (`warning`) | **36 s** | **67 s** | `FIRING` (22:02:13) -> `RESOLVED` (22:02:43) |
| **4. Disco próximo a llenarse** | `DiskSpaceLow` (`warning`) | **36 s** | **52 s** | `FIRING` (22:02:53) -> `RESOLVED` (22:03:03) |

### Detalle del Incidente 1: API Caída
- **Acción:** `sudo systemctl stop servicedesk-api`.
- **Detección:** Nginx devuelve `HTTP 502 Bad Gateway` (`connect() failed (111: Connection refused)` en `servicedesk_error.log`); Prometheus marca `up{job="servicedesk-api"} == 0` y dispara `ServiceDeskAPIDown` (y `HTTPSProbeFailed`).
- **Resolución:** `sudo systemctl start servicedesk-api`; `/health` vuelve a `HTTP 200` y Alertmanager envía `[RESOLVED]`.

### Detalle del Incidente 2: Base de Datos Parada
- **Qué observa el usuario:** las peticiones a `/api/incidents` devuelven `HTTP 500 Internal Server Error` y el frontend muestra error al cargar las incidencias.
- **Qué aparece en los logs:** `journalctl -u servicedesk-api` registra `[ERROR] Fallo de conectividad con PostgreSQL: connection to server at "127.0.0.1", port 5432 failed: Connection refused`; `postgresql-18-main.log` registra `database system is shut down`.
- **Qué muestran las métricas:** `servicedesk_db_connected` cae a `0.0` y sube la tasa de errores `5xx`.
- **Qué ocurre con `/health`:** responde `HTTP 503 Service Unavailable` con `{"status":"degraded","database":"down"}`.
- **Qué alertas se generan:** `DatabaseDown` (`FIRING` a los 20s) y `HighErrorRate` (`FIRING` por tasa 5xx > 5%).
- **Recuperación:** `sudo systemctl start postgresql`; la API reconecta automáticamente sin reiniciarse, `/health` vuelve a `HTTP 200` y llegan las notificaciones `[RESOLVED]`.

### Detalle del Incidente 3: Consumo Elevado de CPU (> 80%)
- **Acción:** ejecución de dos procesos intensivos consumiendo el 100% de ambos núcleos (`0,0% idle` en `top`).
- **Detección y causa:** Node Exporter reporta `99,17%` de CPU; `HighCPUUsage` pasa a `FIRING` tras 30s; `top` identifica los PIDs consumidores (`python3`).
- **Resolución:** finalización con `kill -9`; la CPU vuelve a reposo y la alerta se resuelve automáticamente (`80,75%` -> normal).

### Detalle del Incidente 4: Disco Próximo a Llenarse (< 15% libre)
- **Acción:** creación de un fichero de 4 GB (`fallocate -l 4G /var/tmp/temp_disk_fill.img`), llevando `/` al **92% de uso** (**8,46% libre**).
- **Detección:** `DiskSpaceLow` pasa a `FIRING` (MTTD 36s) y notifica `espacio disponible: 8.46%` en webhook y `ntfy.sh`.
- **Resolución:** eliminación del fichero temporal (`rm -f /var/tmp/temp_disk_fill.img`), recuperando el 26% libre (74% usado) y emitiendo `[RESOLVED]` (MTTR 52s).

---

## 2.15 Fase 15: Comprobación de Resiliencia y Autoarranque tras Reinicio de la VM
Se ejecutó un reinicio completo de la VM (`VBoxManage controlvm "Ubuntu-IS" reset`) y se verificó mediante `systemctl is-enabled` y `/opt/servicedesk/scripts/healthcheck.sh` que todos los componentes necesarios para la operación autónoma están habilitados y arrancan solos:

- `postgresql.service`, `nginx.service`, `servicedesk-api.service`
- `prometheus.service`, `prometheus-node-exporter.service`, `prometheus-alertmanager.service`, `grafana-server.service`
- `prometheus-blackbox-exporter.service`, `prometheus-postgres-exporter.service`, `prometheus-nginx-exporter.service`
- `servicedesk-webhook.service`, `servicedesk-backup.timer`, `fail2ban.service`

Tras el arranque, `/opt/servicedesk/scripts/healthcheck.sh` devolvió `[OK] active` en los 12 servicios/timers monitorizados y `HTTP 200` en `https://127.0.0.1/health`.

---

## 2.16 Fase 16: Ficha Operativa (Runbook) y Mejoras Implementadas
Se elaboró la ficha operativa independiente [Ficha_Operativa_Runbook.md](../Ficha_Operativa_Runbook.md) orientada a cualquier administrador en guardia. A continuación se resumen los comandos esenciales de operación:

| Operación | Comando Esencial |
|---|---|
| **Comprobación integral de salud** | `sudo /opt/servicedesk/scripts/healthcheck.sh` |
| **Reiniciar API REST** | `sudo systemctl restart servicedesk-api` |
| **Logs de la API en tiempo real** | `journalctl -u servicedesk-api -f` |
| **Errores HTTP en Nginx** | `awk '$9 >= 400' /var/log/nginx/servicedesk_access.log` |
| **Logs de alertas y push móvil** | `tail -f /var/log/servicedesk_alerts.log` |
| **Backup manual verificado** | `sudo -u servicedesk PGPASSFILE=/etc/servicedesk/pgpass /opt/servicedesk/scripts/backup.sh` |
| **Restauración inmediata (último dump)** | `sudo -u servicedesk PGPASSFILE=/etc/servicedesk/pgpass /opt/servicedesk/scripts/restore.sh` |
| **Validar reglas Prometheus / Alertmanager** | `promtool check config /etc/prometheus/prometheus.yml && amtool check-config /etc/prometheus/alertmanager.yml` |

### Mejoras Adicionales Implementadas ("Otros aspectos / Mejoras")
1. **Notificaciones push en tiempo real al móvil (`ntfy.sh`):** integración de `webhook_receiver.py` con `https://ntfy.sh/servicedesk-uo288336-alerts` para recibir alertas `FIRING` y `RESOLVED` en el teléfono móvil.
2. **Observabilidad ampliada con 3 exporters adicionales y dashboard de 16 paneles:** `prometheus-blackbox-exporter` (sonda HTTPS y caducidad de certificado TLS), `prometheus-postgres-exporter` y `prometheus-nginx-exporter`, junto con aprovisionamiento declarativo de Grafana servido sobre HTTPS en `/grafana/`.
3. **Endurecimiento avanzado de seguridad:** usuario dedicado sin shell `servicedesk`, `EnvironmentFile`/`PGPASSFILE` (`chmod 600`), directivas `ProtectSystem=strict`/`ProtectHome=true`, SSH restringido a clave pública, `fail2ban` activo, bloqueo externo de `/metrics` (`403`) y eliminación de `CORS *`.
4. **Automatización de verificación:** script `scripts/healthcheck.sh` y verificación automática de integridad de backups con `pg_restore --list` y `sha256sum`.

---

## 2.17 Problemas Encontrados y Solución Adoptada
1. **Aislamiento de servicios internos:** para evitar exposición en `0.0.0.0`, se fijó `listen_addresses='localhost'` en PostgreSQL, `--host 127.0.0.1` en Uvicorn, `http_addr=127.0.0.1` en Grafana (proxy HTTPS `/grafana/`) y se cerró el puerto `3000` en UFW.
2. **Métricas multiproceso en Uvicorn (`--workers 2`):** con varios *workers*, `prometheus_client` por defecto reporta solo las métricas del proceso que atiende `/metrics`. Se habilitó `PROMETHEUS_MULTIPROC_DIR=/run/servicedesk-prom` gestionado por systemd `RuntimeDirectory`.
3. **Advertencias en `pg_restore` por privilegios de rol:** al restaurar como `servicedesk_user` dumps con `ALTER DEFAULT PRIVILEGES FOR ROLE postgres`, `pg_restore` emitía 2 avisos. Se solucionó añadiendo `--no-owner --no-privileges` en `restore.sh`, logrando restauraciones limpias.
4. **Saturación de `sshd` durante pruebas de estrés de CPU:** dos procesos de bucle infinito a prioridad estándar llegaban a ralentizar el *handshake* SSH. Se ejecutó la prueba controlada con `nice -n 19` para saturar al 100% la CPU manteniendo accesible la administración remota.

---

# 3. CONCLUSIONES, LIMITACIONES Y TRABAJO FUTURO
1. **Arquitectura verificada de extremo a extremo:** la separación en capas (Nginx TLS -> FastAPI/Uvicorn -> PostgreSQL) y el plano de observabilidad permiten operar ServiceDesk como un servicio reproducible, seguro y auto-recuperable tras reinicios.
2. **Valor de la observabilidad y automatización:** correlacionar métricas de aplicación, infraestructura y sondas sintéticas permitió demostrar experimentalmente que la CPU (2 vCPU) es el cuello de botella a partir de $c=5$, así como detectar y resolver los 4 incidentes en menos de 67 segundos con aviso inmediato al móvil.
3. **Limitaciones y trabajo futuro:** el entorno corre en un único nodo VirtualBox con certificado autofirmado y copias locales. Como evolución natural para producción real se plantea: (a) automatizar certificados con Let's Encrypt, (b) replicar backups fuera del servidor (S3/`rsync` cifrado) y activar archivado WAL para bajar el RPO a minutos, y (c) contenerizar los servicios con Docker Compose / Kubernetes para escalado horizontal de *workers*.
