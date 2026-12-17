#!/usr/bin/env python3
"""
Receptor de notificaciones de Alertmanager (Webhook) para ServiceDesk.
Registra las alertas en /var/log/servicedesk_alerts.log y las reenvía
como notificación push al canal móvil ntfy.sh configurado.
"""

import http.server
import json
import logging
import os
import urllib.request

LOG_FILE = os.environ.get("ALERTS_LOG_FILE", "/var/log/servicedesk_alerts.log")
NTFY_URL = os.environ.get("NTFY_URL", "https://ntfy.sh/servicedesk-uo288336-alerts")

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)


def send_ntfy_notification(status: str, alertname: str, severity: str, service: str, summary: str, description: str):
    if not NTFY_URL:
        return
    priority = "urgent" if (status == "FIRING" and severity == "CRITICAL") else ("high" if status == "FIRING" else "default")
    tags = "rotating_light" if status == "FIRING" else "white_check_mark"
    title = f"[{status}] {alertname} ({severity})"
    body = f"Servicio: {service}\n{summary}\n{description}".strip()
    try:
        req = urllib.request.Request(
            NTFY_URL,
            data=body.encode("utf-8"),
            headers={
                "Title": title,
                "Priority": priority,
                "Tags": tags,
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=5) as resp:
            logging.info("NTFY PUSH OK (%s) -> %s [%s]", resp.status, NTFY_URL, title)
    except Exception as exc:
        logging.warning("NTFY PUSH ERROR -> %s: %s", NTFY_URL, exc)


class AlertWebhookHandler(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length).decode("utf-8")

        try:
            payload = json.loads(body)
            alerts = payload.get("alerts", [])
            for alert in alerts:
                status = alert.get("status", "unknown").upper()
                labels = alert.get("labels", {})
                annotations = alert.get("annotations", {})
                alertname = labels.get("alertname", "Desconocida")
                severity = labels.get("severity", "info").upper()
                service = labels.get("service", "general")
                summary = annotations.get("summary", "Sin resumen")
                description = annotations.get("description", "Sin detalles")

                log_msg = (
                    f"NOTIFICACION ALERTMANAGER: [{status}] {alertname} | "
                    f"SEVERIDAD={severity} | SERVICIO={service} | "
                    f"RESUMEN='{summary}' | DETALLES='{description}'"
                )
                logging.info(log_msg)
                send_ntfy_notification(status, alertname, severity, service, summary, description)

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "received", "count": len(alerts)}).encode("utf-8"))
        except Exception as e:
            logging.error("Error procesando webhook de Alertmanager: %s", str(e))
            self.send_response(400)
            self.end_headers()

    def log_message(self, format, *args):
        return


if __name__ == "__main__":
    server_address = ("127.0.0.1", 5001)
    httpd = http.server.HTTPServer(server_address, AlertWebhookHandler)
    logging.info("Receptor Webhook de Alertmanager iniciado en http://127.0.0.1:5001/webhook (ntfy=%s)", NTFY_URL)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    httpd.server_close()
