# Arquitectura y dirección visual

## Producto
Libro digital interactivo, estático y adaptable, construido como una experiencia de lectura web para celular, tableta y computadora.

## Dirección visual

- **Movimiento:** editorial de lujo contemporáneo, con tensión introspectiva, contraste cinematográfico y detalles inspirados directamente en la portada.
- **Principios:** lectura primero; contraste dramático; navegación clara; materiales visuales sutiles; controles accesibles.
- **Filosofía de color:** carbón y marfil para reducir distracciones, carmesí como firma visual y oro apagado para dar una sensación de edición cuidada sin competir con la obra.
- **Paradigma de layout:** columna de lectura con navegación lateral flotante en escritorio y barra inferior compacta en móvil.
- **Elementos distintivos:** textura sutil de grano; líneas carmesí y oro apagado; iconos SVG lineales; tarjetas de vidrio oscuro.
- **Interacción:** cada control debe sentirse como una herramienta de lectura, no como decoración. Las transiciones son breves, suaves y respetan `prefers-reduced-motion`.
- **Tipografía:** serif para el cuerpo y títulos de capítulos; sans-serif para interfaz, metadatos y controles.
- **Esencia:** una edición web íntima para leer y compartir una reflexión sobre alma, cuerpo y conciencia. Personalidad: introspectiva, sobria, directa.
- **Voz de interfaz:** “Continúa donde lo dejaste” y “Abre el índice”.
- **Marca:** monograma `L/C` como detalle editorial.
- **Color de firma:** carmesí profundo `#8e1737`.

## Estructura técnica

Aplicación estática sin backend. `index.html` contiene la carcasa; `content.js` contiene la obra estructurada; `app.js` controla navegación, preferencias, compartir y progreso; `styles.css` define responsive y accesibilidad. La portada vive en `public/cover.png`.
