"""Greenshot → "Copiar texto (OCR)".

Greenshot runs:  pythonw.exe greenshot_ocr.py "<capture file>"
It reads the text in the capture, puts it on the clipboard, shows a small
notice and leaves a copy in the vd-ocr plugin's inbox so it also appears in
the Fenn plugin's history. It works with Fenn closed too.
"""
import os
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ocr_core  # noqa: E402
import win  # noqa: E402


def toast(title, body, ok=True):
    try:
        import tkinter as tk
    except ImportError:
        return
    root = tk.Tk()
    root.overrideredirect(True)
    root.attributes("-topmost", True)
    root.attributes("-alpha", 0.96)
    bg, ink, accent = "#120B1F", "#F4EEFF", "#FF2E88" if ok else "#FF3B3B"
    root.configure(bg=accent)
    inner = tk.Frame(root, bg=bg, padx=16, pady=12)
    inner.pack(padx=(4, 0), pady=0, fill="both", expand=True)
    tk.Label(inner, text=title, bg=bg, fg=accent, font=("Segoe UI Semibold", 11),
             anchor="w").pack(fill="x")
    tk.Label(inner, text=body, bg=bg, fg=ink, font=("Segoe UI", 10), justify="left",
             anchor="w", wraplength=360).pack(fill="x", pady=(4, 0))
    root.update_idletasks()
    w, h = max(root.winfo_reqwidth(), 300), root.winfo_reqheight()
    sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
    root.geometry(f"{w}x{h}+{sw - w - 24}+{sh - h - 70}")
    for wdg in (root, inner, *inner.winfo_children()):
        wdg.bind("<Button-1>", lambda e: root.destroy())
    root.after(4500, root.destroy)
    root.mainloop()


def main():
    en = ocr_core.ui_lang() == "en"
    if len(sys.argv) < 2 or not os.path.exists(sys.argv[1]):
        toast("OCR", "Greenshot didn't pass any image." if en else "Greenshot no pasó ninguna imagen.", ok=False)
        return
    src = sys.argv[1]
    os.makedirs(ocr_core.INBOX, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    ext = os.path.splitext(src)[1].lower() or ".png"
    keep = os.path.join(ocr_core.INBOX, f"greenshot-{stamp}{ext}")
    try:
        shutil.copyfile(src, keep)       # Greenshot may delete its temp file afterwards
    except OSError:
        keep = src
    try:
        text = ocr_core.ocr(keep)
    except Exception as e:
        toast("OCR · error", str(e)[:200], ok=False)
        return
    with open(keep + ".txt", "w", encoding="utf-8") as f:
        f.write(text)
    if text:
        win.set_clipboard_text(text)
        lines = text.splitlines()
        preview = "\n".join(lines[:4]) + ("\n…" if len(lines) > 4 else "")
        toast(f"TEXT COPIED · {len(text)} characters" if en else f"TEXTO COPIADO · {len(text)} caracteres",
              preview[:400])
    else:
        toast("OCR", "No text found in the screenshot." if en else "No encontré texto en la captura.", ok=False)


if __name__ == "__main__":
    main()
