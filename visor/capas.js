// Anima escenas renderizadas por capas (kit/blender/escenas.py): cada pieza es un PNG y se mueve en mm.
// Con camara ortografica, mover el sprite equivale a mover la pieza en 3D: 60 fps sin renderizar cada cuadro.
// Una capa con 'aparece' no se mueve: se enciende entre t[0] y t[1] (sirve para pintar una ruta sobre la pieza)
// await CAPAS.carga('render/sp/1') ; CAPAS.dibuja(ctx, lado, esc, vista, p) con p 0 = armado, 1 = abierto
(() => {
  const ease = x => x <= 0 ? 0 : x >= 1 ? 1 : 1 - Math.pow(1 - x, 3.2) * (1 + 2.1 * x), im = src => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(Error(src)); i.src = src; });
  const niveles = async f => Promise.all([1, 2, 4].map(n => im(`${f}${n > 1 ? '@' + n : ''}.png`)));
  async function carga(dir) {
    const e = await (await fetch(dir + '/capas.json')).json(); e.k = e.px / e.mm;
    for (const c of e.capas) c.im = await niveles(`${dir}/${c.id}`);
    for (let i = 0; i < e.capas.length; i++) { const c = e.capas[i]; if (!c.id.endsWith('_junto') || c.id === 'todo_junto' || c.ok) continue; c.ok = 1; const j = e.capas.findIndex(q => q.id === c.id.slice(0, -6)); if (j > i) { e.capas.splice(i, 1); e.capas.splice(j, 0, c); i--; } } // la version con sombras de las demas piezas va encima de la sola
    if (e.n) { e.g = []; e.p = []; for (let i = 0; i < e.n; i++) { const s = String(i).padStart(2, '0'); e.g.push(await niveles(`${dir}/g_${s}`)); if (e.perilla) e.p.push(await niveles(`${dir}/p_${s}`)); } } // sin 'perilla' en el json solo hay cuadros g_
    return e;
  }
  // encuadre automatico: {x,y} centro en mm, mm = lado visible
  function encuadre(e, q, aire = 1.16, alto = aire) {
    let a = 1e9, b = 1e9, c = -1e9, d = -1e9;
    for (const l of e.capas) { if (l.sombra) continue; const x = (l.x - e.px / 2) / e.k + l.off[0] * q, y = (l.y - e.px / 2) / e.k - l.off[1] * q; a = Math.min(a, x); b = Math.min(b, y); c = Math.max(c, x + l.w / e.k); d = Math.max(d, y + l.h / e.k); }
    return { x: (a + c) / 2, y: (b + d) / 2, mm: Math.max((c - a) * aire, (d - b) * alto) };
  }
  function fondo(x, S) {
    const g = x.createRadialGradient(S * .42, S * .34, S * .05, S * .5, S * .5, S * .82); g.addColorStop(0, '#f8efeb'); g.addColorStop(.6, '#f3e7e3'); g.addColorStop(1, '#eaddd9'); x.fillStyle = g; x.fillRect(0, 0, S, S);
  }
  function dibuja(x, S, e, v, p, o = {}) {
    const k = S / v.mm, nv = k / e.k > .6 ? 0 : k / e.k > .3 ? 1 : 2; x.imageSmoothingQuality = 'high';
    if (!o.sinFondo) fondo(x, S);
    const pon = (img, X, Y, w, h, al = 1) => { if (al <= 0) return; x.globalAlpha = al; x.drawImage(img[nv], S / 2 + (X - v.x) * k, S / 2 + (Y - v.y) * k, w / e.k * k, h / e.k * k); x.globalAlpha = 1; };
    for (const c of e.capas) {
      const av = l => { let q = ease((p - l.t[0]) / (l.t[1] - l.t[0])); if (o.inv) q = 1 - q; return q + (o.flota || 0) * (l.off[0] || l.off[1] ? 1 : 0) * .03; }, q = av(c);
      const X = (c.x - e.px / 2) / e.k + c.off[0] * q, Y = (c.y - e.px / 2) / e.k - c.off[1] * q;
      let al = c.sombra ? .62 : 1; if (c.id === 'todo_junto') al = Math.max(0, Math.min(1, o.inv ? (p - .9) / .1 : 1 - p / .045)); else if (c.aparece) al = Math.max(0, Math.min(1, (p - c.t[0]) / (c.t[1] - c.t[0]))); else if (c.id.endsWith('_junto')) al = Math.max(0, Math.min(1, o.inv ? (p - .72) / .28 : 1 - p / .22));
      if (c.corte) { const l = e.capas.find(w => w.id === c.corte.de), r = av(l), cx = c.corte.p[0] + l.off[0] * r, cy = -(c.corte.p[1] + l.off[1] * r), f = u => S / 2 + (cy - c.corte.m * (u - cx) - v.y) * k, h = u => S / 2 + (u - v.x) * k, a0 = v.x - v.mm, b0 = v.x + v.mm; x.save(); x.beginPath(); x.moveTo(h(a0), -S); x.lineTo(h(b0), -S); x.lineTo(h(b0), f(b0)); x.lineTo(h(a0), f(a0)); x.closePath(); x.clip(); pon(c.im, X, Y, c.w, c.h, al); x.restore(); continue; }
      pon(c.im, X, Y, c.w, c.h, al);
    }
    if (e.ciclo) { if (o.ciclo >= 0) { const b = e.giro, X = (b[0] - e.px / 2) / e.k, Y = (b[1] - e.px / 2) / e.k, i = Math.floor(o.ciclo), m = o.ciclo - i; pon(e.g[i % e.n], X, Y, b[2] - b[0], b[3] - b[1]); if (m > .02) pon(e.g[(i + 1) % e.n], X, Y, b[2] - b[0], b[3] - b[1], m); } } // e.ciclo: los cuadros g_ son un loop (un diente de engrane) y o.ciclo dice en cual va
    else if (e.n) { const f = o.giro * (e.n - 1), i = Math.min(e.n - 1, f | 0), r = f - i, f2 = o.perilla * (e.n - 1), j = Math.min(e.n - 1, f2 | 0), s = f2 - j; for (const [L, n, m, b] of [[e.g, i, r, e.giro], [e.p, j, s, e.perilla]]) { if (!b) continue; const X = (b[0] - e.px / 2) / e.k, Y = (b[1] - e.px / 2) / e.k, w = b[2] - b[0], h = b[3] - b[1]; pon(L[n], X, Y, w, h); if (m > .02 && n + 1 < e.n) pon(L[n + 1], X, Y, w, h, m); } }
    if (o.luz) { const X = S / 2 + ((e.led[0] - e.px / 2) / e.k - v.x) * k, Y = S / 2 + ((e.led[1] - e.px / 2) / e.k - v.y) * k, T = o.tono || [60, 255, 110], cl = (f, a) => `rgba(${T.map(c => Math.round(c + (255 - c) * f)).join(',')},${a})`, ra = o.radio || 1; for (const [r, c] of [[7 * ra, cl(0, .34 * o.luz)], [2.4 * ra, cl(.3, .85 * o.luz)], [.75 * ra, cl(.9, o.luz)]]) { const g = x.createRadialGradient(X, Y, 0, X, Y, r * k); g.addColorStop(0, c); g.addColorStop(1, cl(0, 0)); x.fillStyle = g; x.fillRect(X - r * k, Y - r * k, 2 * r * k, 2 * r * k); } }
  }
  window.CAPAS = { carga, encuadre, dibuja, fondo };
})();
