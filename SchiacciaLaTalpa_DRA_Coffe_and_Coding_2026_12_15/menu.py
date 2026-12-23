# Import Python's standard Tkinter library to create windows, buttons, labels, and frames
import tkinter as tk
# Import the json module to read and parse saved leaderboard data
import json
# Import the os module to check whether leaderboard.json already exists on disk
import os

FILE_PARTITA = "partita.json"
# Constant defining the JSON file name where historic records are stored
FILE_LEADERBOARD = "leaderboard.json"

EMOJI_BUCA = "🕳"
EMOJI_TALPA = "🦫"
EMOJI_TALPA_DORATA = "✨🦫✨"


def salva_dati_partita(nickname, punteggio, colpi_riusciti, clic_totali, precisione, reazione_media_ms):
    """Saves the latest match stats to partita.json and appends the record to leaderboard.json."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    dati_partita = {
        "nickname": nickname,
        "punteggio": punteggio,
        "colpi_riusciti": colpi_riusciti,
        "clic_totali": clic_totali,
        "precisione_percentuale": round(precisione, 2),
        "tempo_reazione_medio_ms": round(reazione_media_ms, 2),
        "data": timestamp
    }

    with open(FILE_PARTITA, "w", encoding="utf-8") as f:
        json.dump(dati_partita, f, indent=4, ensure_ascii=False)

    storico = []
    if os.path.exists(FILE_LEADERBOARD):
        try:
            with open(FILE_LEADERBOARD, "r", encoding="utf-8") as f:
                storico = json.load(f)
                if not isinstance(storico, list):
                    storico = []
        except (json.JSONDecodeError, IOError):
            storico = []

    storico.append(dati_partita)
    storico.sort(key=lambda record: record["punteggio"], reverse=True)

    with open(FILE_LEADERBOARD, "w", encoding="utf-8") as f:
        json.dump(storico, f, indent=4, ensure_ascii=False)


def avvia_schermata_gioco(contenitore, torna_al_menu):
    """Initializes and runs the active Whac-A-Mole game screen using a thread-safe UI queue."""

    gioco_attivo = True
    tempo_rimanente = 120

    punteggio = 0
    clic_totali = 0
    colpi_riusciti = 0
    tempi_reazione = []

    buche_occupate = {}
    lock = threading.Lock()

    # Thread-safe queue: background threads push UI actions here; ONLY the main thread reads them
    coda_ui = queue.Queue()

    pool = ThreadPoolExecutor(max_workers=3)

    label_stato = tk.Label(
        contenitore,
        text="Partita in corso!",
        font=("Courier", 18, "bold"),
        fg="#a6e3a1",
        bg="#1e1e2e"
    )
    label_stato.pack(pady=(12, 4))

    info_frame = tk.Frame(contenitore, bg="#1e1e2e")
    info_frame.pack(pady=(0, 8))

    label_punteggio = tk.Label(
        info_frame,
        text="Punti: 0",
        font=("Courier", 14, "bold"),
        fg="#f9e2af",
        bg="#1e1e2e"
    )
    label_punteggio.pack(side="left", padx=20)

    label_timer = tk.Label(
        info_frame,
        text="Tempo: 02:00",
        font=("Courier", 14, "bold"),
        fg="#89b4fa",
        bg="#1e1e2e"
    )
    label_timer.pack(side="left", padx=20)

    griglia_frame = tk.Frame(contenitore, bg="#1e1e2e")
    griglia_frame.pack(pady=8)

    bottoni = []

    def buca_cliccata(riga, colonna):
        """Handles player clicks on the main thread."""
        nonlocal punteggio, clic_totali, colpi_riusciti

        if not gioco_attivo:
            return

        ora_clic = time.perf_counter()

        with lock:
            clic_totali += 1
            if (riga, colonna) in buche_occupate:
                dati_talpa = buche_occupate.pop((riga, colonna))
                tipo_talpa = dati_talpa["tipo"]
                spawn_time = dati_talpa["spawn_time"]

                colpi_riusciti += 1
                if spawn_time is not None:
                    tempi_reazione.append((ora_clic - spawn_time) * 1000.0)

                punteggio += 5 if tipo_talpa == "golden" else 1

                label_punteggio.config(text=f"Punti: {punteggio}")
                bottoni[riga][colonna].config(text=EMOJI_BUCA, bg="#313244", fg="#cdd6f4")

    for riga in range(3):
        fila_bottoni = []
        for colonna in range(3):
            btn = tk.Button(
                griglia_frame,
                text=EMOJI_BUCA,
                font=("Courier", 18, "bold"),
                width=6,
                height=2,
                bg="#313244",
                fg="#cdd6f4",
                bd=0,
                command=lambda r=riga, c=colonna: buca_cliccata(r, c)
            )
            btn.grid(row=riga, column=colonna, padx=8, pady=8)
            fila_bottoni.append(btn)
        bottoni.append(fila_bottoni)

    def ciclo_talpa():
        """Worker thread loop: never touches Tkinter directly, only pushes events to coda_ui."""
        while gioco_attivo:
            time.sleep(random.uniform(0.5, 2.0))
            if not gioco_attivo:
                break

            buca = None
            tipo_talpa = "normal"

            with lock:
                libere = [
                    (r, c) for r in range(3) for c in range(3)
                    if (r, c) not in buche_occupate
                ]
                if libere:
                    buca = random.choice(libere)
                    dorata_presente = any(
                        info["tipo"] == "golden" for info in buche_occupate.values()
                    )
                    if not dorata_presente and random.random() < 0.25:
                        tipo_talpa = "golden"

                    buche_occupate[buca] = {"tipo": tipo_talpa, "spawn_time": None}

            if buca is not None:
                r, c = buca
                coda_ui.put(("mostra", r, c, tipo_talpa))

                if tipo_talpa == "golden":
                    time.sleep(random.uniform(0.5, 1.0))
                else:
                    time.sleep(random.uniform(0.9, 1.8))

                with lock:
                    if (r, c) in buche_occupate:
                        del buche_occupate[(r, c)]
                        if gioco_attivo:
                            coda_ui.put(("nascondi", r, c))

    def timer_master():
        """Dedicated 2-minute countdown thread pushing tick updates to coda_ui."""
        nonlocal gioco_attivo, tempo_rimanente

        while gioco_attivo and tempo_rimanente > 0:
            time.sleep(1)
            if not gioco_attivo:
                return

            tempo_rimanente -= 1
            minuti, secondi = divmod(tempo_rimanente, 60)
            coda_ui.put(("timer", f"Tempo: {minuti:02d}:{secondi:02d}", tempo_rimanente))

        if gioco_attivo and tempo_rimanente <= 0:
            gioco_attivo = False
            with lock:
                buche_occupate.clear()
            pool.shutdown(wait=False)
            coda_ui.put(("fine",))

    def elabora_coda_ui():
        """Main-thread consumer loop: safely processes all queued UI updates every 30ms."""
        if not contenitore.winfo_exists():
            return

        try:
            while True:
                evento = coda_ui.get_nowait()
                azione = evento[0]

                if azione == "mostra" and gioco_attivo:
                    _, r, c, tipo_talpa = evento
                    with lock:
                        if (r, c) in buche_occupate:
                            buche_occupate[(r, c)]["spawn_time"] = time.perf_counter()
                    if tipo_talpa == "golden":
                        bottoni[r][c].config(text=EMOJI_TALPA_DORATA, bg="#fab387", fg="#1e1e2e")
                    else:
                        bottoni[r][c].config(text=EMOJI_TALPA, bg="#f9e2af", fg="#1e1e2e")

                elif azione == "nascondi" and gioco_attivo:
                    _, r, c = evento
                    bottoni[r][c].config(text=EMOJI_BUCA, bg="#313244", fg="#cdd6f4")

                elif azione == "timer" and gioco_attivo:
                    _, testo_timer, rem = evento
                    colore = "#f38ba8" if rem <= 10 else "#89b4fa"
                    label_timer.config(text=testo_timer, fg=colore)

                elif azione == "fine":
                    fine_partita_ui()
                    return

        except queue.Empty:
            pass

        if gioco_attivo:
            contenitore.after(30, elabora_coda_ui)

    def fine_partita_ui():
        """Handles end-of-match UI lock, nickname dialog, and JSON saving on the main thread."""
        if label_stato.winfo_exists():
            label_stato.config(text="Tempo scaduto!", fg="#f38ba8")
        if label_timer.winfo_exists():
            label_timer.config(text="Tempo: 00:00", fg="#f38ba8")

        for r in range(3):
            for c in range(3):
                if bottoni[r][c].winfo_exists():
                    bottoni[r][c].config(text=EMOJI_BUCA, bg="#313244", fg="#6c7086", state="disabled")

        with lock:
            precisione = (colpi_riusciti / clic_totali * 100.0) if clic_totali > 0 else 0.0
            reazione_media = (sum(tempi_reazione) / len(tempi_reazione)) if tempi_reazione else 0.0

        nickname = ""
        while not nickname:
            risposta = simpledialog.askstring(
                "Fine Partita!",
                f"Punteggio: {punteggio}\n"
                f"Precisione: {precisione:.1f}%\n"
                f"Reazione media: {reazione_media:.0f} ms\n\n"
                "Inserisci il tuo nickname per salvare il record:",
                parent=contenitore
            )
            nickname = "Anonimo" if risposta is None else risposta.strip()

        salva_dati_partita(
            nickname=nickname,
            punteggio=punteggio,
            colpi_riusciti=colpi_riusciti,
            clic_totali=clic_totali,
            precisione=precisione,
            reazione_media_ms=reazione_media
        )

        if label_stato.winfo_exists():
            label_stato.config(
                text=f"Salvato! {nickname}: {punteggio} pt ({precisione:.0f}% | {reazione_media:.0f}ms)",
                font=("Courier", 12, "bold"),
                fg="#a6e3a1"
            )

    def esci_dal_gioco():
        nonlocal gioco_attivo
        gioco_attivo = False
        pool.shutdown(wait=False)
        torna_al_menu()

    tk.Button(
        contenitore,
        text="TORNA AL MENU",
        font=("Courier", 12),
        command=esci_dal_gioco,
        bg="#313244",
        fg="#cdd6f4",
        bd=0,
        pady=8,
        padx=15
    ).pack(pady=15)

    # Start the main-thread UI queue consumer before launching background threads
    elabora_coda_ui()

    threading.Thread(target=timer_master, daemon=True).start()
    for _ in range(3):
        pool.submit(ciclo_talpa)