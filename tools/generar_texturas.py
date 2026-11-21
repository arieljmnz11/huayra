"""
Genera las texturas del diseño (se corre una sola vez, o cuando quieras otro "dibujo").

Uso (desde la carpeta huayra):
    python tools/generar_texturas.py

Crea:
    assets/css/texturas.css     la textura de "tinta gastada" de las letras, incrustada
                                en el CSS (así funciona incluso abriendo el HTML con doble clic)
    assets/img/topo-oscuro.svg  curvas de nivel para fondos oscuros
    assets/img/topo-claro.svg   curvas de nivel estilo camiseta, para fondos arena

Cómo funciona:
  - Ruido periódico: generamos ruido aleatorio y lo desenfocamos con la transformada de
    Fourier. Como la FFT trata la imagen como si fuera un toroide, el resultado se puede
    repetir como baldosa sin que se noten las uniones.
  - Tinta gastada: el ruido fino deja puntitos y el ruido medio deja manchas donde la
    "tinta" no pegó. Eso se usa como máscara de opacidad sobre los títulos.
  - Curvas de nivel: tratamos un ruido suave como si fuera un terreno (alturas) y sacamos
    sus isolíneas con contourpy, que es lo mismo que dibuja un mapa topográfico.
"""
import base64
import io
from pathlib import Path

import contourpy
import numpy as np
from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
CSS = RAIZ / "assets" / "css"
IMG = RAIZ / "assets" / "img"


def campo_periodico(alto, ancho, sigma, semilla):
    """Ruido aleatorio desenfocado (gaussiano) que se repite sin costuras."""
    rng = np.random.default_rng(semilla)
    ruido = rng.standard_normal((alto, ancho))
    fy = np.fft.fftfreq(alto)[:, None]
    fx = np.fft.fftfreq(ancho)[None, :]
    filtro = np.exp(-2 * (np.pi ** 2) * (sigma ** 2) * (fx ** 2 + fy ** 2))
    campo = np.real(np.fft.ifft2(np.fft.fft2(ruido) * filtro))
    return (campo - campo.mean()) / campo.std()


def textura_tinta_gastada(lado=480):
    fino = campo_periodico(lado, lado, 0.9, 11)
    medio = campo_periodico(lado, lado, 3.5, 22)
    grande = campo_periodico(lado, lado, 22, 33)

    alfa = np.ones((lado, lado))
    alfa -= 0.22 * np.clip((grande - 0.3) / 1.4, 0, 1)   # zonas de tinta más gastada
    alfa[fino > 1.75] = 0                                  # puntitos
    alfa[medio > 2.05] = 0                                 # manchas
    alfa[(medio > 1.75) & (fino > 0.9)] = 0                # bordes de mancha irregulares

    rgba = np.zeros((lado, lado, 4), np.uint8)
    rgba[..., :3] = 255
    rgba[..., 3] = (alfa * 255).astype(np.uint8)
    buffer = io.BytesIO()
    Image.fromarray(rgba).save(buffer, "PNG", optimize=True)
    datos = base64.b64encode(buffer.getvalue()).decode()

    CSS.mkdir(parents=True, exist_ok=True)
    (CSS / "texturas.css").write_text(
        "/* ARCHIVO GENERADO por tools/generar_texturas.py\n"
        "   Textura de tinta gastada para los títulos (se usa como máscara en huayra.css).\n"
        "   Va incrustada aquí (data URI) para que funcione también al abrir el HTML con doble clic. */\n"
        f':root{{--textura-tinta:url("data:image/png;base64,{datos}")}}\n',
        encoding="utf-8")
    print(f"texturas.css ........ {len(datos) / 1024:.0f} KB")


def curvas_de_nivel(ancho, alto, niveles, semilla, celda=8):
    """Devuelve una lista de (indice_nivel, puntos) en coordenadas de pixel."""
    filas, columnas = alto // celda + 1, ancho // celda + 1
    terreno = (campo_periodico(filas, columnas, 12, semilla)
               + 0.30 * campo_periodico(filas, columnas, 4, semilla + 1))
    generador = contourpy.contour_generator(z=terreno)
    lineas = []
    for i, nivel in enumerate(np.linspace(terreno.min() + 0.2, terreno.max() - 0.2, niveles)):
        for linea in generador.lines(nivel):
            if len(linea) > 14:
                lineas.append((i, linea * celda))
    return lineas


def a_trazo_suave(puntos):
    """Convierte una polilínea en un trazo SVG suave (curvas cuadráticas por puntos medios)."""
    p = puntos[::2] if len(puntos) > 12 else puntos
    d = f"M{p[0][0]:.0f} {p[0][1]:.0f}"
    for a, b in zip(p[1:-1], p[2:]):
        d += f"Q{a[0]:.0f} {a[1]:.0f} {(a[0] + b[0]) / 2:.0f} {(a[1] + b[1]) / 2:.0f}"
    return d + f"L{p[-1][0]:.0f} {p[-1][1]:.0f}"


def svg_topografico(nombre, colores, semilla, niveles=22, ancho=1600, alto=1000):
    trazos = []
    for i, linea in curvas_de_nivel(ancho, alto, niveles, semilla):
        color, grosor, opacidad = colores(i)
        trazos.append(f'<path d="{a_trazo_suave(linea)}" stroke="{color}" '
                      f'stroke-width="{grosor}" stroke-opacity="{opacidad}"/>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {ancho} {alto}" '
           f'width="{ancho}" height="{alto}" preserveAspectRatio="xMidYMid slice">'
           f'<g fill="none" stroke-linecap="round" stroke-linejoin="round">'
           + "".join(trazos) + "</g></svg>")
    IMG.mkdir(parents=True, exist_ok=True)
    (IMG / nombre).write_text(svg, encoding="utf-8")
    print(f"{nombre:.<21} {len(svg) / 1024:.0f} KB, {len(trazos)} curvas")


def colores_oscuro(i):
    if i % 7 == 3:
        return "#CA7842", 1.6, 0.55     # naranja Jumandi
    if i % 11 == 6:
        return "#F7AA26", 1.2, 0.35     # amarillo Huayra
    return "#EDCEAF", 1.0, 0.16         # arena


def colores_claro(i):
    # Los mismos tonos de las curvas de la camiseta
    paleta = [("#9E958C", 1.4, 0.8), ("#D8B24A", 1.2, 0.85), ("#1F3F52", 2.0, 0.9),
              ("#9E958C", 1.2, 0.7), ("#E0662A", 2.2, 0.95), ("#9E958C", 1.2, 0.7),
              ("#2B2B2B", 1.8, 0.8)]
    return paleta[i % len(paleta)]


if __name__ == "__main__":
    textura_tinta_gastada()
    svg_topografico("topo-oscuro.svg", colores_oscuro, semilla=5)
    svg_topografico("topo-claro.svg", colores_claro, semilla=9, niveles=16)
