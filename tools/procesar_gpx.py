"""
Procesa el GPX de la ruta y genera todo lo que la web necesita.

Uso (desde la carpeta huayra):
    python tools/procesar_gpx.py
    python tools/procesar_gpx.py originales/otra_ruta.gpx      (si cambia la ruta)

Crea:
    jumandi/rutas/ruta-jumandi-8k.gpx   GPX limpio (solo lat, lon y altura) para Garmin
    jumandi/rutas/ruta-jumandi-8k.kml   KML para Google Earth / Google Maps
    jumandi/js/ruta-datos.js            números y perfil que dibuja la altimetría y el mapa

Pasos (es un mini pipeline de datos):
  1. Leer los puntos (lat, lon, altura) del XML.
  2. Distancia acumulada con la fórmula de haversine (distancia sobre una esfera).
  3. Suavizar la altura con una media móvil, porque la altura de Strava viene de un
     modelo digital de terreno y trae "dientes de sierra" que inflan el desnivel.
  4. Desnivel positivo/negativo con histéresis: solo cuenta una subida o bajada
     cuando supera UMBRAL_DESNIVEL metros, así el ruido no suma.
  5. Remuestrear el perfil cada PASO_PERFIL metros para que el gráfico sea liviano.
"""
import json
import math
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
GPX_ENTRADA = RAIZ / "originales" / "Ruta_jumandi_trail_2027.gpx"
SALIDA_RUTAS = RAIZ / "jumandi" / "rutas"
SALIDA_JS = RAIZ / "jumandi" / "js" / "ruta-datos.js"

NOMBRE = "Ruta Jumandi 8K · Jumandi Trail Running 2027"
ARCHIVO_BASE = "ruta-jumandi-8k"
VENTANA_SUAVIZADO = 5     # puntos de la media móvil
UMBRAL_DESNIVEL = 2.0     # metros
PASO_PERFIL = 50          # metros entre puntos del perfil
RADIO_TIERRA = 6_371_000  # metros


def leer_gpx(ruta: Path):
    ns = {"g": "http://www.topografix.com/GPX/1/1"}
    raiz = ET.parse(ruta).getroot()
    puntos = []
    for p in raiz.iterfind(".//g:trkpt", ns) or raiz.iterfind(".//g:rtept", ns):
        ele = p.find("g:ele", ns)
        puntos.append((float(p.get("lat")), float(p.get("lon")),
                       float(ele.text) if ele is not None else 0.0))
    if not puntos:
        sys.exit("No encontré puntos <trkpt> ni <rtept> en el GPX.")
    return puntos


def haversine(a, b):
    lat1, lon1, lat2, lon2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 2 * RADIO_TIERRA * math.asin(math.sqrt(h))


def media_movil(valores, ventana):
    medio = ventana // 2
    salida = []
    for i in range(len(valores)):
        tramo = valores[max(0, i - medio): i + medio + 1]
        salida.append(sum(tramo) / len(tramo))
    return salida


def desniveles(alturas, umbral):
    subida = bajada = 0.0
    referencia = alturas[0]
    for h in alturas[1:]:
        if h - referencia >= umbral:
            subida += h - referencia
            referencia = h
        elif referencia - h >= umbral:
            bajada += referencia - h
            referencia = h
    return subida, bajada


def interpolar(distancias, alturas, x):
    for i in range(1, len(distancias)):
        if distancias[i] >= x:
            d0, d1 = distancias[i - 1], distancias[i]
            f = 0 if d1 == d0 else (x - d0) / (d1 - d0)
            return alturas[i - 1] + f * (alturas[i] - alturas[i - 1])
    return alturas[-1]


def escribir_gpx(puntos, destino: Path):
    trkpts = "\n".join(f'      <trkpt lat="{la:.6f}" lon="{lo:.6f}"><ele>{el:.1f}</ele></trkpt>'
                       for la, lo, el in puntos)
    destino.write_text(f"""<?xml version="1.0" encoding="UTF-8"?>
<gpx version="1.1" creator="Grupo Huayra Bike &amp; Trail" xmlns="http://www.topografix.com/GPX/1/1">
  <metadata>
    <name>{NOMBRE}</name>
    <desc>Salida y meta en Cotundo, Napo, Ecuador. Domingo 7 de febrero de 2027, 08:00.</desc>
  </metadata>
  <trk>
    <name>{NOMBRE}</name>
    <trkseg>
{trkpts}
    </trkseg>
  </trk>
</gpx>
""", encoding="utf-8")


def escribir_kml(puntos, destino: Path):
    coords = " ".join(f"{lo:.6f},{la:.6f},{el:.1f}" for la, lo, el in puntos)
    la0, lo0, el0 = puntos[0]
    # En KML el color va como aabbggrr: naranja #CA7842 -> ff4278ca
    destino.write_text(f"""<?xml version="1.0" encoding="UTF-8"?>
<kml xmlns="http://www.opengis.net/kml/2.2">
  <Document>
    <name>{NOMBRE}</name>
    <Style id="ruta"><LineStyle><color>ff4278ca</color><width>4</width></LineStyle></Style>
    <Placemark>
      <name>Salida y meta · Cotundo</name>
      <Point><coordinates>{lo0:.6f},{la0:.6f},{el0:.1f}</coordinates></Point>
    </Placemark>
    <Placemark>
      <name>{NOMBRE}</name>
      <styleUrl>#ruta</styleUrl>
      <LineString><tessellate>1</tessellate><coordinates>{coords}</coordinates></LineString>
    </Placemark>
  </Document>
</kml>
""", encoding="utf-8")


def main():
    entrada = Path(sys.argv[1]) if len(sys.argv) > 1 else GPX_ENTRADA
    puntos = leer_gpx(entrada)

    distancias = [0.0]
    for a, b in zip(puntos, puntos[1:]):
        distancias.append(distancias[-1] + haversine(a, b))
    total = distancias[-1]

    crudas = [p[2] for p in puntos]
    suaves = media_movil(crudas, VENTANA_SUAVIZADO)
    d_pos, d_neg = desniveles(suaves, UMBRAL_DESNIVEL)
    d_pos_crudo, d_neg_crudo = desniveles(crudas, 0.0)

    perfil = []
    x = 0.0
    while x < total:
        perfil.append([round(x / 1000, 3), round(interpolar(distancias, suaves, x), 1)])
        x += PASO_PERFIL
    perfil.append([round(total / 1000, 3), round(suaves[-1], 1)])

    i_max = max(range(len(suaves)), key=suaves.__getitem__)
    i_min = min(range(len(suaves)), key=suaves.__getitem__)
    cierre = haversine(puntos[0], puntos[-1])

    datos = {
        "nombre": NOMBRE,
        "distancia_km": round(total / 1000, 2),
        "desnivel_pos": round(d_pos),
        "desnivel_neg": round(d_neg),
        "alt_min": round(suaves[i_min]),
        "alt_max": round(suaves[i_max]),
        "km_alt_max": round(distancias[i_max] / 1000, 2),
        "alt_salida": round(suaves[0]),
        "perfil": perfil,
        "trazado": [[round(la, 6), round(lo, 6)] for la, lo, _ in puntos],
    }

    SALIDA_RUTAS.mkdir(parents=True, exist_ok=True)
    escribir_gpx(puntos, SALIDA_RUTAS / f"{ARCHIVO_BASE}.gpx")
    escribir_kml(puntos, SALIDA_RUTAS / f"{ARCHIVO_BASE}.kml")
    SALIDA_JS.write_text(
        "// ARCHIVO GENERADO por tools/procesar_gpx.py. No lo edites a mano:\n"
        "// si cambia la ruta, reemplaza el GPX y vuelve a correr el script.\n"
        f"window.RUTA = {json.dumps(datos, ensure_ascii=False, separators=(',', ':'))};\n",
        encoding="utf-8")

    print(f"Puntos leídos ........ {len(puntos)}")
    print(f"Distancia real ....... {total / 1000:.2f} km")
    print(f"Desnivel + / - ....... {d_pos:.0f} m / {d_neg:.0f} m  (sin suavizar: {d_pos_crudo:.0f} / {d_neg_crudo:.0f})")
    print(f"Altitud mín / máx .... {suaves[i_min]:.0f} / {suaves[i_max]:.0f} msnm (máx. en el km {distancias[i_max] / 1000:.2f})")
    print(f"Salida -> meta ....... {cierre:.0f} m de separación")
    print(f"Perfil ............... {len(perfil)} puntos cada {PASO_PERFIL} m")


if __name__ == "__main__":
    main()
