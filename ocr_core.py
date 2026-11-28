"""OCR shared by the plugin and the Greenshot command: Windows' own engine
(Windows.Media.Ocr, Spanish/English) through ocr.ps1. Small captures are
enlarged first because the engine reads tiny UI text badly."""
import os
import subprocess
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PS1 = os.path.join(HERE, "ocr.ps1")
NO_WINDOW = 0x08000000
# The plugin's data folder; the Greenshot command drops captures here so the
# plugin's history picks them up.
INBOX = os.path.join(os.environ.get("APPDATA", ""), "Fenn", "plugin-data", "vd-ocr", "entrada")


def _prepare(path):
    """Returns a PNG path the engine reads well (enlarged/flattened copy if needed)."""
    try:
        from PIL import Image
    except ImportError:
        return path, False
    try:
        im = Image.open(path)
        w, h = im.size
        scale = 1
        if max(w, h) < 900:
            scale = 3 if max(w, h) < 400 else 2
        if im.mode not in ("RGB", "L"):
            bg = Image.new("RGB", im.size, "white")
            bg.paste(im, mask=im.convert("RGBA").split()[3])
            im = bg
        if scale > 1:
            im = im.resize((w * scale, h * scale), Image.LANCZOS)
        if max(im.size) > 9000:          # engine limit is ~10000 px
            k = 9000 / max(im.size)
            im = im.resize((int(im.size[0] * k), int(im.size[1] * k)), Image.LANCZOS)
        fd, tmp = tempfile.mkstemp(suffix=".png", prefix="vd-ocr-")
        os.close(fd)
        im.save(tmp)
        return tmp, True
    except Exception:
        return path, False


def ocr(path, lang=None):
    """Text in the image (lines joined with \\n). Raises RuntimeError on failure."""
    if lang is None:                      # the Greenshot command: use the plugin's setting
        lang = _saved_ocr_lang()
    src, tmp = _prepare(path)
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", PS1,
                            src, lang], capture_output=True, timeout=40, creationflags=NO_WINDOW)
        out = r.stdout.decode("utf-8", "replace").replace("\r\n", "\n").strip()
        if r.returncode != 0 and not out:
            raise RuntimeError(r.stderr.decode("utf-8", "replace").strip()[:300] or "OCR failed")
        return out
    finally:
        if tmp:
            try:
                os.remove(src)
            except OSError:
                pass


DATA = os.path.dirname(INBOX)


def _load(name):
    import json
    try:
        with open(os.path.join(DATA, name + ".json"), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def ui_lang():
    """'en' or 'es': the plugin page's choice, otherwise Windows' display language."""
    saved = _load("language")
    if saved in ("en", "es"):
        return saved
    import ctypes                          # same rule as i18n.system_lang (no fenn import here)
    try:
        return "es" if (ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF) == 0x0A else "en"
    except Exception:
        return "en"


def _saved_ocr_lang():
    cfg = _load("config") or {}
    return cfg.get("idioma") or ("en-US" if ui_lang() == "en" else "es-ES")


def one_line(text):
    return " ".join(text.split())
