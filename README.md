# 🔤 Screenshot to Text: a Fenn plugin

Gets the text out of every screenshot (Win+Shift+S, Print Screen, Greenshot) with Windows' built-in OCR. Includes a Greenshot command.

*[Leer en español](README.es.md)*

Plugin for the [Fenn](https://fenn.click) notch (Windows). Plugin id: `vd-ocr`.

## What it does

Every time an **image lands on the clipboard** (Win+Shift+S, Print Screen, Greenshot, "Copy image"
in the browser…), the plugin reads it in the background with **Windows' built-in OCR**. No cloud
services, no need to install Tesseract.

- The page shows the screenshot, its text and the buttons **Copy text**, **As one line**, **Search on
  Google**, **Open the image** and **Read again**, plus a history of the last 15.
- **Ctrl + Alt + O** (from anywhere) turns the image on your clipboard into text and leaves the
  text on the clipboard.
- **"Copy text on every screenshot"** option, so the text replaces the image automatically.
- OCR language: English or Spanish.
- Small screenshots are enlarged before reading, because the Windows engine reads tiny text badly.

### 🟢 Greenshot command (works without Fenn)

`greenshot_ocr.py` adds a **"Copy text (OCR)"** destination to [Greenshot](https://getgreenshot.org).
Use it from Greenshot's editor (export menu) or from the destination picker. It:

1. reads the text in the screenshot,
2. copies it to the clipboard,
3. shows a notice in the bottom-right corner with the first lines,
4. and if the plugin is installed, the screenshot also shows up in its history.

Installing the command (it closes and reopens Greenshot and keeps a `Greenshot.ini.bak` copy):

```powershell
powershell -ExecutionPolicy Bypass -File "$env:APPDATA\Fenn\plugins\vd-ocr\instalar-greenshot.ps1"
```

> Tip: in Greenshot → Preferences → Destination, tick **"Select destination dynamically"** and after
> each screenshot you'll be able to pick "Copy text (OCR)".

## Details

- The OCR is done by `ocr.ps1` with `Windows.Media.Ocr` (Windows 10/11, nothing to install).
- Screenshots and their text are kept in `%APPDATA%\Fenn\plugin-data\vd-ocr\capturas`.

## Language

The interface is in **English** and **Spanish**. It follows your Windows display language
(Spanish if Windows is in Spanish, English otherwise), and you can switch it any time with the
**English / Español** chips at the bottom of the plugin's page.

## Requirements

- Windows 10 or 11 with [Fenn](https://fenn.click) 0.6 or later.
- [Python 3.8+](https://www.python.org/downloads/windows/) available as `python` on the PATH.
- `Pillow` (required: it reads the images on the clipboard).
- The Windows OCR language (English is usually installed already; if not, Settings → Time & language → Language → add the language with "Optical character recognition").

## Install

**From Fenn (recommended)**

1. In Fenn, open **Plugins** and choose to install from a GitHub link.
2. Paste this repository's address: `https://github.com/adrielmajo/fenn-texto-capturas`.
3. Accept the notice: plugins run with your permissions, like any program.
4. Install the dependency: `python -m pip install Pillow`

**By hand**

1. Download the ZIP of the latest version (**Releases**) or click **Code → Download ZIP**.
2. Copy the folder to `%APPDATA%\Fenn\plugins\vd-ocr` (the folder must be named `vd-ocr`).
3. Fenn picks it up within a few seconds. If not, restart Fenn.
4. Install the dependency: `python -m pip install Pillow`

To uninstall, delete `%APPDATA%\Fenn\plugins\vd-ocr` and its data in `%APPDATA%\Fenn\plugin-data\vd-ocr`.

## Files

| File | What for |
|---|---|
| `LICENSE` | GNU GPL v3.0 |
| `README.es.md` | This document in Spanish |
| `README.md` | This document |
| `THIRD-PARTY-NOTICES.txt` | MIT license of the `fenn.py` SDK |
| `fenn.py` | Fenn's Python plugin SDK (MIT) |
| `greenshot_ocr.py` | "Copy text (OCR)" command for Greenshot |
| `i18n.py` | English / Spanish interface texts |
| `instalar-greenshot.ps1` | Adds that command to Greenshot |
| `main.py` | The plugin (logic and notch views) |
| `ocr.ps1` | OCR with the Windows engine (`Windows.Media.Ocr`) |
| `ocr_core.py` | Prepares the image and calls `ocr.ps1` |
| `plugin.toml` | Manifest Fenn reads (name, icon, command, size) |
| `requirements.txt` | Python dependencies |
| `win.py` | Windows helpers with ctypes (windows, idle time, clipboard, Recycle Bin) |

## Privacy

The OCR is local (Windows engine). A web page only opens if you click "Search on Google".

## License

Code under **GNU GPL v3.0** (see [LICENSE](LICENSE)). `fenn.py` is Fenn's plugin SDK,
distributed under the MIT license (see [THIRD-PARTY-NOTICES.txt](THIRD-PARTY-NOTICES.txt)).

Unofficial plugin: not affiliated with Fenn or its authors.
