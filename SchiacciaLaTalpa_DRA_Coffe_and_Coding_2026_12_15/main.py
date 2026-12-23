# Import Python's standard Tkinter library for building the graphical user interface
import tkinter as tk
# Import json and os to read saved match records from leaderboard.json
import json
import os

# Constant defining the leaderboard file path
FILE_LEADERBOARD = "leaderboard.json"

class MenuGioco:
    """Main controller class managing the application window and screen transitions."""

    def __init__(self, root):
        """Constructor: initializes the main window and the base container frame."""
        # Store a reference to the root window so all class methods can access it
        self.root = root
        # Set the title displayed in the window's top bar
        self.root.title("Schiaccia la Talpa")
        # Set the window dimensions in pixels (widened to 720px to accommodate long nicknames)
        self.root.geometry("720x540")

        # Create a dark-themed container Frame (#1e1e2e) that holds all active screens
        self.contenitore = tk.Frame(self.root, bg="#1e1e2e")
        # Expand the container frame to fill all available space inside the window
        self.contenitore.pack(fill="both", expand=True)

        # Immediately render the main menu screen when the app launches
        self.mostra_menu()

    def pulisci(self):
        """Removes all active widgets currently inside the container frame."""
        # Iterate through every child widget (buttons, labels, frames) inside self.contenitore
        for w in self.contenitore.winfo_children():
            # Destroy each widget to completely clear the screen before switching views
            w.destroy()

    def mostra_menu(self):
        """Builds and displays the initial menu screen with Play and Leaderboard buttons."""
        # Clear any widgets left over from a previous screen
        self.pulisci()

        # Game Title Header
        tk.Label(
            self.contenitore,
            text="SCHIACCIA LA TALPA",
            font=("Courier", 24, "bold"),
            fg="#f9e2af",
            bg="#1e1e2e"
        ).pack(pady=(90, 50))

        # Play Button ("GIOCA")
        tk.Button(
            self.contenitore,
            text="GIOCA",
            command=self.vai_al_gioco,
            font=("Courier", 16, "bold"),
            width=16,
            bg="#a6e3a1",
            fg="#1e1e2e",
            bd=0,
            pady=12
        ).pack(pady=12)

        # Leaderboard Button ("CLASSIFICA")
        tk.Button(
            self.contenitore,
            text="CLASSIFICA",
            command=self.vai_alla_classifica,
            font=("Courier", 16, "bold"),
            width=16,
            bg="#89b4fa",
            fg="#1e1e2e",
            bd=0,
            pady=12
        ).pack(pady=12)

    def vai_al_gioco(self):
        """Transitions from the main menu to the active gameplay screen."""
        # Lazy-import menu.py here so the main window opens immediately on startup
        from menu import avvia_schermata_gioco
        # Clear the menu buttons from the screen
        self.pulisci()
        # Launch the game screen, passing the container and the callback to return to the menu
        avvia_schermata_gioco(self.contenitore, self.mostra_menu)

    def vai_alla_classifica(self):
        """Builds and displays the Leaderboard screen showing top records with full nicknames."""
        # Clear the menu buttons from the screen
        self.pulisci()

        # Screen Title
        tk.Label(
            self.contenitore,
            text=" CLASSIFICA RECORD ",
            font=("Courier", 20, "bold"),
            fg="#f9e2af",
            bg="#1e1e2e"
        ).pack(pady=(20, 15))

        # Load historic records from leaderboard.json
        storico = []
        if os.path.exists(FILE_LEADERBOARD):
            try:
                with open(FILE_LEADERBOARD, "r", encoding="utf-8") as f:
                    storico = json.load(f)
                    if not isinstance(storico, list):
                        storico = []
            except (json.JSONDecodeError, IOError):
                storico = []

        # Container frame for the leaderboard table
        tabella_frame = tk.Frame(self.contenitore, bg="#313244", padx=15, pady=15)
        tabella_frame.pack(pady=10, padx=25, fill="both", expand=True)

        if not storico:
            # Show a placeholder message if no matches have been completed yet
            tk.Label(
                tabella_frame,
                text="Nessuna partita salvata.\nGioca un round completo per entrare in classifica!",
                font=("Courier", 12),
                fg="#cdd6f4",
                bg="#313244",
                justify="center"
            ).pack(pady=80)
        else:
            top_10 = storico[:10]
            # Dynamically calculate column width so the longest nickname fits in full without cutting off
            larghezza_nick = max(
                max(len(str(r.get("nickname", "Anonimo"))) for r in top_10),
                len("NICKNAME")
            ) + 2

            # Table column headers aligned to the dynamic nickname width
            intestazione = f"{'#':<3} {'NICKNAME':<{larghezza_nick}} {'PUNTI':<7} {'PREC.':<7} {'REAZ.':<8}"
            tk.Label(
                tabella_frame,
                text=intestazione,
                font=("Courier", 12, "bold"),
                fg="#89b4fa",
                bg="#313244",
                anchor="w"
            ).pack(fill="x", pady=(0, 8))

            # Display up to the top 10 saved records with full nicknames
            for idx, record in enumerate(top_10, start=1):
                nick = str(record.get("nickname", "Anonimo"))
                punti = record.get("punteggio", 0)
                prec = f"{record.get('precisione_percentuale', 0):.0f}%"
                reaz = f"{record.get('tempo_reazione_medio_ms', 0):.0f}ms"

                riga_testo = f"{idx:<3} {nick:<{larghezza_nick}} {punti:<7} {prec:<7} {reaz:<8}"
                # Highlight the #1 rank in gold, others in light text
                colore_riga = "#f9e2af" if idx == 1 else "#cdd6f4"

                tk.Label(
                    tabella_frame,
                    text=riga_testo,
                    font=("Courier", 12),
                    fg=colore_riga,
                    bg="#313244",
                    anchor="w"
                ).pack(fill="x", pady=3)

        # Back to Menu button at the bottom
        tk.Button(
            self.contenitore,
            text="TORNA AL MENU",
            command=self.mostra_menu,
            font=("Courier", 12, "bold"),
            bg="#313244",
            fg="#cdd6f4",
            bd=0,
            pady=10,
            padx=20
        ).pack(pady=15)

# Entry point: runs only when this script is executed directly
if __name__ == "__main__":
    # Create the main operating system window
    root = tk.Tk()
    # Initialize the game application inside the root window
    MenuGioco(root)
    # Start the Tkinter event loop to keep the window open and listen for user input
    root.mainloop()