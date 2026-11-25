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
        python3 buco_nero_3d.py --salvaschermo   salvaschermo (resta in ascolto; parte da solo all'accesso)
        python3 buco_nero_3d.py --salvaschermo-ora   prova subito il salvaschermo
        python3 buco_nero_3d.py --minuti N       dopo quanti minuti senza mouse e tastiera parte il salvaschermo
        python3 buco_nero_3d.py --rispetta-inibizioni / --ignora-inibizioni
                                             il salvaschermo aspetta (o no) i programmi che chiedono di
                                             restare svegli (di base: no, vedi minuti_salvaschermo)
        python3 buco_nero_3d.py --esporta-sfondo [cartella]
                                             pagina per lo sfondo animato del desktop (Hidamari)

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
VERSIONE = "1.9"
COPYRIGHT = "© 2026 Edoardo Battistel"
PORTA = 8793
FIRMA = b"BucoNero3D"
CARTELLA = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
WEB = CARTELLA / "web"
CACHE = Path.home() / ".cache" / "buco_nero_3d"
ATTESA_CHIUSURA = 180          # secondi senza segnali dalla pagina prima di chiudersi
ultimo_segnale = time.time()
PORTA_SS = 8794                # porta del salvaschermo (diversa da quella del programma)
FILE_CONFIG = Path.home() / ".config" / "buco_nero_3d.json"
esci_richiesto = threading.Event()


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
        elif self.path.startswith("/esci"):            # il salvaschermo ha visto muovere il mouse
            esci_richiesto.set()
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


# ---------------------------------------------------------------- impostazioni
def leggi_config():
    import json
    try:
        return json.loads(FILE_CONFIG.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def scrivi_config(cfg):
    import json
    FILE_CONFIG.parent.mkdir(parents=True, exist_ok=True)
    FILE_CONFIG.write_text(json.dumps(cfg, indent=1), encoding="utf-8")


# ---------------------------------------------------------------- GNOME: inattivita', blocco, inibizioni
def _gdbus(*arg, timeout=5):
    try:
        r = subprocess.run(["gdbus", "call", "--session", *arg], capture_output=True, text=True,
                           timeout=timeout, env=ambiente_pulito())
        return r.stdout.strip() if r.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired):
        return None


def leggi_uint(testo):
    """«(uint64 12345,)» -> 12345"""
    import re
    m = re.search(r"uint\d+\s+(\d+)", testo or "") or re.search(r"(?<![a-z])(\d+)", testo or "")
    return int(m.group(1)) if m else None


def leggi_bool(testo):
    """«(true,)» -> True"""
    return bool(testo) and "true" in testo


def inattivo_ms():
    """Millisecondi senza mouse e tastiera (Mutter, GNOME su Wayland e X11)."""
    return leggi_uint(_gdbus("--dest", "org.gnome.Mutter.IdleMonitor", "--object-path",
                             "/org/gnome/Mutter/IdleMonitor/Core", "--method",
                             "org.gnome.Mutter.IdleMonitor.GetIdletime"))


def schermo_bloccato():
    return leggi_bool(_gdbus("--dest", "org.gnome.ScreenSaver", "--object-path", "/org/gnome/ScreenSaver",
                             "--method", "org.gnome.ScreenSaver.GetActive"))


def inattivita_inibita():
    """Vero se un programma (video, presentazione...) chiede di non andare in inattivita'."""
    return leggi_bool(_gdbus("--dest", "org.gnome.SessionManager", "--object-path", "/org/gnome/SessionManager",
                             "--method", "org.gnome.SessionManager.IsInhibited", "8"))


def ritardo_schermo_vuoto():
    """Secondi dopo cui GNOME spegne lo schermo (0 = mai), da gsettings."""
    try:
        r = subprocess.run(["gsettings", "get", "org.gnome.desktop.session", "idle-delay"], capture_output=True,
                           text=True, timeout=5, env=ambiente_pulito())
        return leggi_uint(r.stdout)
    except (OSError, subprocess.TimeoutExpired):
        return None


def minuti_salvaschermo():
    cfg = leggi_config()
    if "minuti_salvaschermo" in cfg:
        return max(1, int(cfg["minuti_salvaschermo"]))
    rit = ritardo_schermo_vuoto()
    if rit:                                   # prima che GNOME spenga lo schermo
        return max(1, min(5, rit // 60 - 1))
    return 5


# ---------------------------------------------------------------- finestra a schermo intero
def cartella_profilo(exe, nome):
    """Profilo separato del browser (cosi' chiudere il salvaschermo non tocca le altre finestre).
    I browser «snap» non possono scrivere nelle cartelle nascoste della home: si usa ~/snap/<browser>/common."""
    vero = os.path.realpath(exe)
    if "/snap/" in vero or exe.startswith("/snap/"):
        for b in ("chromium", "firefox"):
            if b in exe or b in vero:
                d = Path.home() / "snap" / b / "common" / nome
                d.mkdir(parents=True, exist_ok=True)
                return d
    d = CACHE / nome
    d.mkdir(parents=True, exist_ok=True)
    return d


def apri_schermo_intero(url):
    env = ambiente_pulito()
    for b in ("chromium", "chromium-browser", "google-chrome", "google-chrome-stable", "brave-browser", "microsoft-edge"):
        exe = shutil.which(b)
        if exe:
            prof = cartella_profilo(exe, "salvaschermo-chrome")
            cmd = [exe, "--kiosk", f"--app={url}", f"--user-data-dir={prof}", "--no-first-run", "--noerrdialogs",
                   "--disable-session-crashed-bubble", "--disable-features=Translate", "--class=BucoNero3DSalvaschermo"]
            try:
                return subprocess.Popen(cmd, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                        start_new_session=True), str(prof)
            except OSError as e:
                log("non riesco ad avviare", b, e)
    exe = shutil.which("firefox")
    if exe:
        prof = cartella_profilo(exe, "salvaschermo-firefox")
        try:
            return subprocess.Popen([exe, "--kiosk", "--new-instance", "--profile", str(prof), url], env=env,
                                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                    start_new_session=True), str(prof)
        except OSError as e:
            log("non riesco ad avviare firefox", e)
    return None, None


def chiudi_schermo_intero(proc, prof):
    if proc is None:
        return
    try:
        os.killpg(proc.pid, 15)
    except OSError:
        pass
    try:
        proc.wait(timeout=4)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(proc.pid, 9)
        except OSError:
            pass
    if prof and shutil.which("pkill"):            # i browser snap possono lasciare processi figli
        subprocess.run(["pkill", "-f", prof], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def salvaschermo(subito=False):
    """Resta in ascolto: dopo N minuti senza mouse e tastiera (se nessun video chiede di restare svegli e lo
    schermo non e' bloccato) apre la scena a schermo intero; al primo movimento la chiude."""
    url = f"http://127.0.0.1:{PORTA_SS}/?modo=salvaschermo"
    if gia_aperto(PORTA_SS):
        log("salvaschermo gia' attivo")
        return 0
    try:
        srv = avvia_server(PORTA_SS)
    except OSError as e:
        log(f"porta {PORTA_SS} occupata ({e}): salvaschermo non avviato")
        return 1
    soglia = minuti_salvaschermo() * 60000
    # di base le richieste di restare svegli si ignorano: GNOME ne mostra spesso una («mutter, idle-inhibit»)
    # sempre attiva senza dire chi la fa, e il salvaschermo non partirebbe mai; muovendo il mouse si chiude subito
    rispetta = bool(leggi_config().get("rispetta_inibizioni", False))
    log(f"salvaschermo in ascolto: parte dopo {soglia // 60000} minuti senza mouse e tastiera"
        + ("" if rispetta else " (anche se un programma chiede di restare svegli)"))
    if inattivo_ms() is None:
        log("ATTENZIONE: GNOME non risponde (org.gnome.Mutter.IdleMonitor): il salvaschermo automatico non funziona")
    proc, prof, inizio = None, None, 0.0
    try:
        while True:
            idle = inattivo_ms()
            if proc is None:
                if subito or (idle is not None and idle >= soglia and not schermo_bloccato()
                              and not (rispetta and inattivita_inibita())):
                    esci_richiesto.clear()
                    proc, prof = apri_schermo_intero(url)
                    inizio = time.time()
                    log("salvaschermo aperto" if proc else "nessun browser per il salvaschermo")
                    if proc is None and subito:
                        return 1
            else:
                # mentre la finestra compare GNOME conta l'apertura come attivita': per i primi 10 secondi si
                # guarda solo la pagina (tasti e clic), poi anche i movimenti del mouse visti da GNOME
                aperto_da = time.time() - inizio
                attivo = idle is not None and idle < 2500 and aperto_da > 10
                motivo = ("tasto o clic nella pagina" if esci_richiesto.is_set() else
                          f"mouse o tastiera (inattivo da {idle} ms)" if attivo else
                          "schermo bloccato" if schermo_bloccato() else
                          f"il browser si e' chiuso da solo (codice {proc.poll()})" if proc.poll() is not None else "")
                if motivo:
                    chiudi_schermo_intero(proc, prof)
                    proc = None
                    log(f"salvaschermo chiuso dopo {aperto_da:.0f} s: {motivo}")
                    if subito:
                        return 0
            time.sleep(1 if proc else 3)
    except KeyboardInterrupt:
        chiudi_schermo_intero(proc, prof)
    finally:
        srv.shutdown()
    return 0


def esporta_sfondo(dest=None):
    """Pagina per lo sfondo animato (Hidamari o Lively): stessa scena in modo «sfondo», senza server."""
    dest = Path(dest).expanduser() if dest else Path.home() / "Immagini" / "Sgr_A_sfondo"
    dest.mkdir(parents=True, exist_ok=True)
    pagina = (WEB / "index.html").read_text(encoding="utf-8")
    pagina = pagina.replace("<script>", '<script>window.MODO_PREDEFINITO = "sfondo";</script>\n<script>', 1)
    f = dest / "sgr_a_sfondo.html"
    f.write_text(pagina, encoding="utf-8")
    print(f"Pagina per lo sfondo animato: {f}\nIndirizzo da dare a Hidamari: {f.as_uri()}")
    return f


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
    ok("modi sfondo e salvaschermo nella pagina", "MODO_PREDEFINITO" in pagina and 'MODO === "salvaschermo"' in pagina)
    ok("lettura delle risposte di GNOME", leggi_uint("(uint64 123456,)") == 123456 and leggi_bool("(true,)")
       and not leggi_bool("(false,)"))
    porta = PORTA_SS + 7
    srv = avvia_server(porta)
    try:
        esci_richiesto.clear()
        urllib.request.urlopen(f"http://127.0.0.1:{porta}/esci", timeout=5).read()
        ok("la pagina del salvaschermo puo' chiedere di chiudersi", esci_richiesto.is_set())
    finally:
        srv.shutdown()
    tmp = CACHE / "prova_sfondo"
    f = esporta_sfondo(tmp)
    ok("pagina per lo sfondo animato", 'window.MODO_PREDEFINITO = "sfondo"' in f.read_text(encoding="utf-8"))
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"[info] GNOME: inattivo da {inattivo_ms()} ms; schermo vuoto dopo {ritardo_schermo_vuoto()} s; "
          f"salvaschermo dopo {minuti_salvaschermo()} minuti; schermo bloccato: {schermo_bloccato()}; "
          f"inibito: {inattivita_inibita()} (" + ("rispettato" if leggi_config().get("rispetta_inibizioni") else
          "ignorato dal salvaschermo") + ")", flush=True)
    env = ambiente_pulito()
    ok("ambiente pulito per il browser", "LD_LIBRARY_PATH" not in env or not getattr(sys, "frozen", False)
       or env.get("LD_LIBRARY_PATH") == os.environ.get("LD_LIBRARY_PATH_ORIG"))
    print(f"\nAutotest: {ok_tot}/{n} " + ("TUTTO OK" if ok_tot == n else "CI SONO ERRORI"), flush=True)
    return 0 if ok_tot == n else 1


if __name__ == "__main__":
    if "--autotest" in sys.argv:
        sys.exit(autotest())
    if "--minuti" in sys.argv:
        i = sys.argv.index("--minuti")
        cfg = leggi_config()
        cfg["minuti_salvaschermo"] = max(1, int(sys.argv[i + 1]))
        scrivi_config(cfg)
        print(f"Salvaschermo dopo {cfg['minuti_salvaschermo']} minuti (vale dal prossimo avvio del salvaschermo)")
        sys.exit(0)
    for opz, val in (("--rispetta-inibizioni", True), ("--ignora-inibizioni", False)):
        if opz in sys.argv:
            cfg = leggi_config()
            cfg["rispetta_inibizioni"] = val
            scrivi_config(cfg)
            print("Il salvaschermo " + ("aspetta" if val else "non aspetta piu'") + " i programmi che chiedono di restare "
                  "svegli (vale dal prossimo avvio del salvaschermo)")
            sys.exit(0)
    if "--salvaschermo" in sys.argv:
        sys.exit(salvaschermo())
    if "--salvaschermo-ora" in sys.argv:
        sys.exit(salvaschermo(subito=True))
    if "--esporta-sfondo" in sys.argv:
        i = sys.argv.index("--esporta-sfondo")
        esporta_sfondo(sys.argv[i + 1] if len(sys.argv) > i + 1 else None)
        sys.exit(0)
    if "--esporta" in sys.argv:
        i = sys.argv.index("--esporta")
        sys.exit(esporta(sys.argv[i + 1] if len(sys.argv) > i + 1 else Path.home() / "Scrivania"))
    sys.exit(principale())
