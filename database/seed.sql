-- Datos iniciales de prueba para ServiceDesk
-- Asignatura: Ingeniería de Servicios (Práctica Individual 2026-2027)

-- Inserción de Usuarios
INSERT INTO users (name, email) VALUES
('Nicolás Iglesias García', 'uo288336@uniovi.es'),
('Administrador TI', 'admin.ti@servicedesk.local'),
('Técnico de Soporte', 'soporte@servicedesk.local'),
('Usuario Pruebas', 'usuario.demo@servicedesk.local')
ON CONFLICT (email) DO NOTHING;

-- Inserción de Incidencias iniciales
INSERT INTO incidents (title, description, priority, status) VALUES
('Fallo en el servicio de correo corporativo', 'Los usuarios no pueden autenticarse contra el servidor IMAP desde las 09:00.', 'Alta', 'En progreso'),
('Latencia elevada en la base de datos de producción', 'Las consultas sobre la tabla de transacciones tardan más de 5000ms.', 'Critica', 'Abierta'),
('Solicitud de ampliación de cuota en almacenamiento', 'El usuario solicita 50GB adicionales para el directorio de copias de seguridad.', 'Baja', 'Abierta'),
('Error 502 Bad Gateway intermitente en el portal de clientes', 'Nginx devuelve 502 de forma esporádica durante los picos de tráfico.', 'Alta', 'Resuelta'),
('Actualización de certificados SSL/TLS en frontend', 'El certificado wildcard expira en 15 días y requiere renovación inmediata.', 'Media', 'Resuelta')
ON CONFLICT DO NOTHING;

-- Inserción de Comentarios iniciales
INSERT INTO comments (incident_id, user_id, comment) VALUES
(1, 2, 'Se ha reiniciado el servicio saslauthd y verificado la conectividad LDAP.'),
(1, 3, 'El servicio vuelve a responder con normalidad en pruebas de laboratorio.'),
(2, 2, 'Identificado bloqueo por transacción larga en proceso batch nocturno.'),
(4, 3, 'Ajustados los buffers y keepalive en la configuración upstream de Nginx.')
ON CONFLICT DO NOTHING;
