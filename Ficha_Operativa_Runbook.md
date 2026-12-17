# FICHA OPERATIVA DEL SERVICIO (RUNBOOK DE ADMINISTRACIÓN)
## Plataforma de Gestión de Incidencias: ServiceDesk
**Asignatura:** Ingeniería de Servicios (Curso 2026/2027)  
**Institución:** Escuela de Ingeniería Informática - Universidad de Oviedo  
**Autor / Administrador del Sistema:** Nicolás Iglesias García  
**Identificador UO:** `uo288336` | **Correo:** `uo288336@uniovi.es`  
**Host:** `is-uo288336` | **IP Interna:** `10.0.2.15`  

---

## 1. Arquitectura General y Componentes

La plataforma **ServiceDesk** es un servicio distribuido de soporte y gestión de incidencias IT, diseñado bajo principios de resiliencia, alta disponibilidad, observabilidad y seguridad en profundidad (*defense in depth*).

```
                      [ CLIENTES / NAVEGADORES WEB ]
                                    │
                                    │ HTTPS (443 / 8443)
                                    ▼
                        ┌───────────────────────┐
                        │   Nginx Reverse Proxy │
                        │  (SSL/TLS + Frontend) │
                        └───────────┬───────────┘
                                    │ Proxy Pass (HTTP)
                                    ▼
                        ┌───────────────────────┐
                        │  FastAPI REST API     │
                        │ (Uvicorn 127.0.0.1:   │
                        │        8000)          │
                        └───────────┬───────────┘
                                    │ Conexión TCP
                                    ▼
                        ┌───────────────────────┐
                        │ PostgreSQL Database   │
                        │   (127.0.0.1:5432)    │
                        └───────────────────────┘
                                    ▲
┌───────────────────────────────────┼──────────────────────────────────┐
│ OBSERVABILIDAD Y OPERACIÓN        │                                  │
│                                   │ Scrape                           │
│  ┌────────────────────────┐       │                                  │
│  │   Prometheus (9090)    ├───────┴──────┐                           │
│  └───────────┬────────────┘              │ Scrape                    │
│              │ Envía alertas             ▼                           │
│              ▼                 ┌───────────────────┐                 │
│  ┌────────────────────────┐    │Node Exporter(9100)│                 │
│  │  Alertmanager (9093)   │    └───────────────────┘                 │
│  └───────────┬────────────┘                                          │
│              │ Notificación Webhook                                  │
│              ▼                                                       │
│  ┌────────────────────────┐    ┌───────────────────┐                 │
│  │ Webhook Receiver (5001)│    │  Grafana (3000)   │                 │
│  │ (/var/log/...alerts)   │    │  (Cuadro de Mando)│                 │
│  └────────────────────────┘    └───────────────────┘                 │
└──────────────────────────────────────────────────────────────────────┘
```

### Componentes de la Plataforma:
1. **Punto de Entrada Seguro:** Nginx 1.28 con terminación TLSv1.2/1.3, redirección HTTP 301 forzada a HTTPS, cabeceras de seguridad, proxy `/grafana/` y alojamiento de frontend estático en `/var/www/servicedesk`.
2. **Capa de Negocio (Backend):** API REST (`v1.1.0`) en Python con FastAPI y Uvicorn (2 workers) en `127.0.0.1:8000` bajo usuario sin privilegios `servicedesk` (`/opt/servicedesk`).
3. **Capa de Persistencia:** PostgreSQL 18 en `127.0.0.1:5432` con base de datos `servicedesk` y usuario `servicedesk_user` (secretos en `/etc/servicedesk/api.env` y `/etc/servicedesk/pgpass`).
4. **Capa de Observabilidad:**
   - **Prometheus 2.53:** Recolecta métricas cada 5s de la API (`:8000`), Node Exporter (`:9100`), Postgres Exporter (`:9187`), Nginx Exporter (`:9113`) y Blackbox Exporter (`:9115`). Evalúa 7 reglas de alerta.
   - **Alertmanager + Webhook + `ntfy.sh`:** Enruta las alertas a `http://127.0.0.1:5001/webhook`, registra en `/var/log/servicedesk_alerts.log` y envía push móvil en tiempo real a `https://ntfy.sh/servicedesk-uo288336-alerts`.
   - **Grafana 13.3:** Cuadro de mando integral con 16 paneles accesible por HTTPS en `/grafana/`.
5. **Capa de Resiliencia:** Temporizador `servicedesk-backup.timer`, scripts `backup.sh` (verificación `pg_restore --list` + `sha256sum`), `restore.sh` y `healthcheck.sh`.

---

## 2. Inventario de Puertos y Servicios

| Componente | Servicio systemd | Puerto Interno | Puerto Host (NAT) | Protocolo | Acceso |
|---|---|---|---|---|---|
| **Nginx (HTTP)** | `nginx.service` | `80/tcp` | `8080/tcp` | HTTP | Público (Redirige a 443) |
| **Nginx (HTTPS)** | `nginx.service` | `443/tcp` | `8443/tcp` | HTTPS | Público (Entrada principal) |
| **API REST** | `servicedesk-api.service` | `8000/tcp` | N/A | HTTP | Local (`127.0.0.1`) |
| **PostgreSQL** | `postgresql.service` | `5432/tcp` | N/A | PostgreSQL | Local (`127.0.0.1`) |
| **Grafana** | `grafana-server.service` | `3000/tcp` | Vía `8443/tcp` (`/grafana/`) | HTTPS (Nginx) | Local `127.0.0.1` (proxied) |
| **Prometheus** | `prometheus.service` | `9090/tcp` | `9090/tcp` | HTTP | Gestión / Métricas |
| **Alertmanager** | `prometheus-alertmanager.service` | `9093/tcp` | `9093/tcp` | HTTP | Gestión / Alertas |
| **Node Exporter** | `prometheus-node-exporter.service`| `9100/tcp` | `9100/tcp` | HTTP | Local / Scrape |
| **Webhook Receiver** | `servicedesk-webhook.service` | `5001/tcp` | N/A | HTTP | Local / Receptor alertas |
| **SSH** | `ssh.service` | `22/tcp` | `2222/tcp` | SSH | Administración remota |

---

## 3. Procedimientos Habituales de Operación

### 3.1 Comprobación del Estado de los Servicios
Para verificar el estado de toda la pila tecnológica y `/health` de un solo comando:
```bash
/opt/servicedesk/scripts/healthcheck.sh
```

### 3.2 Parada, Arranque y Reinicio de Componentes
- **Backend API:**
  ```bash
  sudo systemctl restart servicedesk-api
  sudo systemctl status servicedesk-api
  ```
- **Base de Datos PostgreSQL:**
  ```bash
  sudo systemctl restart postgresql
  ```
- **Proxy Nginx:**
  ```bash
  sudo nginx -t                      # Verificar sintaxis antes de recargar
  sudo systemctl reload nginx        # Recarga en caliente sin desconectar usuarios
  ```
- **Pila de Monitorización:**
  ```bash
  sudo systemctl restart prometheus prometheus-alertmanager grafana-server
  ```

---

## 4. Diagnóstico, Health Checks y Logs

### 4.1 Comprobación Rápida de Salud (Health Checks)
1. **Comprobar Health Check de la Plataforma:**
   ```bash
   curl -k -i https://127.0.0.1/health
   ```
   - **Respuesta esperada (HTTP 200 OK):**
     ```json
     {"status":"ok","database":"ok","service":"servicedesk-api","timestamp":"2026-11-17T..."}
     ```
   - **Degradación / Error (HTTP 503 Service Unavailable):**
     Indica que el backend responde pero PostgreSQL está inaccesible.
2. **Comprobar API Swagger Docs:**
   Visitar en navegador `https://127.0.0.1:8443/docs`.
3. **Comprobar Métricas Prometheus:**
   ```bash
   curl -s http://localhost:9090/api/v1/targets | jq .
   ```

### 4.2 Ubicación de Archivos de Registro (Logs)
- **Acceso Web y Proxy:** `/var/log/nginx/servicedesk_access.log`
- **Errores de Proxy Nginx:** `/var/log/nginx/servicedesk_error.log`
- **Logs de la API Backend:** `journalctl -u servicedesk-api.service -f`
- **Logs de PostgreSQL:** `/var/log/postgresql/postgresql-18-main.log`
- **Alertas Recibidas (Alertmanager):** `/var/log/servicedesk_alerts.log`
- **Copias de Seguridad:** `/var/log/servicedesk_backup.log`
- **Restauraciones:** `/var/log/servicedesk_restore.log`

---

## 5. Procedimientos de Respuesta ante Incidentes Comunes

### Incidente 1: La API No Responde (502 Bad Gateway)
* **Síntomas:** Nginx devuelve HTTP 502, el endpoint `/health` falla, la alerta `ServiceDeskAPIDown` se dispara.
* **Diagnóstico:**
  ```bash
  sudo systemctl status servicedesk-api
  sudo journalctl -u servicedesk-api -n 50 --no-pager
  ```
* **Mitigación:**
  1. Si el proceso ha terminado inesperadamente:
     ```bash
     sudo systemctl restart servicedesk-api
     ```
  2. Verificar conectividad local: `curl http://127.0.0.1:8000/health`.

### Incidente 2: Fallo de Conectividad con Base de Datos
* **Síntomas:** La API devuelve HTTP 503 en `/health`, alerta `DatabaseDown` activa.
* **Diagnóstico:**
  ```bash
  sudo systemctl status postgresql
  tail -n 30 /var/log/postgresql/postgresql-18-main.log
  ```
* **Mitigación:**
  ```bash
  sudo systemctl start postgresql
  psql -h 127.0.0.1 -U servicedesk_user -d servicedesk -c "SELECT 1;"
  ```

### Incidente 3: Saturación de CPU (> 80%)
* **Síntomas:** Alerta `HighCPUUsage` disparada, latencia en Grafana elevada.
* **Diagnóstico:**
  ```bash
  top -bn1 | head -n 20
  ps -eo pid,ppid,cmd,%mem,%cpu --sort=-%cpu | head -n 10
  ```
* **Mitigación:**
  Identificar el PID anómalo y terminarlo:
  ```bash
  sudo kill -TERM <PID>   # O kill -9 si no responde
  ```

### Incidente 4: Espacio en Disco Insuficiente (< 15% libre)
* **Síntomas:** Alerta `DiskSpaceLow` activa.
* **Diagnóstico:**
  ```bash
  df -h /
  sudo du -sh /var/log/* /var/backups/* /tmp/* | sort -hr | head -n 10
  ```
* **Mitigación:**
  1. Limpiar logs antiguos de journald: `sudo journalctl --vacuum-time=3d`
  2. Purgar copias de seguridad obsoletas: `sudo find /var/backups/servicedesk -name "*.dump" -mtime +7 -delete`
  3. Eliminar paquetes en caché: `sudo apt-get clean`

---

## 6. Procedimientos de Copia de Seguridad y Recuperación ante Desastres (DRP)

### 6.1 Política de Copias y RPO
- **Herramienta:** `pg_dump` con formato custom comprimido (`-Fc`).
- **Ubicación:** `/var/backups/servicedesk/`
- **Frecuencia:** Ejecución diaria automática a las 02:00 UTC gestionada por `servicedesk-backup.timer`.
- **Retención:** 7 días (rotación automática).
- **RPO Nominal:** 24 horas (máxima pérdida de datos admisible en caso de catástrofe total).

### 6.2 Ejecución de Backup Manual Inmediato
```bash
/opt/servicedesk/scripts/backup.sh
```

### 6.3 Procedimiento de Restauración y RTO
- **Herramienta:** `pg_restore` con flags `--clean --if-exists --no-owner --no-privileges` y verificación previa SHA-256.
- **RTO Real Medido:** **0,922 segundos** (`0,536 s` de `pg_restore`, 0 advertencias, menos de 1 segundo de indisponibilidad).
- **Instrucción de Restauración:**
  ```bash
  # Restaurar la copia más reciente disponible
  sudo /opt/servicedesk/scripts/restore.sh

  # O especificar un archivo de volcado concreto:
  sudo /opt/servicedesk/scripts/restore.sh /var/backups/servicedesk/servicedesk_YYYYMMDD_HHMMSS.dump
  ```
- **Verificación Post-Restauración:**
  ```bash
  sudo -u servicedesk PGPASSFILE=/etc/servicedesk/pgpass psql -h 127.0.0.1 -U servicedesk_user -d servicedesk -c "SELECT count(*) FROM incidents;"
  curl -k https://127.0.0.1/health
  ```

---

## 7. Contactos y Protocolo de Escalado

| Rol | Responsable | Contacto | Nivel de Soporte |
|---|---|---|---|
| **Administrador de Sistemas** | Nicolás Iglesias García (`uo288336`) | `uo288336@uniovi.es` | L1 / L2 (Operación y Guardia) |
| **Coordinación Docente** | Área de Ingeniería Telemática | Campus de los Catalanes, Uniovi | L3 (Arquitectura) |
