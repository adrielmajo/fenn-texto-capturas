# 🔤 Texto de capturas: plugin para Fenn

Saca el texto de cada captura de pantalla (Win+Shift+S, Impr Pant, Greenshot) con el OCR de Windows. Incluye un comando para Greenshot.

*[Read in English](README.md)*

La interfaz está en español e inglés: sigue el idioma de Windows y se cambia con los botones
**English / Español** al pie de la página del plugin.

Plugin para la notch de [Fenn](https://fenn.click) (Windows). Id del plugin: `vd-ocr`.

## Qué hace

Cada vez que llega una **imagen al portapapeles** (Win+Shift+S, Impr Pant, Greenshot, «Copiar imagen»
en el navegador…), el plugin la lee en segundo plano con el **OCR integrado de Windows**. No usa
servicios en la nube ni hace falta instalar Tesseract.

- La página muestra la captura, su texto y los botones **Copiar texto**, **En una línea**, **Buscar en
  Google**, **Abrir imagen** y **Volver a leer**, además del historial de las últimas 15.
- **Ctrl + Alt + O** (desde cualquier sitio) convierte en texto la imagen que tengas copiada y deja el
  texto en el portapapeles.
- Opción **«Copiar texto en cada captura»** para que el texto sustituya a la imagen automáticamente.
- Idioma del OCR: español o inglés.
- Las capturas pequeñas se amplían antes de leerlas, porque el motor de Windows lee mal la letra diminuta.

### 🟢 Comando para Greenshot (funciona sin Fenn)

`greenshot_ocr.py` añade a [Greenshot](https://getgreenshot.org) el destino **«Copiar texto OCR»**.
Úsalo desde el editor de Greenshot (menú de exportar) o desde el selector de destinos. Hace lo siguiente:

1. lee el texto de la captura,
2. lo copia al portapapeles,
3. muestra un aviso abajo a la derecha con las primeras líneas,
4. y si el plugin está instalado, la captura también aparece en su historial.

Instalación del comando (cierra y vuelve a abrir Greenshot y guarda una copia `Greenshot.ini.bak`):

```powershell
powershell -ExecutionPolicy Bypass -File "$env:APPDATA\Fenn\plugins\vd-ocr\instalar-greenshot.ps1"
```

> Truco: en Greenshot → Preferencias → Destino, marca **«Seleccionar destino de forma dinámica»** y después
> de cada captura podrás elegir «Copiar texto OCR».

## Detalles

- El OCR lo hace `ocr.ps1` con `Windows.Media.Ocr` (Windows 10/11, sin instalar nada).
- Las capturas y su texto se guardan en `%APPDATA%\Fenn\plugin-data\vd-ocr\capturas`.

## Requisitos

- Windows 10 u 11 con [Fenn](https://fenn.click) 0.6 o posterior.
- [Python 3.8+](https://www.python.org/downloads/windows/) disponible como `python` en el PATH.
- `Pillow` (obligatorio: lee las imágenes del portapapeles).
- El idioma de OCR de Windows (español e inglés suelen venir ya instalados; si no, Configuración → Hora e idioma → Idioma → añade el idioma con «Reconocimiento óptico de caracteres»).

## Instalación

**Desde Fenn (recomendado)**

1. En Fenn, abre la sección de **Plugins** y elige instalar desde un enlace de GitHub.
2. Pega la dirección de este repositorio: `https://github.com/adrielmajo/fenn-texto-capturas`.
3. Acepta el aviso: los plugins se ejecutan con tus permisos, como cualquier programa.
4. Instala la dependencia: `python -m pip install Pillow`

**A mano**

1. Descarga el ZIP de la última versión (**Releases**) o pulsa **Code → Download ZIP**.
2. Copia la carpeta en `%APPDATA%\Fenn\plugins\vd-ocr` (el nombre de la carpeta tiene que ser `vd-ocr`).
3. Fenn la detecta sola en unos segundos. Si no, reinícialo.
4. Instala la dependencia: `python -m pip install Pillow`

Para desinstalar, borra `%APPDATA%\Fenn\plugins\vd-ocr` y sus datos en `%APPDATA%\Fenn\plugin-data\vd-ocr`.

## Archivos

| Archivo | Para qué |
|---|---|
| `LICENSE` | GNU GPL v3.0 |
| `README.es.md` | Este documento |
| `README.md` | Este documento en inglés |
| `THIRD-PARTY-NOTICES.txt` | Licencia MIT del SDK `fenn.py` |
| `fenn.py` | SDK de plugins de Fenn para Python (MIT) |
| `greenshot_ocr.py` | Comando «Copiar texto OCR» para Greenshot |
| `i18n.py` | Textos de la interfaz en inglés y español |
| `instalar-greenshot.ps1` | Añade ese comando a Greenshot |
| `main.py` | El plugin (lógica y vistas de la notch) |
| `ocr.ps1` | OCR con el motor de Windows (`Windows.Media.Ocr`) |
| `ocr_core.py` | Prepara la imagen y llama a `ocr.ps1` |
| `plugin.toml` | Manifiesto que lee Fenn (nombre, icono, comando, tamaño) |
| `requirements.txt` | Dependencias de Python |
| `win.py` | Utilidades de Windows con ctypes (ventanas, inactividad, portapapeles, papelera) |

## Privacidad

El OCR es local (motor de Windows). Solo se abre una web si pulsas «Buscar en Google».

## Licencia

Código bajo **GNU GPL v3.0** (ver [LICENSE](LICENSE)). El archivo `fenn.py` es el SDK de plugins de Fenn,
distribuido bajo licencia MIT (ver [THIRD-PARTY-NOTICES.txt](THIRD-PARTY-NOTICES.txt)).

Plugin no oficial: no está afiliado a Fenn ni a sus autores.
