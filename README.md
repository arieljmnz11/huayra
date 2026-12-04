# Grupo Huayra · páginas de carrera

Web estática (HTML + CSS + JavaScript, sin servidor ni base de datos) para las carreras del
Grupo Huayra Bike & Trail. La primera es **Jumandi Trail Running 2027** (2.ª edición, 8K,
Cotundo, domingo 7 de febrero de 2027). **Desafío Cerro Chiuta** (`chiuta/`) y **Tena Querido**
(`tenaquerido/`, nocturna) tienen por ahora una página en preparación, con sus colores y
categorías, a la espera de fecha, ruta y fotos.

## Cómo verla en tu computadora

- **Rápido:** doble clic en `jumandi/index.html`. Necesitas internet para las fuentes y los mapas.
- **Mejor, mientras editas:** abre la carpeta `huayra` en VS Code, instala la extensión
  *Live Server*, clic derecho en `jumandi/index.html` → *Open with Live Server*. La página se
  recarga sola cada vez que guardas.

## Qué hay en cada carpeta

```
huayra/
├── index.html            Redirige a /jumandi/ (luego será la portada del grupo)
├── assets/               Lo que comparten TODAS las carreras de Huayra
│   ├── css/huayra.css    Diseño: colores (los de Jumandi), fuentes, botones, secciones
│   ├── css/tema-*.css    Colores de Chiuta y Tena Querido (solo cambian variables)
│   ├── css/texturas.css  Textura de tinta gastada (generada con Python)
│   ├── js/huayra.js      Interacciones: menú, cuenta regresiva, altimetría, mapa, carrusel
│   └── img/              Escudo Huayra y curvas de nivel
├── jumandi/              La página de esta carrera
│   ├── index.html        Todo el contenido y los textos
│   ├── deslinde.html     Deslinde imprimible
│   ├── js/evento.js      ← DATOS EDITABLES (inscripción, hidratación, fecha)
│   ├── js/ruta-datos.js  Datos del GPX (generado con Python, no editar)
│   ├── img/              Logos, camiseta y fotos (por ahora de relleno)
│   ├── video/            Aquí va portada.mp4
│   ├── rutas/            GPX y KML que se descargan
│   └── docs/             PDF del deslinde
├── chiuta/               Desafío Cerro Chiuta (en preparación)
│   ├── index.html
│   └── js/evento.js      ← DATOS EDITABLES (fecha, inscripción, interruptores)
├── tenaquerido/          Tena Querido, carrera nocturna (en preparación)
│   ├── index.html
│   └── js/evento.js
├── tools/                Scripts de Python (no se publican como página)
└── originales/           Archivos originales que nos pasaste
```

## Lo que más vas a editar

| Quiero cambiar…                  | Dónde                                                                      |
|----------------------------------|----------------------------------------------------------------------------|
| Enlace de inscripción            | `<carrera>/js/evento.js` → `inscripcion: '...'`                            |
| Mostrar u ocultar bloques        | `<carrera>/js/evento.js` → `deslinde`, `infantil`, `edadMinima` (`true`/`false`) |
| Puntos de hidratación            | `jumandi/js/evento.js` → lista `hidratacion`                               |
| Categorías                       | `jumandi/index.html`, sección `CATEGORÍAS`                                 |
| Textos                           | `jumandi/index.html` (cada sección tiene un comentario `<!-- === ... === -->`) |
| Colores de Jumandi               | `assets/css/huayra.css`, bloque `:root` al inicio                          |
| Colores de Chiuta / Tena Querido | `assets/css/tema-chiuta.css`, `assets/css/tema-tenaquerido.css`            |

## Fotos y video: qué va en cada archivo

Reemplaza el archivo en `jumandi/img/` **con el mismo nombre y la misma proporción**.
Cada relleno muestra su proporción y medidas.

| Archivo                              | Proporción | Tamaño       | Qué foto                                   |
|--------------------------------------|-----------|--------------|--------------------------------------------|
| `portada.jpg`                        | 16:9      | 1920 × 1080  | Portada (también es la imagen del video mientras carga) |
| `ruta-banner.jpg`                    | 21:9      | 2400 × 1030  | Paisaje panorámico del recorrido           |
| `galeria-01, 03, 05, 06, 08.jpg`     | 4:5       | 1080 × 1350  | Verticales: personas                       |
| `galeria-02, 04, 07.jpg`             | 3:2       | 1620 × 1080  | Horizontales: sendero, petroglifos, grupo  |
| `grupo-huayra.jpg`                   | 3:2       | 1800 × 1200  | Foto grupal del Grupo Huayra               |
| `destino-01, 02, 03.jpg`             | 3:2       | 1600 × 1067  | Cavernas de Jumandi, petroglifos, el valle |
| `cierre.jpg`                         | 16:9      | 1920 × 1080  | Fondo de la llamada final                  |
| `auspiciantes.jpg`                   | 16:9      | 1600 × 900   | Una sola imagen con todos los logos        |
| `compartir.jpg`                      | 1,91:1    | 1200 × 630   | Lo que se ve al compartir el link (ya está hecha) |
| `video/portada.mp4`                  | 16:9      | 1920 × 1080  | 10–20 s, sin audio, MP4, menos de 8 MB     |

Consejos: pide las fotos originales por Drive (WhatsApp las comprime) y procura que cada
foto pese menos de 400 KB.

**Imágenes que ya son reales** (no son rellenos): se guardan en `originales/` y
`python tools/optimizar_imagenes.py` crea su versión liviana en `jumandi/img/`.

| Original en `originales/` | En la página (`jumandi/img/`) | Dónde aparece                    |
|---------------------------|-------------------------------|----------------------------------|
| `frente.jpg`, `atras.jpg` | `camiseta-frente/atras.jpg`   | Kit, miniaturas de la camiseta   |
| `medalla.jpg`             | `medalla.jpg`                 | Kit, miniatura de la medalla     |
| `indumentaria.jpg`        | `kit-completo.jpg`            | Kit, imagen grande               |
| `tarjeta.jpg`             | `tarjeta-8k.jpg`              | Tarjeta de la distancia (ruta)   |

Para una foto nueva, agrega una línea a la lista `IMAGENES` de ese script.

## Scripts de Python (carpeta `tools/`)

Se corren desde la carpeta `huayra`, por ejemplo `python tools/procesar_gpx.py`.
Necesitan `numpy`, `pillow`, `scipy` y `contourpy` (este último viene con `matplotlib`).

| Script                     | Qué hace                                                   | Cuándo correrlo                    |
|----------------------------|------------------------------------------------------------|------------------------------------|
| `procesar_gpx.py`          | Distancia, desnivel, KML, GPX limpio y datos de altimetría | Si cambia la ruta (nuevo GPX)      |
| `quitar_fondo.py`          | Logos sin fondo + íconos de pestaña                         | Si cambian los logos               |
| `generar_texturas.py`      | Tinta gastada y curvas de nivel                            | Solo si quieres otro "dibujo"      |
| `optimizar_imagenes.py`    | Versiones livianas de las imágenes de `originales/`        | Cuando agregues o cambies una imagen real |
| `generar_placeholders.py`  | Rellenos que falten + imagen para compartir                | Si cambia el logo (no pisa fotos reales; `--forzar` sí) |

## Mostrar u ocultar información sin borrarla

Los bloques con `data-interruptor="nombre"` en el HTML van ocultos y aparecen cuando
`nombre: true` en el `js/evento.js` de esa carrera. Hoy se usan para el deslinde propio,
la categoría infantil y la edad mínima de 10 años. Para ocultar algo nuevo, agrega al HTML
`data-interruptor="loquesea" hidden` y en `evento.js` la línea `loquesea: false`.

## Deslinde

Hoy está oculto (`deslinde: false`), porque la empresa de cronometraje lo maneja.
Edita `jumandi/deslinde.html` y vuelve a generar el PDF (PowerShell, desde `huayra`):

```powershell
& "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" --headless=new --no-pdf-header-footer --virtual-time-budget=8000 --print-to-pdf="$PWD\jumandi\docs\deslinde-jumandi-2027.pdf" "$PWD\jumandi\deslinde.html"
```

## Publicar (cuando toque)

1. Subir esta carpeta a un repositorio de GitHub.
2. Activar **GitHub Pages** (Settings → Pages → rama `main`). Queda gratis en
   `https://<usuario>.github.io/<repositorio>/jumandi/`.
3. Comprar `grupohuayra.com`, apuntar sus DNS a GitHub Pages y activar HTTPS.
4. Al estar en GitHub, cada `git push` actualiza la página en un minuto.
