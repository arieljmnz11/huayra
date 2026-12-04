# Estado del proyecto (4 dic 2026)

## 1. En qué estábamos y qué quedó terminado

Página informativa de **Jumandi Trail Running 2027** (2.ª edición, 8K, domingo 7 feb 2027,
Cotundo) dentro del sitio del Grupo Huayra. La v1 está completa y subida a GitHub
(`arieljmnz11/huayra`, rama `main`, sin cambios pendientes de subir).

Desde el 4 dic está publicada con GitHub Pages (rama `main`, carpeta raíz) en
https://arieljmnz11.github.io/huayra/jumandi/ . La raíz `/huayra/` redirige ahí.

Ya funciona:
- Portada con cuenta regresiva.
- Ruta con altimetría y mapa hechos a partir del GPX real (7,58 km, +175/−161 m).
- Categorías: 7 en varones y 6 en damas (confirmadas por Ariel el 4 dic). La categoría infantil y la edad mínima de 10 años están **ocultas** hasta que se confirmen (`infantil` y `edadMinima` en `jumandi/js/evento.js`). Cuando `edadMinima` pase a `true`, aparece la frase "Desde los 10 años…" después de "Cada categoría se abre con un mínimo de 10 participantes.", el dato en la ficha de la ruta y en la pregunta frecuente de menores.
- Kit con imágenes reales: camiseta, medalla 3D e indumentaria.
- Tarjeta 8K en la ficha de la ruta.
- Programa, cómo llegar, preguntas frecuentes y contactos.
- Deslinde propio (HTML y PDF): existe pero está **oculto** desde el 4 dic, porque Cronotech lo maneja en la inscripción. Se vuelve a mostrar con `deslinde: true` en `jumandi/js/evento.js`. `deslinde.html` y el PDF siguen publicados, solo que sin enlaces.
- Botón de inscripción con el enlace de Cronotech.

Páginas en preparación de las otras dos carreras (4 dic). **Solo están en la laptop de Ariel, sin commit**: Ariel pidió publicar solo lo de Jumandi. Lo que no está en el repo: `chiuta/`, `tenaquerido/`, `assets/css/tema-*.css`, los cambios de `assets/css/huayra.css` (colores como variables y sección 14) y los del `README.md`. Se suben juntos cuando Ariel diga.
- `chiuta/` (Desafío Cerro Chiuta) y `tenaquerido/` (Tena Querido, nocturna): portada con dibujo SVG propio, "Lo que viene", categorías iguales a Jumandi, contacto y pie. Llevan `noindex` para que Google no las muestre hasta tener fecha y fotos.
- Colores sacados de los flyers anteriores (en `C:/Users/Ariel/Downloads/huayra`, no están en el repo): `assets/css/tema-chiuta.css` (selva, taupe de la montaña, naranja 1.ª edición, magenta 2.ª edición, amarillo) y `assets/css/tema-tenaquerido.css` (noche, luna, turquesa y rayos rojo/coral/naranja de la camiseta).
- Los textos de los flyers no se usaron porque eran de ediciones anteriores.

Lo último que se hizo antes (7 nov):
- Se cambiaron las categorías por las nuevas, con Pre Juvenil.
- Se puso el kit de 10 elementos.
- Se reescribió `quitar_fondo.py` para el logo nuevo, que trae petroglifos de fondo.
- Se agregó `optimizar_imagenes.py`.

## 2. Pendiente, por prioridad

1. **Dominio propio.**
   - GitHub Pages ya está activo y verificado el 4 dic. Cargan todos los recursos menos `video/portada.mp4`, y no hay desborde en computadora ni en celular (375 px).
   - Falta comprar `grupohuayra.com` (sigue libre al 4 dic), agregar el archivo `CNAME`, apuntar los DNS y activar HTTPS.
   - Hasta entonces, la vista previa de WhatsApp no muestra la imagen, porque `og:image` y el JSON-LD ya apuntan a `https://grupohuayra.com/jumandi/`.
   - Antes de difundir el enlace conviene cambiar la foto de portada, que todavía es de relleno (ver punto 5).
2. **GPX:** la salida y la meta quedan a 510 m. Marcelo va a corregir la ruta. Cuando llegue, se reemplaza `originales/Ruta_jumandi_trail_2027.gpx` y se corre `procesar_gpx.py`.
3. **Puntos de hidratación:** los km 3 y 5 son aproximados (`jumandi/js/evento.js`).
4. **Edades de la categoría infantil y edad mínima de 10 años** (más o menos de 5 a 10 años, gratis por WhatsApp con Marcelo). Ambas ocultas. Cuando Ariel confirme, poner `infantil: true` y/o `edadMinima: true` en el `evento.js` de cada carrera.
5. **Fotos y video reales:** siguen como relleno la portada (y `video/portada.mp4`), `ruta-banner`, la galería 01–08, `grupo-huayra`, destino 01–03, `cierre` y `auspiciantes`.
6. **Categorías con menos de 10 inscritos:** no está definido qué pasa con ellas. La web solo dice el mínimo.
7. **Deslinde propio:** oculto mientras Cronotech maneje el deslinde. Si se vuelve a mostrar, conviene que antes lo revise alguien con conocimiento legal.
8. **Portada del grupo y las otras dos carreras:** `chiuta/` y `tenaquerido/` ya tienen página en preparación. Faltan fechas, distancias, rutas (GPX), kit, logos en buena calidad (los de los flyers son capturas), fotos y confirmar el contacto de WhatsApp de cada carrera (hoy usan el de Marcelo, 099 178 6183). Ariel lo va a pedir al grupo. Cuando llegue, se completa cada página con la estructura de Jumandi y se quita el `noindex`. Mientras no exista la portada del grupo, la raíz redirige a la carrera en temporada (`index.html`, una línea). Idea propuesta para la portada: la próxima carrera destacada según la fecha, con opción de fijarla a mano.

## 3. Decisiones no evidentes en el código

- **Una carpeta por carrera** bajo `grupohuayra.com`, porque el grupo organiza al menos tres carreras al año. `assets/` es compartido.
- **Contenido escrito directo en el HTML** (no generado con JS), para que Google y la vista previa de WhatsApp lo lean.
- **La página debe funcionar con doble clic** (`file://`). Por eso no hay `fetch()`: los datos del GPX van como `window.RUTA` en un `.js`. Por eso también la textura de tinta va incrustada en `texturas.css`: si `mask-image` apunta a un archivo, falla por CORS y el texto queda invisible.
- **Desnivel:** se calcula con media móvil de 5 puntos e histéresis de 2 m. Sin eso daba +226 m, inflado por el ruido de Strava.
- **La tarjeta de la distancia ya no se queda fija al hacer scroll.** Es más alta que la pantalla y su parte de abajo no se veía.
- **`_config.yml` saca del sitio publicado** `ESTADO.md`, `README.md`, `originales/` y `tools/`. Siguen en el repo, que es público. Si se agrega otra nota o carpeta interna, hay que sumarla ahí.
- **Colores por carrera:** `huayra.css` tiene los de Jumandi como variables (también en versión `-rgb` para las transparencias). Cada tema (`tema-*.css`) solo cambia esas variables. En Tena Querido `--naranja` es turquesa y `--turquesa` es coral: los nombres vienen de Jumandi y se mantuvieron para no tocar el CSS compartido.
- **Interruptores:** cualquier bloque con `data-interruptor="nombre" hidden` se muestra solo si `nombre: true` en el `evento.js` de la carrera. Van ocultos en el HTML (no los oculta el JS), así no parpadean al cargar.
- **Los textos públicos no nombran la plataforma de inscripción.** Solo el enlace en `evento.js` la define.
- **Los textos para el público evitan los dos puntos**, por preferencia del grupo.

## 4. Problemas conocidos

- **Panel de navegador de la app de Claude:** muestra los archivos locales sin CSS ni JS, así que no sirve para revisar la copia local. La versión publicada en GitHub Pages sí se ve bien ahí.
- **Consola:** la página da un error 404 de `video/portada.mp4` hasta que exista el video.
- **`quitar_fondo.py`:** recorta el rostro con `ROSTRO_HASTA = 0.58`. Si cambia la composición del logo, hay que ajustar ese valor.
- **`generar_placeholders.py`:** usa fuentes de `C:/Windows/Fonts` (Impact y Segoe UI), así que solo corre en Windows.
- **Tildes en la consola:** algunas consolas de Windows las muestran mal en la salida de los scripts. Es solo visual.

## 5. Levantar en otra laptop

```bash
git clone https://github.com/arieljmnz11/huayra.git
pip install numpy pillow scipy matplotlib
```

**Pruebas:**
- No hay pruebas automáticas en el repo. Las de esta sesión usaron un script temporal que ya no existe: manejaba Edge sin ventana mediante su protocolo de depuración.
- Para revisar a mano, abre `jumandi/index.html` en el navegador, en ancho de computadora y en modo celular (F12 → 390 px).
- Revisa que no haya desborde horizontal y que la altimetría, el mapa y el botón de inscripción funcionen.
