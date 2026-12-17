#!/usr/bin/env bash
# ==============================================================================
# Script de Comprobación de Salud Integral (Health Check) - ServiceDesk
# Verifica servicios systemd, endpoint HTTPS /health y uso de disco.
# ==============================================================================

set -u

SERVICES=(
    nginx
    postgresql
    servicedesk-api
    prometheus
    prometheus-node-exporter
    prometheus-alertmanager
    grafana-server
    servicedesk-webhook
    prometheus-blackbox-exporter
    prometheus-postgres-exporter
    prometheus-nginx-exporter
    servicedesk-backup.timer
)

FAIL=0
echo "=== HEALTH CHECK SERVICEDESK ($(date '+%Y-%m-%d %H:%M:%S')) ==="

for svc in "${SERVICES[@]}"; do
    state=$(systemctl is-active "${svc}" 2>/dev/null || true)
    if [ "${state}" = "active" ]; then
        printf "  [OK]   %-32s %s\n" "${svc}" "${state}"
    else
        printf "  [FAIL] %-32s %s\n" "${svc}" "${state}"
        FAIL=1
    fi
done

echo "--- Endpoint HTTPS /health ---"
HTTP_CODE=$(curl -sk -o /tmp/sd_health.json -w "%{http_code}" https://127.0.0.1/health || echo "000")
BODY=$(cat /tmp/sd_health.json 2>/dev/null || true)
rm -f /tmp/sd_health.json
echo "  HTTP ${HTTP_CODE}: ${BODY}"
if [ "${HTTP_CODE}" != "200" ]; then
    FAIL=1
fi

echo "--- Uso de disco raíz ---"
DISK_PCT=$(df --output=pcent / | tail -n1 | tr -dc '0-9')
echo "  Uso /: ${DISK_PCT}%"
if [ "${DISK_PCT:-0}" -ge 85 ]; then
    echo "  [WARN] Disco por encima del 85%"
    FAIL=1
fi

exit "${FAIL}"
