"""
Pet Food AI Formulator — macOS-style desktop interface
"""
import tkinter as tk
from tkinter import ttk, messagebox, font as tkfont
import sys
import threading
import math

print("--- Checking Dependencies ---")
try:
    import pandas as pd
    import numpy as np
    import joblib
    print("[OK] Core libraries found.")
except ImportError as e:
    print(f"[FATAL] Missing: {e}")
    sys.exit(1)

from src import config, cost_config
from src.logic_utils import validate_and_format_inputs


# ── Design System (macOS Sonoma light) ───────────────────────────────────────
BG        = "#f2f2f7"
CARD      = "#ffffff"
CARD2     = "#f5f5f7"
SEP       = "#e5e5ea"
T1        = "#1c1c1e"
T2        = "#48484a"
T3        = "#8e8e93"
BLUE      = "#007aff"
BLUE_D    = "#0058cc"
GREEN     = "#34c759"
ORANGE    = "#ff9f0a"
RED       = "#ff3b30"
GREEN_LT  = "#edfaf1"
ORANGE_LT = "#fff8ec"
RED_LT    = "#fff0ef"

# ── Field metadata (unit, one-line explanation) ───────────────────────────────
FIELD_INFO = {
    "crude_protein":    ("% DM",         "Obligate carnivore — ideal 35–80% (FEDIAF min 25%)"),
    "crude_fat":        ("% DM",         "Energy & coat health — ideal 15–60% (FEDIAF min 9%)"),
    "crude_carb":       ("% DM",         "Not required by FEDIAF — keep below 20% for cats"),
    "phosphorus_ratio": ("mg / 100 kcal","Kidney health — ideal 120–400 (>600 risks kidney issues)"),
    "calories_serving": ("kcal / 5.5 oz","Energy per serving — typical wet food 150–250 kcal"),
}


def _font(size, weight="normal"):
    """Picks the best available font, macOS-first."""
    if not hasattr(_font, "_family"):
        for f in ("SF Pro Display", "Helvetica Neue", ".AppleSystemUIFont", "Helvetica", "Arial"):
            if f in tkfont.families():
                _font._family = f
                break
        else:
            _font._family = "Arial"
    return (_font._family, size, weight)


# ── Loader ───────────────────────────────────────────────────────────────────

class SystemLoader:
    def __init__(self):
        self.config   = config
        self.models   = {}
        self.metadata = {}
        self.model_handler = None
        self.errors   = []
        try:
            from src.ai_models import ModelHandler
            self.model_handler = ModelHandler()
        except ImportError as e:
            self.errors.append(f"Could not import ModelHandler: {e}")

    def load(self):
        print("[SYSTEM] Starting model load...")
        if not hasattr(self.config, "FEATURE_MAP"):
            self.errors.append("Config missing FEATURE_MAP.")
            return False
        if not self.model_handler or not self.model_handler.load():
            self.errors.append("Models not found. Run 'python train.py' first.")
            return False
        self.models["features"] = list(self.config.FEATURE_MAP.keys())
        self.metadata = self.model_handler.metadata
        print(f"[SYSTEM] Loaded: {self.metadata.get('model_type', '?')}")
        return True


# ── Primitive Widgets ─────────────────────────────────────────────────────────

class HSep(tk.Frame):
    """1-pixel hairline separator."""
    def __init__(self, parent, **kw):
        super().__init__(parent, bg=SEP, height=1, bd=0, **kw)


def _card(parent, **kw):
    """Plain white card frame with SEP border."""
    return tk.Frame(parent, bg=CARD, bd=0,
                    highlightbackground=SEP, highlightthickness=1,
                    relief="flat", **kw)


class PillBtn(tk.Canvas):
    """Smooth pill-shaped button with hover feedback."""
    def __init__(self, parent, text, command,
                 bg=BLUE, fg="white", size=11, px=20, py=9, **kw):
        self._t  = text
        self._cb = command
        self._bg = bg
        self._hv = self._shade(bg, 0.14)
        self._fg = fg
        self._fn = _font(size, "bold")

        est_w = int(len(text) * size * 0.65 + px * 2)
        est_h = size + py * 2 + 4

        super().__init__(parent, width=est_w, height=est_h,
                         bg=parent.cget("bg"), highlightthickness=0,
                         cursor="hand2", **kw)
        self._hover = False
        self._render(self._bg)
        self.bind("<Configure>", lambda e: self._render(self._hv if self._hover else self._bg))
        self.bind("<Enter>",     lambda e: self._set_hover(True))
        self.bind("<Leave>",     lambda e: self._set_hover(False))
        self.bind("<Button-1>",  lambda e: command())

    def _set_hover(self, state):
        self._hover = state
        self._render(self._hv if state else self._bg)

    def _shade(self, col, amt):
        r, g, b = int(col[1:3],16), int(col[3:5],16), int(col[5:7],16)
        r = max(0, int(r*(1-amt))); g = max(0, int(g*(1-amt))); b = max(0, int(b*(1-amt)))
        return f"#{r:02x}{g:02x}{b:02x}"

    def _render(self, fill):
        self.delete("all")
        w = self.winfo_width() or self.winfo_reqwidth()
        h = self.winfo_height() or self.winfo_reqheight()
        self._rrect(2, 2, w-2, h-2, min(h//2, 18), fill=fill, outline="")
        self.create_text(w//2, h//2, text=self._t, fill=self._fg, font=self._fn)

    def _rrect(self, x1, y1, x2, y2, r, **kw):
        pts = [x1+r,y1, x2-r,y1, x2,y1, x2,y1+r,
               x2,y2-r, x2,y2, x2-r,y2, x1+r,y2,
               x1,y2, x1,y2-r, x1,y1+r, x1,y1]
        self.create_polygon(pts, smooth=True, **kw)

    def set_text(self, text):
        self._t = text
        self._render(self._bg)


class GaugeArc(tk.Canvas):
    """Arc-based palatability gauge — big number + arc fill."""
    def __init__(self, parent, size=120, **kw):
        super().__init__(parent, width=size, height=size,
                         bg=CARD, highlightthickness=0, **kw)
        self._s = size
        self._draw(0, "—")

    def _color(self, v):
        if v >= 4.0: return GREEN
        if v >= 3.0: return ORANGE
        return RED

    def set(self, v):
        self._draw(v, f"{v:.1f}")

    def reset(self):
        self._draw(0, "—")

    def _draw(self, v, lbl):
        self.delete("all")
        s, m = self._s, 12
        # Track
        self.create_arc(m, m, s-m, s-m, start=-210, extent=240,
                        style="arc", outline=CARD2, width=9)
        # Fill
        if v > 0:
            col = self._color(v)
            self.create_arc(m, m, s-m, s-m, start=-210,
                            extent=(v/5)*240,
                            style="arc", outline=col, width=9)
        # Text
        self.create_text(s//2, s//2-6, text=lbl, fill=T1, font=_font(22, "bold"))
        self.create_text(s//2, s//2+13, text="/ 5.0", fill=T3, font=_font(9))


class FormulaBar(tk.Canvas):
    """Horizontal track bar — ideal zone + value fill, color-coded."""
    _IDEAL = {
        # (ideal_lo, ideal_hi, label, scale_max)
        # FEDIAF 2025: protein min 25% DM, no max — higher is better for cats
        "crude_protein":    (25, 80,  "Protein",    90),
        # FEDIAF 2025: fat min 9% DM, no max
        "crude_fat":        (9,  60,  "Fat",         65),
        # No FEDIAF carb standard — lower is better for obligate carnivores
        "crude_carb":       (0,  20,  "Carbohydrate",65),
        # FEDIAF safe range; >600 mg/100kcal approaches kidney-risk threshold
        "phosphorus_ratio": (120,400, "Phosphorus", 650),
        # Typical wet food 150–250 kcal/5.5oz
        "calories_serving": (150,250, "Calories",   600),
    }

    def __init__(self, parent, key, **kw):
        super().__init__(parent, height=36, bg=CARD,
                         highlightthickness=0, **kw)
        d = self._IDEAL.get(key, (0, 100, key, 100))
        self._lo, self._hi, self._lbl, self._max = d
        self._v = None
        self.bind("<Configure>", lambda e: self._redraw())

    def draw(self, value):
        self._v = value
        self._redraw()

    def _redraw(self):
        if self._v is None:
            return
        self.delete("all")
        W = self.winfo_width() or 500
        H = 36
        LW, RW = 110, 56   # label width, value width
        BX1 = LW + 6
        BX2 = W - RW - 6
        BW  = max(BX2 - BX1, 10)
        BY1, BY2 = 12, 24
        R = 5

        # Label
        self.create_text(LW - 6, H//2, text=self._lbl,
                         anchor="e", fill=T2, font=_font(10))

        # Track background
        self._bar(BX1, BY1, BX2, BY2, R, fill=BG, outline="")

        # Ideal zone (subtle green tint)
        ix1 = BX1 + (self._lo / self._max) * BW
        ix2 = BX1 + (self._hi / self._max) * BW
        if ix2 > ix1:
            self._bar(ix1, BY1, ix2, BY2, R, fill="#e6f9ee", outline="")

        # Value fill
        pct = min(self._v / self._max, 1.0)
        fx2 = BX1 + pct * BW
        color = self._color(self._v)
        if fx2 > BX1 + 2:
            self._bar(BX1, BY1, fx2, BY2, R, fill=color, outline="")

        # Value label
        self.create_text(W - RW + 8, H//2,
                         text=f"{self._v:.0f}",
                         anchor="w", fill=T1, font=_font(10, "bold"))

    def _color(self, v):
        lo_m = self._lo * 0.25
        hi_m = self._hi * 0.25
        if self._lo <= v <= self._hi:
            return GREEN
        if (self._lo - lo_m) <= v <= (self._hi + hi_m):
            return ORANGE
        return RED

    def _bar(self, x1, y1, x2, y2, r, **kw):
        r = min(r, int((y2-y1)//2), max(int((x2-x1)//2), 1))
        pts = [x1+r,y1, x2-r,y1, x2,y1, x2,y1+r,
               x2,y2-r, x2,y2, x2-r,y2, x1+r,y2,
               x1,y2, x1,y2-r, x1,y1+r, x1,y1]
        self.create_polygon(pts, smooth=True, **kw)


# ── Main Application ──────────────────────────────────────────────────────────

class PetFoodApp:
    def __init__(self, root, loader):
        self.root  = root
        self.loader = loader
        self.root.title("Pet Food AI")
        self.root.geometry("1360x840")
        self.root.configure(bg=BG)
        self.root.minsize(1100, 720)
        self.input_vars    = {}
        self._opt_anim     = None
        self._opt_running  = False
        self.optimizer     = None

        try:
            from src.genetic_optimizer import FormulationOptimizer
            self.optimizer = FormulationOptimizer()
            print("[OK] Optimizer ready.")
        except Exception as e:
            print(f"[WARN] Optimizer unavailable: {e}")

        self._build()

    # ── Layout assembly ───────────────────────────────────────────────────────

    def _build(self):
        self._titlebar()
        self._info_strip()

        body = tk.Frame(self.root, bg=BG)
        body.pack(fill=tk.BOTH, expand=True)
        body.columnconfigure(0, minsize=370, weight=0)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)

        sidebar = tk.Frame(body, bg=CARD, bd=0,
                           highlightbackground=SEP, highlightthickness=1)
        sidebar.grid(row=0, column=0, sticky="nsew")
        self._sidebar(sidebar)

        main = tk.Frame(body, bg=BG)
        main.grid(row=0, column=1, sticky="nsew")
        self._main(main)

    def _titlebar(self):
        bar = tk.Frame(self.root, bg=CARD, height=46,
                       highlightbackground=SEP, highlightthickness=1)
        bar.pack(fill=tk.X)
        bar.pack_propagate(False)

        # Traffic lights
        dots = tk.Frame(bar, bg=CARD)
        dots.pack(side=tk.LEFT, padx=14, pady=16)
        for col in ("#ff5f57", "#febc2e", "#28c840"):
            c = tk.Canvas(dots, width=13, height=13, bg=CARD,
                          highlightthickness=0)
            c.create_oval(1, 1, 12, 12, fill=col, outline="")
            c.pack(side=tk.LEFT, padx=3)

        tk.Label(bar, text="Pet Food AI Formulator", bg=CARD, fg=T1,
                 font=_font(13, "bold")).pack(side=tk.LEFT, padx=8)

        mtype = self.loader.metadata.get("model_type", "Supervised RF")
        n_pts = self.loader.metadata.get("n_data_points", "?")
        tk.Label(bar, text=f"{mtype}  ·  {n_pts} training formulas",
                 bg=CARD, fg=T3, font=_font(11)).pack(side=tk.RIGHT, padx=18)

    def _info_strip(self):
        """Thin banner explaining the two workflows."""
        strip = tk.Frame(self.root, bg="#e8f4fd", bd=0,
                         highlightbackground="#b8d9f5", highlightthickness=1)
        strip.pack(fill=tk.X)
        steps = [
            ("① INPUT",   "Enter nutritional values (left sidebar)  →"),
            ("② PREDICT", "AI scores palatability & quality grade  →"),
            ("③ OPTIMIZE","Or let the Inverse Designer auto-generate the best formula within budget"),
        ]
        row = tk.Frame(strip, bg="#e8f4fd")
        row.pack(pady=5, padx=16, anchor="w")
        for title, desc in steps:
            tk.Label(row, text=title, bg="#e8f4fd", fg=BLUE,
                     font=_font(9, "bold")).pack(side=tk.LEFT, padx=(0, 3))
            tk.Label(row, text=desc, bg="#e8f4fd", fg=T2,
                     font=_font(9)).pack(side=tk.LEFT, padx=(0, 16))

    # ── Sidebar ───────────────────────────────────────────────────────────────

    def _sidebar(self, p):
        # Brand row
        brand = tk.Frame(p, bg=CARD)
        brand.pack(fill=tk.X, padx=18, pady=(18, 10))
        tk.Label(brand, text="🐾", font=_font(26), bg=CARD).pack(side=tk.LEFT)
        info = tk.Frame(brand, bg=CARD)
        info.pack(side=tk.LEFT, padx=10)
        tk.Label(info, text="Formula Engine", bg=CARD, fg=T1,
                 font=_font(13, "bold")).pack(anchor="w")
        tk.Label(info, text="AAFCO · NRC 2006", bg=CARD, fg=T3,
                 font=_font(9)).pack(anchor="w")

        HSep(p).pack(fill=tk.X, pady=8)
        self._designer_section(p)
        HSep(p).pack(fill=tk.X, pady=8)
        self._inputs_section(p)

    def _section_label(self, parent, text):
        tk.Label(parent, text=text, bg=CARD, fg=T3,
                 font=_font(9, "bold")).pack(anchor="w", padx=18, pady=(6, 2))

    def _designer_section(self, p):
        self._section_label(p, "INVERSE DESIGNER")
        body = tk.Frame(p, bg=CARD)
        body.pack(fill=tk.X, padx=18, pady=(0, 6))

        tk.Label(body,
                 text="Set a target and cost ceiling. The genetic algorithm "
                      "runs 100 generations to find the optimal formula — "
                      "results fill the fields below automatically.",
                 bg=CARD, fg=T3, font=_font(10), justify="left",
                 wraplength=300).pack(anchor="w", pady=(0, 10))

        def _row(label, var, extra=""):
            r = tk.Frame(body, bg=CARD)
            r.pack(fill=tk.X, pady=3)
            tk.Label(r, text=label, bg=CARD, fg=T2, font=_font(11),
                     width=17, anchor="w").pack(side=tk.LEFT)
            e = tk.Entry(r, textvariable=var, width=7, font=_font(11),
                         justify="center", bg=BG, fg=T1, bd=1, relief="flat",
                         highlightbackground=SEP, highlightthickness=1,
                         insertbackground=T1)
            e.pack(side=tk.LEFT, padx=4)
            if extra:
                tk.Label(r, text=extra, bg=CARD, fg=T3, font=_font(9)).pack(side=tk.LEFT)

        self.target_var = tk.DoubleVar(value=4.2)
        self.budget_var = tk.DoubleVar(value=500.0)
        _row("Target Palatability", self.target_var, "/ 5.0")
        _row("Max Budget",          self.budget_var, "$/ton")

        tk.Frame(body, bg=CARD, height=6).pack()
        self.gen_btn = PillBtn(body, "GENERATE OPTIMAL FORMULA",
                               command=self.run_optimizer,
                               bg=BLUE, size=11, px=18, py=9)
        self.gen_btn.pack(fill=tk.X)

        self.opt_status = tk.Label(body, text="", bg=CARD, fg=T3, font=_font(10))
        self.opt_status.pack(anchor="w", pady=(5, 0))

    def _inputs_section(self, p):
        self._section_label(p, "MANUAL PREDICTION")
        body = tk.Frame(p, bg=CARD)
        body.pack(fill=tk.X, padx=18, pady=(0, 8))

        for label, key, lo, hi, default in self.loader.config.INPUT_FIELDS:
            short = label.split("(")[0].strip()
            unit, desc = FIELD_INFO.get(key, ("", ""))
            r = tk.Frame(body, bg=CARD)
            r.pack(fill=tk.X, pady=(3, 0))
            tk.Label(r, text=short, bg=CARD, fg=T2, font=_font(11),
                     width=14, anchor="w").pack(side=tk.LEFT)
            var = tk.StringVar(value=str(default))
            tk.Entry(r, textvariable=var, width=7, font=_font(11),
                     justify="center", bg=BG, fg=T1, bd=1, relief="flat",
                     highlightbackground=SEP, highlightthickness=1,
                     insertbackground=T1).pack(side=tk.LEFT, padx=4)
            tk.Label(r, text=unit, bg=CARD, fg=T3,
                     font=_font(9)).pack(side=tk.LEFT)
            self.input_vars[key] = var
            if desc:
                tk.Label(body, text=f"    ↳ {desc}",
                         bg=CARD, fg=T3, font=_font(9),
                         anchor="w").pack(fill=tk.X, pady=(0, 2))

        brow = tk.Frame(body, bg=CARD)
        brow.pack(fill=tk.X, pady=(12, 0))
        PillBtn(brow, "PREDICT",
                command=self.predict, bg=GREEN, size=11, px=16, py=9).pack(side=tk.LEFT)
        PillBtn(brow, "RESET",
                command=self.reset, bg=CARD2, fg=T2, size=11, px=16, py=9).pack(side=tk.LEFT, padx=8)

    # ── Main content ──────────────────────────────────────────────────────────

    def _main(self, p):
        p.columnconfigure(0, weight=1)
        p.rowconfigure(1, weight=1)

        # ── Metric cards row
        cards = tk.Frame(p, bg=BG)
        cards.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 8))
        cards.columnconfigure(0, weight=1)
        cards.columnconfigure(1, weight=1)
        cards.columnconfigure(2, weight=1)
        self._pal_card(cards)
        self._grade_card(cards)
        self._cost_card(cards)

        # ── Formula breakdown + insights (scrollable area)
        lower = tk.Frame(p, bg=BG)
        lower.grid(row=1, column=0, sticky="nsew", padx=16, pady=(0, 16))
        lower.rowconfigure(0, weight=1)
        lower.columnconfigure(0, weight=1)

        # Breakdown card
        bc = _card(lower)
        bc.grid(row=0, column=0, sticky="nsew", pady=(0, 8))
        tk.Label(bc, text="FORMULA BREAKDOWN", bg=CARD, fg=T3,
                 font=_font(9, "bold")).pack(anchor="w", padx=16, pady=(12, 0))
        HSep(bc).pack(fill=tk.X, pady=(6, 0))
        self._bars = {}
        bframe = tk.Frame(bc, bg=CARD)
        bframe.pack(fill=tk.BOTH, expand=True, padx=16, pady=(8, 16))
        for _, key, _, _, _ in self.loader.config.INPUT_FIELDS:
            bar = FormulaBar(bframe, key)
            bar.pack(fill=tk.X, pady=4)
            self._bars[key] = bar

        # Legend
        leg = tk.Frame(bc, bg=CARD)
        leg.pack(fill=tk.X, padx=16, pady=(0, 12))
        for color, label in [(GREEN, "Ideal range"), (ORANGE, "Marginal"), (RED, "Out of range")]:
            dot = tk.Canvas(leg, width=10, height=10, bg=CARD, highlightthickness=0)
            dot.create_oval(1, 1, 9, 9, fill=color, outline="")
            dot.pack(side=tk.LEFT, padx=(0, 3))
            tk.Label(leg, text=label, bg=CARD, fg=T3, font=_font(9)).pack(side=tk.LEFT, padx=(0, 14))


    def _pal_card(self, p):
        c = _card(p)
        c.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        tk.Label(c, text="PALATABILITY SCORE", bg=CARD, fg=T3,
                 font=_font(9, "bold")).pack(anchor="w", padx=14, pady=(12, 0))
        tk.Label(c, text="How much cats will enjoy this formula",
                 bg=CARD, fg=T3, font=_font(9), wraplength=160,
                 justify="left").pack(anchor="w", padx=14)
        self.gauge = GaugeArc(c, size=120)
        self.gauge.pack(pady=(6, 0))
        tk.Label(c, text="1.0 = rejected  ·  5.0 = highly preferred",
                 bg=CARD, fg=T3, font=_font(8)).pack()
        self.pal_conf = tk.Label(c, text="", bg=CARD, fg=T3, font=_font(9))
        self.pal_conf.pack(pady=(2, 12))

    def _grade_card(self, p):
        c = _card(p)
        c.grid(row=0, column=1, sticky="nsew", padx=6)
        tk.Label(c, text="QUALITY GRADE", bg=CARD, fg=T3,
                 font=_font(9, "bold")).pack(anchor="w", padx=14, pady=(12, 0))
        tk.Label(c, text="AAFCO/NRC nutritional compliance",
                 bg=CARD, fg=T3, font=_font(9), wraplength=160,
                 justify="left").pack(anchor="w", padx=14)
        self.grade_badge = tk.Label(c, text="—", bg=CARD2, fg=T3,
                                    font=_font(40, "bold"), width=3)
        self.grade_badge.pack(padx=14, pady=(10, 2))
        tk.Label(c, text="A = top 35%  ·  B = mid 45%  ·  C = bottom 20%",
                 bg=CARD, fg=T3, font=_font(8)).pack()
        self.grade_conf = tk.Label(c, text="", bg=CARD, fg=T3, font=_font(9))
        self.grade_conf.pack(pady=(2, 12))

    def _cost_card(self, p):
        c = _card(p)
        c.grid(row=0, column=2, sticky="nsew", padx=(6, 0))
        tk.Label(c, text="ESTIMATED COST", bg=CARD, fg=T3,
                 font=_font(9, "bold")).pack(anchor="w", padx=14, pady=(12, 0))
        tk.Label(c, text="Raw-material cost index (protein + fat + carb)",
                 bg=CARD, fg=T3, font=_font(9), wraplength=160,
                 justify="left").pack(anchor="w", padx=14)
        self.cost_val = tk.Label(c, text="$—", bg=CARD, fg=T1, font=_font(32, "bold"))
        self.cost_val.pack(anchor="w", padx=14, pady=(10, 0))
        self.cost_sub = tk.Label(c, text="per ton", bg=CARD, fg=T3, font=_font(10))
        self.cost_sub.pack(anchor="w", padx=14, pady=(0, 12))

    # ── Actions ───────────────────────────────────────────────────────────────

    def run_optimizer(self):
        if not self.optimizer:
            messagebox.showerror("Optimizer Unavailable",
                                 "Genetic optimizer not loaded. Check console for details.")
            return
        if self._opt_running:
            return
        self._opt_running = True
        self._tick_anim(0)

        def _worker():
            try:
                sol = self.optimizer.run(self.target_var.get(), self.budget_var.get())
                self.root.after(0, lambda: self._on_solution(sol))
            except Exception as e:
                self.root.after(0, lambda: self._on_opt_error(str(e)))

        threading.Thread(target=_worker, daemon=True).start()

    def _tick_anim(self, t):
        if not self._opt_running:
            return
        dots = "  " + "●" * (t % 3 + 1) + "○" * (2 - t % 3)
        self.opt_status.config(text=f"Optimizing{dots}", fg=ORANGE)
        self._opt_anim = self.root.after(350, lambda: self._tick_anim(t + 1))

    def _on_solution(self, sol):
        self._opt_running = False
        if self._opt_anim:
            self.root.after_cancel(self._opt_anim)
        for i, (_, key, *_) in enumerate(self.loader.config.INPUT_FIELDS):
            self.input_vars[key].set(str(round(sol[i], 2)))
        self.opt_status.config(text="✓  Formula generated", fg=GREEN)
        self.predict()

    def _on_opt_error(self, msg):
        self._opt_running = False
        if self._opt_anim:
            self.root.after_cancel(self._opt_anim)
        self.opt_status.config(text="Error", fg=RED)
        messagebox.showerror("Optimizer Error", msg)

    def predict(self):
        try:
            raw = validate_and_format_inputs(self.input_vars)
            res = self.loader.model_handler.predict(raw)

            pal      = res["palatability"]
            grade    = res["quality"]
            pal_conf = res.get("palatability_confidence")
            q_conf   = res.get("quality_confidence")

            # Gauge
            self.gauge.set(pal)
            self.pal_conf.config(
                text=f"Confidence {pal_conf:.0%}" if pal_conf is not None else "Legacy model",
                fg=T3
            )

            # Grade badge
            gc = {"A": (GREEN, GREEN_LT), "B": (ORANGE, ORANGE_LT),
                  "C": (RED, RED_LT)}.get(grade, (T3, CARD2))
            self.grade_badge.config(text=grade, fg=gc[0], bg=gc[1])
            self.grade_conf.config(
                text=f"Confidence {q_conf:.0%}" if q_conf is not None else "Legacy model",
                fg=T3
            )

            # Cost
            cost   = sum(cost_config.COST_PER_UNIT.get(k, 0) * raw[k]
                         for k in cost_config.COST_PER_UNIT if k in raw)
            budget = self.budget_var.get()
            over   = cost > budget
            self.cost_val.config(text=f"${cost:.0f}", fg=RED if over else T1)
            self.cost_sub.config(
                text=f"per ton  ·  {'⚠ over budget' if over else '✓ within budget'}",
                fg=RED if over else GREEN
            )

            # Bars
            for _, key, *_ in self.loader.config.INPUT_FIELDS:
                if key in self._bars:
                    self._bars[key].draw(raw[key])

        except ValueError as e:
            messagebox.showerror("Input Error", str(e))
        except Exception as e:
            import traceback; traceback.print_exc()
            messagebox.showerror("Prediction Error", str(e))

    def reset(self):
        for _, key, _, _, default in self.loader.config.INPUT_FIELDS:
            self.input_vars[key].set(str(default))
        self.gauge.reset()
        self.pal_conf.config(text="")
        self.grade_badge.config(text="—", fg=T3, bg=CARD2)
        self.grade_conf.config(text="")
        self.cost_val.config(text="$—", fg=T1)
        self.cost_sub.config(text="per ton", fg=T3)
        for bar in self._bars.values():
            bar.delete("all")
        self.opt_status.config(text="")


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    root = tk.Tk()
    loader = SystemLoader()
    if not loader.load():
        print("\n--- SYSTEM FAILURE ---")
        for e in loader.errors:
            print(e)
        try:
            messagebox.showerror("Startup Failed", "\n".join(loader.errors))
        except Exception:
            pass
        sys.exit(1)
    PetFoodApp(root, loader)
    root.mainloop()
