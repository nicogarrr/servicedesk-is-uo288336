// Lógica Frontend para ServiceDesk
// Conexión asíncrona vía fetch a la API REST

let currentIncidentId = null;

document.addEventListener("DOMContentLoaded", () => {
    checkHealth();
    loadIncidents();

    // Eventos de filtros y actualización
    document.getElementById("filterStatus").addEventListener("change", loadIncidents);
    document.getElementById("filterPriority").addEventListener("change", loadIncidents);
    document.getElementById("btnRefresh").addEventListener("click", () => {
        checkHealth();
        loadIncidents();
    });

    // Modales
    setupModals();

    // Formulario de creación
    document.getElementById("createIncidentForm").addEventListener("submit", handleCreateIncident);

    // Acciones de detalle
    document.getElementById("btnUpdateStatus").addEventListener("click", handleUpdateStatus);
    document.getElementById("btnDeleteIncident").addEventListener("click", handleDeleteIncident);
    document.getElementById("addCommentForm").addEventListener("submit", handleAddComment);

    // Polling periódico de salud cada 15 segundos
    setInterval(checkHealth, 15000);
});

// Comprobar salud del servicio
async function checkHealth() {
    const dot = document.getElementById("healthDot");
    const text = document.getElementById("healthText");

    try {
        const res = await fetch("/health");
        if (res.ok) {
            const data = await res.json();
            dot.className = "status-dot dot-online";
            text.innerHTML = `Servicio Operativo &bull; Base de Datos: <span style="color:#16a34a; font-weight:700;">OK</span>`;
        } else {
            dot.className = "status-dot dot-offline";
            text.innerHTML = `Servicio Degradado (HTTP ${res.status})`;
        }
    } catch (e) {
        dot.className = "status-dot dot-offline";
        text.innerHTML = `Servicio Inaccesible / Caído`;
    }
}

// Cargar lista de incidencias
async function loadIncidents() {
    const listEl = document.getElementById("incidentsList");
    const loadingEl = document.getElementById("loadingIndicator");
    const statusVal = document.getElementById("filterStatus").value;
    const priorityVal = document.getElementById("filterPriority").value;

    loadingEl.style.display = "block";
    listEl.innerHTML = "";

    let url = "/api/incidents?";
    const params = new URLSearchParams();
    if (statusVal) params.append("status", statusVal);
    if (priorityVal) params.append("priority", priorityVal);
    url += params.toString();

    try {
        const res = await fetch(url);
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const incidents = await res.json();

        loadingEl.style.display = "none";
        renderStats(incidents);

        if (incidents.length === 0) {
            listEl.innerHTML = `<div class="loading">No se encontraron incidencias con los filtros seleccionados.</div>`;
            return;
        }

        incidents.forEach(inc => {
            const card = document.createElement("div");
            card.className = "incident-card";
            const normStatus = inc.status.replace(" ", "_");

            const dateStr = new Date(inc.created_at).toLocaleString("es-ES", {
                day: "2-digit", month: "2-digit", year: "numeric", hour: "2-digit", minute: "2-digit"
            });

            card.innerHTML = `
                <div>
                    <div class="incident-card-header">
                        <span class="badge-id">#${inc.id}</span>
                        <div class="incident-badges">
                            <span class="pill-priority priority-${inc.priority}">${inc.priority}</span>
                            <span class="pill-status status-${normStatus}">${inc.status}</span>
                        </div>
                    </div>
                    <h3 class="incident-title">${escapeHtml(inc.title)}</h3>
                    <p class="incident-desc">${escapeHtml(inc.description)}</p>
                </div>
                <div class="incident-footer">
                    <span>💬 ${inc.comments_count || 0} comentarios</span>
                    <span>${dateStr}</span>
                </div>
            `;
            card.addEventListener("click", () => openDetailModal(inc.id));
            listEl.appendChild(card);
        });
    } catch (e) {
        loadingEl.style.display = "none";
        listEl.innerHTML = `<div class="loading" style="color:#ef4444;">Error al cargar incidencias: ${e.message}</div>`;
    }
}

// Actualizar contadores de estadísticas
function renderStats(incidents) {
    let open = 0, progress = 0, resolved = 0;
    incidents.forEach(i => {
        if (i.status === "Abierta") open++;
        else if (i.status === "En progreso") progress++;
        else if (i.status === "Resuelta" || i.status === "Cerrada") resolved++;
    });

    document.getElementById("statTotal").textContent = incidents.length;
    document.getElementById("statOpen").textContent = open;
    document.getElementById("statProgress").textContent = progress;
    document.getElementById("statResolved").textContent = resolved;
}

// Configurar Modales
function setupModals() {
    const createModal = document.getElementById("createModal");
    const detailModal = document.getElementById("detailModal");

    document.getElementById("btnOpenCreateModal").addEventListener("click", () => {
        createModal.style.display = "flex";
    });
    document.getElementById("btnCloseCreateModal").addEventListener("click", () => {
        createModal.style.display = "none";
    });
    document.getElementById("btnCancelCreate").addEventListener("click", () => {
        createModal.style.display = "none";
    });

    document.getElementById("btnCloseDetailModal").addEventListener("click", () => {
        detailModal.style.display = "none";
        currentIncidentId = null;
    });

    window.addEventListener("click", (e) => {
        if (e.target === createModal) createModal.style.display = "none";
        if (e.target === detailModal) detailModal.style.display = "none";
    });
}

// Crear Incidencia
async function handleCreateIncident(e) {
    e.preventDefault();
    const title = document.getElementById("incTitle").value.trim();
    const description = document.getElementById("incDesc").value.trim();
    const priority = document.getElementById("incPriority").value;
    const status = document.getElementById("incStatus").value;

    try {
        const res = await fetch("/api/incidents", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ title, description, priority, status })
        });

        if (!res.ok) {
            const err = await res.json();
            throw new Error(err.detail || `HTTP ${res.status}`);
        }

        document.getElementById("createIncidentForm").reset();
        document.getElementById("createModal").style.display = "none";
        loadIncidents();
    } catch (err) {
        alert("Error al crear incidencia: " + err.message);
    }
}

// Abrir Detalle de Incidencia
async function openDetailModal(id) {
    currentIncidentId = id;
    const modal = document.getElementById("detailModal");

    try {
        const res = await fetch(`/api/incidents/${id}`);
        if (!res.ok) throw new Error("No se pudo cargar la incidencia");
        const inc = await res.json();

        document.getElementById("detailId").textContent = `#${inc.id}`;
        document.getElementById("detailTitle").textContent = inc.title;
        document.getElementById("detailDesc").textContent = inc.description;

        const pEl = document.getElementById("detailPriority");
        pEl.textContent = inc.priority;
        pEl.className = `pill-priority priority-${inc.priority}`;

        const sEl = document.getElementById("detailStatus");
        sEl.textContent = inc.status;
        const normStatus = inc.status.replace(" ", "_");
        sEl.className = `pill-status status-${normStatus}`;

        document.getElementById("quickStatus").value = inc.status;

        const dateStr = new Date(inc.created_at).toLocaleString("es-ES", {
            day: "2-digit", month: "2-digit", year: "numeric", hour: "2-digit", minute: "2-digit"
        });
        document.getElementById("detailDate").textContent = `Creada el ${dateStr}`;

        renderComments(inc.comments || []);
        modal.style.display = "flex";
    } catch (e) {
        alert(e.message);
    }
}

// Renderizar Comentarios
function renderComments(comments) {
    const list = document.getElementById("commentsList");
    document.getElementById("commentsCount").textContent = comments.length;
    list.innerHTML = "";

    if (comments.length === 0) {
        list.innerHTML = `<p style="color:var(--text-muted); font-size:0.85rem;">No hay comentarios registrados para esta incidencia.</p>`;
        return;
    }

    comments.forEach(c => {
        const cDate = new Date(c.created_at).toLocaleString("es-ES", {
            day: "2-digit", month: "2-digit", year: "numeric", hour: "2-digit", minute: "2-digit"
        });
        const card = document.createElement("div");
        card.className = "comment-card";
        card.innerHTML = `
            <div class="comment-header">
                <span>👤 ${escapeHtml(c.user_name || "Técnico")}</span>
                <span>${cDate}</span>
            </div>
            <div class="comment-body">${escapeHtml(c.comment)}</div>
        `;
        list.appendChild(card);
    });
}

// Añadir Comentario
async function handleAddComment(e) {
    e.preventDefault();
    if (!currentIncidentId) return;

    const textEl = document.getElementById("commentText");
    const comment = textEl.value.trim();
    if (!comment) return;

    try {
        const res = await fetch(`/api/incidents/${currentIncidentId}/comments`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ comment, user_id: 1 })
        });

        if (!res.ok) throw new Error("Error al publicar comentario");
        textEl.value = "";
        openDetailModal(currentIncidentId);
    } catch (err) {
        alert(err.message);
    }
}

// Actualizar Estado
async function handleUpdateStatus() {
    if (!currentIncidentId) return;
    const newStatus = document.getElementById("quickStatus").value;

    try {
        const res = await fetch(`/api/incidents/${currentIncidentId}`, {
            method: "PUT",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ status: newStatus })
        });

        if (!res.ok) throw new Error("No se pudo actualizar el estado");
        openDetailModal(currentIncidentId);
        loadIncidents();
    } catch (err) {
        alert(err.message);
    }
}

// Eliminar Incidencia
async function handleDeleteIncident() {
    if (!currentIncidentId) return;
    if (!confirm(`¿Estás seguro de que deseas eliminar permanentemente la incidencia #${currentIncidentId}?`)) return;

    try {
        const res = await fetch(`/api/incidents/${currentIncidentId}`, {
            method: "DELETE"
        });

        if (!res.ok && res.status !== 204) throw new Error("Error al eliminar");
        document.getElementById("detailModal").style.display = "none";
        currentIncidentId = null;
        loadIncidents();
    } catch (err) {
        alert(err.message);
    }
}

function escapeHtml(text) {
    if (!text) return "";
    return text
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");
}
