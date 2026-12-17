#!/usr/bin/env bash
# ==============================================================================
# Script de Copia de Seguridad Automatizada - ServiceDesk PostgreSQL
# Práctica Individual - Ingeniería de Servicios - Universidad de Oviedo
# Autor: Nicolás Iglesias García (uo288336)
# ==============================================================================

set -euo pipefail

BACKUP_DIR="/var/backups/servicedesk"
LOG_FILE="/var/log/servicedesk_backup.log"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
BACKUP_FILE="${BACKUP_DIR}/servicedesk_${TIMESTAMP}.dump"
RETENTION_DAYS=7

DB_NAME="servicedesk"
DB_USER="servicedesk_user"
DB_HOST="127.0.0.1"
export PGPASSFILE="${PGPASSFILE:-/etc/servicedesk/pgpass}"

mkdir -p "${BACKUP_DIR}"

log() {
    local msg="[$(date +'%Y-%m-%d %H:%M:%S')] $1"
    echo "${msg}"
    echo "${msg}" >> "${LOG_FILE}"
}

log "INICIO: Ejecutando volcado consistente de la base de datos '${DB_NAME}'..."

if pg_dump -h "${DB_HOST}" -U "${DB_USER}" -Fc "${DB_NAME}" > "${BACKUP_FILE}"; then
    BACKUP_SIZE=$(du -h "${BACKUP_FILE}" | cut -f1)
    log "ÉXITO: Copia generada en ${BACKUP_FILE} (Tamaño: ${BACKUP_SIZE})"
else
    log "ERROR: Falló la ejecución de pg_dump"
    exit 1
fi

# Verificación de integridad de la copia (índice del archivo + suma SHA-256)
if pg_restore --list "${BACKUP_FILE}" > /dev/null 2>&1; then
    (cd "${BACKUP_DIR}" && sha256sum "$(basename "${BACKUP_FILE}")" > "$(basename "${BACKUP_FILE}").sha256")
    CHECKSUM=$(cut -d' ' -f1 "${BACKUP_FILE}.sha256")
    log "VERIFICACIÓN OK: pg_restore --list válido | SHA256=${CHECKSUM}"
else
    log "ERROR: La copia ${BACKUP_FILE} está corrupta o incompleta"
    exit 1
fi

# Política de rotación: eliminar copias y checksums anteriores a RETENTION_DAYS días
log "ROTACIÓN: Purgando copias anteriores a ${RETENTION_DAYS} días..."
find "${BACKUP_DIR}" -type f \( -name "servicedesk_*.dump" -o -name "servicedesk_*.dump.sha256" \) -mtime +${RETENTION_DAYS} -exec rm -f {} \; -print >> "${LOG_FILE}" || true

log "FIN: Proceso de copia de seguridad completado y verificado."
