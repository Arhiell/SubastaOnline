// Manejo de login, registro, pujas y WebSocket.

// Utilidades
const ORIGIN = window.location.origin.startsWith("file")
  ? "http://127.0.0.1:8000"
  : window.location.origin;
const WS_SCHEME = window.location.protocol === "https:" ? "wss" : "ws";
const WS_HOST = window.location.host || "127.0.0.1:8000";

// LOGIN
const loginForm = document.getElementById("loginForm");
if (loginForm) {
  loginForm.addEventListener("submit", async (e) => {
    e.preventDefault();

    const user = document.getElementById("username").value.trim();
    const pass = document.getElementById("password").value.trim();
    try {
      const res = await fetch(`${ORIGIN}/api/token/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username: user, password: pass }),
      });
      if (!res.ok) {
        alert("Usuario o contraseña incorrectos");
        return;
      }
      const data = await res.json();
      if (data.access) {
        localStorage.setItem("token", data.access);
        localStorage.setItem("username", user);
        try { sessionStorage.setItem("token", data.access); } catch {}
        try { sessionStorage.setItem("username", user); } catch {}
        window.location.href = "/frontend/subasta.html";
      } else {
        alert("Credenciales incorrectas");
      }
    } catch (err) {
      alert("No se pudo conectar al servidor. Verifique que esté corriendo.");
    }
  });
}

// REGISTRO DE USUARIOS
const registerForm = document.getElementById("registerForm");
if (registerForm) {
  registerForm.addEventListener("submit", async (e) => {
    e.preventDefault();

    const user = document.getElementById("username").value.trim();
    const pass = document.getElementById("password").value.trim();

    try {
      const res = await fetch(`${ORIGIN}/api/register/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username: user, password: pass }),
      });
      const data = await res.json();
      if (res.status === 201) {
        // Auto-login inmediato y redirección a subastas
        const loginRes = await fetch(`${ORIGIN}/api/token/`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ username: user, password: pass }),
        });
        if (loginRes.ok) {
          const tokens = await loginRes.json();
          if (tokens && tokens.access) {
            localStorage.setItem("token", tokens.access);
            localStorage.setItem("username", user);
            try { sessionStorage.setItem("token", tokens.access); } catch {}
            try { sessionStorage.setItem("username", user); } catch {}
            window.location.href = "/frontend/subasta.html"; // lista de subastas
            return;
          }
        }
        // Fallback: si no se pudo loguear automáticamente, ir a login
        window.location.href = "/frontend/login.html";
      } else {
        alert(data.error || "No se pudo registrar");
      }
    } catch (err) {
      alert("No se pudo conectar al servidor. Verifique que esté corriendo.");
    }
  });
}

// SUBASTA + WEBSOCKET
const titulo = document.getElementById("titulo");
const precio = document.getElementById("precio");
const descripcion = document.getElementById("descripcion");
const precioBase = document.getElementById("precioBase");
const estado = document.getElementById("estado");
const creador = document.getElementById("creador");
const ganador = document.getElementById("ganador");
const timerEl = document.getElementById("timer");
const lista = document.getElementById("lista");
const listaCard = document.getElementById("listaCard");
const detalleCard = document.getElementById("detalleCard");
const bienLista = document.getElementById("bienvenida");
const bienDet = document.getElementById("bienvenidaDetalle");
const abandonBtn = document.getElementById("abandonBtn");
const pujaForm = document.getElementById("pujaForm");
const logoutListBtn = document.getElementById("logoutListBtn");
const logoutDetailBtn = document.getElementById("logoutDetailBtn");

function getQueryId() {
  const u = new URL(window.location.href);
  const id = u.searchParams.get("id");
  return id ? parseInt(id, 10) : null;
}

if (pujaForm) {
  let currentSubastaId = null;
  let ws = null;
  let pollingId = null;
  let retryDelay = 1000;
  let deadline = null;
  let countdownId = null;

  function updateCountdown() {
    if (!timerEl) return;
    if (!deadline) {
      timerEl.innerText = "-";
      return;
    }
    const ms = new Date(deadline).getTime() - Date.now();
    if (ms <= 0) {
      timerEl.innerText = "0s";
      estado && (estado.innerText = "Cerrada");
      const inputMonto = document.getElementById("monto");
      const btn = pujaForm.querySelector("button[type='submit']");
      if (inputMonto) inputMonto.disabled = true;
      if (btn) btn.disabled = true;
      return;
    }
    const s = Math.ceil(ms / 1000);
    timerEl.innerText = `${s}s`;
  }

  function startPolling() {
    if (pollingId) return;
    pollingId = setInterval(() => {
      fetch(`${ORIGIN}/api/subastas/${currentSubastaId}/`)
        .then((res) => res.json())
        .then((s) => {
          if (!s || !s.id) return;
          precio.innerText = "$" + s.precio_actual;
          if (ganador) ganador.innerText = s.ganador_username || "-";
          if (s.deadline) { deadline = s.deadline; updateCountdown(); }
        })
        .catch(() => {});
    }, 3000);
  }

  function stopPolling() {
    if (pollingId) {
      clearInterval(pollingId);
      pollingId = null;
    }
  }

  function connectWS() {
    const scheme = window.location.protocol === "https:" ? "wss" : "ws";
    ws = new WebSocket(
      `${WS_SCHEME}://${WS_HOST}/ws/subasta/${currentSubastaId}/`
    );
    ws.onopen = () => {
      stopPolling();
      retryDelay = 1000;
    };
    ws.onmessage = (e) => {
      const msg = JSON.parse(e.data);
      if (msg.precio_actual) {
        precio.innerText = "$" + msg.precio_actual;
      }
      if (ganador && msg.ganador) ganador.innerText = msg.ganador;
      if (msg.deadline) {
        deadline = msg.deadline;
        if (!countdownId) countdownId = setInterval(updateCountdown, 250);
        updateCountdown();
      }
      if (msg.cerrada) {
        estado && (estado.innerText = "Cerrada");
        if (ganador && msg.ganador) ganador.innerText = msg.ganador;
        deadline = new Date();
        updateCountdown();
        try {
          ws.close();
        } catch (e) {}
      }
    };
    ws.onclose = () => {
      startPolling();
      setTimeout(() => connectWS(), retryDelay);
      retryDelay = Math.min(retryDelay * 2, 10000);
    };
    ws.onerror = () => {
      try {
        ws.close();
      } catch (e) {}
    };
  }

  const paramId = getQueryId();
  if (!paramId) {
    detalleCard && (detalleCard.style.display = "none");
    listaCard && (listaCard.style.display = "block");
    async function loadWelcome() {
      const token = sessionStorage.getItem("token");
      if (!bienLista) return;
      if (token) {
        try {
          const res = await fetch(`${ORIGIN}/api/me/`, { headers: { Authorization: `Bearer ${token}` } });
          if (res.ok) {
            const data = await res.json();
            bienLista.innerText = data.username ? `Bienvenido, ${data.username}` : "";
            return;
          }
        } catch {}
      }
      const name = sessionStorage.getItem("username");
      bienLista.innerText = name ? `Bienvenido, ${name}` : "";
    }
    loadWelcome();
    function renderList() {
      fetch(`${ORIGIN}/api/subastas/`, { cache: 'no-store' })
        .then((res) => {
          if (!res.ok) throw new Error('Error al cargar subastas');
          return res.json();
        })
        .then((data) => {
          if (!Array.isArray(data) || data.length === 0) {
            if (lista)
              lista.innerHTML = `<div class="pill"><b>Sin subastas activas</b><span>-</span></div>`;
            return;
          }
          if (lista) {
            lista.innerHTML = data
              .map(
                (s) =>
                  `<div class="pill"><b>${s.titulo}</b><span>$${s.precio_actual}</span><br/><small>${s.ganador_username ? ('Ganando: ' + s.ganador_username) : ''}</small><br/><button class="btn" data-id="${s.id}">Ingresar</button></div>`
              )
              .join("");
            lista.querySelectorAll("button[data-id]").forEach((btn) => {
              btn.addEventListener("click", () => {
                const id = btn.getAttribute("data-id");
                window.location.href = `/frontend/subasta.html?id=${id}`;
              });
            });
          }
        })
        .catch(()=>{
          if (lista)
            lista.innerHTML = `<div class="pill"><b>No se pudo cargar subastas</b><span>Reintentando...</span></div>`;
        });
    }

    renderList();
    let listPollingId = setInterval(renderList, 3000);
    document.addEventListener('visibilitychange', ()=>{
      if (!document.hidden) renderList();
    });
    
  } else {
    async function loadWelcomeDet() {
      const token = sessionStorage.getItem("token");
      if (!bienDet) return;
      if (token) {
        try {
          const res = await fetch(`${ORIGIN}/api/me/`, { headers: { Authorization: `Bearer ${token}` } });
          if (res.ok) {
            const data = await res.json();
            bienDet.innerText = data.username ? `Bienvenido, ${data.username}` : "";
            return;
          }
        } catch {}
      }
      const name = sessionStorage.getItem("username");
      bienDet.innerText = name ? `Bienvenido, ${name}` : "";
    }
    loadWelcomeDet();
    fetch(`${ORIGIN}/api/subastas/${paramId}/`)
      .then((res) => res.json())
      .then((s) => {
        currentSubastaId = s.id;
        titulo.innerText = s.titulo;
        precio.innerText = "$" + s.precio_actual;
        if (descripcion) descripcion.innerText = s.descripcion || "";
        if (precioBase) precioBase.innerText = "$" + s.precio_base;
        if (estado) estado.innerText = s.activo ? "Activa" : "Cerrada";
        if (creador)
          creador.innerText = s.creador_username
            ? s.creador_username
            : s.creador || "-";
      if (ganador) ganador.innerText = s.ganador_username || "-";
      if (s.deadline) {
        deadline = s.deadline;
        if (!countdownId) countdownId = setInterval(updateCountdown, 250);
        updateCountdown();
      }
        connectWS();
      });

    pujaForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const monto = document.getElementById("monto").value;
      const token = sessionStorage.getItem("token");

      if (!currentSubastaId) {
        alert("No hay subasta disponible");
        return;
      }

      const res = await fetch(`${ORIGIN}/api/pujas/`, {
        method: "POST",
        headers: {
          Authorization: "Bearer " + token,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ subasta: currentSubastaId, monto: monto }),
      });

      if (res.status !== 201) {
        const err = await res.json();
        alert(err.error || "Puja inválida");
      }
    });

    if (abandonBtn) {
      abandonBtn.addEventListener("click", () => {
        try { if (ws) ws.close(); } catch(e){}
        window.location.href = "/frontend/subasta.html";
      });
    }

    function doLogout() {
      try { if (ws) ws.close(); } catch(e){}
      try { sessionStorage.removeItem("token"); sessionStorage.removeItem("username"); } catch {}
      try { localStorage.removeItem("token"); localStorage.removeItem("username"); } catch {}
      window.location.href = "/frontend/login.html";
    }
    if (logoutListBtn) logoutListBtn.addEventListener("click", doLogout);
    if (logoutDetailBtn) logoutDetailBtn.addEventListener("click", doLogout);
  }
}
