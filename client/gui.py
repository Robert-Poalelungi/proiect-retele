import tkinter as tk
from tkinter import font as tkfont
from client import colors as C
from client.client import SocketClient
from client.protocol import (
    MSG_JOIN, MSG_JOIN_OK, MSG_JOIN_ERROR,
    MSG_GUESS, MSG_GUESS_RESULT, MSG_GUESS_INVALID,
    MSG_ROUND_WON, MSG_NEW_ROUND, MSG_SCOREBOARD,
)

SERVER_HOST = "localhost"
SERVER_PORT = 5000


class CentraleaApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Centratea")
        self.resizable(False, False)
        self.configure(bg=C.BG_MAIN)
        self._socket = SocketClient(
            on_message=self._on_server_message,
            on_disconnect=self._on_disconnect,
        )
        self._name: str = ""
        self._last_guess: str = ""
        self._build_ui()

    # ------------------------------------------------------------------ build

    def _build_ui(self):
        f = tkfont.nametofont("TkDefaultFont")
        f.configure(family="Segoe UI", size=10)

        # Header
        header = tk.Frame(self, bg=C.BG_PANEL, padx=16, pady=10)
        header.pack(fill="x")
        tk.Label(
            header, text="Centratea", bg=C.BG_PANEL,
            fg=C.ACCENT_LILAC_DARK, font=("Segoe UI", 16, "bold"),
        ).pack(side="left")
        self._status_lbl = tk.Label(
            header, text="", bg=C.BG_PANEL,
            fg=C.TEXT_SECONDARY, font=("Segoe UI", 9),
        )
        self._status_lbl.pack(side="right")

        # Body: log + scoreboard
        body = tk.Frame(self, bg=C.BG_MAIN)
        body.pack(fill="both", expand=True, padx=12, pady=(10, 4))

        # Log
        log_frame = tk.Frame(body, bg=C.BORDER, bd=1)
        log_frame.pack(side="left", fill="both", expand=True)
        self._log = tk.Text(
            log_frame, width=46, height=18, state="disabled",
            bg=C.BG_LOG, fg=C.TEXT_PRIMARY, relief="flat",
            font=("Segoe UI", 9), padx=8, pady=6, wrap="word",
            cursor="arrow",
        )
        self._log.pack(side="left", fill="both", expand=True)
        sb = tk.Scrollbar(log_frame, command=self._log.yview)
        sb.pack(side="right", fill="y")
        self._log.configure(yscrollcommand=sb.set)
        self._configure_log_tags()

        # Clasament
        score_outer = tk.Frame(body, bg=C.BG_PANEL, width=160, bd=1, relief="flat")
        score_outer.pack(side="right", fill="y", padx=(10, 0))
        score_outer.pack_propagate(False)
        tk.Label(
            score_outer, text="CLASAMENT", bg=C.BG_PANEL,
            fg=C.ACCENT_LILAC_DARK, font=("Segoe UI", 9, "bold"),
            pady=8,
        ).pack()
        tk.Frame(score_outer, bg=C.BORDER, height=1).pack(fill="x", padx=8)
        self._score_frame = tk.Frame(score_outer, bg=C.BG_PANEL)
        self._score_frame.pack(fill="both", expand=True, padx=8, pady=6)

        # Connect panel
        self._connect_panel = tk.Frame(self, bg=C.BG_MAIN, padx=12, pady=8)
        self._connect_panel.pack(fill="x")
        tk.Label(
            self._connect_panel, text="Nume:", bg=C.BG_MAIN,
            fg=C.TEXT_PRIMARY, font=("Segoe UI", 10),
        ).pack(side="left")
        self._name_var = tk.StringVar()
        self._name_entry = tk.Entry(
            self._connect_panel, textvariable=self._name_var,
            bg=C.BG_INPUT, fg=C.TEXT_PRIMARY, relief="solid",
            bd=1, font=("Segoe UI", 10), width=18,
        )
        self._name_entry.pack(side="left", padx=(6, 8))
        self._name_entry.bind("<Return>", lambda _: self._do_connect())
        self._connect_btn = self._make_button(
            self._connect_panel, "Conectare", C.ACCENT_LILAC, C.ACCENT_LILAC_DARK,
            self._do_connect,
        )
        self._connect_btn.pack(side="left")
        self._connect_err = tk.Label(
            self._connect_panel, text="", bg=C.BG_MAIN,
            fg=C.TEXT_ERROR, font=("Segoe UI", 9),
        )
        self._connect_err.pack(side="left", padx=(10, 0))

        # Guess panel (ascuns pana la conectare)
        self._guess_panel = tk.Frame(self, bg=C.BG_MAIN, padx=12, pady=8)
        tk.Label(
            self._guess_panel, text="Ghicire:", bg=C.BG_MAIN,
            fg=C.TEXT_PRIMARY, font=("Segoe UI", 10),
        ).pack(side="left")
        self._guess_var = tk.StringVar()
        self._guess_entry = tk.Entry(
            self._guess_panel, textvariable=self._guess_var,
            bg=C.BG_INPUT, fg=C.TEXT_PRIMARY, relief="solid",
            bd=1, font=("Segoe UI", 13, "bold"), width=8,
        )
        self._guess_entry.pack(side="left", padx=(6, 8))
        self._guess_entry.bind("<Return>", lambda _: self._do_guess())
        self._guess_btn = self._make_button(
            self._guess_panel, "Trimite", C.ACCENT_MINT, C.ACCENT_MINT_DARK,
            self._do_guess,
        )
        self._guess_btn.pack(side="left")

        self._name_entry.focus_set()

    def _make_button(self, parent, text, bg, bg_hover, cmd):
        btn = tk.Button(
            parent, text=text, bg=bg, fg=C.TEXT_PRIMARY,
            activebackground=bg_hover, activeforeground=C.TEXT_PRIMARY,
            relief="flat", bd=0, padx=14, pady=6,
            font=("Segoe UI", 10, "bold"), cursor="hand2",
            command=cmd,
        )
        btn.bind("<Enter>", lambda _: btn.configure(bg=bg_hover))
        btn.bind("<Leave>", lambda _: btn.configure(bg=bg))
        return btn

    def _configure_log_tags(self):
        self._log.tag_configure("info",      foreground=C.TEXT_PRIMARY)
        self._log.tag_configure("secondary", foreground=C.TEXT_SECONDARY)
        self._log.tag_configure("own",       foreground=C.TEXT_OWN)
        self._log.tag_configure("win",       foreground=C.TEXT_WIN, background=C.BG_WIN_ROW)
        self._log.tag_configure("error",     foreground=C.TEXT_ERROR)

    # ------------------------------------------------------------------ actions

    def _do_connect(self):
        name = self._name_var.get().strip()
        if not name:
            self._connect_err.configure(text="Introdu un nume.")
            return
        self._connect_err.configure(text="")
        self._connect_btn.configure(state="disabled")
        try:
            self._socket.connect(SERVER_HOST, SERVER_PORT)
        except OSError as e:
            self._connect_err.configure(text=f"Nu ma pot conecta: {e}")
            self._connect_btn.configure(state="normal")
            return
        self._socket.send({"type": MSG_JOIN, "name": name})

    def _do_guess(self):
        number = self._guess_var.get().strip()
        self._guess_var.set("")
        self._last_guess = number
        self._socket.send({"type": MSG_GUESS, "number": number})

    # ------------------------------------------------------------------ server messages

    def _on_server_message(self, msg: dict):
        self.after(0, self._dispatch_message, msg)

    def _dispatch_message(self, msg: dict):
        mtype = msg.get("type")

        if mtype == MSG_JOIN_OK:
            self._name = self._name_var.get().strip()
            self._status_lbl.configure(text=f"Conectat ca {self._name}")
            self._connect_panel.pack_forget()
            self._guess_panel.pack(fill="x")
            self._guess_entry.focus_set()
            self._log_line(f"Te-ai conectat ca {self._name}. Jocul e in desfasurare!", "info")

        elif mtype == MSG_JOIN_ERROR:
            self._connect_btn.configure(state="normal")
            self._connect_err.configure(text=msg.get("reason", "Eroare."))
            self._socket.disconnect()

        elif mtype == MSG_GUESS_RESULT:
            bulls = msg["bulls"]
            cows = msg["cows"]
            guess = getattr(self, "_last_guess", "????")
            self._log_line(f"  {guess}  ->  {bulls} centrate, {cows} necentrate", "own")

        elif mtype == MSG_GUESS_INVALID:
            self._log_line(f"  x Invalid: {msg.get('reason', '')}", "error")

        elif mtype == MSG_ROUND_WON:
            winner = msg["winner"]
            attempts = msg["attempts"]
            secret = msg["secret"]
            if winner == self._name:
                self._log_line(
                    f"Ai castigat! Numarul era {secret} — {attempts} incercari.", "win"
                )
            else:
                self._log_line(
                    f"  {winner} a castigat in {attempts} incercari. Numarul era {secret}.", "info"
                )

        elif mtype == MSG_NEW_ROUND:
            self._log_line("── Runda noua! ──────────────────────", "secondary")

        elif mtype == MSG_SCOREBOARD:
            self._update_scoreboard(msg.get("scores", {}))

    def _on_disconnect(self):
        self.after(0, self._handle_disconnect)

    def _handle_disconnect(self):
        self._log_line("Deconectat de la server.", "error")
        self._status_lbl.configure(text="")
        self._guess_panel.pack_forget()
        self._connect_panel.pack(fill="x")
        self._connect_btn.configure(state="normal")
        self._name = ""

    # ------------------------------------------------------------------ helpers

    def _log_line(self, text: str, tag: str = "info"):
        self._log.configure(state="normal")
        self._log.insert("end", text + "\n", tag)
        self._log.configure(state="disabled")
        self._log.see("end")

    def _update_scoreboard(self, scores: dict):
        for w in self._score_frame.winfo_children():
            w.destroy()
        if not scores:
            tk.Label(
                self._score_frame, text="—", bg=C.BG_PANEL,
                fg=C.TEXT_SECONDARY, font=("Segoe UI", 9),
            ).pack()
            return
        sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        for name, wins in sorted_scores:
            row = tk.Frame(self._score_frame, bg=C.BG_PANEL)
            row.pack(fill="x", pady=2)
            fg = C.ACCENT_LILAC_DARK if name == self._name else C.TEXT_PRIMARY
            tk.Label(
                row, text=name, bg=C.BG_PANEL, fg=fg,
                font=("Segoe UI", 9, "bold"), anchor="w",
            ).pack(side="left")
            tk.Label(
                row, text=str(wins), bg=C.BG_PANEL, fg=C.TEXT_PRIMARY,
                font=("Segoe UI", 9), anchor="e",
            ).pack(side="right")
