# discourseAnalyser

Script sencillo para extraer transcripts de canales de YouTube y usarlos después en análisis de discurso.

## Qué hace

- Recorre la pestaña de videos de un canal de YouTube.
- Intenta obtener subtítulos manuales o automáticos.
- Prioriza idiomas `en`, `es` y `de`.
- Guarda cada transcript en un archivo `.txt` dentro de `transcripts/<canal>/`.

## Requisitos

- Python 3.10+
- `yt-dlp`

## Instalación

```powershell
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

## Uso

Ejemplo básico:

```powershell
python extractor.py
```

Con un canal distinto:

```powershell
python extractor.py "https://www.youtube.com/@NombreDelCanal/videos"
```

Con límite personalizado:

```powershell
python extractor.py "https://www.youtube.com/@NombreDelCanal/videos" --limit 25
```

Los archivos se guardan en:

```text
transcripts/<nombre_del_canal>/
```

## Estructura del proyecto

```text
discourseAnalyser/
├── extractor.py
├── prompts/
│   └── discourse_analysis_prompt.md
├── requirements.txt
└── transcripts/
```

## Prompt para análisis de discurso

En [prompts/discourse_analysis_prompt.md](prompts/discourse_analysis_prompt.md) está guardado el prompt base para pegarle el contenido de cualquier transcript y pedir el análisis.

## Notas

- No todos los videos tienen subtítulos disponibles.
- Los transcripts automáticos pueden traer errores fonéticos o falta de puntuación.
- `transcripts/` está ignorado por Git para no subir datos pesados o sensibles por accidente.

## Sugerencia para GitHub

Antes de publicar:

1. Revisa si quieres mantener privados los transcripts ya extraídos.
2. Crea un repositorio vacío en GitHub.
3. Desde esta carpeta ejecuta:

```powershell
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin <TU_URL_DE_GITHUB>
git push -u origin main
```
