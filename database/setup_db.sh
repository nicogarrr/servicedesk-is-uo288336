#!/bin/bash
# Script para inicializar la base de datos PostgreSQL de ServiceDesk
set -e

DB_NAME="${DB_NAME:-servicedesk}"
DB_USER="${DB_USER:-servicedesk_user}"
DB_PASS="${DB_PASS:?Debe definir la variable de entorno DB_PASS antes de ejecutar este script}"

echo "1. Creando usuario y base de datos PostgreSQL..."
sudo -u postgres psql << EOF
DO \$\$
BEGIN
   IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = '${DB_USER}') THEN
      CREATE ROLE ${DB_USER} WITH LOGIN PASSWORD '${DB_PASS}';
   END IF;
END
\$\$;

SELECT 'CREATE DATABASE ${DB_NAME} OWNER ${DB_USER}'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = '${DB_NAME}')\gexec

GRANT ALL PRIVILEGES ON DATABASE ${DB_NAME} TO ${DB_USER};
EOF

echo "2. Concediendo permisos sobre el esquema public..."
sudo -u postgres psql -d ${DB_NAME} << EOF
GRANT ALL ON SCHEMA public TO ${DB_USER};
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO ${DB_USER};
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO ${DB_USER};
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO ${DB_USER};
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO ${DB_USER};
EOF

echo "3. Ejecutando schema.sql y seed.sql..."
PGPASSWORD="${DB_PASS}" psql -h localhost -U ${DB_USER} -d ${DB_NAME} -f schema.sql
PGPASSWORD="${DB_PASS}" psql -h localhost -U ${DB_USER} -d ${DB_NAME} -f seed.sql

echo "4. Comprobando contenido de la base de datos..."
PGPASSWORD="${DB_PASS}" psql -h localhost -U ${DB_USER} -d ${DB_NAME} -c "SELECT count(*) AS total_incidencias FROM incidents;"

echo "Base de datos ${DB_NAME} inicializada con éxito."
