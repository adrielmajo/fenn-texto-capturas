"""Texto de capturas (OCR): every screenshot that lands on the clipboard
(Win+Shift+S, Impr Pant, Greenshot…) is read with Windows' OCR in the
background. Copy its text with one click, or press Ctrl+Alt+O to turn the
image on the clipboard into text right away. Greenshot's "Copiar texto (OCR)"
command (greenshot_ocr.py) works without Fenn and also lands here."""
import hashlib
import os
import shutil
import threading
import time
import urllib.parse

import sys

import fenn

for _s in (sys.stdin, sys.stdout, sys.stderr):  # Fenn speaks UTF-8 JSON
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass
import i18n
import ocr_core
import win

try:
    from PIL import Image, ImageGrab
except ImportError:  # pragma: no cover
    Image = ImageGrab = None

app = fenn.Plugin()
CAPS = os.path.join(app.data_dir, "capturas")
os.makedirs(CAPS, exist_ok=True)
os.makedirs(ocr_core.INBOX, exist_ok=True)
EN = {
    "Texto copiado al portapapeles.": "Text copied to the clipboard.",
    "OCR falló: {e}": "OCR failed: {e}",
    "No encontré texto en la imagen.": "No text found in the image.",
    "portapapeles": "clipboard",
    "(sin texto)": "(no text)",
    "Leyendo…": "Reading…", "Texto de capturas": "Screenshot to Text",
    "Haz una captura": "Take a screenshot",
    "Haz una captura (Win+Shift+S, Impr Pant o Greenshot) y su texto aparecerá aquí.":
        "Take a screenshot (Win+Shift+S, Print Screen or Greenshot) and its text will show up here.",
    "Ctrl+Alt+O convierte en texto la imagen que tengas copiada.": "Ctrl+Alt+O turns the image on your clipboard into text.",
    "leyendo…": "reading…", "{n} caracteres": "{n} characters",
    "No encontré texto.": "No text found.",
    "Copiar texto": "Copy text", "En una línea": "As one line",
    "Buscar en Google": "Search on Google", "Abrir la imagen": "Open the image",
    "Volver a leer": "Read again", "Quitar del historial": "Remove from history",
    "HISTORIAL": "HISTORY",
    "Idioma del OCR": "OCR language",
    "Copiar texto en cada captura": "Copy text on every screenshot",
    "Idioma de la interfaz": "Interface language",
    "No hay ninguna imagen copiada.": "There's no image on the clipboard.",
    "Texto copiado.": "Text copied.", "Copiado en una sola línea.": "Copied as a single line.",
}
T = i18n.Lang(app, EN)
cfg = {"auto_copiar": False, "idioma": "en-US" if i18n.system_lang() == "en" else "es-ES",
       **(app.load("config", {}) or {})}
LANGS = [("Español", "es-ES"), ("English", "en-US")]
MAX = 15

lock = threading.Lock()
hist = [h for h in (app.load("historial", []) or []) if os.path.exists(h.get("img", ""))]
sel = {"id": hist[0]["id"] if hist else ""}
busy = {"n": 0}
note = {"text": "", "until": 0.0}


def say(t, s=4):
    note.update(text=t, until=time.time() + s)


def digest(im):
    return hashlib.md5(im.convert("RGB").tobytes()).hexdigest()


def add_capture(im, src, text=None, copy_after=False):
    """Saves the image, runs OCR (unless text is given) and adds it to the history."""
    h = digest(im)
    with lock:
        if any(x.get("hash") == h for x in hist[:5]):
            dup = next(x for x in hist if x.get("hash") == h)
            if text is not None and not dup["text"]:
                dup["text"] = text
            if copy_after and dup["text"]:
                win.set_clipboard_text(dup["text"])
                say(T("Texto copiado al portapapeles."))
            sel["id"] = dup["id"]
            return dup
    cid = time.strftime("%Y%m%d-%H%M%S") + f"-{int(time.time() * 1000) % 1000:03d}"
    path = os.path.join(CAPS, f"cap-{cid}.png")
    im.save(path)
    item = {"id": cid, "img": path, "w": im.size[0], "h": im.size[1], "text": text or "",
            "ts": time.time(), "src": src, "hash": h, "pending": text is None}
    with lock:
        hist.insert(0, item)
        for old in hist[MAX:]:
            try:
                os.remove(old["img"])
            except OSError:
                pass
        del hist[MAX:]
        sel["id"] = cid
    draw()
    if text is None:
        busy["n"] += 1
        draw()
        try:
            item["text"] = ocr_core.ocr(path, cfg["idioma"])
        except Exception as e:
            item["text"] = ""
            say(T("OCR falló: {e}", e=e)[:120], 8)
        finally:
            busy["n"] -= 1
            item["pending"] = False
    if copy_after or cfg["auto_copiar"]:
        if item["text"]:
            win.set_clipboard_text(item["text"])
            say(T("Texto copiado al portapapeles."))
        else:
            say(T("No encontré texto en la imagen."))
    with lock:
        app.save("historial", hist)
    draw()
    return item


def grab_clipboard():
    if ImageGrab is None:
        return None
    try:
        im = ImageGrab.grabclipboard()
    except Exception:
        return None
    return im if Image and isinstance(im, Image.Image) else None


def clipboard_watcher():
    last = win.clipboard_seq()
    while True:
        time.sleep(0.6)
        try:
            seq = win.clipboard_seq()
            if seq == last:
                continue
            last = seq
            if not win.clipboard_has_image():
                continue
            time.sleep(0.2)               # let the app finish writing the clipboard
            im = grab_clipboard()
            if im is not None and im.size[0] * im.size[1] >= 400:
                threading.Thread(target=add_capture, args=(im.copy(), "portapapeles"), daemon=True).start()
        except Exception as e:
            app.log(f"clipboard: {e}", "error")


def inbox_watcher():
    """Captures sent by Greenshot's command (already read and copied)."""
    while True:
        time.sleep(1.5)
        try:
            for f in sorted(os.listdir(ocr_core.INBOX)):
                p = os.path.join(ocr_core.INBOX, f)
                if f.endswith(".txt") or not os.path.exists(p + ".txt"):
                    continue
                with open(p + ".txt", encoding="utf-8") as fh:
                    text = fh.read()
                try:
                    with Image.open(p) as im:
                        im.load()
                        add_capture(im.copy(), "Greenshot", text=text)
                except Exception as e:
                    app.log(f"inbox {f}: {e}", "error")
                for q in (p, p + ".txt"):
                    try:
                        os.remove(q)
                    except OSError:
                        pass
        except Exception as e:
            app.log(f"inbox: {e}", "error")


def current():
    with lock:
        return next((h for h in hist if h["id"] == sel["id"]), hist[0] if hist else None)


def first_line(t, n=46):
    s = ocr_core.one_line(t)
    return (s[: n - 1] + "…") if len(s) > n else (s or T("(sin texto)"))


def clock(ts):
    return time.strftime("%H:%M", time.localtime(ts))


def draw():
    cur = current()
    with lock:
        items = list(hist)
    last = items[0] if items else None
    app.tile(fenn.row([
        fenn.icon("text-t", size=26, color="pink" if busy["n"] else "accent", fill=True),
        fenn.column([
            fenn.text(T("Leyendo…") if busy["n"] else T("Texto de capturas"), size="small", color="dim", bold=True),
            fenn.text(first_line(last["text"], 30) if last else T("Haz una captura"), wrap=False),
        ], gap=0),
    ], gap=8, align="center"))

    kids = []
    if time.time() < note["until"]:
        kids.append(fenn.card([fenn.text(note["text"], size="small", color="accent", wrap=True)], padding=8))
    if not cur:
        kids.append(fenn.column([
            fenn.icon("scan", size=40, color="dim"),
            fenn.text(T("Haz una captura (Win+Shift+S, Impr Pant o Greenshot) y su texto aparecerá aquí."),
                      color="dim", wrap=True),
            fenn.text(T("Ctrl+Alt+O convierte en texto la imagen que tengas copiada."), size="small",
                      color="faint", wrap=True),
        ], align="center", gap=6))
    else:
        w, h = cur.get("w", 520), cur.get("h", 200)
        k = min(1.0, 520 / max(w, 1), 190 / max(h, 1))
        kids.append(fenn.row([
            fenn.image(cur["img"], width=int(w * k), height=int(h * k), rounding=8),
        ]))
        kids.append(fenn.text(f"{T(cur['src']).upper()} · {clock(cur['ts'])} · "
                              + (T("leyendo…") if cur.get("pending") else T("{n} caracteres", n=len(cur['text']))),
                              size="small", color="dim", bold=True))
        body = cur["text"] if cur["text"] else ("…" if cur.get("pending") else T("No encontré texto."))
        kids.append(fenn.card([fenn.text(body[:1800] + ("…" if len(body) > 1800 else ""), wrap=True,
                                         mono=True, size="small")], padding=10))
        kids.append(fenn.row([
            fenn.button("copiar", label=T("Copiar texto"), icon="copy", primary=True),
            fenn.button("linea", label=T("En una línea"), icon="text-align-left"),
            fenn.button("buscar", icon="magnifying-glass", tooltip=T("Buscar en Google")),
            fenn.button("abrir", icon="image", tooltip=T("Abrir la imagen")),
            fenn.button("releer", icon="arrow-clockwise", tooltip=T("Volver a leer")),
            fenn.spacer(),
            fenn.button("borrar", icon="trash", tooltip=T("Quitar del historial")),
        ], align="center", gap=6))
    if len(items) > 1:
        kids.append(fenn.text(T("HISTORIAL"), size="small", color="dim", bold=True))
        kids.append(fenn.list_view([
            fenn.item(x["id"], first_line(x["text"], 60) if not x.get("pending") else T("leyendo…"),
                      icon="image", trailing=f"{T(x['src'])[:10]} · {clock(x['ts'])}",
                      selected=(cur and x["id"] == cur["id"]))
            for x in items]))
    kids.append(fenn.divider())
    kids.append(fenn.row([
        fenn.text(T("Idioma del OCR"), size="small", color="dim"),
        fenn.chips("idioma", [n for n, _ in LANGS],
                   next((i for i, (_, c) in enumerate(LANGS) if c == cfg["idioma"]), 0)),
        fenn.spacer(),
        fenn.toggle("auto", cfg["auto_copiar"], label=T("Copiar texto en cada captura")),
    ], align="center", gap=8))
    kids.append(fenn.row([
        fenn.text(T("Idioma de la interfaz"), size="small", color="dim"),
        T.chips(),
    ], align="center", gap=8))
    app.page(fenn.column(kids, gap=8, scroll=True))


def ocr_clipboard_now():
    im = grab_clipboard()
    if im is None:
        say(T("No hay ninguna imagen copiada."))
        app.show()
        draw()
        return
    app.show()
    add_capture(im.copy(), "Ctrl+Alt+O", copy_after=True)


@app.on_message("hotkey")
def _(m):
    threading.Thread(target=ocr_clipboard_now, daemon=True).start()


@app.on_message("event")
def _(e):
    i = e.get("id")
    cur = current()
    if i == "idioma":
        cfg["idioma"] = LANGS[e["value"]["index"]][1]
        app.save("config", cfg)
    elif i == "auto":
        cfg["auto_copiar"] = bool(e.get("value"))
        app.save("config", cfg)
    elif i == "copiar" and cur:
        win.set_clipboard_text(cur["text"])
        say(T("Texto copiado."))
    elif i == "linea" and cur:
        win.set_clipboard_text(ocr_core.one_line(cur["text"]))
        say(T("Copiado en una sola línea."))
    elif i == "buscar" and cur and cur["text"]:
        app.open("https://www.google.com/search?q=" + urllib.parse.quote(ocr_core.one_line(cur["text"])[:300]))
    elif i == "abrir" and cur:
        app.open(cur["img"])
    elif i == "releer" and cur:
        def again(c=cur):
            c["pending"] = True
            busy["n"] += 1
            draw()
            try:
                c["text"] = ocr_core.ocr(c["img"], cfg["idioma"])
            except Exception as ex:
                say(T("OCR falló: {e}", e=ex)[:120])
            busy["n"] -= 1
            c["pending"] = False
            app.save("historial", hist)
            draw()
        threading.Thread(target=again, daemon=True).start()
        return
    elif i == "borrar" and cur:
        with lock:
            hist[:] = [x for x in hist if x["id"] != cur["id"]]
            sel["id"] = hist[0]["id"] if hist else ""
            app.save("historial", hist)
        try:
            os.remove(cur["img"])
        except OSError:
            pass
    elif any(x["id"] == i for x in hist):
        sel["id"] = i
    draw()


T.on_change(lambda: draw())


@app.on_message("page_open")
def _(m):
    draw()


app.every(4, lambda: draw() if app.page_open and time.time() < note["until"] + 4 else None)
threading.Thread(target=clipboard_watcher, daemon=True).start()
threading.Thread(target=inbox_watcher, daemon=True).start()
draw()
app.run()
