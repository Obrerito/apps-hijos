#!/usr/bin/env python3
"""Genera las tarjetas a partir de su datos.json y reconstruye el panel.

Uso (desde la raíz del repositorio):
    python3 herramientas/generar.py                # todas las tarjetas con datos.json + panel
    python3 herramientas/generar.py luciana-belen  # solo esa tarjeta + panel

Cada tarjeta es una carpeta. Si la carpeta tiene datos.json, este programa
escribe index.html, manifest.json, sw.js y qr.png. Las carpetas sin datos.json
(tarjetas hechas a mano) no se tocan: solo se listan en el panel.

La foto (avatar.jpg) y los íconos (icon-192.png, icon-512.png) se preparan
aparte y se dejan dentro de la carpeta.
"""
import html
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SITIO = "https://obrerito.github.io/apps-hijos"
REPO = "https://github.com/Obrerito/apps-hijos"
NO_SON_TARJETAS = {"herramientas", "panel"}

FLECHA = ('<svg width="16" height="16" viewBox="0 0 16 16" fill="none"><path d="M4 12L12 4M12 4H6M12 4V10" '
          'stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>')

ICONOS = {
    "whatsapp": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12.04 2C6.58 2 2.13 6.45 2.13 11.91c0 1.77.46 3.45 1.28 4.94L2 22l5.29-1.39a9.9 9.9 0 0 0 4.75 1.21h.01c5.46 0 9.91-4.45 9.91-9.91C21.96 6.45 17.51 2 12.04 2Zm5.8 14.02c-.24.68-1.4 1.33-1.93 1.4-.5.07-1.12.1-1.8-.11-.42-.13-.95-.3-1.64-.6-2.88-1.24-4.76-4.14-4.9-4.33-.14-.19-1.17-1.56-1.17-2.97 0-1.42.74-2.11 1-2.4.26-.29.57-.36.76-.36.19 0 .38 0 .55.01.18.01.42-.07.65.5.24.58.8 2.01.87 2.16.07.15.12.32.02.51-.1.19-.15.31-.3.48-.15.17-.31.38-.44.51-.15.15-.3.31-.13.6.17.29.76 1.26 1.63 2.04 1.12 1 2.06 1.31 2.35 1.46.29.15.46.13.63-.08.17-.21.72-.84.91-1.13.19-.29.38-.24.64-.14.26.1 1.66.78 1.94.92.28.14.47.21.54.33.07.12.07.68-.17 1.36Z"/></svg>',
    "email": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="3" y="5" width="18" height="14" rx="2.2"/><path d="M3.5 6.5 12 13l8.5-6.5" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "web": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.6 3.8 5.7 3.8 9s-1.3 6.4-3.8 9c-2.5-2.6-3.8-5.7-3.8-9s1.3-6.4 3.8-9Z" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "instagram": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.2" cy="6.8" r="1" fill="currentColor" stroke="none"/></svg>',
    "youtube": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="3" y="6" width="18" height="12" rx="3.2"/><path d="M10.5 9.8v4.4l4-2.2Z" fill="currentColor" stroke="none"/></svg>',
    "telefono": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M5 4h3.5l1.6 4.2-2.2 1.5a12 12 0 0 0 6.4 6.4l1.5-2.2L20 15.5V19a1.5 1.5 0 0 1-1.6 1.5C10.6 20 4 13.400 3.500 5.600A1.500 1.500 0 0 1 5 4Z" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "mapa": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M12 21s-6.500-5.800-6.500-11a6.500 6.500 0 0 1 13 0c0 5.200-6.500 11-6.500 11Z" stroke-linejoin="round"/><circle cx="12" cy="10" r="2.400"/></svg>',
    "compartir": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M12 15V3.500M12 3.500 8 7.500M12 3.500l4 4" stroke-linecap="round" stroke-linejoin="round"/><path d="M7.500 10.500H6A1.500 1.500 0 0 0 4.500 12v7A1.500 1.500 0 0 0 6 20.500h12a1.500 1.500 0 0 0 1.500-1.500v-7a1.500 1.500 0 0 0-1.500-1.500h-1.500" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "enlace": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M10 14a4 4 0 0 0 5.700 0l3-3a4 4 0 0 0-5.700-5.700l-1 1M14 10a4 4 0 0 0-5.700 0l-3 3a4 4 0 0 0 5.700 5.700l1-1" stroke-linecap="round" stroke-linejoin="round"/></svg>',
}

SW = """self.addEventListener('fetch', (event) => {
  event.respondWith(fetch(event.request));
});
"""


def e(texto):
    return html.escape(str(texto), quote=True)


def carpetas_de_tarjetas():
    return sorted(p for p in RAIZ.iterdir()
                  if p.is_dir() and not p.name.startswith(".")
                  and p.name not in NO_SON_TARJETAS and (p / "index.html").exists()
                  or (p.is_dir() and (p / "datos.json").exists()))


def bloque_compartir(carpeta, datos):
    """Botón "Compartir esta tarjeta" con su hoja (QR, enviar enlace, copiar).

    Sale en todas las tarjetas; para quitarlo, poner "compartir": false en datos.json.
    """
    if datos.get("compartir") is False:
        return ""
    url = f"{SITIO}/{carpeta.name}/"
    texto = datos.get("compartir_texto") or f"Tarjeta de contacto de {datos['nombre']}"
    guia = ('\n      <a class="sheet-btn" href="instructivo.pdf" target="_blank" rel="noopener">Cómo instalarla en el teléfono</a>'
            if (carpeta / "instructivo.pdf").exists() else "")
    return f"""
  <button class="link-row share" type="button" id="compartir"
          data-url="{e(url)}" data-titulo="{e(datos['nombre'])}" data-texto="{e(texto)}">
    <span class="link-icon" aria-hidden="true">{ICONOS['compartir']}</span>
    <span class="link-text">
      <span class="link-label">Compartir esta tarjeta</span>
      <span class="link-sub">Enviar el enlace o mostrar el código QR</span>
    </span>
  </button>

  <dialog class="sheet" id="hoja-compartir" aria-labelledby="hoja-titulo">
    <h2 id="hoja-titulo">Compartir la tarjeta</h2>
    <p>Quien la reciba puede abrirla, instalarla en su teléfono y volver a compartirla.</p>
    <img class="qr" src="qr.png" alt="Código QR de la tarjeta de {e(datos['nombre'])}" width="190" height="190" loading="lazy">
    <p class="address">{e(url.split('//')[1])}</p>
    <div class="sheet-actions">
      <button class="sheet-btn main" type="button" id="compartir-enviar" hidden>Enviar el enlace</button>
      <button class="sheet-btn" type="button" id="compartir-copiar">Copiar el enlace</button>{guia}
      <button class="sheet-btn plain" type="button" id="compartir-cerrar">Cerrar</button>
    </div>
  </dialog>
"""


def bloque_instalar(datos):
    """Barra «Instalar» al pie. Sale solo con "instalar": true en datos.json."""
    if not datos.get("instalar"):
        return ""
    puntos = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><circle cx="{}" cy="{}" r="2"/><circle cx="12" cy="12" r="2"/><circle cx="{}" cy="{}" r="2"/></svg>'
    tres_v = puntos.format(12, 5, 12, 19)
    mas = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" aria-hidden="true"><rect x="4" y="4" width="16" height="16" rx="4"/><path d="M12 8.5v7M8.5 12h7"/></svg>'
    listo = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5 10 17.500 19 7"/></svg>'
    compartir = ICONOS["compartir"]

    def barra(dentro):  # dibujo de la barra de Safari con el botón a tocar rodeado
        return ('<svg class="barra-safari" viewBox="0 0 240 48" fill="none" stroke="currentColor" stroke-width="2" '
                'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + dentro + '</svg>')
    flecha = '<circle cx="22" cy="24" r="15" opacity=".35"/><path d="M25 18l-6 6 6 6" opacity=".35"/>'
    direccion = '<rect x="46" y="8" width="146" height="32" rx="16" opacity=".35"/><path d="M96 24h62" opacity=".35"/>'
    barra_27 = barra(flecha + direccion + '<circle cx="66" cy="24" r="19" stroke-width="3"/><path d="M58 18h16M58 24h16M58 30h10"/>'
                     '<rect x="209" y="15" width="14" height="14" rx="3" opacity=".35"/>')
    barra_26 = barra(flecha + direccion + '<circle cx="216" cy="24" r="19" stroke-width="3"/>'
                     '<path d="M208 24h.01M216 24h.01M224 24h.01" stroke-width="5"/>')
    barra_18 = barra('<path d="M25 18l-6 6 6 6M66 18l6 6-6 6" opacity=".35"/><circle cx="120" cy="24" r="19" stroke-width="3"/>'
                     '<path d="M120 28V14M115 18l5-5 5 5M114 21h-2v12h16V21h-2"/><path d="M166 17h14v14h-14zM210 17h14v14h-14z" opacity=".35"/>')
    return f"""
<div class="install-bar" id="barra-instalar" hidden>
  <img src="icon-192.png{'?v=' + str(datos['icono_version']) if datos.get('icono_version') else ''}" alt="">
  <div class="install-text" id="instalar-texto" role="status"><strong>{e(datos['nombre_app'])}</strong>Tenla en tu teléfono</div>
  <button class="install-btn" type="button" id="instalar">Instalar</button>
  <button class="install-close" type="button" id="instalar-cerrar" aria-label="Ahora no">×</button>
</div>

<dialog class="sheet" id="hoja-instalar" aria-labelledby="hoja-instalar-titulo">
  <h2 id="hoja-instalar-titulo">Instalar la tarjeta</h2>
  <div id="pasos-iphone" hidden>
    <p>Deja este cuadro abierto. Los botones están en la barra del iPhone, fuera de la tarjeta.</p>
    <ol class="steps">
      <li class="paso-barra" data-ios="27">{barra_27}<span>Toca las <strong>tres rayitas</strong>, junto a la dirección, y luego <strong>Compartir</strong></span></li>
      <li class="paso-barra" data-ios="26" hidden>{barra_26}<span>Toca los <strong>tres puntos</strong>, junto a la dirección, y luego <strong>Compartir</strong></span></li>
      <li class="paso-barra" data-ios="18" hidden>{barra_18}<span>Toca <strong>Compartir</strong>, en la barra de abajo</span></li>
      <li>{mas}<span>Baja y elige <strong>Añadir a pantalla de inicio</strong> o <strong>Agregar a inicio</strong>. Si no está, toca antes <strong>Ver más</strong></span></li>
      <li>{listo}<span>Toca <strong>Añadir</strong> o <strong>Agregar</strong></span></li>
    </ol>
    <p class="ayuda"><strong>¿Tu barra es distinta?</strong> Busca el dibujo {compartir} Compartir: puede estar a la vista, en las tres rayitas o en los tres puntos.</p>
    <button class="sheet-btn" type="button" id="instalar-copiar" data-url="{SITIO}/{datos['carpeta']}/">¿No estás en Safari? Copia el enlace</button>
  </div>
  <ol class="steps" id="pasos-android" hidden>
    <li>{tres_v}<span>Toca el menú de <strong>tres puntos</strong> de Chrome</span></li>
    <li>{mas}<span>Elige <strong>Instalar aplicación</strong> o <strong>Agregar a pantalla de inicio</strong></span></li>
    <li>{listo}<span>Si te pregunta, elige <strong>Instalar</strong>, no «Crear acceso directo»</span></li>
    <li>{ICONOS['web']}<span>¿No aparece? Abre esta página en <strong>Chrome</strong> y repite</span></li>
  </ol>
  <button class="sheet-btn plain" type="button" id="hoja-instalar-cerrar">Cerrar</button>
</dialog>
"""


def generar_tarjeta(carpeta):
    datos = json.loads((carpeta / "datos.json").read_text(encoding="utf-8"))
    estilo = datos["estilo"]
    colores = estilo["colores"]

    if estilo.get("encabezado") == "retrato":
        foto = f'    <img class="portrait" src="{e(datos["foto"])}" alt="{e(datos["foto_alt"])}">'
    else:
        foto = f'    <img class="avatar" src="{e(datos["foto"])}" alt="{e(datos["foto_alt"])}" width="92" height="92">'
    clases = (["caps"] if estilo.get("nombre_en_mayusculas") else []) + \
             (["one-line"] if estilo.get("nombre_en_una_linea") else [])
    clase = f' class="{" ".join(clases)}"' if clases else ""
    identidad = [foto, f'    <h1{clase}>{e(datos["nombre"])}</h1>']
    if datos.get("profesion"):
        identidad.append(f'    <p class="specialty">{e(datos["profesion"])}</p>')
    if datos.get("frase"):
        identidad.append(f'    <p class="tagline">{e(datos["frase"])}</p>')

    if datos.get("registro"):  # número de agente, colegiado, etc.
        identidad.append(f'    <p class="registro">{e(datos["registro"])}</p>')

    filas = []
    for enlace in datos["enlaces"]:
        url = enlace["url"]
        externo = '' if url.startswith(("mailto:", "tel:")) else ' target="_blank" rel="noopener"'
        clase_fila = "link-row primary" if enlace.get("principal") else "link-row"
        icono = ICONOS.get(enlace.get("tipo"), ICONOS["enlace"])
        filas.append(
            f'    <a class="{clase_fila}" href="{e(url)}"{externo}>\n'
            f'      <span class="link-icon" aria-hidden="true">{icono}</span>\n'
            f'      <span class="link-text">\n'
            f'        <span class="link-label">{e(enlace["titulo"])}</span>\n'
            f'        <span class="link-sub">{e(enlace["detalle"])}</span>\n'
            f'      </span>\n'
            f'      <span class="link-arrow" aria-hidden="true">{FLECHA}</span>\n'
            f'    </a>')

    icono_v = f'?v={datos["icono_version"]}' if datos.get("icono_version") else ""
    valores = {
        "bloque_compartir": bloque_compartir(carpeta, datos),
        "bloque_instalar": bloque_instalar(datos),
        # al cambiar el ícono, subir "icono_version" para que el teléfono no use el viejo
        "icono_v": icono_v,
        "nombre": e(datos["nombre"]),
        "nombre_app": e(datos["nombre_app"]),
        "descripcion": e(datos["descripcion"]),
        "pie": e(datos.get("pie", "Tarjeta de contacto digital")),
        "foto_encuadre": datos.get("foto_encuadre", "50% 30%"),
        "google_fonts": estilo["google_fonts"].replace("&", "&amp;"),
        "fuente_titulo": estilo["fuente_titulo"],
        "nombre_tamano": estilo.get("nombre_tamano", "clamp(22px, 7.6vw, 33px)"),
        "nombre_espaciado": estilo.get("nombre_espaciado", "0.12em"),
        "fuente_texto": estilo["fuente_texto"],
        "bloque_identidad": "\n".join(identidad),
        "bloque_enlaces": "\n\n".join(filas),
        **colores,
    }
    pagina = (RAIZ / "herramientas" / "plantilla.html").read_text(encoding="utf-8")
    pagina = re.sub(r"\{\{(\w+)\}\}", lambda m: valores[m.group(1)], pagina)
    (carpeta / "index.html").write_text(pagina, encoding="utf-8")

    manifest = {
        "start_url": "./index.html",
        "scope": "./",
        "display": "standalone",
        "background_color": colores["fondo"],
        "theme_color": colores["fondo"],
        "orientation": "portrait",
        "name": datos["nombre"],
        "short_name": datos["nombre_app"],
        "description": datos["descripcion"],
        "icons": [
            {"src": "icon-192.png" + icono_v, "sizes": "192x192", "type": "image/png", "purpose": "any maskable"},
            {"src": "icon-512.png" + icono_v, "sizes": "512x512", "type": "image/png", "purpose": "any maskable"},
        ],
    }
    if datos.get("instalar"):  # permite a Android saber si ya está instalada
        manifest["related_applications"] = [
            {"platform": "webapp", "url": f"{SITIO}/{carpeta.name}/manifest.json"}]
    (carpeta / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (carpeta / "sw.js").write_text(SW, encoding="utf-8")

    try:
        import segno
        segno.make(f"{SITIO}/{carpeta.name}/", error="m").save(
            str(carpeta / "qr.png"), scale=16, border=4, dark="#000000", light="#ffffff")
    except ImportError:
        print(f"  (sin la librería 'segno' no se regenera el QR de {carpeta.name}; el existente sigue valiendo)")
    generar_instructivo(carpeta, datos, valores)
    print(f"✓ {carpeta.name}")


def generar_instructivo(carpeta, datos, valores):
    """Escribe <carpeta>/instructivo.pdf (cómo instalar la tarjeta en iPhone y Android)."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print(f"  (sin 'playwright' no se regenera el instructivo de {carpeta.name})")
        return
    campos = dict(valores, url_corta=f"{SITIO.split('//')[1]}/{carpeta.name}/")
    pagina = (RAIZ / "herramientas" / "instructivo.html").read_text(encoding="utf-8")
    pagina = re.sub(r"\{\{(\w+)\}\}", lambda m: campos[m.group(1)], pagina)
    temporal = carpeta / "_instructivo.html"
    temporal.write_text(pagina, encoding="utf-8")
    try:
        with sync_playwright() as p:
            navegador = p.chromium.launch()
            hoja = navegador.new_page()
            hoja.goto(temporal.as_uri())
            hoja.wait_for_timeout(800)
            hoja.pdf(path=str(carpeta / "instructivo.pdf"), format="A4", print_background=True,
                     margin={"top": "0", "right": "0", "bottom": "0", "left": "0"})
            navegador.close()
    finally:
        temporal.unlink()


def generar_panel():
    fichas = []
    for carpeta in carpetas_de_tarjetas():
        nombre, detalle, generada = carpeta.name, "", (carpeta / "datos.json").exists()
        if generada:
            datos = json.loads((carpeta / "datos.json").read_text(encoding="utf-8"))
            nombre = datos["nombre"]
            detalle = datos.get("profesion") or datos.get("descripcion", "")
        else:
            texto = (carpeta / "index.html").read_text(encoding="utf-8")
            titulo = re.search(r"<title>([^<]*)", texto)
            nombre = html.unescape(titulo.group(1)) if titulo else carpeta.name
        icono = f"../{carpeta.name}/icon-192.png"
        qr = (f'<a href="../{carpeta.name}/qr.png">QR</a>' if (carpeta / "qr.png").exists() else "")
        guia = (f'<a href="../{carpeta.name}/instructivo.pdf">Instructivo</a>'
                if (carpeta / "instructivo.pdf").exists() else "")
        datos_link = (f'<a href="{REPO}/blob/main/{carpeta.name}/datos.json">Datos</a>' if generada else "")
        tipo = "Con ficha de datos" if generada else "Hecha a mano"
        fichas.append(f"""    <li class="ficha">
      <img src="{icono}" alt="" width="64" height="64">
      <div class="cuerpo">
        <h2>{e(nombre)}</h2>
        <p class="detalle">{e(detalle)}</p>
        <p class="ruta"><code>{carpeta.name}/</code> · {tipo}</p>
        <p class="acciones">
          <a class="ver" href="../{carpeta.name}/">Abrir tarjeta</a>
          <a href="{REPO}/tree/main/{carpeta.name}">Archivos</a>
          {datos_link}
          {qr}
          {guia}
        </p>
        <p class="url">{SITIO}/{carpeta.name}/</p>
      </div>
    </li>""")

    pagina = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<title>Panel de tarjetas</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<style>
  :root {{ --bg:#F6F4EF; --surface:#FFFFFF; --ink:#22211E; --soft:#625E56; --line:#E2DDD2; --accent:#7A5F3E; }}
  @media (prefers-color-scheme: dark) {{
    :root {{ --bg:#171614; --surface:#211F1C; --ink:#F1EEE7; --soft:#B0AA9D; --line:#35322D; --accent:#D8C4AD; }}
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin:0; background:var(--bg); color:var(--ink);
         font-family:-apple-system,"Segoe UI",Roboto,sans-serif; padding:32px 16px 56px; }}
  main {{ max-width:760px; margin:0 auto; }}
  h1 {{ font-family:Georgia,serif; font-weight:400; font-size:30px; margin:0 0 6px; }}
  .intro {{ color:var(--soft); line-height:1.55; margin:0 0 6px; max-width:62ch; }}
  .intro a {{ color:var(--accent); }}
  ul {{ list-style:none; padding:0; margin:26px 0 0; display:grid; gap:12px; }}
  .ficha {{ display:flex; gap:16px; background:var(--surface); border:1px solid var(--line);
           border-radius:10px; padding:16px; }}
  .ficha img {{ border-radius:14px; flex:none; object-fit:cover; background:var(--line); }}
  .cuerpo {{ min-width:0; flex:1; }}
  h2 {{ margin:0; font-size:18px; font-weight:600; }}
  p {{ margin:4px 0 0; }}
  .detalle, .ruta {{ color:var(--soft); font-size:14px; }}
  .acciones {{ display:flex; flex-wrap:wrap; gap:8px; margin-top:12px; }}
  .acciones a {{ font-size:14px; text-decoration:none; color:var(--ink); border:1px solid var(--line);
                border-radius:6px; padding:6px 12px; }}
  .acciones a.ver {{ background:var(--accent); border-color:var(--accent); color:var(--bg); }}
  .url {{ font-size:12.5px; color:var(--soft); margin-top:10px; overflow-wrap:anywhere; }}
  code {{ font-family:ui-monospace,Menlo,monospace; font-size:13px; }}
</style>
</head>
<body>
<main>
  <h1>Panel de tarjetas</h1>
  <p class="intro">Todas las tarjetas están guardadas en el repositorio
    <a href="{REPO}">Obrerito/apps-hijos</a> de GitHub: una carpeta por tarjeta.
    Lo que se guarda ahí se publica solo en <code>obrerito.github.io/apps-hijos/</code>.</p>
  <p class="intro">Cómo se modifica y cómo se crea una nueva: <a href="{REPO}/blob/main/LEEME.md">LEEME</a>.</p>
  <ul>
{chr(10).join(fichas)}
  </ul>
</main>
</body>
</html>
"""
    (RAIZ / "panel").mkdir(exist_ok=True)
    (RAIZ / "panel" / "index.html").write_text(pagina, encoding="utf-8")
    print(f"✓ panel ({len(fichas)} tarjetas)")


if __name__ == "__main__":
    pedidas = sys.argv[1:]
    for carpeta in carpetas_de_tarjetas():
        if (carpeta / "datos.json").exists() and (not pedidas or carpeta.name in pedidas):
            generar_tarjeta(carpeta)
    generar_panel()
