# La Carne es Débil

Libro digital interactivo de Brady Moncada. La aplicación es estática y funciona directamente en GitHub Pages.

## Publicación en GitHub Pages

1. Sube este proyecto a un repositorio de GitHub.
2. En **Settings → Pages**, selecciona **GitHub Actions** como fuente.
3. Haz push a la rama `main` o ejecuta manualmente el workflow **Deploy book to GitHub Pages**.
4. GitHub mostrará la URL pública en la ejecución del workflow.

El archivo `.github/workflows/pages.yml` publica el contenido de la raíz del repositorio. Las rutas son relativas para que funcionen también cuando GitHub Pages usa una URL con el nombre del repositorio.

## Descargas incluidas

La carpeta `downloads/` contiene la edición en `.docx`, `.pdf`, `.epub`, `.html` y `.txt`.
