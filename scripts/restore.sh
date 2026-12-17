#!/usr/bin/env bash
# ==============================================================================
# Script de Restauración de Base de Datos - ServiceDesk PostgreSQL
# Práctica Individual - Ingeniería de Servicios - Universidad de Oviedo
# Autor: Nicolás Iglesias García (uo288336)
# Uso: ./restore.sh [ruta_al_archivo.dump]  (si se omite, usa la última copia)
# ==============================================================================

set -euo pipefail

BACKUP_DIR="/var/backups/servicedesk"
LOG_FILE="/var/log/servicedesk_restore.log"

DB_NAME="servicedesk"
DB_USER="servicedesk_user"
DB_HOST="127.0.0.1"
export PGPASSFILE="${PGPASSFILE:-/etc/servicedesk/pgpass}"

log() {
    local msg="[$(date +'%Y-%m-%d %H:%M:%S')] $1"
    echo "${msg}"
    echo "${msg}" >> "${LOG_FILE}"
}

if [ $# -ge 1 ]; then
    TARGET_DUMP="$1"
else
    TARGET_DUMP=$(ls -t "${BACKUP_DIR}"/servicedesk_*.dump 2>/dev/null | head -n 1 || true)
fi

if [ -z "${TARGET_DUMP}" ] || [ ! -f "${TARGET_DUMP}" ]; then
    log "ERROR: No se encontró ningún archivo de respaldo válido."
    exit 1
fi

if [ -f "${TARGET_DUMP}.sha256" ]; then
    if (cd "$(dirname "${TARGET_DUMP}")" && sha256sum -c "$(basename "${TARGET_DUMP}").sha256" --status); then
        log "INTEGRIDAD OK: Checksum SHA-256 verificado para ${TARGET_DUMP}"
    else
        log "ERROR: El checksum SHA-256 de ${TARGET_DUMP} no coincide."
        exit 1
    fi
fi

log "INICIO: Restaurando '${DB_NAME}' desde ${TARGET_DUMP}..."
START_TIME=$(date +%s%N)

pg_restore -h "${DB_HOST}" -U "${DB_USER}" -d "${DB_NAME}" \
    --clean --if-exists --no-owner --no-privileges \
    "${TARGET_DUMP}" 2>&1 | tee -a "${LOG_FILE}"

END_TIME=$(date +%s%N)
ELAPSED_MS=$(( (END_TIME - START_TIME) / 1000000 ))
ELAPSED_SEC=$(awk "BEGIN {printf \"%.3f\", ${ELAPSED_MS}/1000}")

log "FIN: Restauración completada."
log "TIEMPO pg_restore MEDIDO: ${ELAPSED_SEC} segundos (${ELAPSED_MS} ms)"
