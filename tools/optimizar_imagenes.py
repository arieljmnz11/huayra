"""
Convierte las imágenes originales (pesadas) en versiones livianas para la web.

Uso (desde la carpeta huayra):
    python tools/optimizar_imagenes.py

Pones el archivo original en originales/ y agregas una línea a la lista IMAGENES.
El script lo achica (sin deformarlo) y lo guarda en jumandi/img/ con el nombre que
usa la página. Los originales nunca se tocan.

Por qué: una foto de celular pesa 2–5 MB; la web debe cargar rápido con datos móviles,
así que cada imagen debe quedar por debajo de ~400 KB.
"""
from pathlib import Path

from PIL import Image, ImageOps

RAIZ = Path(__file__).resolve().parent.parent
ORIG = RAIZ / "originales"
IMG = RAIZ / "jumandi" / "img"

#  original en originales/   nombre en jumandi/img/    lado más largo (px)
IMAGENES = [
    ("frente.jpg",          "camiseta-frente.jpg",    900),
    ("atras.jpg",           "camiseta-atras.jpg",     900),
    ("indumentaria.jpg",    "kit-completo.jpg",       1400),
    ("tarjeta.jpg",         "tarjeta-8k.jpg",         1280),
    ("medalla.jpg",         "medalla.jpg",            1080),
]


def optimizar(origen: Path, destino: Path, lado_max: int):
    foto = ImageOps.exif_transpose(Image.open(origen)).convert("RGB")  # respeta la rotación del celular
    foto.thumbnail((lado_max, lado_max), Image.LANCZOS)
    foto.save(destino, "JPEG", quality=82, optimize=True, progressive=True)
    antes, despues = origen.stat().st_size / 1024, destino.stat().st_size / 1024
    print(f"{origen.name:<22} -> {destino.name:<22} {foto.width}x{foto.height}  {antes:,.0f} KB -> {despues:,.0f} KB")


if __name__ == "__main__":
    IMG.mkdir(parents=True, exist_ok=True)
    for original, final, lado in IMAGENES:
        if (ORIG / original).exists():
            optimizar(ORIG / original, IMG / final, lado)
        else:
            print(f"(falta originales/{original}, se omite)")
