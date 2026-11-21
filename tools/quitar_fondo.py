"""
Quita el fondo de los logos y genera las versiones que usa la web.

Uso (desde la carpeta huayra):
    python tools/quitar_fondo.py

Lee:
    originales/cotundo_trail.jpg   logo de Jumandi Trail (fondo crema con petroglifos)
    originales/huayra_logo.jpg     escudo del Grupo Huayra (fondo turquesa)

Crea:
    jumandi/img/logo-jumandi-oscuro.png   colores originales, para fondos claros
    jumandi/img/logo-jumandi-claro.png    líneas color arena, para fondos oscuros
    jumandi/img/rostro-jumandi-claro.png  solo el rostro (marca del menú)
    jumandi/img/favicon-32.png, apple-touch-icon.png, icono-512.png
    assets/img/huayra-logo.png            escudo Huayra sin el fondo exterior

Idea de cada método (en términos de datos):
  - Logo Jumandi: tiene tres "tintas" (azul de las líneas, gris del relleno del rostro
    y naranja) sobre un fondo crema. Cada píxel se explica como la mezcla de dos colores
    (fondo+tinta, o gris+azul dentro del rostro): probamos cada pareja, nos quedamos con
    la que deja menos error (residuo) y la proporción de la mezcla nos da la opacidad.
    Los petroglifos del fondo son una mezcla muy débil con el gris, así que un umbral
    los deja transparentes, y luego borramos manchitas sueltas con componentes conexas.
  - Escudo Huayra: el turquesa de afuera y el de adentro son el mismo color, así
    que no sirve borrar por color. Hacemos un "relleno por inundación" desde las
    esquinas (como el bote de pintura de Paint) y solo se borra lo conectado al borde.
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

RAIZ = Path(__file__).resolve().parent.parent
ORIG = RAIZ / "originales"
IMG_JUMANDI = RAIZ / "jumandi" / "img"
IMG_COMUN = RAIZ / "assets" / "img"

ARENA_CLARA = np.array([240, 214, 186], float)  # reemplaza al azul en la versión para fondos oscuros
OPACIDAD_RELLENO_CLARO = 0.0                    # relleno gris del rostro en la versión clara (0 = sin relleno)
ROSTRO_HASTA = 0.58      # fracción de la altura donde termina el rostro y empieza la palabra "Jumandi"
PETROLEO = (10, 29, 36)  # fondo de la web (para el favicon)


def recortar(img: Image.Image, margen: int = 8) -> Image.Image:
    """Recorta al área donde hay algo visible (alfa > 0) dejando un pequeño margen."""
    caja = img.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
    x0, y0, x1, y1 = caja
    return img.crop((max(x0 - margen, 0), max(y0 - margen, 0),
                     min(x1 + margen, img.width), min(y1 + margen, img.height)))


def rampa(x, desde, hasta):
    """0 por debajo de 'desde', 1 por encima de 'hasta' y una subida lineal entre ambos."""
    return np.clip((x - desde) / (hasta - desde), 0, 1)


def logo_jumandi():
    rgb = np.asarray(Image.open(ORIG / "cotundo_trail.jpg").convert("RGB"), float)
    h, w, _ = rgb.shape
    pix = rgb.reshape(-1, 3)
    luz = pix @ [0.299, 0.587, 0.114]

    # Colores detectados del propio logo (así sirve aunque cambien un poco el diseño)
    esquinas = np.concatenate([rgb[:40, :40].reshape(-1, 3), rgb[:40, -40:].reshape(-1, 3),
                               rgb[-40:, :40].reshape(-1, 3), rgb[-40:, -40:].reshape(-1, 3)])
    fondo = np.median(esquinas, axis=0)
    azul = np.median(pix[luz < np.percentile(luz, 4)], axis=0)
    gris = np.median(pix[(np.abs(luz - 146) < 14) & (np.ptp(pix, axis=1) < 40)], axis=0)
    naranja = np.median(pix[(pix[:, 0] > 170) & (pix[:, 0] - pix[:, 2] > 110)], axis=0)

    def mezcla(a, b):
        """Proporción t (0 = color a, 1 = color b) y error de explicar el píxel así."""
        d = b - a
        t = np.clip(((rgb - a) @ d) / (d @ d), 0, 1)
        return t, np.linalg.norm(rgb - (a + t[..., None] * d), axis=2)

    t_az, r_az = mezcla(fondo, azul)
    t_gr, r_gr = mezcla(fondo, gris)
    t_na, r_na = mezcla(fondo, naranja)
    s, r_ga = mezcla(gris, azul)  # dentro del rostro: del gris al azul
    mejor = np.argmin(np.stack([r_az, r_gr, r_na, r_ga]), axis=0)

    # Cuánto hay de cada tinta en cada píxel (0 a 1)
    f_azul = np.where(mejor == 0, rampa(t_az, 0.15, 0.85), np.where(mejor == 3, s, 0.0))
    f_gris = np.where(mejor == 1, rampa(t_gr, 0.55, 0.90), np.where(mejor == 3, 1 - s, 0.0))
    f_naranja = np.where(mejor == 2, rampa(t_na, 0.15, 0.85), 0.0)

    # Limpieza: se borran las manchitas sueltas (restos de petroglifos). Una letra real
    # llega a opacidad casi total; un resto de petroglifo se queda en tinta débil o diminuta.
    total = f_azul + f_gris + f_naranja
    etiquetas, n = ndimage.label(total > 0.3)
    indices = np.arange(1, n + 1)
    areas = ndimage.sum(np.ones_like(etiquetas), etiquetas, index=indices)
    picos = ndimage.maximum(total, etiquetas, index=indices)
    pequenas = np.isin(etiquetas, indices[(areas < 25) | (picos < 0.8)])
    ruido = ~ndimage.binary_dilation(etiquetas > 0, iterations=2) | ndimage.binary_dilation(pequenas, iterations=2)
    f_azul, f_gris, f_naranja = (np.where(ruido, 0.0, f) for f in (f_azul, f_gris, f_naranja))

    def componer(color_azul, color_gris, opacidad_gris):
        fg = f_gris * opacidad_gris
        alfa = np.clip(f_azul + fg + f_naranja, 0, 1)
        suma = np.maximum(f_azul + fg + f_naranja, 1e-6)[..., None]
        color = (f_azul[..., None] * color_azul + fg[..., None] * color_gris
                 + f_naranja[..., None] * naranja) / suma
        return Image.fromarray(np.dstack([color, alfa * 255]).astype(np.uint8))

    oscuro = recortar(componer(azul, gris, 1.0))
    claro_completo = componer(ARENA_CLARA, gris, OPACIDAD_RELLENO_CLARO)
    claro = recortar(claro_completo)
    for img, nombre in [(oscuro, "logo-jumandi-oscuro.png"), (claro, "logo-jumandi-claro.png")]:
        img.thumbnail((800, 1150), Image.LANCZOS)
        # Paleta de 128 colores: el logo tiene pocas tintas, así el PNG pesa mucho menos
        img.quantize(128, method=Image.Quantize.FASTOCTREE).save(IMG_JUMANDI / nombre, optimize=True)

    # Solo el rostro: las piezas del dibujo que empiezan antes de la palabra "Jumandi"
    corte = int(h * ROSTRO_HASTA)
    piezas = ndimage.find_objects(etiquetas)
    del_rostro = [i + 1 for i, caja in enumerate(piezas)
                  if caja is not None and caja[0].start < corte and areas[i] >= 400 and picos[i] >= 0.8]
    mascara = ndimage.binary_dilation(np.isin(etiquetas, del_rostro), iterations=3)
    rostro_rgba = np.asarray(claro_completo).copy()
    rostro_rgba[..., 3] = np.where(mascara, rostro_rgba[..., 3], 0)
    rostro = recortar(Image.fromarray(rostro_rgba))
    rostro.thumbnail((400, 400), Image.LANCZOS)
    rostro.quantize(128, method=Image.Quantize.FASTOCTREE).save(IMG_JUMANDI / "rostro-jumandi-claro.png", optimize=True)

    # Íconos de pestaña: rostro arena sobre cuadrado petróleo con esquinas redondeadas
    for nombre, lado in [("favicon-32.png", 32), ("apple-touch-icon.png", 180), ("icono-512.png", 512)]:
        lienzo = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
        ImageDraw.Draw(lienzo).rounded_rectangle([0, 0, lado - 1, lado - 1],
                                                 radius=int(lado * 0.22), fill=PETROLEO + (255,))
        marca = rostro.copy()
        marca.thumbnail((int(lado * 0.78), int(lado * 0.78)), Image.LANCZOS)
        lienzo.alpha_composite(marca, ((lado - marca.width) // 2, (lado - marca.height) // 2))
        lienzo.save(IMG_JUMANDI / nombre, optimize=True)

    print(f"Logo Jumandi listo  (fondo {fondo.round().astype(int)}, azul {azul.round().astype(int)}, "
          f"gris {gris.round().astype(int)}, naranja {naranja.round().astype(int)})")


def logo_huayra():
    original = Image.open(ORIG / "huayra_logo.jpg").convert("RGB")
    rgb = np.asarray(original, float)
    h, w, _ = rgb.shape
    turquesa = np.median(rgb[:30, :30].reshape(-1, 3), axis=0)

    # Relleno por inundación desde las 4 esquinas con un color "testigo" (magenta)
    marcado = original.copy()
    for esquina in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
        ImageDraw.floodfill(marcado, esquina, (255, 0, 255), thresh=70)
    m = np.asarray(marcado)
    es_fondo = (m[..., 0] == 255) & (m[..., 1] == 0) & (m[..., 2] == 255)

    # Banda de 3 px alrededor del escudo: ahí el color es mezcla turquesa/negro
    mascara = Image.fromarray((es_fondo * 255).astype(np.uint8))
    ampliada = np.asarray(mascara.filter(ImageFilter.MaxFilter(7))) > 0
    banda = ampliada & ~es_fondo

    alfa = np.where(es_fondo, 0.0, 1.0)
    dist = np.linalg.norm(rgb - turquesa, axis=2) / np.linalg.norm(turquesa)
    alfa = np.where(banda, np.clip(dist, 0, 1), alfa)
    color = np.where(banda[..., None], 0.0, rgb)  # el borde del escudo es negro

    rgba = np.dstack([color, alfa * 255]).astype(np.uint8)
    escudo = recortar(Image.fromarray(rgba), margen=4)
    escudo.thumbnail((700, 700), Image.LANCZOS)
    escudo.save(IMG_COMUN / "huayra-logo.png", optimize=True)
    print(f"Escudo Huayra listo ({escudo.width}x{escudo.height})")


if __name__ == "__main__":
    IMG_JUMANDI.mkdir(parents=True, exist_ok=True)
    IMG_COMUN.mkdir(parents=True, exist_ok=True)
    logo_jumandi()
    logo_huayra()
