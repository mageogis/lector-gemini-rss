# 📰 Lector RSS & Resumen diario con la API de Gemini

Es un sistema que automatiza el resumen de feeds RSS utilizando la API de Gemini, desarrollado en Python y diseñado para ejecutarse en entornos de terminal minimalistas como Linux (Desktop) y Termux (Android)

## Características
- Procesa feeds RSS/Atom y elimina residuos HTML.
- Controla la cuota de tokens haciendo pausas inteligentes para operar con fluidez dentro del Free Tier de la API.
- Exporta a Markdown como notas diarias.

## Clonar el repositorio

```bash
git clone [https://github.com/mageogis/lector-gemini-rss.git](https://github.com/mageogis/lector-gemini-rss.git)
cd lector-gemini-rss
```

## Cómo lo hice en Linux

Crear carpeta 

```
mkdir ~/lector-gemini-rss
cd ~/lector-gemini-rss
```

Crear y activar el entorno virtual

```
python3 -m venv venv
source venv/bin/activate
```

Instalar el SDK oficial actualizado de Google GenAI

```
pip install google-genai
```

Ve a [aistudio.google.com](http://aistudio.google.com), genera una nueva API Key y la guardas en tu entorno:

```
export GEMINI_API_KEY=<TU_API_KEY_AQUI>
```

Verificar con `nano test_gemini.py`

Ejecutar el script `python3 resumen_diario.py` y listo, el resumen llega a la terminal y la carpeta de "resumen_obsidian". 

Obsidian es una aplicación para crear notas en Markdown, algo que llaman también como "segundo cerebro", es lo que utilizo para estudiar, guardar apuntes y procesos.
