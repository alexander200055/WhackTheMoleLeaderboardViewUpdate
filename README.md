# 🦫 Whac-A-Mole (Schiaccia la Talpa)

A multithreaded desktop arcade game built with Python and **Tkinter**. Players race against a **2-minute countdown timer** to hit regular moles (`🦫`) and rare, high-speed **Golden Moles** (`✨🦫✨`) across a **3x3 grid**, while the engine tracks hit accuracy, reaction times, and historic records in JSON.

---

## 📂 Project Structure

```text
├── main.py            # Entry point, window setup, main menu, and Leaderboard screen
├── menu.py            # Gameplay screen, 3x3 grid, thread pool, timer master, and JSON persistence
├── partita.json       # Auto-generated summary of the most recently completed round
└── leaderboard.json   # Auto-generated historic leaderboard sorted by highest score
```

---

## ✨ What's New & How It Works

### 1. Leaderboard View & Dynamic Full-Nickname Table (`main.py`)
* **Menu Navigation (`mostra_menu`)**: Added a **CLASSIFICA** (Leaderboard) button alongside **GIOCA** (Play) to switch directly to the historic records view.
* **Lazy Module Loading (`vai_al_gioco`)**: Moved `from menu import avvia_schermata_gioco` inside `vai_al_gioco()` so the root window and main menu render instantaneously on startup without waiting for gameplay modules to initialize.
* **Historic Records Screen (`vai_alla_classifica`)**:
  * Reads saved match records from `leaderboard.json` safely, displaying a placeholder prompt if no games have been completed yet.
  * **Full Nickname Support (`larghezza_nick`)**: Dynamically calculates the column width from the longest nickname in the Top 10 (`max(len(...)) + 2`) and widens the window (`720x540`) so full player names are displayed without truncation.
  * Displays **Rank (`#`)**, **Full Nickname**, **Score (`PUNTI`)**, **Hit Precision (`PREC.`)**, and **Average Reaction Time (`REAZ.`)**, highlighting the **#1** player in gold (`#f9e2af`).

### 2. Interactive 3x3 Grid & Visuals (`menu.py`)
* **Isolated Grid Layout (`griglia_frame`)**: Uses a dedicated sub-frame so `.grid()` manages the 9 hole buttons (`🕳`) cleanly without conflicting with `.pack()` on the outer layout.
* **Normal & Golden Moles**:
  * **Regular Mole (`🦫`)**: Awards **+1 point** and stays visible for **0.9s to 1.8s**.
  * **Golden Mole (`✨🦫✨`)**: Has a **25% spawn chance** when no other golden mole is active on the board. Awards **+5 points** and stays visible for only **0.5s to 1.0s**.

### 3. Thread-Safe Concurrency Architecture (`menu.py`)
* **`ThreadPoolExecutor(max_workers=3)`**: Runs **3 independent mole worker threads** (`ciclo_talpa`), allowing up to 3 moles to pop up and hide independently at randomized intervals.
* **Dedicated Timer Master Thread (`timer_master`)**: Runs a separate daemon thread for the **2-minute (`120`-second) countdown**, formatting remaining time as `MM:SS` and turning the timer alert red (`#f38ba8`) during the final 10 seconds.
* **Mutual Exclusion (`threading.Lock`)**: Protects shared state (`buche_occupate`, score, and click counters) to prevent race conditions across threads.
* **Producer-Consumer UI Queue (`queue.Queue` + `after()`)**: Background threads push UI events (`"mostra"`, `"nascondi"`, `"timer"`, `"fine"`) into `coda_ui`, while Tkinter's main thread safely drains the queue every `30ms` via `elabora_coda_ui()`.

### 4. Real-Time Telemetry & JSON Persistence (`menu.py`)
* **Live Score & Accuracy Tracking**: Compares successful hits (`colpi_riusciti`) against total grid clicks (`clic_totali`) to compute **Hit Precision (%)**.
* **Millisecond Reaction Time (`time.perf_counter`)**: Stamps the exact render timestamp (`spawn_time`) when a mole appears and compares it to the click timestamp to compute **Average Reaction Time (ms)**.
* **Post-Round Nickname & Storage (`salva_dati_partita`)**: Prompts for a nickname via `tkinter.simpledialog` when time expires, saves the latest round to **`partita.json`**, and appends the sorted record to **`leaderboard.json`**.
---
