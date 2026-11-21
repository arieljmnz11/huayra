"""
Crea las imágenes de relleno (placeholders) con la proporción exacta de cada foto
y la imagen para compartir en WhatsApp/Facebook.

Uso (desde la carpeta huayra):
    python tools/generar_placeholders.py            solo crea los rellenos que falten
    python tools/generar_placeholders.py --forzar   vuelve a crear TODOS los rellenos

Cuando tengan la foto real, reemplacen el archivo en jumandi/img/ con el MISMO
nombre y la misma proporción. Sin --forzar, este script no la sobrescribe.
La lista completa está en el README.md.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from generar_texturas import curvas_de_nivel

RAIZ = Path(__file__).resolve().parent.parent
IMG = RAIZ / "jumandi" / "img"
ORIG = RAIZ / "originales"
FUENTES = Path("C:/Windows/Fonts")

PETROLEO = (10, 29, 36)
PETROLEO_2 = (20, 53, 65)
ARENA = (237, 206, 175)
NARANJA = (202, 120, 66)

#  archivo                 ancho  alto  proporción  qué foto va
FOTOS = [
    ("portada.jpg",         1920, 1080, "16:9", "Portada · toma aérea o corredores en el sendero (también es la imagen del video mientras carga)"),
    ("ruta-banner.jpg",     2400, 1030, "21:9", "Banner de la ruta · paisaje panorámico del recorrido"),
    ("galeria-01.jpg",      1080, 1350, "4:5",  "Galería · salida en Cotundo"),
    ("galeria-02.jpg",      1620, 1080, "3:2",  "Galería · sendero con lodo"),
    ("galeria-03.jpg",      1080, 1350, "4:5",  "Galería · corredor en lastre"),
    ("galeria-04.jpg",      1620, 1080, "3:2",  "Galería · petroglifos del recorrido"),
    ("galeria-05.jpg",      1080, 1350, "4:5",  "Galería · punto de hidratación"),
    ("galeria-06.jpg",      1080, 1350, "4:5",  "Galería · llegada a la meta"),
    ("galeria-07.jpg",      1620, 1080, "3:2",  "Galería · grupo en la meta o premiación"),
    ("galeria-08.jpg",      1080, 1350, "4:5",  "Galería · detalle de zapatillas, dorsal o medalla"),
    ("grupo-huayra.jpg",    1800, 1200, "3:2",  "Quiénes somos · foto grupal del Grupo Huayra"),
    ("destino-01.jpg",      1600, 1067, "3:2",  "Destino · Cavernas de Jumandi"),
    ("destino-02.jpg",      1600, 1067, "3:2",  "Destino · petroglifos"),
    ("destino-03.jpg",      1600, 1067, "3:2",  "Destino · Cotundo y el valle"),
    ("cierre.jpg",          1920, 1080, "16:9", "Llamada final · corredores en el sendero (se oscurece por encima)"),
    ("auspiciantes.jpg",    1600,  900, "16:9", "Auspiciantes · una sola imagen con todos los logos"),
]


def fuente(nombre, tam):
    return ImageFont.truetype(str(FUENTES / nombre), tam)


def fondo_topografico(ancho, alto, semilla):
    lienzo = Image.new("RGB", (ancho, alto), PETROLEO)
    # degradado diagonal suave
    degradado = Image.linear_gradient("L").resize((ancho, alto))
    lienzo.paste(Image.new("RGB", (ancho, alto), PETROLEO_2), (0, 0), degradado.point(lambda v: v // 2))
    capa = Image.new("RGBA", (ancho, alto), (0, 0, 0, 0))
    trazo = ImageDraw.Draw(capa)
    for i, linea in curvas_de_nivel(ancho, alto, 14, semilla, celda=max(ancho, alto) // 160):
        color = NARANJA + (110,) if i % 5 == 2 else ARENA + (38,)
        trazo.line([tuple(p) for p in linea], fill=color, width=max(2, ancho // 900))
    lienzo.paste(capa, (0, 0), capa)
    return lienzo


def placeholder(nombre, ancho, alto, proporcion, descripcion, semilla):
    img = fondo_topografico(ancho, alto, semilla)
    d = ImageDraw.Draw(img)
    escala = min(ancho, alto) / 1080
    grande = fuente("impact.ttf", int(150 * escala))
    media = fuente("segoeuib.ttf", int(40 * escala))
    chica = fuente("segoeui.ttf", int(32 * escala))

    titulo = f"FOTO {proporcion}"
    medidas = f"{ancho} × {alto} px  ·  {nombre}"
    cx, cy = ancho / 2, alto / 2
    d.text((cx, cy - 70 * escala), titulo, font=grande, fill=ARENA, anchor="mm")
    d.text((cx, cy + 50 * escala), medidas, font=media, fill=NARANJA, anchor="mm")

    # descripción en varias líneas si no entra
    palabras, lineas, actual = descripcion.split(), [], ""
    for p in palabras:
        prueba = f"{actual} {p}".strip()
        if d.textlength(prueba, font=chica) > ancho * 0.8:
            lineas.append(actual)
            actual = p
        else:
            actual = prueba
    lineas.append(actual)
    for k, linea in enumerate(lineas):
        d.text((cx, cy + (115 + 42 * k) * escala), linea, font=chica, fill=ARENA, anchor="mm")

    # marco fino
    m = int(24 * escala)
    d.rectangle([m, m, ancho - m, alto - m], outline=ARENA + (0,), width=max(2, int(2 * escala)))
    img.save(IMG / nombre, quality=78, optimize=True, progressive=True)


def imagen_para_compartir():
    """La imagen que aparece al pegar el enlace en WhatsApp, Facebook, etc. (1200x630)."""
    img = fondo_topografico(1200, 630, 77)
    rostro = Image.open(IMG / "rostro-jumandi-claro.png").convert("RGBA")
    rostro.thumbnail((420, 420), Image.LANCZOS)
    img.paste(rostro, (70, (630 - rostro.height) // 2), rostro)
    d = ImageDraw.Draw(img)
    x = 70 + rostro.width + 60
    d.text((x, 150), "2.ª EDICIÓN · DOMINGO 7 DE FEBRERO DE 2027", font=fuente("segoeuib.ttf", 26), fill=NARANJA)
    d.text((x, 185), "JUMANDI", font=fuente("impact.ttf", 150), fill=ARENA)
    d.text((x, 350), "TRAIL RUNNING · 8K", font=fuente("impact.ttf", 62), fill=ARENA)
    d.text((x, 440), "Valle Sagrado de Cotundo · Napo", font=fuente("segoeui.ttf", 32), fill=ARENA)
    d.text((x, 485), "Organiza Grupo Huayra Bike & Trail", font=fuente("segoeui.ttf", 26), fill=(169, 180, 179))
    img.save(IMG / "compartir.jpg", quality=85, optimize=True)


if __name__ == "__main__":
    IMG.mkdir(parents=True, exist_ok=True)
    forzar = "--forzar" in sys.argv
    creados = 0
    for k, (nombre, ancho, alto, proporcion, descripcion) in enumerate(FOTOS):
        if forzar or not (IMG / nombre).exists():
            placeholder(nombre, ancho, alto, proporcion, descripcion, semilla=100 + k)
            creados += 1
    imagen_para_compartir()
    print(f"{creados} placeholders nuevos + compartir.jpg en {IMG}")
