/* HoodieCustom - motor 2D del personalizador (Fabric.js 5.3.1).
 * LienzoLado: un lienzo Fabric independiente por cada vista (frente/espalda).
 * EditorHoodie: orquesta controles, estado y envio al carrito. */
'use strict';

const ANCHO = 420, ALTO = 500;
const ESCALA_TALLA = { XS: 0.88, S: 0.92, M: 1, L: 1.06, XL: 1.12, XXL: 1.18 };
const CUERPO = 'M130 70 L70 95 Q40 110 28 160 L12 330 Q10 345 28 349 L66 357 Q80 359 84 345 L104 215 L104 445 ' +
  'Q104 455 114 455 L286 455 Q296 455 296 445 L296 215 L316 345 Q320 359 334 357 L372 349 ' +
  'Q390 345 388 330 L372 160 Q360 110 330 95 L270 70 Z';

fabric.Object.prototype.set({ transparentCorners: false, cornerColor: '#f5c400', cornerStrokeColor: '#16181d',
  cornerStyle: 'circle', cornerSize: 11, borderColor: '#16181d', borderScaleFactor: 1.5 });

function luminancia(hex) {
  const n = parseInt(hex.slice(1), 16);
  return (((n >> 16) * 299) + (((n >> 8) & 255) * 587) + ((n & 255) * 114)) / 1000;
}

class LienzoLado {
  constructor(idCanvas, lado) {
    this.lado = lado;
    this.canvas = new fabric.Canvas(idCanvas, { width: ANCHO, height: ALTO, preserveObjectStacking: true,
      backgroundColor: '#f1f2f4' });
    this.base = null;
    this.guia = new fabric.Rect({ left: 125, top: 125, width: 170, height: 190, fill: 'transparent',
      stroke: 'rgba(120,120,120,.8)', strokeDashArray: [6, 5], selectable: false, evented: false, isBase: true });
    this.canvas.add(this.guia);
  }

  /** Redibuja la silueta (color y talla) manteniendo el diseno encima. */
  dibujarBase(color, talla) {
    if (this.base) this.canvas.remove(this.base);
    const trazo = luminancia(color) < 110 ? 'rgba(255,255,255,.35)' : 'rgba(0,0,0,.30)';
    const sombra = 'rgba(0,0,0,.18)';
    const p = (d, o) => new fabric.Path(d, Object.assign({ fill: '', stroke: trazo, strokeWidth: 2, objectCaching: false }, o));
    const partes = [
      p(CUERPO, { fill: color, strokeLineJoin: 'round' }),
      p('M104 420 L296 420 L296 445 Q296 455 286 455 L114 455 Q104 455 104 445 Z', { fill: sombra, stroke: '' }),
      p('M13 315 L88 331 M387 315 L312 331', { fill: '' }),
    ];
    if (this.lado === 'frente') {
      partes.push(p('M140 72 Q200 150 260 72 Q200 40 140 72 Z', { fill: sombra }));
      partes.push(p('M180 112 L176 190 M220 112 L224 190', { fill: '', strokeWidth: 3 }));
      partes.push(p('M135 330 L265 330 L282 395 L118 395 Z', { fill: '' }));
    } else {
      partes.push(p('M130 70 Q130 150 200 175 Q270 150 270 70 Q200 40 130 70 Z', { fill: sombra }));
      partes.push(p('M200 175 L200 440', { fill: '', strokeDashArray: [6, 5] }));
    }
    const s = ESCALA_TALLA[talla] || 1;
    this.base = new fabric.Group(partes, { left: ANCHO / 2, top: ALTO / 2, originX: 'center', originY: 'center',
      scaleX: s, scaleY: s, selectable: false, evented: false, isBase: true });
    this.canvas.add(this.base);
    this.canvas.sendToBack(this.base);
    this.canvas.renderAll();
  }

  elementos() { return this.canvas.getObjects().filter(o => !o.isBase); }

  /** Estado del diseno sin la silueta ni la guia. */
  serializar() {
    const json = this.canvas.toJSON(['isBase']);
    json.objects = json.objects.filter(o => !o.isBase);
    delete json.background;
    return json;
  }

  /** PNG Base64 de la vista (sin guia ni controles de seleccion). */
  exportar() {
    this.canvas.discardActiveObject();
    this.guia.visible = false;
    this.canvas.renderAll();
    const png = this.canvas.toDataURL({ format: 'png', multiplier: 0.7 });
    this.guia.visible = true;
    this.canvas.renderAll();
    return png;
  }
}

class EditorHoodie {
  constructor(cfg) {
    this.cfg = cfg;
    this.color = cfg.colores[0];
    this.talla = cfg.tallas.includes('M') ? 'M' : cfg.tallas[0];
    this.lados = { frente: new LienzoLado('lienzo-frente', 'frente'), espalda: new LienzoLado('lienzo-espalda', 'espalda') };
    this.activo = 'frente';
    this.$ = id => document.getElementById(id);
    this.refrescarBases();
    this.mostrarLado('frente');
    this.enlazarControles();
    this.actualizarPrecio();
  }

  get lienzo() { return this.lados[this.activo]; }
  get canvas() { return this.lienzo.canvas; }

  refrescarBases() {
    Object.values(this.lados).forEach(l => l.dibujarBase(this.color.hex, this.talla));
    this.$('color-nombre').textContent = this.color.nombre;
  }

  mostrarLado(lado) {
    this.activo = lado;
    Object.entries(this.lados).forEach(([k, l]) => { l.canvas.wrapperEl.style.display = k === lado ? 'block' : 'none'; });
    document.querySelectorAll('.pestana[data-lado]').forEach(b => b.classList.toggle('activa', b.dataset.lado === lado));
    this.actualizarEstado();
  }

  actualizarEstado() {
    this.$('estado-lienzo').textContent =
      `Frente: ${this.lados.frente.elementos().length} elementos · Espalda: ${this.lados.espalda.elementos().length} elementos`;
  }

  toast(msg, error) {
    const t = this.$('toast');
    t.textContent = msg; t.className = 'toast' + (error ? ' error' : ''); t.hidden = false;
    clearTimeout(this._t); this._t = setTimeout(() => { t.hidden = true; }, 3200);
  }

  actualizarPrecio() {
    const cant = Math.max(1, Math.min(50, parseInt(this.$('cantidad').value, 10) || 1));
    this.$('precio-total').textContent = '$' + (this.cfg.precio * cant).toLocaleString('es-CO');
  }

  propsTexto() {
    return { fontFamily: this.$('txt-fuente').value, fill: this.$('txt-color').value,
      fontWeight: this.$('txt-negrita').checked ? 'bold' : 'normal',
      fontStyle: this.$('txt-cursiva').checked ? 'italic' : 'normal', underline: this.$('txt-subrayado').checked };
  }

  esTexto(o) { return o && ['i-text', 'text', 'textbox'].includes(o.type); }

  agregarTexto() {
    const contenido = this.$('txt-contenido').value.trim() || 'Tu texto';
    const t = new fabric.IText(contenido, Object.assign({ left: ANCHO / 2, top: 215, originX: 'center', originY: 'center',
      fontSize: 34 }, this.propsTexto()));
    this.canvas.add(t); this.canvas.setActiveObject(t); this.canvas.renderAll();
    this.actualizarEstado();
  }

  /** Cambios en los controles de texto se aplican al texto seleccionado (feedback inmediato). */
  aplicarATextoActivo() {
    const o = this.canvas.getActiveObject();
    if (!this.esTexto(o)) return;
    o.set(this.propsTexto());
    const txt = this.$('txt-contenido').value;
    if (txt.trim() && document.activeElement === this.$('txt-contenido')) o.set('text', txt);
    this.canvas.renderAll();
  }

  subirImagen(archivo) {
    if (!archivo) return;
    if (!/^image\/(png|jpeg|webp|svg\+xml)$/.test(archivo.type)) return this.toast('Formato no permitido. Usa PNG, JPG, WEBP o SVG.', true);
    if (archivo.size > 3 * 1024 * 1024) return this.toast('La imagen supera los 3 MB.', true);
    const lector = new FileReader();
    lector.onload = () => {
      const img = new Image();
      img.onload = () => {
        // Se reduce a 800 px max. para que el diseno viaje liviano al servidor.
        const k = Math.min(1, 800 / Math.max(img.width, img.height));
        const c = document.createElement('canvas');
        c.width = Math.round(img.width * k); c.height = Math.round(img.height * k);
        c.getContext('2d').drawImage(img, 0, 0, c.width, c.height);
        fabric.Image.fromURL(c.toDataURL('image/png'), fi => {
          fi.scaleToWidth(140);
          fi.set({ left: ANCHO / 2, top: 215, originX: 'center', originY: 'center' });
          this.canvas.add(fi); this.canvas.setActiveObject(fi); this.canvas.renderAll();
          this.actualizarEstado(); this.toast('Imagen agregada.');
        });
      };
      img.onerror = () => this.toast('No se pudo leer la imagen.', true);
      img.src = lector.result;
    };
    lector.readAsDataURL(archivo);
  }

  eliminarSeleccion() {
    const sel = this.canvas.getActiveObjects().filter(o => !o.isBase);
    if (!sel.length) return this.toast('Selecciona un elemento primero.', true);
    this.canvas.discardActiveObject();
    sel.forEach(o => this.canvas.remove(o));
    this.canvas.renderAll(); this.actualizarEstado();
  }

  orden(adelante) {
    const o = this.canvas.getActiveObject();
    if (!o || o.isBase) return;
    adelante ? this.canvas.bringForward(o) : this.canvas.sendBackwards(o);
    // La silueta siempre queda al fondo.
    this.canvas.sendToBack(this.lienzo.base); this.canvas.renderAll();
  }

  disenoCompleto() {
    return { producto: this.cfg.nombre, color: this.color, talla: this.talla,
      frente: this.lados.frente.serializar(), espalda: this.lados.espalda.serializar() };
  }

  async agregarAlCarrito() {
    const btn = this.$('btn-carrito');
    btn.disabled = true; btn.textContent = 'Guardando diseño…';
    try {
      const resp = await fetch('/api/carrito/agregar', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'X-CSRF-Token': document.querySelector('meta[name=csrf-token]').content },
        body: JSON.stringify({ producto_id: this.cfg.producto_id, talla: this.talla, color: this.color.nombre,
          cantidad: parseInt(this.$('cantidad').value, 10) || 1,
          vista_frente: this.lados.frente.exportar(), vista_espalda: this.lados.espalda.exportar(),
          diseno: this.disenoCompleto() })
      });
      const datos = await resp.json();
      if (!resp.ok) throw new Error(datos.error || 'No se pudo agregar al carrito.');
      this.toast('Agregado al carrito. Llevándote al carrito…');
      setTimeout(() => { window.location.href = '/carrito'; }, 900);
    } catch (e) {
      this.toast(e.message, true);
      btn.disabled = false; btn.textContent = 'Agregar al carrito';
    }
  }

  enlazarControles() {
    document.querySelectorAll('.pestana[data-lado]').forEach(b => b.addEventListener('click', () => this.mostrarLado(b.dataset.lado)));
    this.$('colores').addEventListener('click', e => {
      const b = e.target.closest('.muestra'); if (!b) return;
      this.color = { nombre: b.dataset.nombre, hex: b.dataset.hex };
      document.querySelectorAll('#colores .muestra').forEach(m => m.classList.toggle('sel', m === b));
      this.refrescarBases();
    });
    this.$('tallas').addEventListener('click', e => {
      const b = e.target.closest('.talla'); if (!b) return;
      this.talla = b.dataset.talla;
      document.querySelectorAll('#tallas .talla').forEach(m => m.classList.toggle('sel', m === b));
      this.refrescarBases();
    });
    this.$('btn-texto').addEventListener('click', () => this.agregarTexto());
    ['txt-fuente', 'txt-color', 'txt-negrita', 'txt-cursiva', 'txt-subrayado', 'txt-contenido']
      .forEach(id => this.$(id).addEventListener(id === 'txt-contenido' ? 'input' : 'change', () => this.aplicarATextoActivo()));
    this.$('img-archivo').addEventListener('change', e => { this.subirImagen(e.target.files[0]); e.target.value = ''; });
    this.$('btn-eliminar').addEventListener('click', () => this.eliminarSeleccion());
    this.$('btn-adelante').addEventListener('click', () => this.orden(true));
    this.$('btn-atras').addEventListener('click', () => this.orden(false));
    this.$('cantidad').addEventListener('input', () => this.actualizarPrecio());
    this.$('btn-carrito').addEventListener('click', () => this.agregarAlCarrito());
    Object.values(this.lados).forEach(l => {
      l.canvas.on('object:added', () => this.actualizarEstado());
      l.canvas.on('object:removed', () => this.actualizarEstado());
      l.canvas.on('selection:created', e => this.sincronizarControles(e.selected && e.selected[0]));
      l.canvas.on('selection:updated', e => this.sincronizarControles(e.selected && e.selected[0]));
    });
    document.addEventListener('keydown', e => {
      const campo = /INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName);
      const editando = this.canvas.getActiveObject() && this.canvas.getActiveObject().isEditing;
      if (e.key === 'Delete' && !campo && !editando) this.eliminarSeleccion();
    });
  }

  sincronizarControles(o) {
    if (!this.esTexto(o)) return;
    this.$('txt-fuente').value = o.fontFamily; this.$('txt-color').value = o.fill;
    this.$('txt-negrita').checked = o.fontWeight === 'bold'; this.$('txt-cursiva').checked = o.fontStyle === 'italic';
    this.$('txt-subrayado').checked = !!o.underline;
  }
}

document.addEventListener('DOMContentLoaded', () => { window.editor = new EditorHoodie(window.HC_CFG); });
