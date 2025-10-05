# Resumen de páginas web a partir de URL

Una página web donde puedes pegar una URL y obtener un resumen del contenido de esa página.

## Requisitos
- Python 3.10+

## Instalación
1. Crear y activar un entorno virtual (opcional pero recomendado):
   - Linux/macOS:
     - python3 -m venv .venv
     - source .venv/bin/activate
2. Instalar dependencias:
   - pip install -r requirements.txt

## Ejecutar
- python app.py
- Abre http://localhost:5000 en tu navegador

## Uso
- Ingresa una URL válida (http o https) y presiona “Resumir”.
- La aplicación llamará a /api/summarize y mostrará el título y un resumen.

## API
- POST /api/summarize
  - Body JSON: { "url": "https://ejemplo.com" }
  - Respuesta: { "title": "...", "summary": ["...", "..."], "url": "..." }

## Notas
- No dependemos de servicios externos de IA. El resumen es extractivo y simple.
- Si la página tiene restricciones (CORS al intentar leer desde el navegador), el backend se encarga de obtener el contenido.
- Si necesitas producción, considera agregar validaciones, límites de tamaño y logs más robustos.
