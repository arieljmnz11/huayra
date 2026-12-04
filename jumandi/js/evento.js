/* ==========================================================================
   JUMANDI TRAIL RUNNING 2027 · DATOS EDITABLES
   --------------------------------------------------------------------------
   Este es el archivo que más vas a tocar. Cambia los valores entre comillas
   o los números, guarda y recarga la página.
   ========================================================================== */
window.EVENTO = {
  // Nombre corto, para el mensaje "¡Hoy se corre ...!" de la cuenta regresiva
  nombre: 'Jumandi',

  // Fecha y hora de la salida (hora de Ecuador, -05:00). Lo usa la cuenta regresiva.
  inicio: '2027-02-07T08:00:00-05:00',

  // Enlace de inscripción (el que les dé la empresa de cronometraje).
  // Mientras esté vacío, los botones dicen "Inscripciones pronto" y llevan a la
  // sección final de la página. Se pega entre las comillas: 'https://...'
  inscripcion: 'https://www.cronotechcarreras.com/eventos/jumandi-trail-running',

  // Deslinde propio (recuadro del programa y enlace del pie de página).
  // false = oculto, porque la empresa de cronometraje lo maneja en la inscripción.
  // true  = se muestra con los botones Leer y Descargar PDF.
  deslinde: false,

  // Categoría infantil (recuadro de categorías y frase en preguntas frecuentes).
  // false = oculta hasta que se confirmen las edades. true = se muestra.
  infantil: false,

  // Edad mínima de 10 años para correr los 8 km (nota bajo las categorías,
  // ficha de la ruta y preguntas frecuentes). true cuando se confirme.
  edadMinima: false,

  // Textos de la salida y la meta en la lista de puntos de la ruta
  salida: 'Cotundo · 08:00',
  meta: 'Cotundo · hidratación, fruta, fisioterapia y medalla finisher',

  // Puntos de hidratación. Por ahora son aproximados (km 3 y km 5).
  // Para agregar otro, copia una línea; para quitarlo, bórrala.
  hidratacion: [
    { km: 3, nombre: 'Hidratación', detalle: 'Ubicación aproximada, por confirmar' },
    { km: 5, nombre: 'Hidratación', detalle: 'Ubicación aproximada, por confirmar' }
  ]
};
