;(function(){
  const path = window.location.pathname;
  const m = path.match(/\/admin\/subastas\/subasta\/(\d+)\/change\//);
  if (!m) return;
  const id = m[1];
  const scheme = window.location.protocol === 'https:' ? 'wss' : 'ws';
  try {
    const ws = new WebSocket(`${scheme}://${window.location.host}/ws/subasta/${id}/`);
    ws.onmessage = (e) => {
      try {
        const msg = JSON.parse(e.data);
        if (msg.precio_actual) {
          const precio = document.getElementById('id_precio_actual');
          if (precio) precio.value = msg.precio_actual;
        }
        if (msg.cerrada) {
          const activo = document.getElementById('id_activo');
          if (activo) activo.checked = false;
        }
      } catch {}
    };
  } catch {}
})();