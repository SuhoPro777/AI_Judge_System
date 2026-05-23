"""
AI Judge System — Tkinter Desktop Interface
API siz, to'liq lokal ishlaydi.
"""

import asyncio
import threading
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, font as tkfont
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# ─── Ranglar ─────────────────────────────────────────────────────────────────
BG_DARK      = "#0a0e1a"
BG_PANEL     = "#111827"
BG_CARD      = "#1a2035"
BG_INPUT     = "#0d1526"
ACCENT_CYAN  = "#00d4ff"
ACCENT_BLUE  = "#3b82f6"
ACCENT_GOLD  = "#f59e0b"
ACCENT_RED   = "#ef4444"
ACCENT_GREEN = "#10b981"
TEXT_PRIMARY = "#e2e8f0"
TEXT_DIM     = "#64748b"
TEXT_MUTED   = "#334155"
BORDER       = "#1e3a5f"

VERDICT_COLORS = {
    "guilty":       ("#ef4444", "AYBDOR"),
    "not_guilty":   ("#10b981", "AYBSIZ"),
    "insufficient": ("#f59e0b", "DALIL YETARLI EMAS"),
    "suspended":    ("#8b5cf6", "KO'RIB CHIQILMOQDA"),
    "dismissed":    ("#64748b", "BEK QIL'INDI"),
    "referred":     ("#3b82f6", "YO'NALTIRILDI"),
}

# ─── Async yordamchi ─────────────────────────────────────────────────────────
def run_async(coro, callback=None):
    def run():
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            result = loop.run_until_complete(coro)
            if callback:
                callback(result, None)
        except Exception as e:
            if callback:
                callback(None, e)
        finally:
            loop.close()
    threading.Thread(target=run, daemon=True).start()


# ─── Asosiy ilova ─────────────────────────────────────────────────────────────
class AIJudgeApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("AI Judge System v1.2.0")
        self.geometry("1200x780")
        self.minsize(900, 600)
        self.configure(bg=BG_DARK)

        self._setup_fonts()

        self.engine = None
        self.current_case_id = None
        self.evidence_list = []
        self._last_verdict = None

        # Lokal chat engine (API siz)
        from core.local_chat_engine import LocalChatEngine
        self._local_chat = LocalChatEngine()

        self._build_ui()
        self._init_engine()

    # ─── Shriftlar ────────────────────────────────────────────────────────────
    def _setup_fonts(self):
        self.font_title  = tkfont.Font(family="Courier New", size=18, weight="bold")
        self.font_header = tkfont.Font(family="Courier New", size=11, weight="bold")
        self.font_mono   = tkfont.Font(family="Courier New", size=9)
        self.font_body   = tkfont.Font(family="Helvetica",   size=10)
        self.font_small  = tkfont.Font(family="Helvetica",   size=9)
        self.font_label  = tkfont.Font(family="Helvetica",   size=10, weight="bold")
        self.font_badge  = tkfont.Font(family="Courier New", size=14, weight="bold")

    # ─── UI qurish ────────────────────────────────────────────────────────────
    def _build_ui(self):
        self._build_header()

        main = tk.Frame(self, bg=BG_DARK)
        main.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        left = tk.Frame(main, bg=BG_PANEL, highlightthickness=1,
                        highlightbackground=BORDER)
        left.pack(side="left", fill="both", expand=True, padx=(0, 6))

        right = tk.Frame(main, bg=BG_PANEL, highlightthickness=1,
                         highlightbackground=BORDER)
        right.pack(side="right", fill="both", expand=True, padx=(6, 0))

        self._build_left_panel(left)
        self._build_right_panel(right)
        self._build_statusbar()

    def _build_header(self):
        header = tk.Frame(self, bg=BG_PANEL, height=60)
        header.pack(fill="x", padx=12, pady=(12, 8))
        header.pack_propagate(False)

        logo = tk.Frame(header, bg=BG_PANEL)
        logo.pack(side="left", padx=16, fill="y")
        tk.Label(logo, text="⚖", font=("Courier New", 24),
                 bg=BG_PANEL, fg=ACCENT_CYAN).pack(side="left", padx=(0, 10))
        tf = tk.Frame(logo, bg=BG_PANEL)
        tf.pack(side="left", fill="y", pady=8)
        tk.Label(tf, text="AI JUDGE SYSTEM", font=self.font_title,
                 bg=BG_PANEL, fg=ACCENT_CYAN).pack(anchor="w")
        tk.Label(tf, text="Lokal huquqiy tahlil tizimi  v1.2.0  •  API siz",
                 font=self.font_small, bg=BG_PANEL, fg=TEXT_DIM).pack(anchor="w")

        self.status_dot = tk.Label(header, text="●", font=("Helvetica", 14),
                                   bg=BG_PANEL, fg=ACCENT_GOLD)
        self.status_dot.pack(side="right", padx=16)
        self.status_lbl = tk.Label(header, text="YUKLANMOQDA...",
                                   font=self.font_mono, bg=BG_PANEL, fg=ACCENT_GOLD)
        self.status_lbl.pack(side="right")

    def _build_left_panel(self, parent):
        tk.Label(parent, text="ISH MA'LUMOTLARI", font=self.font_header,
                 bg=BG_PANEL, fg=ACCENT_CYAN, pady=10).pack(fill="x", padx=14)
        self._separator(parent)

        canvas = tk.Canvas(parent, bg=BG_PANEL, highlightthickness=0)
        scroll = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        sf = tk.Frame(canvas, bg=BG_PANEL)
        sf.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=sf, anchor="nw")
        canvas.configure(yscrollcommand=scroll.set)
        canvas.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        canvas.bind_all("<MouseWheel>",
            lambda e: canvas.yview_scroll(int(-1*(e.delta/120)), "units"))

        pad = {"padx": 14, "pady": 4}

        self._field_label(sf, "Ish nomi", pad)
        self.var_title = tk.StringVar(value="Kiberjinoyat ishi #2024-001")
        self._entry(sf, self.var_title, pad)

        self._field_label(sf, "Tavsif", pad)
        self.txt_desc = tk.Text(sf, height=3, bg=BG_INPUT, fg=TEXT_PRIMARY,
                                font=self.font_body, relief="flat", bd=0,
                                insertbackground=ACCENT_CYAN,
                                highlightthickness=1, highlightbackground=BORDER)
        self.txt_desc.pack(fill="x", **pad)
        self.txt_desc.insert("1.0", "Korporativ serverga ruxsatsiz kirish va ma'lumotlar o'g'irlash")

        self._field_label(sf, "Ish turi", pad)
        self.var_type = tk.StringVar(value="cyber")
        tf2 = tk.Frame(sf, bg=BG_PANEL)
        tf2.pack(fill="x", **pad)
        for val, lbl in [("cyber","Kiber"),("criminal","Jinoyat"),
                         ("civil","Fuqaro"),("general","Umumiy")]:
            tk.Radiobutton(tf2, text=lbl, variable=self.var_type, value=val,
                           bg=BG_PANEL, fg=TEXT_PRIMARY, selectcolor=BG_INPUT,
                           activebackground=BG_PANEL,
                           font=self.font_body).pack(side="left", padx=(0,12))

        tk.Label(sf, text="Tomonlar", font=self.font_label,
                 bg=BG_PANEL, fg=TEXT_DIM).pack(anchor="w", **pad)
        pf = tk.Frame(sf, bg=BG_PANEL)
        pf.pack(fill="x", padx=14, pady=2)
        tk.Label(pf, text="Ayblanuvchi:", font=self.font_small,
                 bg=BG_PANEL, fg=TEXT_DIM).grid(row=0, column=0, sticky="w", pady=2)
        self.var_defendant = tk.StringVar(value="Sardor Karimov")
        tk.Entry(pf, textvariable=self.var_defendant, bg=BG_INPUT,
                 fg=TEXT_PRIMARY, font=self.font_body, relief="flat", bd=4,
                 insertbackground=ACCENT_CYAN).grid(row=0, column=1, sticky="ew", padx=(8,0))
        tk.Label(pf, text="Jabrlanuvchi:", font=self.font_small,
                 bg=BG_PANEL, fg=TEXT_DIM).grid(row=1, column=0, sticky="w", pady=2)
        self.var_victim = tk.StringVar(value="TechCorp LLC")
        tk.Entry(pf, textvariable=self.var_victim, bg=BG_INPUT,
                 fg=TEXT_PRIMARY, font=self.font_body, relief="flat", bd=4,
                 insertbackground=ACCENT_CYAN).grid(row=1, column=1, sticky="ew", padx=(8,0))
        pf.columnconfigure(1, weight=1)

        self._separator(sf)

        tk.Label(sf, text="DALILLAR", font=self.font_header,
                 bg=BG_PANEL, fg=ACCENT_CYAN).pack(anchor="w", padx=14, pady=(8,4))

        self._field_label(sf, "Dalil matni", pad)
        self.txt_ev = tk.Text(sf, height=3, bg=BG_INPUT, fg=TEXT_PRIMARY,
                              font=self.font_body, relief="flat", bd=0,
                              insertbackground=ACCENT_CYAN,
                              highlightthickness=1, highlightbackground=BORDER)
        self.txt_ev.pack(fill="x", **pad)

        em = tk.Frame(sf, bg=BG_PANEL)
        em.pack(fill="x", padx=14, pady=2)
        tk.Label(em, text="Turi:", font=self.font_small,
                 bg=BG_PANEL, fg=TEXT_DIM).pack(side="left")
        self.var_ev_type = tk.StringVar(value="digital_evidence")
        ttk.Combobox(em, textvariable=self.var_ev_type,
                     values=["digital_evidence","witness_testimony",
                             "physical_evidence","expert_opinion","document"],
                     width=16, state="readonly").pack(side="left", padx=(4,12))
        tk.Label(em, text="Ishonch:", font=self.font_small,
                 bg=BG_PANEL, fg=TEXT_DIM).pack(side="left")
        self.var_ev_rel = tk.DoubleVar(value=0.85)
        tk.Spinbox(em, from_=0.0, to=1.0, increment=0.05,
                   textvariable=self.var_ev_rel, width=5,
                   bg=BG_INPUT, fg=TEXT_PRIMARY, font=self.font_small,
                   relief="flat", buttonbackground=BG_CARD).pack(side="left", padx=(4,12))
        tk.Label(em, text="Manba:", font=self.font_small,
                 bg=BG_PANEL, fg=TEXT_DIM).pack(side="left")
        self.var_ev_src = tk.StringVar(value="Server log")
        tk.Entry(em, textvariable=self.var_ev_src, width=12,
                 bg=BG_INPUT, fg=TEXT_PRIMARY, font=self.font_small,
                 relief="flat", bd=4).pack(side="left", padx=(4,0))

        self.var_ev_sup = tk.BooleanVar(value=True)
        tk.Checkbutton(sf, text="Ayblovni qo'llab-quvvatlaydi",
                       variable=self.var_ev_sup, bg=BG_PANEL, fg=TEXT_PRIMARY,
                       selectcolor=BG_INPUT, activebackground=BG_PANEL,
                       font=self.font_small).pack(anchor="w", padx=14)

        tk.Button(sf, text="+ DALIL QO'SHISH", command=self._add_evidence,
                  bg=BG_CARD, fg=ACCENT_CYAN, font=self.font_label,
                  relief="flat", bd=0, pady=6, cursor="hand2",
                  activebackground=BORDER).pack(fill="x", padx=14, pady=6)

        self._field_label(sf, "Qo'shilgan dalillar", pad)
        self.ev_list_frame = tk.Frame(sf, bg=BG_INPUT,
                                      highlightthickness=1,
                                      highlightbackground=BORDER)
        self.ev_list_frame.pack(fill="x", padx=14, pady=2)
        self.ev_placeholder = tk.Label(self.ev_list_frame,
                                       text="Hali dalil qo'shilmagan",
                                       font=self.font_small, bg=BG_INPUT,
                                       fg=TEXT_MUTED, pady=10)
        self.ev_placeholder.pack()

        self._separator(sf)

        self.btn_analyze = tk.Button(sf, text="⚡  TAHLIL QILISH",
                                     command=self._start_analysis,
                                     bg=ACCENT_BLUE, fg="white",
                                     font=("Courier New", 12, "bold"),
                                     relief="flat", bd=0, pady=12,
                                     cursor="hand2", activebackground="#2563eb")
        self.btn_analyze.pack(fill="x", padx=14, pady=(8,4))

        tk.Button(sf, text="↺  TOZALASH", command=self._reset_all,
                  bg=BG_CARD, fg=TEXT_DIM, font=self.font_label,
                  relief="flat", bd=0, pady=6, cursor="hand2",
                  activebackground=BORDER).pack(fill="x", padx=14, pady=(0,14))

    def _build_right_panel(self, parent):
        tk.Label(parent, text="TAHLIL NATIJALARI", font=self.font_header,
                 bg=BG_PANEL, fg=ACCENT_CYAN, pady=10).pack(fill="x", padx=14)
        self._separator(parent)

        self.verdict_badge = tk.Label(parent,
            text="─── TAHLIL KUTILMOQDA ───",
            font=self.font_badge, bg=BG_CARD, fg=TEXT_DIM,
            pady=18, padx=20, relief="flat",
            highlightthickness=1, highlightbackground=BORDER)
        self.verdict_badge.pack(fill="x", padx=14, pady=12)

        cf = tk.Frame(parent, bg=BG_PANEL)
        cf.pack(fill="x", padx=14, pady=(0,10))
        tk.Label(cf, text="ISHONCH DARAJASI:", font=self.font_label,
                 bg=BG_PANEL, fg=TEXT_DIM).pack(side="left")
        self.conf_lbl = tk.Label(cf, text="─",
                                 font=("Courier New", 11, "bold"),
                                 bg=BG_PANEL, fg=ACCENT_GOLD)
        self.conf_lbl.pack(side="left", padx=8)

        self.conf_bar = ttk.Progressbar(parent, length=200, mode="determinate")
        self.conf_bar.pack(fill="x", padx=14, pady=(0,10))

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TProgressbar", troughcolor=BG_INPUT,
                        background=ACCENT_CYAN, thickness=8)
        style.configure("TCombobox", fieldbackground=BG_INPUT,
                        background=BG_INPUT, foreground=TEXT_PRIMARY)
        style.configure("TNotebook", background=BG_PANEL)
        style.configure("TNotebook.Tab", background=BG_CARD, foreground=TEXT_DIM,
                        padding=[12,6], font=("Courier New",9,"bold"))
        style.map("TNotebook.Tab",
                  background=[("selected", BG_PANEL)],
                  foreground=[("selected", ACCENT_CYAN)])

        self._separator(parent)

        nb = ttk.Notebook(parent)
        nb.pack(fill="both", expand=True, padx=14, pady=8)

        for title, attr in [("XULOSA","txt_summary"),
                             ("MANTIQ","txt_reasoning"),
                             ("DALILLAR","txt_evidence")]:
            tab = tk.Frame(nb, bg=BG_PANEL)
            nb.add(tab, text=title)
            setattr(self, attr, self._result_text(tab))

        chat_tab = tk.Frame(nb, bg=BG_PANEL)
        nb.add(chat_tab, text="SAVOL-JAVOB")
        self._build_chat_tab(chat_tab)

    def _result_text(self, parent):
        txt = scrolledtext.ScrolledText(
            parent, bg=BG_INPUT, fg=TEXT_PRIMARY,
            font=self.font_mono, relief="flat", bd=0,
            insertbackground=ACCENT_CYAN, wrap="word",
            state="disabled", highlightthickness=0)
        txt.pack(fill="both", expand=True)
        return txt

    def _build_chat_tab(self, parent):
        # Status satri
        tk.Label(parent,
                 text="⚡ Lokal AI  •  API siz  •  O'zbekiston huquq bazasi",
                 font=self.font_small, bg=BG_PANEL, fg=ACCENT_CYAN,
                 pady=4).pack(fill="x")

        # Chat ekrani
        self.chat_display = scrolledtext.ScrolledText(
            parent, bg=BG_INPUT, fg=TEXT_PRIMARY,
            font=self.font_mono, relief="flat", bd=0,
            insertbackground=ACCENT_CYAN, wrap="word",
            state="disabled", highlightthickness=0)
        self.chat_display.pack(fill="both", expand=True)
        self.chat_display.tag_configure("user",    foreground=ACCENT_CYAN,
                                        font=("Courier New", 9, "bold"))
        self.chat_display.tag_configure("ai",      foreground=ACCENT_GREEN)
        self.chat_display.tag_configure("system",  foreground=TEXT_DIM,
                                        font=("Courier New", 8))
        self.chat_display.tag_configure("sources", foreground=ACCENT_GOLD,
                                        font=("Courier New", 8))

        # Tezkor savollar
        qf = tk.Frame(parent, bg=BG_PANEL)
        qf.pack(fill="x", pady=(4,0))
        tk.Label(qf, text="Tezkor:", font=self.font_small,
                 bg=BG_PANEL, fg=TEXT_DIM).pack(side="left", padx=(0,4))
        for lbl, q in [("Aybsizlik","Aybsizlik prezumpsiyasi nima?"),
                        ("Dalillar","Qanday dalillar kerak?"),
                        ("Kiber","Kiberjinoyat uchun qanday jazo?"),
                        ("Advokat","Advokat huquqlari nima?"),
                        ("278-modda","278-modda nima?")]:
            tk.Button(qf, text=lbl,
                      command=lambda question=q: self._quick_chat(question),
                      bg=BG_CARD, fg=ACCENT_CYAN, font=self.font_small,
                      relief="flat", bd=0, padx=8, pady=2, cursor="hand2",
                      activebackground=BORDER).pack(side="left", padx=2)

        # Input
        inp_frame = tk.Frame(parent, bg=BG_PANEL)
        inp_frame.pack(fill="x", pady=(6,0))
        self.chat_input = tk.Entry(inp_frame, bg=BG_INPUT, fg=TEXT_DIM,
                                   font=self.font_body, relief="flat", bd=6,
                                   insertbackground=ACCENT_CYAN)
        self.chat_input.pack(side="left", fill="x", expand=True)
        self.chat_input.insert(0, "Savol yozing...")
        self.chat_input.bind("<FocusIn>",  self._chat_focus_in)
        self.chat_input.bind("<FocusOut>", self._chat_focus_out)
        self.chat_input.bind("<Return>",   lambda e: self._send_chat())

        tk.Button(inp_frame, text="YUBORISH", command=self._send_chat,
                  bg=ACCENT_BLUE, fg="white", font=self.font_label,
                  relief="flat", bd=0, padx=12, cursor="hand2",
                  activebackground="#2563eb").pack(side="right", padx=(4,0))
        tk.Button(inp_frame, text="TOZALA", command=self._clear_chat,
                  bg=BG_CARD, fg=TEXT_DIM, font=self.font_label,
                  relief="flat", bd=0, padx=8, cursor="hand2",
                  activebackground=BORDER).pack(side="right", padx=(4,0))

        self.after(400, self._chat_welcome)

    # ─── Chat metodlar ────────────────────────────────────────────────────────
    def _chat_focus_in(self, e):
        if self.chat_input.get() == "Savol yozing...":
            self.chat_input.delete(0, "end")
            self.chat_input.configure(fg=TEXT_PRIMARY)

    def _chat_focus_out(self, e):
        if not self.chat_input.get():
            self.chat_input.insert(0, "Savol yozing...")
            self.chat_input.configure(fg=TEXT_DIM)

    def _chat_welcome(self):
        self._chat_append(
            "AI Judge System — Lokal huquqiy yordamchi\n"
            "API siz ishlaydi. O'zbekiston huquq bazasiga asoslangan.\n"
            "──────────────────────────────────────────────────\n"
            "Savol bering yoki yuqoridagi tezkor tugmalarni bosing.\n\n",
            "system"
        )

    def _quick_chat(self, question: str):
        self.chat_input.delete(0, "end")
        self.chat_input.insert(0, question)
        self.chat_input.configure(fg=TEXT_PRIMARY)
        self._send_chat()

    def _send_chat(self):
        msg = self.chat_input.get().strip()
        if not msg or msg == "Savol yozing...":
            return
        self.chat_input.delete(0, "end")
        self.chat_input.configure(fg=TEXT_DIM)
        self.chat_input.insert(0, "Savol yozing...")

        self._chat_append(f"\nSIZ:  {msg}\n", "user")

        case = None
        if self.current_case_id and self.engine:
            case = self.engine._cases.get(self.current_case_id)

        try:
            resp = self._local_chat.respond(
                msg, case=case, verdict=self._last_verdict
            )
            self._chat_append(f"\nAI:   {resp.text}\n", "ai")
            if resp.sources:
                self._chat_append(
                    "      Manbalar: " + ", ".join(resp.sources) + "\n",
                    "sources"
                )
            self._chat_append("\n", "system")
        except Exception as ex:
            self._chat_append(f"  ⚠ Xato: {ex}\n", "system")

    def _chat_append(self, text, tag="system"):
        self.chat_display.configure(state="normal")
        self.chat_display.insert("end", text, tag)
        self.chat_display.see("end")
        self.chat_display.configure(state="disabled")

    def _clear_chat(self):
        self._set_text(self.chat_display, "")
        self._chat_welcome()

    # ─── Status bar ───────────────────────────────────────────────────────────
    def _build_statusbar(self):
        bar = tk.Frame(self, bg=BG_CARD, height=28)
        bar.pack(fill="x", side="bottom")
        bar.pack_propagate(False)
        self.status_msg = tk.Label(bar, text="  Tizim yuklanmoqda...",
                                   font=self.font_small, bg=BG_CARD,
                                   fg=TEXT_DIM, anchor="w")
        self.status_msg.pack(side="left", fill="both")
        tk.Label(bar, text="AI JUDGE  |  v1.2.0  |  Lokal  |  API siz  ",
                 font=self.font_small, bg=BG_CARD, fg=TEXT_MUTED,
                 anchor="e").pack(side="right")

    # ─── Yordamchi ────────────────────────────────────────────────────────────
    def _separator(self, p):
        tk.Frame(p, bg=BORDER, height=1).pack(fill="x", padx=14, pady=6)

    def _field_label(self, p, text, pad):
        tk.Label(p, text=text, font=self.font_label,
                 bg=BG_PANEL, fg=TEXT_DIM).pack(anchor="w", **{**pad, "pady": 2})

    def _entry(self, p, var, pad):
        tk.Entry(p, textvariable=var, bg=BG_INPUT, fg=TEXT_PRIMARY,
                 font=self.font_body, relief="flat", bd=6,
                 insertbackground=ACCENT_CYAN,
                 highlightthickness=1,
                 highlightbackground=BORDER).pack(fill="x", **pad)

    def _set_text(self, w, text):
        w.configure(state="normal")
        w.delete("1.0", "end")
        w.insert("1.0", text)
        w.configure(state="disabled")

    def _append_text(self, w, text):
        w.configure(state="normal")
        w.insert("end", text)
        w.see("end")
        w.configure(state="disabled")

    def _set_status(self, msg, color=TEXT_DIM):
        self.status_msg.configure(text=f"  {msg}", fg=color)

    # ─── Engine init ──────────────────────────────────────────────────────────
    def _init_engine(self):
        self._set_status("Engine ishga tushirilmoqda...", ACCENT_GOLD)

        async def init():
            from core.engine import CoreEngine
            engine = CoreEngine()
            ok = await engine.initialize()
            return engine if ok else None

        def on_done(engine, err):
            self.after(0, self._on_engine_ready, engine, err)

        run_async(init(), on_done)

    def _on_engine_ready(self, engine, err):
        if err or engine is None:
            self.status_dot.configure(fg=ACCENT_RED)
            self.status_lbl.configure(text="XATO", fg=ACCENT_RED)
            self._set_status(f"Engine xatosi: {err}", ACCENT_RED)
            return
        self.engine = engine
        self.status_dot.configure(fg=ACCENT_GREEN)
        self.status_lbl.configure(text="TAYYOR", fg=ACCENT_GREEN)
        self._set_status("Tizim tayyor. Ish yarating va dalillar qo'shing.", ACCENT_GREEN)

    # ─── Dalillar ─────────────────────────────────────────────────────────────
    def _add_evidence(self):
        content = self.txt_ev.get("1.0", "end").strip()
        if not content:
            messagebox.showwarning("Xato", "Dalil matnini kiriting!")
            return
        self.evidence_list.append({
            "type":             self.var_ev_type.get(),
            "content":          content,
            "reliability":      float(self.var_ev_rel.get()),
            "relevance":        float(self.var_ev_rel.get()),
            "supports_verdict": self.var_ev_sup.get(),
            "source":           self.var_ev_src.get(),
        })
        self._refresh_ev_list()
        self.txt_ev.delete("1.0", "end")
        self._set_status(f"{len(self.evidence_list)} ta dalil qo'shildi", ACCENT_CYAN)

    def _refresh_ev_list(self):
        for w in self.ev_list_frame.winfo_children():
            w.destroy()
        if not self.evidence_list:
            tk.Label(self.ev_list_frame, text="Hali dalil qo'shilmagan",
                     font=self.font_small, bg=BG_INPUT, fg=TEXT_MUTED,
                     pady=10).pack()
            return
        for i, ev in enumerate(self.evidence_list):
            row = tk.Frame(self.ev_list_frame, bg=BG_INPUT)
            row.pack(fill="x", pady=1)
            dot_color = ACCENT_GREEN if ev["supports_verdict"] else ACCENT_RED
            tk.Label(row, text="●", font=self.font_small,
                     bg=BG_INPUT, fg=dot_color).pack(side="left", padx=4)
            short = ev["content"][:45] + ("..." if len(ev["content"]) > 45 else "")
            tk.Label(row, text=f"[{ev['type'][:8]}] {short}",
                     font=self.font_small, bg=BG_INPUT, fg=TEXT_PRIMARY,
                     anchor="w").pack(side="left", fill="x", expand=True, padx=4)
            tk.Label(row, text=f"{ev['reliability']:.0%}",
                     font=self.font_small, bg=BG_INPUT, fg=ACCENT_GOLD).pack(side="left")
            tk.Button(row, text="✕",
                      command=lambda idx=i: self._remove_evidence(idx),
                      bg=BG_INPUT, fg=ACCENT_RED, font=self.font_small,
                      relief="flat", bd=0, cursor="hand2").pack(side="right", padx=4)

    def _remove_evidence(self, idx):
        if 0 <= idx < len(self.evidence_list):
            self.evidence_list.pop(idx)
            self._refresh_ev_list()

    # ─── Tahlil ───────────────────────────────────────────────────────────────
    def _start_analysis(self):
        if not self.engine:
            messagebox.showerror("Xato", "Engine tayyor emas!")
            return
        title = self.var_title.get().strip()
        if not title:
            messagebox.showwarning("Xato", "Ish nomini kiriting!")
            return
        if not self.evidence_list:
            messagebox.showwarning("Xato", "Kamida 1 ta dalil qo'shing!")
            return

        self.btn_analyze.configure(state="disabled", text="⏳  TAHLIL QILINMOQDA...")
        self._set_status("Tahlil qilinmoqda...", ACCENT_GOLD)
        self._set_text(self.txt_summary, "Tahlil qilinmoqda...\n")
        self._set_text(self.txt_reasoning, "")
        self._set_text(self.txt_evidence, "")
        self.verdict_badge.configure(text="⏳  TAHLIL QILINMOQDA...",
                                     bg=BG_CARD, fg=ACCENT_GOLD)
        self.conf_bar["value"] = 0
        self._last_verdict = None

        desc    = self.txt_desc.get("1.0", "end").strip()
        parties = []
        if self.var_defendant.get().strip():
            parties.append({"name": self.var_defendant.get(), "role": "defendant"})
        if self.var_victim.get().strip():
            parties.append({"name": self.var_victim.get(), "role": "victim"})
        ev_snapshot = list(self.evidence_list)

        async def do_analysis():
            resp = await self.engine.create_case(
                title=title, description=desc,
                case_type=self.var_type.get(), parties=parties)
            if not resp.success:
                return "error", f"Ish yaratishda xato: {resp.error}"
            case_id = resp.data["id"]
            for ev in ev_snapshot:
                await self.engine.add_evidence(case_id, ev)
            result = await self.engine.analyze_case(case_id)
            return "ok", case_id, result

        def on_done(res, err):
            self.after(0, self._on_analysis_done, res, err)

        run_async(do_analysis(), on_done)

    def _on_analysis_done(self, res, err):
        self.btn_analyze.configure(state="normal", text="⚡  TAHLIL QILISH")
        if err:
            self._set_status(f"Xato: {err}", ACCENT_RED)
            self.verdict_badge.configure(text="XATO", bg=BG_CARD, fg=ACCENT_RED)
            return
        if res[0] == "error":
            self._set_status(res[1], ACCENT_RED)
            return

        _, case_id, result = res
        self.current_case_id = case_id

        if not result.success:
            self._set_status(f"Tahlil xatosi: {result.error}", ACCENT_RED)
            return

        verdict   = result.data["verdict"]
        reasoning = result.data["reasoning"]
        self._last_verdict = verdict

        vtype = verdict.get("verdict", "insufficient")
        color, label = VERDICT_COLORS.get(vtype, (ACCENT_GOLD, vtype.upper()))
        self.verdict_badge.configure(text=f"  {label}  ", bg=color, fg="white")

        conf = verdict.get("confidence", 0.0)
        self.conf_lbl.configure(
            text=f"{conf:.1%}",
            fg=ACCENT_GREEN if conf >= 0.6 else ACCENT_GOLD)
        self.conf_bar["value"] = conf * 100

        self._set_text(self.txt_summary,   self._fmt_summary(verdict, result))
        self._set_text(self.txt_reasoning, self._fmt_reasoning(reasoning))
        self._set_text(self.txt_evidence,  self._fmt_evidence())

        self._set_status(
            f"Tahlil tugadi — {result.duration_ms:.0f}ms | Hukm: {label}",
            ACCENT_GREEN)

    def _fmt_summary(self, v, result) -> str:
        lines = ["═"*50, "  YAKUNIY XULOSA", "═"*50,
                 f"\n  Hukm:      {v.get('verdict','─').upper()}",
                 f"  Ishonch:   {v.get('confidence',0):.1%}",
                 f"  Yakuniy:   {'Ha' if v.get('is_final') else 'Yoq'}",
                 f"\n  Qonunlar:  {', '.join(v.get('applicable_laws',['─']))}",
                 f"\n  Xulosa:\n  {v.get('summary','─')}"]
        recs = v.get("recommendations", [])
        if recs:
            lines += ["\n  Tavsiyalar:"] + [f"    • {r}" for r in recs]
        dis = v.get("dissenting_views", [])
        if dis:
            lines += ["\n  Qarshi fikrlar:"] + [f"    ○ {d}" for d in dis[:3]]
        plan = result.data.get("plan_summary", {})
        lines += ["", "─"*50,
                  f"  Vazifalar: {plan.get('tasks_total',0)} ta",
                  f"  Vaqt:      {result.duration_ms:.0f}ms",
                  "═"*50]
        return "\n".join(lines)

    def _fmt_reasoning(self, r: dict) -> str:
        lines = ["═"*50, "  MANTIQIY TAHLIL", "═"*50,
                 f"\n  Savol:   {r.get('question','─')}",
                 f"  Mantiq:  {r.get('logic_type','─').upper()}",
                 f"  Ishonch: {r.get('confidence',0):.1%}",
                 f"\n  Xulosa:\n  {r.get('answer','─')}"]
        for s in r.get("steps", []):
            lines.append(f"    [{s.get('step','?').upper()}] {s.get('description','')}")
        for w in r.get("warnings", []):
            lines.append(f"    ⚠ {w}")
        return "\n".join(lines)

    def _fmt_evidence(self) -> str:
        lines = ["═"*50, "  DALILLAR TAHLILI", "═"*50,
                 f"\n  Jami: {len(self.evidence_list)} ta dalil\n"]
        for i, ev in enumerate(self.evidence_list, 1):
            sup = "✓ Qo'llab-quvvatlaydi" if ev["supports_verdict"] else "✗ Qarshi"
            lines += [f"  [{i}] {ev['type'].upper()}",
                      f"      Manba:   {ev.get('source','─')}",
                      f"      Ishonch: {ev.get('reliability',0):.0%}  {sup}",
                      f"      Matn:    {ev['content'][:80]}..."]
        sup_n = sum(1 for e in self.evidence_list if e.get("supports_verdict"))
        lines += ["", "─"*50,
                  f"  Qo'llovchi: {sup_n} | Qarshi: {len(self.evidence_list)-sup_n}"]
        return "\n".join(lines)

    # ─── Reset ────────────────────────────────────────────────────────────────
    def _reset_all(self):
        self.evidence_list.clear()
        self.current_case_id = None
        self._last_verdict = None
        self._refresh_ev_list()
        self.var_title.set("")
        self.txt_desc.delete("1.0", "end")
        self.verdict_badge.configure(text="─── TAHLIL KUTILMOQDA ───",
                                     bg=BG_CARD, fg=TEXT_DIM)
        self.conf_lbl.configure(text="─")
        self.conf_bar["value"] = 0
        for w in (self.txt_summary, self.txt_reasoning, self.txt_evidence):
            self._set_text(w, "")
        self._set_status("Tozalandi. Yangi ish yarating.", TEXT_DIM)


# ─── Ishga tushirish ─────────────────────────────────────────────────────────
if __name__ == "__main__":
    app = AIJudgeApp()
    app.mainloop()
