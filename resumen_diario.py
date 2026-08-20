from datetime import datetime
import os
import time
from bs4 import BeautifulSoup
import feedparser
from google import genai
from google.genai.errors import APIError

# 1. Inicialización del cliente y configuración de modelo y rutas
client = genai.Client()
MODELO = "gemini-latest"  # Usa el identificador activo en tu entorno

# Ruta donde se guardarán las notas de síntesis para Obsidian
CARPETA_SALIDA = os.path.expanduser("~/lector-gemini-rss/resumenes_obsidian")


def limpiar_html(html_raw):
    """Extrae el texto plano limpio del contenido HTML del artículo."""
    if not html_raw:
        return ""
    soup = BeautifulSoup(html_raw, "html.parser")
    return soup.get_text(separator=" ", strip=True)


def resumir_articulo(titulo, texto, reintentos=3):
    """Envía el contenido a Gemini con control de cuota (Rate Limit) y reintentos."""
    prompt = f"""
    Eres un asistente de lectura ejecutiva altamente sintetizador.
    Analiza el siguiente artículo y devuelve un resumen breve estructurado exactamente así:

    ### 📌 [{titulo}]
    * **💡 Idea Principal:** (1 frase)
    * **🔑 Puntos Clave:**
      - Punto 1
      - Punto 2
      - Punto 3

    Título: {titulo}
    Contenido: {texto[:2500]}
    """

    for intento in range(reintentos):
        try:
            response = client.models.generate_content(
                model=MODELO,
                contents=prompt,
            )
            return response.text
        except APIError as e:
            # Control específico para cuotas o límites de peticiones por minuto (429)
            if "429" in str(e) or "quota" in str(e).lower():
                tiempo_espera = (intento + 1) * 15
                print(
                    f"\n⏳ Cuota alcanzada. Esperando {tiempo_espera} segundos para reintentar ({intento + 1}/{reintentos})..."
                )
                time.sleep(tiempo_espera)
            else:
                return f"⚠️ Error API al resumir '{titulo}': {e.message}"
        except Exception as e:
            return f"⚠️ Error inesperado en '{titulo}': {str(e)}"

    return f"⚠️ No se pudo resumir '{titulo}' tras varios reintentos debido a límites de cuota."


def procesar_feeds():
    """Lee las URLs de feeds.txt, genera los resúmenes y crea la nota Markdown."""
    ruta_feeds = os.path.expanduser("~/lector-gemini-rss/feeds.txt")
    if not os.path.exists(ruta_feeds):
        print(f"❌ Error: No se encontró el archivo de fuentes en {ruta_feeds}")
        return

    # Preparar directorio y archivo Markdown de salida
    os.makedirs(CARPETA_SALIDA, exist_ok=True)
    fecha_hoy = datetime.now().strftime("%Y-%m-%d")
    archivo_md = os.path.join(CARPETA_SALIDA, f"Sintesis_{fecha_hoy}.md")

    with open(ruta_feeds, "r") as f:
        urls = [line.strip() for line in f if line.strip()]

    print(f"\n🚀 === INICIANDO SÍNTESIS DIARIA ({fecha_hoy}) ===\n")

    bloque_markdown = f"# 📰 Síntesis Diaria de Lectura - {fecha_hoy}\n\n"
    bloque_markdown += (
        f"*Generado automáticamente con Gemini (`{MODELO}`)*\n\n---\n\n"
    )

    for url in urls:
        feed = feedparser.parse(url)
        nombre_sitio = feed.feed.get("title", url)
        print(f"🌐 FUENTE: {nombre_sitio}")
        print("=" * 60)

        bloque_markdown += f"## 🌐 Fuente: {nombre_sitio}\n\n"

        # Procesar los 2 artículos más recientes por cada feed
        for entry in feed.entries[:2]:
            titulo = entry.get("title", "Sin título")
            link = entry.get("link", "")
            contenido_raw = ""

            if "content" in entry:
                contenido_raw = entry.content[0].value
            elif "summary" in entry:
                contenido_raw = entry.summary

            texto_limpio = limpiar_html(contenido_raw)

            if len(texto_limpio) < 100:
                print(f"⚠️ Contenido muy corto o no extraíble para: {titulo}\n")
                continue

            print(f"⏳ Resumiendo: {titulo}...")
            resumen = resumir_articulo(titulo, texto_limpio)

            # Imprimir salida en la terminal
            print("\n" + resumen)
            print("-" * 60 + "\n")

            # Construir bloque Markdown
            bloque_markdown += (
                f"{resumen}\n\n🔗 **Enlace original:** [{titulo}]({link})\n\n---\n\n"
            )

            # Pausa fija de 5 segundos entre artículos para respetar la ventana por minuto
            time.sleep(5)

    # Escribir el resultado final en el archivo .md
    with open(archivo_md, "w", encoding="utf-8") as f:
        f.write(bloque_markdown)

    print(f"✅ Proceso finalizado. Nota Markdown guardada en:")
    print(f"📄 {archivo_md}\n")


if __name__ == "__main__":
    procesar_feeds()
