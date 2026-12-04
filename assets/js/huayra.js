/* ==========================================================================
   GRUPO HUAYRA · interacciones compartidas para las páginas de carrera
   --------------------------------------------------------------------------
   Lee dos objetos que carga la página antes de este archivo:
     window.EVENTO  datos editables (<carrera>/js/evento.js)
     window.RUTA    datos del GPX (<carrera>/js/ruta-datos.js, generado con Python).
                    Si la página no lo tiene, se saltan altimetría, puntos y mapa.

   Índice
     1. Utilidades
     2. Encabezado y menú del celular
     3. Botones de inscripción y deslinde
     4. Cuenta regresiva
     5. Números de la ruta dentro del texto
     6. Altimetría (SVG con grano)
     7. Lista de puntos de hidratación
     8. Mapa de la ruta (Leaflet + OpenTopoMap)
     9. Carrusel y lightbox
    10. Aparición al hacer scroll
   ========================================================================== */
(function () {
  'use strict';

  /* ---------- 1. UTILIDADES ---------- */
  const $ = (s, r) => (r || document).querySelector(s);
  const $$ = (s, r) => Array.from((r || document).querySelectorAll(s));
  const EVENTO = window.EVENTO || {};
  const RUTA = window.RUTA || null;
  const numero = (n, dec) => Number(n).toLocaleString('es-EC', { minimumFractionDigits: dec || 0, maximumFractionDigits: dec || 0 });
  const svgNS = 'http://www.w3.org/2000/svg';

  // Altura (msnm) en un km cualquiera, interpolando entre puntos del perfil
  function alturaEn(km) {
    const p = RUTA.perfil;
    for (let i = 1; i < p.length; i++) {
      if (p[i][0] >= km) {
        const f = (km - p[i - 1][0]) / (p[i][0] - p[i - 1][0] || 1);
        return p[i - 1][1] + f * (p[i][1] - p[i - 1][1]);
      }
    }
    return p[p.length - 1][1];
  }

  /* ---------- 2. ENCABEZADO Y MENÚ ---------- */
  const header = $('#header');
  const alScroll = () => header && header.classList.toggle('is-scrolled', window.scrollY > 40);
  alScroll();
  window.addEventListener('scroll', alScroll, { passive: true });

  const burger = $('#burger');
  const nav = $('#nav');
  if (burger && nav) {
    const cerrar = () => { nav.classList.remove('is-open'); burger.setAttribute('aria-expanded', 'false'); };
    burger.addEventListener('click', () => {
      const abierto = nav.classList.toggle('is-open');
      burger.setAttribute('aria-expanded', String(abierto));
    });
    $$('a', nav).forEach(a => a.addEventListener('click', cerrar));
    document.addEventListener('keydown', e => { if (e.key === 'Escape') cerrar(); });
  }

  /* ---------- 3. INSCRIPCIÓN ----------
     Mientras EVENTO.inscripcion esté vacío, los botones llevan a la sección
     #inscripcion. Cuando pongan el enlace de inscripción, todos apuntan allá. */
  const enlace = (EVENTO.inscripcion || '').trim();
  if (enlace) {
    $$('[data-inscripcion]').forEach(a => {
      a.href = enlace;
      a.target = '_blank';
      a.rel = 'noopener';
      const texto = $('.btn__texto', a) || a;
      texto.textContent = a.dataset.abierto || 'Inscríbete';
    });
    $$('[data-sin-inscripcion]').forEach(el => { el.hidden = true; });
  }

  // Interruptores: los bloques marcados con data-interruptor="nombre" van ocultos
  // en el HTML (atributo hidden) y solo se muestran si EVENTO.nombre es true.
  // Así se esconde información sin borrarla (deslinde, categoría infantil, etc.).
  $$('[data-interruptor]').forEach(el => {
    if (EVENTO[el.dataset.interruptor] === true) el.hidden = false;
  });

  /* ---------- 4. CUENTA REGRESIVA ---------- */
  const cuenta = $('[data-cuenta]');
  if (cuenta && EVENTO.inicio) {
    const objetivo = new Date(EVENTO.inicio).getTime();
    const celdas = {
      d: $('[data-d]', cuenta), h: $('[data-h]', cuenta),
      m: $('[data-m]', cuenta), s: $('[data-s]', cuenta)
    };
    const dos = n => String(n).padStart(2, '0');
    const tic = () => {
      let falta = Math.max(0, objetivo - Date.now());
      if (falta === 0) {
        cuenta.innerHTML = '<p class="label" style="color:var(--arena)">¡Hoy se corre ' + (EVENTO.nombre || 'la carrera') + '!</p>';
        return;
      }
      const d = Math.floor(falta / 864e5); falta -= d * 864e5;
      const h = Math.floor(falta / 36e5); falta -= h * 36e5;
      const m = Math.floor(falta / 6e4); falta -= m * 6e4;
      celdas.d.textContent = d;
      celdas.h.textContent = dos(h);
      celdas.m.textContent = dos(m);
      celdas.s.textContent = dos(Math.floor(falta / 1e3));
      setTimeout(tic, 1000);
    };
    tic();
  }

  /* ---------- 5. NÚMEROS DE LA RUTA EN EL TEXTO ----------
     <span data-ruta="desnivel_pos">175</span> se actualiza solo con el GPX. */
  if (RUTA) {
    $$('[data-ruta]').forEach(el => {
      const valor = RUTA[el.dataset.ruta];
      if (valor !== undefined) el.textContent = numero(valor, Number(el.dataset.dec || 0));
    });
  }

  /* ---------- 6. ALTIMETRÍA ---------- */
  const contAlt = $('#altimetria');
  if (contAlt && RUTA) {
    let ancho = 0;
    const dibujar = () => {
      const W = Math.max(300, Math.round(contAlt.clientWidth));
      if (W === ancho) return;
      ancho = W;
      contAlt.innerHTML = altimetriaSVG(W);
      activarCursor(contAlt, W);
    };
    dibujar();
    let espera;
    window.addEventListener('resize', () => { clearTimeout(espera); espera = setTimeout(dibujar, 150); });
  }

  // Medidas y escalas del gráfico (las usan el dibujo y el cursor)
  function geometria(W) {
    const movil = W < 640;
    const H = movil ? 270 : 350;
    const PL = movil ? 46 : 58, PR = movil ? 14 : 22, PT = movil ? 70 : 80, PB = 38;
    const total = RUTA.perfil[RUTA.perfil.length - 1][0];
    const rango = RUTA.alt_max - RUTA.alt_min;
    const paso = rango > 300 ? 100 : rango > 150 ? 50 : 25;
    const lo = Math.floor((RUTA.alt_min - 20) / paso) * paso;
    const hi = Math.ceil((RUTA.alt_max + 10) / paso) * paso;
    return {
      movil, H, PL, PR, PT, PB, total, paso, lo, hi, base: H - PB,
      X: km => PL + (km / total) * (W - PL - PR),
      Y: a => PT + (1 - (a - lo) / (hi - lo)) * (H - PT - PB)
    };
  }

  function altimetriaSVG(W) {
    const { movil, H, PL, PR, PT, total, paso, lo, hi, base, X, Y } = geometria(W);
    const p = RUTA.perfil;
    const f = n => n.toFixed(1);

    let linea = '';
    p.forEach((pt, i) => { linea += (i ? 'L' : 'M') + f(X(pt[0])) + ' ' + f(Y(pt[1])); });
    const area = linea + 'L' + f(X(total)) + ' ' + base + 'L' + PL + ' ' + base + 'Z';

    let rejilla = '';
    for (let a = lo; a <= hi; a += paso) {
      rejilla += `<line x1="${PL}" x2="${W - PR}" y1="${f(Y(a))}" y2="${f(Y(a))}" stroke="rgba(237,206,175,.09)"/>` +
        `<text x="${PL - 10}" y="${f(Y(a) + 4)}" text-anchor="end" class="alt-eje">${a}</text>`;
    }

    // Una línea vertical por kilómetro con un punto amarillo arriba (como Ultra Cayambe).
    // Las etiquetas "1 km, 2 km..." se saltan si no caben entre "Salida" y "Meta".
    const textoMeta = movil ? 'Meta' : 'Meta ' + numero(total, 1) + ' km';
    const anchoSalida = movil ? 36 : 46, anchoMeta = movil ? 30 : 84, mitadEtiqueta = movil ? 14 : 17;
    const cadaCuantos = Math.ceil((movil ? 44 : 50) / (X(1) - X(0)));
    let kms = '';
    for (let k = 1; k < total; k++) {
      kms += `<line x1="${f(X(k))}" x2="${f(X(k))}" y1="${PT - 26}" y2="${base}" stroke="rgba(237,206,175,.16)"/>` +
        `<circle cx="${f(X(k))}" cy="${PT - 26}" r="3" fill="#F7AA26"/>`;
      const cabe = X(k) - mitadEtiqueta > PL + anchoSalida + 6 && X(k) + mitadEtiqueta < W - PR - anchoMeta - 6;
      if (cabe && k % cadaCuantos === 0) kms += `<text x="${f(X(k))}" y="${base + 24}" text-anchor="middle" class="alt-eje">${k} km</text>`;
    }
    kms += `<text x="${PL}" y="${base + 24}" text-anchor="start" class="alt-eje alt-eje--fuerte">Salida</text>` +
      `<text x="${W - PR}" y="${base + 24}" text-anchor="end" class="alt-eje alt-eje--fuerte">${textoMeta}</text>`;

    // Puntos de hidratación (editables en evento.js)
    let agua = '';
    (EVENTO.hidratacion || []).forEach(h => {
      const x = X(h.km), y = Y(alturaEn(h.km)), yi = PT - 52;
      const derecha = x < W * 0.7;
      agua += `<line x1="${f(x)}" x2="${f(x)}" y1="${yi + 12}" y2="${f(y)}" stroke="#5AC0CC" stroke-width="1.5" stroke-dasharray="3 4"/>` +
        `<circle cx="${f(x)}" cy="${f(y)}" r="4.5" fill="#5AC0CC" stroke="#0A1D24" stroke-width="2"/>` +
        `<circle cx="${f(x)}" cy="${yi}" r="12" fill="#5AC0CC"/>` +
        `<path d="M${f(x)} ${yi - 7}c3 3.6 4.6 6 4.6 8a4.6 4.6 0 0 1-9.2 0c0-2 1.6-4.4 4.6-8z" fill="#0A1D24"/>` +
        (movil ? '' : `<text x="${f(x + (derecha ? 18 : -18))}" y="${yi + 5}" text-anchor="${derecha ? 'start' : 'end'}" class="alt-agua">Hidratación · km ${numero(h.km, h.km % 1 ? 1 : 0)}</text>`);
    });

    // Punto más alto
    const xm = X(RUTA.km_alt_max), ym = Y(RUTA.alt_max);
    const cima = `<circle cx="${f(xm)}" cy="${f(ym)}" r="6" fill="#CA7842" stroke="#0A1D24" stroke-width="2.5"/>` +
      `<text x="${f(xm)}" y="${f(ym - 14)}" text-anchor="middle" class="alt-cima">${numero(RUTA.alt_max)} msnm</text>`;

    return `<svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-label="Perfil de altimetría de la ruta: ${numero(total, 1)} km, de ${numero(RUTA.alt_min)} a ${numero(RUTA.alt_max)} metros sobre el nivel del mar">
      <style>
        .alt-eje{font:600 ${movil ? 11 : 13}px 'Barlow Condensed',sans-serif;letter-spacing:.06em;fill:#A9B7B6}
        .alt-eje--fuerte{fill:#EDCEAF;text-transform:uppercase}
        .alt-agua{font:700 13px 'Barlow Condensed',sans-serif;letter-spacing:.08em;fill:#5AC0CC;text-transform:uppercase}
        .alt-cima{font:700 ${movil ? 13 : 15}px 'Barlow Condensed',sans-serif;letter-spacing:.06em;fill:#CA7842}
      </style>
      <defs>
        <linearGradient id="alt-degradado" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stop-color="#EDCEAF" stop-opacity=".42"/>
          <stop offset="1" stop-color="#EDCEAF" stop-opacity=".03"/>
        </linearGradient>
        <filter id="alt-grano" x="0" y="0" width="100%" height="100%">
          <feTurbulence type="fractalNoise" baseFrequency="1.15" numOctaves="2" stitchTiles="stitch"/>
          <feColorMatrix values="0 0 0 0 .93  0 0 0 0 .81  0 0 0 0 .69  0 0 0 2.2 -.95"/>
        </filter>
        <clipPath id="alt-recorte"><path d="${area}"/></clipPath>
      </defs>
      ${rejilla}
      <path d="${area}" fill="url(#alt-degradado)"/>
      <rect x="${PL}" y="${PT - 30}" width="${W - PL - PR}" height="${base - PT + 30}" clip-path="url(#alt-recorte)" filter="url(#alt-grano)"/>
      ${kms}
      <path d="${linea}" fill="none" stroke="#EDCEAF" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>
      <line x1="${PL}" x2="${W - PR}" y1="${base}" y2="${base}" stroke="rgba(237,206,175,.3)"/>
      ${agua}${cima}
      <g class="alt-cursor" style="display:none">
        <line y1="${PT - 26}" y2="${base}" stroke="#F4EBDD" stroke-width="1"/>
        <circle r="5" fill="#F4EBDD" stroke="#0A1D24" stroke-width="2"/>
      </g>
      <rect class="alt-zona" x="${PL}" y="0" width="${W - PL - PR}" height="${H}" fill="transparent"/>
    </svg><div class="altimetria__tip" aria-hidden="true"></div>`;
  }

  // Cursor que muestra km y altura al pasar el mouse o el dedo
  function activarCursor(cont, W) {
    const svg = $('svg', cont), zona = $('.alt-zona', cont), cursor = $('.alt-cursor', cont), tip = $('.altimetria__tip', cont);
    if (!svg || !zona) return;
    const { PL, PR, total, X, Y } = geometria(W);

    const mover = e => {
      const r = svg.getBoundingClientRect();
      const x = (e.clientX - r.left) * (W / r.width);
      const km = Math.min(total, Math.max(0, (x - PL) / (W - PL - PR) * total));
      const alt = alturaEn(km);
      const cx = X(km);
      cursor.style.display = '';
      cursor.querySelector('line').setAttribute('x1', cx);
      cursor.querySelector('line').setAttribute('x2', cx);
      cursor.querySelector('circle').setAttribute('cx', cx);
      cursor.querySelector('circle').setAttribute('cy', Y(alt));
      tip.textContent = 'km ' + numero(km, 1) + ' · ' + numero(alt) + ' msnm';
      tip.style.left = Math.min(Math.max(cx * r.width / W, 70), r.width - 70) + 'px';
      cont.classList.add('is-activa');
    };
    const salir = () => { cursor.style.display = 'none'; cont.classList.remove('is-activa'); };
    zona.addEventListener('pointermove', mover);
    zona.addEventListener('pointerdown', mover);
    zona.addEventListener('pointerleave', salir);
  }

  /* ---------- 7. PUNTOS DE HIDRATACIÓN ---------- */
  const lista = $('#lista-puntos');
  if (lista && RUTA) {
    const total = RUTA.distancia_km;
    const filas = [{ km: 0, nombre: 'Salida', detalle: EVENTO.salida || '' }]
      .concat((EVENTO.hidratacion || []).map(h => ({ km: h.km, nombre: h.nombre || 'Hidratación', detalle: h.detalle || '' })))
      .concat([{ km: total, nombre: 'Meta', detalle: EVENTO.meta || '' }]);
    lista.innerHTML = filas.map(r =>
      `<li><span class="km">km ${numero(r.km, r.km % 1 ? 1 : 0)}</span><span><b>${r.nombre}</b>${r.detalle ? '<small>' + r.detalle + '</small>' : ''}</span></li>`
    ).join('');
  }

  /* ---------- 8. MAPA DE LA RUTA ---------- */
  const contMapa = $('#mapa');
  if (contMapa && RUTA) {
    if (!window.L) {
      contMapa.innerHTML = '<p class="mapa__aviso">El mapa necesita conexión a internet.<br>Descarga el GPX o el KML para verlo en tu reloj o en Google Earth.</p>';
    } else {
      const L = window.L;
      const mapa = L.map(contMapa, { scrollWheelZoom: false, attributionControl: true });
      L.tileLayer('https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png', {
        maxZoom: 17,
        attribution: 'Mapa: &copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>, SRTM · Estilo: &copy; <a href="https://opentopomap.org">OpenTopoMap</a> (CC-BY-SA)'
      }).addTo(mapa);
      // Borde oscuro debajo para que la ruta no se confunda con las carreteras naranjas del mapa
      L.polyline(RUTA.trazado, { color: '#0A1D24', weight: 9, opacity: .85 }).addTo(mapa);
      const linea = L.polyline(RUTA.trazado, { color: '#E0662A', weight: 5, opacity: 1 }).addTo(mapa);
      mapa.fitBounds(linea.getBounds(), { padding: [28, 28] });

      const icono = (clase, texto) => L.divIcon({ className: '', html: `<span class="marcador ${clase}">${texto}</span>`, iconSize: [30, 30], iconAnchor: [15, 15] });
      const t = RUTA.trazado;
      L.marker(t[0], { icon: icono('marcador--inicio', 'S'), title: 'Salida' }).addTo(mapa).bindPopup('<b>Salida</b><br>Cotundo · 08:00');
      L.marker(t[t.length - 1], { icon: icono('marcador--meta', 'M'), title: 'Meta' }).addTo(mapa).bindPopup('<b>Meta</b><br>Cotundo');

      // Ubicar cada punto de hidratación sobre el trazado según su km
      const acumulado = [0];
      for (let i = 1; i < t.length; i++) acumulado.push(acumulado[i - 1] + mapa.distance(t[i - 1], t[i]) / 1000);
      (EVENTO.hidratacion || []).forEach(h => {
        const i = acumulado.findIndex(d => d >= h.km);
        if (i > 0) {
          L.marker(t[i], { icon: icono('marcador--agua', numero(h.km)), title: 'Hidratación km ' + h.km })
            .addTo(mapa).bindPopup('<b>Hidratación</b><br>km ' + numero(h.km, h.km % 1 ? 1 : 0) + ' (ubicación aproximada)');
        }
      });
    }
  }

  /* ---------- 9. CARRUSEL Y LIGHTBOX ---------- */
  $$('[data-carrusel]').forEach(c => {
    const pista = $('.carrusel__pista', c);
    const mover = dir => pista.scrollBy({ left: dir * pista.clientWidth * 0.8, behavior: 'smooth' });
    const ant = $('[data-ant]', c), sig = $('[data-sig]', c);
    if (ant) ant.addEventListener('click', () => mover(-1));
    if (sig) sig.addEventListener('click', () => mover(1));
  });

  const lb = $('#lightbox');
  if (lb) {
    const lbImg = $('img', lb), lbCap = $('figcaption', lb);
    const abrir = fig => {
      const img = $('img', fig);
      lbImg.src = img.currentSrc || img.src;
      lbImg.alt = img.alt;
      lbCap.textContent = (($('figcaption', fig) || {}).textContent || img.alt).trim();
      lb.classList.add('is-open');
      $('.lightbox__cerrar', lb).focus();
    };
    const cerrar = () => lb.classList.remove('is-open');
    $$('[data-lb]').forEach(fig => {
      fig.setAttribute('tabindex', '0');
      fig.setAttribute('role', 'button');
      fig.addEventListener('click', () => abrir(fig));
      fig.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); abrir(fig); } });
    });
    $('.lightbox__cerrar', lb).addEventListener('click', cerrar);
    lb.addEventListener('click', e => { if (e.target === lb) cerrar(); });
    document.addEventListener('keydown', e => { if (e.key === 'Escape') cerrar(); });
  }

  /* ---------- 10. APARICIÓN AL HACER SCROLL ---------- */
  const revelar = $$('.reveal');
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(entradas => {
      entradas.forEach(en => { if (en.isIntersecting) { en.target.classList.add('is-in'); io.unobserve(en.target); } });
    }, { rootMargin: '0px 0px -8% 0px' });
    revelar.forEach(el => io.observe(el));
  } else {
    revelar.forEach(el => el.classList.add('is-in'));
  }
})();
