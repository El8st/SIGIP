const API_URL = window.location.hostname === "127.0.0.1" || window.location.hostname === "localhost"
  ? "https://sigip-production.up.railway.app"
  : "https://TU-BACKEND-SIGIP.onrender.com";

// Registro de Service Worker para PWA (instalable en navegador y celular)
if ("serviceWorker" in navigator) {
  window.addEventListener("load", () => {
    navigator.serviceWorker.register("./sw.js").catch(() => {});
  });
}

// Botón de instalación de PWA
let deferredPrompt = null;
window.addEventListener("beforeinstallprompt", (e) => {
  e.preventDefault();
  deferredPrompt = e;
  const btnInstalar = document.getElementById("btnInstalarApp");
  if (btnInstalar) btnInstalar.classList.remove("d-none");
});

document.addEventListener("click", async (e) => {
  if (e.target && e.target.id === "btnInstalarApp" && deferredPrompt) {
    deferredPrompt.prompt();
    await deferredPrompt.userChoice;
    deferredPrompt = null;
    e.target.classList.add("d-none");
  }
});

function getToken() {
  return localStorage.getItem("sigip_token");
}

function getUsuario() {
  const raw = localStorage.getItem("sigip_usuario");
  return raw ? JSON.parse(raw) : null;
}

function mostrarAlerta(idElemento, mensaje, tipo = "info") {
  const el = document.getElementById(idElemento);
  if (!el) return;
  el.className = `alert alert-${tipo} py-2 small`;
  el.textContent = mensaje;
  el.classList.remove("d-none");
}

async function apiFetch(endpoint, options = {}) {
  const headers = options.headers ? { ...options.headers } : {};
  const token = getToken();
  if (token) headers["Authorization"] = `Bearer ${token}`;

  if (!(options.body instanceof FormData) && !headers["Content-Type"]) {
    headers["Content-Type"] = "application/json";
  }

  const res = await fetch(`${API_URL}${endpoint}`, { ...options, headers });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.error || `Error HTTP ${res.status}`);
  }
  return data;
}

// --- LÓGICA DE LOGIN (index.html) ---
const formLogin = document.getElementById("formLogin");
if (formLogin) {
  if (getToken() && getUsuario()) {
    window.location.href = "./dashboard.html";
  }

  formLogin.addEventListener("submit", async (e) => {
    e.preventDefault();
    const correo = document.getElementById("correo").value.trim();
    const password = document.getElementById("password").value;

    try {
      const data = await apiFetch("/api/auth/login", {
        method: "POST",
        body: JSON.stringify({ correo, password })
      });
      localStorage.setItem("sigip_token", data.access_token);
      localStorage.setItem("sigip_usuario", JSON.stringify(data.usuario));
      window.location.href = "./dashboard.html";
    } catch (err) {
      mostrarAlerta("alertaLogin", err.message, "danger");
    }
  });

  const btnSeed = document.getElementById("btnSeed");
  if (btnSeed) {
    btnSeed.addEventListener("click", async () => {
      try {
        const res = await apiFetch("/api/auth/seed", { method: "POST" });
        mostrarAlerta("alertaInfo", res.mensaje || "Usuarios verificados/creados.", "info");
      } catch (err) {
        mostrarAlerta("alertaLogin", err.message, "danger");
      }
    });
  }
}

// --- LÓGICA DE PANEL (dashboard.html) ---
const badgeUsuario = document.getElementById("badgeUsuario");
if (badgeUsuario) {
  const usuario = getUsuario();
  const token = getToken();
  if (!token || !usuario) {
    window.location.href = "./index.html";
  } else {
    const rol = usuario.rol?.nombre || usuario.rol || "USUARIO";
    badgeUsuario.textContent = `${usuario.nombre} (${rol})`;

    document.getElementById("btnLogout").addEventListener("click", () => {
      localStorage.removeItem("sigip_token");
      localStorage.removeItem("sigip_usuario");
      window.location.href = "./index.html";
    });

    if (rol === "ADMIN") {
      document.getElementById("vistaAdmin").classList.remove("d-none");
      cargarUsuariosAdmin();
      configurarFormUsuario();
    } else if (rol === "RRHH") {
      document.getElementById("vistaRRHH").classList.remove("d-none");
      cargarAspirantesRRHH();
      configurarFormAspirante();
    } else if (rol === "SEGURIDAD") {
      document.getElementById("vistaSeguridad").classList.remove("d-none");
      cargarSeguridad();
      configurarFormAntecedentes();
    }
  }
}

// --- ADMIN ---
async function cargarUsuariosAdmin() {
  try {
    const lista = await apiFetch("/api/auth/usuarios");
    const tbody = document.getElementById("tablaUsuarios");
    tbody.innerHTML = lista.map(u => `
      <tr>
        <td>${u.nombre}</td>
        <td>${u.correo}</td>
        <td><span class="badge bg-secondary">${u.rol?.nombre || u.rol || ""}</span></td>
      </tr>
    `).join("");
  } catch (err) {
    mostrarAlerta("alertaGlobal", err.message, "danger");
  }
}

function configurarFormUsuario() {
  document.getElementById("formCrearUsuario").addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      await apiFetch("/api/auth/usuarios", {
        method: "POST",
        body: JSON.stringify({
          nombre: document.getElementById("uNombre").value.trim(),
          correo: document.getElementById("uCorreo").value.trim(),
          password: document.getElementById("uPassword").value,
          rol: document.getElementById("uRol").value
        })
      });
      e.target.reset();
      mostrarAlerta("alertaGlobal", "Usuario creado correctamente.", "success");
      cargarUsuariosAdmin();
    } catch (err) {
      mostrarAlerta("alertaGlobal", err.message, "danger");
    }
  });
}

// --- RR. HH. ---
let aspiranteActualId = null;
let preguntasCache = [];
let puntajesSeleccionados = {};

function formatearEstadoRRHH(aspirante) {
  const estado = aspirante.estado || "";
  const seg = aspirante.estudio_seguridad;

  if (estado === "ENVIADO_JEFE" || estado === "NOTIFICADO_JEFE") {
    return { texto: "Consolidado enviado a Jefatura", clase: "bg-success" };
  }
  if (seg) {
    if (seg.aprobado) {
      return { texto: "Apto — Listo para enviar a Jefatura", clase: "bg-success" };
    }
    return { texto: "No continúa — Rechazado por Seguridad", clase: "bg-danger" };
  }
  if (estado === "PENDIENTE_PRUEBA") {
    return { texto: "Pendiente de prueba técnica", clase: "bg-warning text-dark" };
  }
  if (estado === "APLICA_TECNICAMENTE") {
    return { texto: "Continúa en proceso (En Seguridad)", clase: "bg-primary" };
  }
  return { texto: "No aplica — No continúa en el proceso", clase: "bg-danger" };
}

async function cargarAspirantesRRHH() {
  try {
    const lista = await apiFetch("/api/rrhh/aspirantes");
    const tbody = document.getElementById("tablaAspirantes");
    tbody.innerHTML = lista.map(a => {
      const seg = a.estudio_seguridad;
      const esPendiente = a.estado === "PENDIENTE_PRUEBA";
      const est = formatearEstadoRRHH(a);

      const infoSeg = seg
        ? `<div class="mt-1">
             <span class="badge ${seg.aprobado ? "bg-success" : "bg-danger"}">
               Seguridad: ${seg.aprobado ? "Aprobado" : "No aprobado"}
             </span>
             <div class="small text-muted-custom mt-1">
               <strong>Msg Seguridad:</strong> ${seg.observaciones || "Sin observaciones"}
             </div>
           </div>`
        : "";

      return `
        <tr>
          <td><strong>${a.nombre_completo}</strong><br><small class="text-muted-custom">${a.documento}</small></td>
          <td>${a.cargo_postulado}<br><small class="text-muted-custom">${a.area_solicitante}</small></td>
          <td><strong>${a.puntaje_total ?? 0}</strong></td>
          <td>
            <span class="badge ${est.clase}">${est.texto}</span>
            ${infoSeg}
          </td>
          <td>
            <div class="d-flex flex-column gap-1">
              ${esPendiente ? `
                <button class="btn btn-sm btn-sigip" onclick="abrirCalificacion(${a.id}, '${a.nombre_completo.replace(/'/g, "\\'")}')">
                  Calificar prueba
                </button>
              ` : `
                <span class="badge bg-light text-secondary border py-2">Calificación cerrada</span>
              `}
              ${seg && seg.tiene_evidencia ? `
                <button class="btn btn-sm btn-outline-primary" onclick="verEvidencia(${a.id})">
                  Ver evidencia
                </button>
              ` : ""}
            </div>
          </td>
        </tr>
      `;
    }).join("");

    // Renderizar sección de consolidado para envío al Jefe de Área
    const contJefe = document.getElementById("listaConsolidadoJefe");
    const conRespuestaSeg = lista.filter(a => a.estudio_seguridad);

    if (conRespuestaSeg.length === 0) {
      contJefe.innerHTML = `<p class="small text-muted-custom mb-0">Aún no hay aspirantes con respuesta de Seguridad listos para enviar a jefatura.</p>`;
    } else {
      contJefe.innerHTML = conRespuestaSeg.map(a => {
        const seg = a.estudio_seguridad;
        const yaEnviado = a.estado === "ENVIADO_JEFE" || a.estado === "NOTIFICADO_JEFE" || seg.correo_enviado_jefe;
        return `
          <div class="border rounded-3 p-3 mb-2 bg-light">
            <div class="d-flex justify-content-between align-items-start flex-wrap gap-2">
              <div>
                <strong>${a.nombre_completo}</strong> — <span class="small">${a.cargo_postulado} (${a.area_solicitante})</span>
                <div class="small mt-1">
                  <strong>Puntaje técnico:</strong> ${a.puntaje_total} pts |
                  <strong>Antecedentes:</strong> ${seg.aprobado ? "Aprobado" : "No aprobado"}
                </div>
                <div class="small text-muted-custom">
                  <strong>Mensaje de Seguridad:</strong> ${seg.observaciones || "Sin observaciones"}
                </div>
                <div class="small text-muted-custom">
                  <strong>Destinatario Jefe de Área:</strong> ${a.correo_jefe_area}
                </div>
              </div>
              <div class="d-flex flex-column gap-1">
                ${seg.tiene_evidencia ? `
                  <button class="btn btn-sm btn-outline-secondary" onclick="verEvidencia(${a.id})">
                    Abrir adjunto seguridad
                  </button>
                ` : ""}
                <button class="btn btn-sm ${yaEnviado ? "btn-success" : "btn-turquesa"}"
                  onclick="notificarJefeArea(${a.id})">
                  ${yaEnviado ? "Reenviar correo al Jefe" : "Enviar informe al Jefe"}
                </button>
              </div>
            </div>
          </div>
        `;
      }).join("");
    }
  } catch (err) {
    mostrarAlerta("alertaGlobal", err.message, "danger");
  }
}

function configurarFormAspirante() {
  document.getElementById("formAspirante").addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      await apiFetch("/api/rrhh/aspirantes", {
        method: "POST",
        body: JSON.stringify({
          nombre_completo: document.getElementById("aspNombre").value.trim(),
          documento: document.getElementById("aspDocumento").value.trim(),
          correo_aspirante: document.getElementById("aspCorreo").value.trim() || null,
          cargo_postulado: document.getElementById("aspCargo").value.trim(),
          area_solicitante: document.getElementById("aspArea").value.trim(),
          correo_jefe_area: document.getElementById("aspCorreoJefe").value.trim()
        })
      });
      e.target.reset();
      mostrarAlerta("alertaGlobal", "Aspirante registrado.", "success");
      cargarAspirantesRRHH();
    } catch (err) {
      mostrarAlerta("alertaGlobal", err.message, "danger");
    }
  });
}

window.abrirCalificacion = async function(aspiranteId, nombre) {
  aspiranteActualId = aspiranteId;
  puntajesSeleccionados = {};
  const panel = document.getElementById("panelCalificacion");
  const cont = document.getElementById("listaPreguntas");
  document.getElementById("tituloCalificacion").textContent = `Calificar prueba: ${nombre}`;
  cont.innerHTML = `<p class="small text-muted-custom py-3 mb-0">Cargando banco de preguntas...</p>`;
  panel.classList.remove("d-none");

  try {
    preguntasCache = await apiFetch("/api/rrhh/preguntas");
    const categorias = [...new Set(preguntasCache.map(p => p.categoria))];
    const selectCat = document.getElementById("filtroCategoria");
    selectCat.innerHTML = `<option value="">Todas las categorías (${preguntasCache.length})</option>` +
      categorias.map(c => `<option value="${c}">${c}</option>`).join("");
    selectCat.onchange = renderPreguntas;
    renderPreguntas();
    panel.scrollIntoView({ behavior: "smooth", block: "nearest" });
  } catch (err) {
    cont.innerHTML = `<p class="small text-danger py-2 mb-0">${err.message}</p>`;
  }
};

function renderPreguntas() {
  const cat = document.getElementById("filtroCategoria").value;
  const filtradas = cat ? preguntasCache.filter(p => p.categoria === cat) : preguntasCache;
  const cont = document.getElementById("listaPreguntas");

  if (!filtradas || filtradas.length === 0) {
    cont.innerHTML = `<p class="small text-muted-custom py-3 mb-0">No hay preguntas disponibles en esta categoría.</p>`;
    return;
  }

  const respondidas = Object.keys(puntajesSeleccionados).length;
  const totalBanco = preguntasCache.length || respondidas;
  const sumaActual = Object.values(puntajesSeleccionados).reduce((acc, v) => acc + v, 0);
  const porcentajeActual = totalBanco > 0 ? Math.round((sumaActual / totalBanco) * 100) : 0;

  const barraResumen = `
    <div class="bg-light border rounded-2 px-3 py-2 my-2 d-flex justify-content-between align-items-center flex-wrap gap-2 small">
      <span><strong>Progreso:</strong> ${respondidas} de ${totalBanco} pregunta(s) | <strong>Puntaje:</strong> ${sumaActual} pts</span>
      <span class="badge ${porcentajeActual >= 60 ? "bg-success" : "bg-secondary"}">
        Rendimiento actual: ${porcentajeActual}% (Mínimo requerido: 60%)
      </span>
    </div>
  `;

  cont.innerHTML = barraResumen + filtradas.map((p, idx) => {
    const val = puntajesSeleccionados[p.id];
    const textoPregunta = p.enunciado || p.pregunta || p.texto || `Pregunta #${p.id}`;
    return `
      <div class="pregunta-item d-flex justify-content-between align-items-start gap-3">
        <div>
          <span class="badge bg-light text-dark border me-1">${idx + 1}. ${p.categoria}</span>
          <span class="small text-dark">${textoPregunta}</span>
        </div>
        <div class="btn-group btn-group-sm flex-shrink-0">
          ${[1, 0.5, 0].map(pts => `
            <button type="button"
              class="btn ${val === pts ? "btn-sigip" : "btn-outline-secondary"}"
              onclick="seleccionarPuntaje(${p.id}, ${pts})">${pts}</button>
          `).join("")}
        </div>
      </div>
    `;
  }).join("");
}

window.seleccionarPuntaje = function(preguntaId, pts) {
  puntajesSeleccionados[preguntaId] = pts;
  renderPreguntas();
};

document.getElementById("btnCancelarCalificacion")?.addEventListener("click", () => {
  document.getElementById("panelCalificacion").classList.add("d-none");
});

document.getElementById("btnGuardarCalificacion")?.addEventListener("click", async () => {
  const respuestas = Object.entries(puntajesSeleccionados).map(([pregunta_id, puntaje]) => ({
    pregunta_id: Number(pregunta_id),
    puntaje
  }));
  if (respuestas.length === 0) {
    mostrarAlerta("alertaGlobal", "Califica al menos una pregunta antes de guardar.", "warning");
    return;
  }

  try {
    const res = await apiFetch(`/api/rrhh/aspirantes/${aspiranteActualId}/calificar`, {
      method: "POST",
      body: JSON.stringify({ respuestas })
    });
    const paso = res.aplica ?? (res.porcentaje >= 60);
    const tipoAlerta = paso ? "success" : "info";
    const textoDecision = res.decision || (
      paso
        ? "Continúa en el proceso (Perfil técnico favorable ≥ 60%)"
        : "No continúa en el proceso (Puntaje inferior al 60% requerido)"
    );
    mostrarAlerta("alertaGlobal", `Resultado registrado: ${textoDecision} (${res.porcentaje}%).`, tipoAlerta);
    document.getElementById("panelCalificacion").classList.add("d-none");
    cargarAspirantesRRHH();
  } catch (err) {
    mostrarAlerta("alertaGlobal", err.message, "danger");
  }
});

window.verEvidencia = async function(aspiranteId) {
  try {
    const res = await fetch(`${API_URL}/api/rrhh/aspirantes/${aspiranteId}/evidencia`, {
      headers: { Authorization: `Bearer ${getToken()}` }
    });
    if (!res.ok) throw new Error("No se pudo abrir el archivo adjunto.");
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    window.open(url, "_blank");
  } catch (err) {
    mostrarAlerta("alertaGlobal", err.message, "danger");
  }
};

window.notificarJefeArea = async function(aspiranteId) {
  try {
    const res = await apiFetch(`/api/rrhh/aspirantes/${aspiranteId}/notificar-jefe`, {
      method: "POST"
    });
    mostrarAlerta("alertaGlobal", res.mensaje, "success");
    cargarAspirantesRRHH();
  } catch (err) {
    mostrarAlerta("alertaGlobal", err.message, "danger");
  }
};

// --- SEGURIDAD ---
let aspiranteSegId = null;

async function cargarSeguridad() {
  try {
    const [pendientes, aprobados] = await Promise.all([
      apiFetch("/api/seguridad/pendientes"),
      apiFetch("/api/seguridad/aprobados")
    ]);

    document.getElementById("tablaPendientesSeg").innerHTML = pendientes.map(a => `
      <tr>
        <td>${a.nombre_completo}</td>
        <td>${a.cargo_postulado}</td>
        <td>${a.puntaje_total}</td>
        <td><small>${a.correo_jefe_area}</small></td>
        <td>
          <button class="btn btn-sm btn-turquesa" onclick="prepararValidacion(${a.id}, '${a.nombre_completo.replace(/'/g, "\\'")}', '${a.correo_jefe_area}')">
            Validar
          </button>
        </td>
      </tr>
    `).join("") || `<tr><td colspan="5" class="text-muted-custom small">Sin pendientes.</td></tr>`;

    document.getElementById("tablaAprobadosSeg").innerHTML = aprobados.map(a => `
      <tr>
        <td>${a.nombre_completo}</td>
        <td><span class="badge bg-success">${a.estado}</span></td>
        <td>${a.estudio?.correo_enviado_jefe ? "Notificado al jefe" : "Devuelto a RR. HH."}</td>
      </tr>
    `).join("") || `<tr><td colspan="3" class="text-muted-custom small">Sin registros procesados.</td></tr>`;
  } catch (err) {
    mostrarAlerta("alertaGlobal", err.message, "danger");
  }
}

window.prepararValidacion = function(id, nombre, correoJefe) {
  aspiranteSegId = id;
  document.getElementById("panelValidarAntecedentes").classList.remove("d-none");
  document.getElementById("tituloValidar").textContent = `Validar: ${nombre}`;
  document.getElementById("subtituloValidar").textContent = `Jefe de área asociado: ${correoJefe}`;
};

function configurarFormAntecedentes() {
  document.getElementById("formAntecedentes").addEventListener("submit", async (e) => {
    e.preventDefault();
    if (!aspiranteSegId) return;

    const formData = new FormData();
    formData.append("aprobado", document.getElementById("segAprobado").value);
    formData.append("observaciones", document.getElementById("segObservaciones").value);
    const archivo = document.getElementById("segEvidencia").files[0];
    if (archivo) formData.append("evidencia", archivo);

    try {
      const res = await apiFetch(`/api/seguridad/aspirantes/${aspiranteSegId}/validar`, {
        method: "POST",
        body: formData
      });
      e.target.reset();
      document.getElementById("panelValidarAntecedentes").classList.add("d-none");
      mostrarAlerta("alertaGlobal", res.mensaje || "Validación registrada y devuelta a RR. HH.", "success");
      cargarSeguridad();
    } catch (err) {
      mostrarAlerta("alertaGlobal", err.message, "danger");
    }
  });
}
