#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SGR A* IN 3D - il buco nero al centro della Galassia, in scala vera
===================================================================
© 2026 Edoardo Battistel

Programma a se': apre la pagina 3D (stelle S sulle orbite vere, gas caldo, macchia calda,
orizzonte ed ergosfera, tempo regolabile, zoom dall'orizzonte a 80 000 UA) in una finestra
del browser, servendola da un piccolo server locale (127.0.0.1). Funziona senza Internet.

Avvio:  python3 buco_nero_3d.py              apre la finestra (se e' gia' aperto, la riapre)
        python3 buco_nero_3d.py --autotest   prova del programma
        python3 buco_nero_3d.py --esporta <cartella>
                                             copia la pagina da sola (si apre con un doppio clic)

Avviato dall'icona non serve il terminale: i messaggi vanno in ~/.cache/buco_nero_3d/avvio.log
e il programma si chiude da solo qualche minuto dopo che si e' chiusa la pagina.
"""

import os
import shutil
import subprocess
import sys
import threading
import time
import urllib.request
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path

NOME = "Sgr A* in 3D"
VERSIONE = "1.6"
COPYRIGHT = "© 2026 Edoardo Battistel"
PORTA = 8793
FIRMA = b"BucoNero3D"
CARTELLA = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
WEB = CARTELLA / "web"
CACHE = Path.home() / ".cache" / "buco_nero_3d"
ATTESA_CHIUSURA = 180          # secondi senza segnali dalla pagina prima di chiudersi
ultimo_segnale = time.time()


def log(*a):
    testo = " ".join(str(x) for x in a)
    print(testo, flush=True)
    try:
        CACHE.mkdir(parents=True, exist_ok=True)
        with open(CACHE / "avvio.log", "a", encoding="utf-8") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + testo + "\n")
    except OSError:
        pass


def ambiente_pulito():
    """Ambiente per i programmi esterni: nell'eseguibile PyInstaller rimette LD_LIBRARY_PATH originale."""
    env = dict(os.environ)
    for k in ("LD_LIBRARY_PATH", "LD_PRELOAD"):
        orig = env.get(k + "_ORIG")
        if orig is not None:
            env[k] = orig
        elif getattr(sys, "frozen", False):
            env.pop(k, None)
    return env


def apri_finestra(url):
    """Una finestra a se' (modalita' «app» di Chrome/Chromium se c'e'), se no il browser predefinito."""
    env = ambiente_pulito()
    for b in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "brave-browser", "microsoft-edge"):
        exe = shutil.which(b)
        if exe:
            try:
                subprocess.Popen([exe, f"--app={url}", "--class=BucoNero3D", "--new-window"], env=env,
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
                log("aperta la finestra con", b)
                return b
            except OSError as e:
                log("non riesco ad avviare", b, e)
    # Firefox (il browser di Ubuntu): almeno una finestra nuova, non una scheda in mezzo alle altre
    exe = shutil.which("firefox")
    if exe:
        try:
            subprocess.Popen([exe, "--new-window", url], env=env, stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL, start_new_session=True)
            log("aperta una finestra nuova di Firefox")
            return "firefox"
        except OSError as e:
            log("non riesco ad avviare firefox", e)
    for cmd in (["xdg-open", url], ["gio", "open", url]):
        if shutil.which(cmd[0]):
            try:
                subprocess.Popen(cmd, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                 start_new_session=True)
                log("aperta la pagina con", cmd[0])
                return cmd[0]
            except OSError as e:
                log("non riesco ad avviare", cmd[0], e)
    import webbrowser
    webbrowser.open(url)
    return "webbrowser"


class Gestore(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=str(WEB), **k)

    def log_message(self, *a):
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_GET(self):
        global ultimo_segnale
        if self.path.startswith("/chi-sei"):
            corpo = FIRMA + b" " + VERSIONE.encode()
        elif self.path.startswith("/vivo"):
            ultimo_segnale = time.time()
            corpo = b"ok"
        else:
            ultimo_segnale = time.time()
            return super().do_GET()
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)


def gia_aperto(porta=PORTA):
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{porta}/chi-sei", timeout=2) as r:
            return r.read().startswith(FIRMA)
    except Exception:  # noqa: BLE001
        return False


def avvia_server(porta=PORTA):
    srv = ThreadingHTTPServer(("127.0.0.1", porta), Gestore)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def principale():
    url = f"http://127.0.0.1:{PORTA}/"
    if gia_aperto():
        log("gia' aperto: riapro solo la pagina")
        apri_finestra(url)
        return 0
    try:
        srv = avvia_server()
    except OSError as e:
        log(f"la porta {PORTA} e' occupata da un altro programma ({e}); apro la pagina da file")
        apri_finestra((WEB / "index.html").as_uri())
        return 0
    log(f"{NOME} {VERSIONE}: pagina su {url}")
    apri_finestra(url)
    try:
        while time.time() - ultimo_segnale < ATTESA_CHIUSURA:
            time.sleep(5)
    except KeyboardInterrupt:
        pass
    log("la pagina e' chiusa da qualche minuto: fine")
    srv.shutdown()
    return 0


def esporta(dest):
    dest = Path(dest).expanduser()
    dest.mkdir(parents=True, exist_ok=True)
    shutil.copy2(WEB / "index.html", dest / "sgr_a_3d.html")
    print(f"Pagina copiata in {dest / 'sgr_a_3d.html'} (si apre con un doppio clic, anche senza Internet)")
    return 0


def autotest():
    ok_tot, n = 0, 0

    def ok(nome, cond, extra=""):
        nonlocal ok_tot, n
        n += 1
        ok_tot += bool(cond)
        print(f"[{'ok' if cond else 'ERRORE'}] {nome} {extra}", flush=True)

    pagina = (WEB / "index.html").read_text(encoding="utf-8")
    ok("pagina presente", len(pagina) > 20000, f"({len(pagina)} caratteri)")
    import re
    nomi = re.findall(r'\["([SR]\d+)",[0-9.]+,', pagina)
    ok("orbite delle stelle S nella pagina", len(nomi) == 39 and "S2" in nomi, f"({len(nomi)} stelle)")
    ok("firma nella pagina", COPYRIGHT in pagina)
    ok("battito verso il programma", "/vivo" in pagina)
    ok("icona nella pagina", 'rel="icon"' in pagina)
    ok("stelle con i parametri misurati (Habibi 2017)", "S2: [28513, 5.53, 13.6" in pagina and "coloreCorpoNero" in pagina)
    ok("disco con l'effetto lente (WebGL) nella pagina", "gl_FragColor" in pagina and "vistaDisco" in pagina)
    porta = PORTA + 7
    srv = avvia_server(porta)
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{porta}/", timeout=5) as r:
            servita = r.read()
        ok("pagina servita dal programma", servita.decode("utf-8") == pagina)
        ok("riconosce se e' gia' aperto", gia_aperto(porta))
        global ultimo_segnale
        ultimo_segnale = 0
        urllib.request.urlopen(f"http://127.0.0.1:{porta}/vivo", timeout=5).read()
        ok("riceve il battito della pagina", time.time() - ultimo_segnale < 5)
    finally:
        srv.shutdown()
    ok("porta libera dopo la chiusura", not gia_aperto(porta))
    tmp = CACHE / "prova_esporta"
    esporta(tmp)
    ok("esporta la pagina da sola", (tmp / "sgr_a_3d.html").stat().st_size == len(pagina.encode("utf-8")))
    shutil.rmtree(tmp, ignore_errors=True)
    env = ambiente_pulito()
    ok("ambiente pulito per il browser", "LD_LIBRARY_PATH" not in env or not getattr(sys, "frozen", False)
       or env.get("LD_LIBRARY_PATH") == os.environ.get("LD_LIBRARY_PATH_ORIG"))
    print(f"\nAutotest: {ok_tot}/{n} " + ("TUTTO OK" if ok_tot == n else "CI SONO ERRORI"), flush=True)
    return 0 if ok_tot == n else 1


if __name__ == "__main__":
    if "--autotest" in sys.argv:
        sys.exit(autotest())
    if "--esporta" in sys.argv:
        i = sys.argv.index("--esporta")
        sys.exit(esporta(sys.argv[i + 1] if len(sys.argv) > i + 1 else Path.home() / "Scrivania"))
    sys.exit(principale())
