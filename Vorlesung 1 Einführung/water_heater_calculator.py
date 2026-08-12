"""
=============================================================================
 Water Heater Calculator
 A tool for students to compute heat and time required to raise water
 temperature for a given mass and heating power.
=============================================================================
 Physics:
   Q  = m · Cp · ΔT          [J]   total heat energy
   t  = Q  / P               [s]   time at constant power
   T(t) = T₁ + (P / (m·Cp)) · t   temperature profile
   E(t) = P · t                    cumulative energy consumed
=============================================================================
"""

import tkinter as tk
from tkinter import ttk, font as tkfont
import numpy as np
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import sys

# ─────────────────────────── CONSTANTS ──────────────────────────────────────
CP_WATER   = 4186.0   # J / (kg·K)  specific heat of water
RHO_WATER  = 1000.0   # kg/m³       density (for litre display)

ACCENT     = "#00B4D8"
ACCENT2    = "#0077B6"
BG_DARK    = "#03045E"
BG_MID     = "#023E8A"
BG_LIGHT   = "#0096C7"
TEXT_WHITE = "#FFFFFF"
TEXT_GREY  = "#ADE8F4"
SUCCESS    = "#48CAE4"
ERROR      = "#FF6B6B"
CARD_BG    = "#011F6F"

PARAM_RANGES = {
    # key: (min, max, default, step, unit_label, display_name)
    "mass":    (0.1,  500.0,  10.0,  0.1,  "kg",   "Water Mass"),
    "T_init":  (1.0,   95.0,  20.0,  0.5,  "°C",   "Initial Temperature"),
    "T_final": (2.0,  100.0,  80.0,  0.5,  "°C",   "Final Temperature"),
    "power":   (10.0, 5000.0, 1000.0, 10.0, "W",   "Heater Power"),
}


# ─────────────────────────── PHYSICS ENGINE ──────────────────────────────────
def validate_inputs(mass, T_init, T_final, power):
    """Return (True, None) or (False, error_message)."""
    if mass <= 0:
        return False, "❌  Mass must be greater than 0 kg."
    if power <= 0:
        return False, "❌  Heater power must be greater than 0 W."
    if T_init < 1.0:
        return False, "❌  Initial temperature must be ≥ 1 °C (avoid freezing)."
    if T_final > 100.0:
        return False, "❌  Final temperature cannot exceed 100 °C (boiling point)."
    if T_final <= T_init:
        return False, "❌  Final temperature must be HIGHER than initial temperature."
    if T_final - T_init < 0.5:
        return False, "❌  Temperature difference must be at least 0.5 °C."
    return True, None


def calculate(mass, T_init, T_final, power):
    """
    Calculate heat and time required to heat water.

    Parameters
    ----------
    mass    : float  Water mass [kg]
    T_init  : float  Initial temperature [°C]
    T_final : float  Target temperature [°C]
    power   : float  Heating power [W]

    Returns
    -------
    dict with keys: Q_J, Q_kJ, Q_kWh, time_s, time_min, time_h,
                    delta_T, efficiency_note, t_arr, T_arr, E_arr
    """
    ok, msg = validate_inputs(mass, T_init, T_final, power)
    if not ok:
        raise ValueError(msg)

    delta_T  = T_final - T_init
    Q_J      = mass * CP_WATER * delta_T          # Joules
    Q_kJ     = Q_J / 1_000
    Q_kWh    = Q_J / 3_600_000
    time_s   = Q_J / power
    time_min = time_s / 60
    time_h   = time_s / 3600

    # Profile arrays (500 points for smooth curves)
    t_arr = np.linspace(0, time_s, 500)
    T_arr = T_init + (power / (mass * CP_WATER)) * t_arr
    E_arr = power * t_arr / 1_000                 # kJ

    return dict(
        Q_J=Q_J, Q_kJ=Q_kJ, Q_kWh=Q_kWh,
        time_s=time_s, time_min=time_min, time_h=time_h,
        delta_T=delta_T,
        t_arr=t_arr, T_arr=T_arr, E_arr=E_arr,
    )


def fmt_time(seconds):
    """Return a nicely formatted time string."""
    if seconds < 60:
        return f"{seconds:.1f} s"
    elif seconds < 3600:
        m = int(seconds // 60)
        s = seconds % 60
        return f"{m} min {s:.0f} s"
    else:
        h = int(seconds // 3600)
        m = int((seconds % 3600) // 60)
        return f"{h} h {m} min"


# ─────────────────────────── APPLICATION ────────────────────────────────────
class WaterHeaterApp(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("💧 Water Heater Calculator — Student Edition")
        self.configure(bg=BG_DARK)
        self.resizable(True, True)
        self.minsize(900, 680)

        # State variables (StringVar / DoubleVar tied to widgets)
        self._vars = {}
        for key, (mn, mx, default, step, unit, name) in PARAM_RANGES.items():
            self._vars[key] = {"entry": tk.StringVar(value=str(default)),
                               "slider": tk.DoubleVar(value=default)}

        self._build_ui()
        self._calculate()   # draw initial chart immediately

    # ── BUILD ─────────────────────────────────────────────────────────────
    def _build_ui(self):
        # ── Header ────────────────────────────────────────────────────────
        header = tk.Frame(self, bg=BG_MID, pady=10)
        header.pack(fill="x")
        tk.Label(header, text="💧  Water Heater Calculator",
                 bg=BG_MID, fg=TEXT_WHITE,
                 font=("Courier New", 20, "bold")).pack()
        tk.Label(header, text="Enter the parameters below — the calculator will do the rest!",
                 bg=BG_MID, fg=TEXT_GREY,
                 font=("Courier New", 10)).pack()

        # ── Main layout: left panel | right chart ─────────────────────────
        main = tk.Frame(self, bg=BG_DARK)
        main.pack(fill="both", expand=True, padx=10, pady=10)

        left  = tk.Frame(main, bg=BG_DARK, width=340)
        left.pack(side="left", fill="y", padx=(0, 10))
        left.pack_propagate(False)

        right = tk.Frame(main, bg=BG_DARK)
        right.pack(side="left", fill="both", expand=True)

        self._build_inputs(left)
        self._build_results(left)
        self._build_chart(right)

        # ── Status bar ────────────────────────────────────────────────────
        self._status_var = tk.StringVar(value="Ready — adjust sliders or enter values and press Calculate.")
        status = tk.Label(self, textvariable=self._status_var,
                          bg=BG_MID, fg=TEXT_GREY,
                          font=("Courier New", 9), anchor="w", padx=10, pady=4)
        status.pack(fill="x", side="bottom")

    # ── INPUT PANEL ───────────────────────────────────────────────────────
    def _build_inputs(self, parent):
        card = tk.LabelFrame(parent, text="  📥  Input Parameters  ",
                             bg=CARD_BG, fg=ACCENT, bd=1, relief="solid",
                             font=("Courier New", 11, "bold"), pady=8, padx=8)
        card.pack(fill="x", pady=(0, 8))

        for key, (mn, mx, default, step, unit, name) in PARAM_RANGES.items():
            self._build_param_row(card, key, name, mn, mx, step, unit)

        # ── Litres hint (live update) ──────────────────────────────────
        self._litre_var = tk.StringVar(value="≈ 10.0 litres")
        tk.Label(card, textvariable=self._litre_var,
                 bg=CARD_BG, fg=TEXT_GREY,
                 font=("Courier New", 9, "italic")).pack(anchor="e")

        # ── Calculate button ────────────────────────────────────────────
        btn = tk.Button(parent, text="⚡  CALCULATE",
                        command=self._calculate,
                        bg=ACCENT2, fg=TEXT_WHITE, activebackground=ACCENT,
                        activeforeground=TEXT_WHITE, relief="flat",
                        font=("Courier New", 13, "bold"),
                        cursor="hand2", pady=10)
        btn.pack(fill="x", pady=(0, 8))

        # ── Reset button ────────────────────────────────────────────────
        reset_btn = tk.Button(parent, text="🔄  Reset to Defaults",
                              command=self._reset,
                              bg=BG_MID, fg=TEXT_GREY, activebackground=BG_LIGHT,
                              activeforeground=TEXT_WHITE, relief="flat",
                              font=("Courier New", 10),
                              cursor="hand2", pady=5)
        reset_btn.pack(fill="x")

    def _build_param_row(self, parent, key, name, mn, mx, step, unit):
        """Build a labelled slider + entry field pair."""
        frame = tk.Frame(parent, bg=CARD_BG)
        frame.pack(fill="x", pady=5)

        # Label row
        label_row = tk.Frame(frame, bg=CARD_BG)
        label_row.pack(fill="x")
        tk.Label(label_row, text=name, bg=CARD_BG, fg=TEXT_WHITE,
                 font=("Courier New", 10, "bold"), anchor="w").pack(side="left")
        tk.Label(label_row, text=unit, bg=CARD_BG, fg=TEXT_GREY,
                 font=("Courier New", 9), anchor="e").pack(side="right")

        # Slider + entry row
        ctrl_row = tk.Frame(frame, bg=CARD_BG)
        ctrl_row.pack(fill="x")

        slider = ttk.Scale(ctrl_row, from_=mn, to=mx,
                           variable=self._vars[key]["slider"],
                           orient="horizontal", length=200,
                           command=lambda val, k=key: self._on_slider(k, val))
        slider.pack(side="left", fill="x", expand=True, padx=(0, 6))

        entry = tk.Entry(ctrl_row, textvariable=self._vars[key]["entry"],
                         width=8, bg=BG_MID, fg=TEXT_WHITE,
                         insertbackground=TEXT_WHITE, relief="flat",
                         font=("Courier New", 10), justify="right")
        entry.pack(side="right")
        entry.bind("<Return>",    lambda e, k=key: self._on_entry(k))
        entry.bind("<FocusOut>",  lambda e, k=key: self._on_entry(k))

        # Range hint
        tk.Label(frame, text=f"Range: {mn} – {mx} {unit}",
                 bg=CARD_BG, fg=TEXT_GREY,
                 font=("Courier New", 8)).pack(anchor="w")

    # ── RESULTS PANEL ─────────────────────────────────────────────────────
    def _build_results(self, parent):
        self._result_card = tk.LabelFrame(parent, text="  📊  Results  ",
                                          bg=CARD_BG, fg=SUCCESS, bd=1, relief="solid",
                                          font=("Courier New", 11, "bold"), pady=8, padx=8)
        self._result_card.pack(fill="x", pady=(8, 0))

        self._result_vars = {}
        rows = [
            ("heat_kj",   "Total Heat (Q)",    "kJ"),
            ("heat_kwh",  "Energy",            "kWh"),
            ("time",      "Time Required",     ""),
            ("delta_t",   "ΔT",               "°C"),
            ("rate",      "Heating Rate",      "°C/min"),
        ]
        for key, label, unit in rows:
            row = tk.Frame(self._result_card, bg=CARD_BG)
            row.pack(fill="x", pady=2)
            tk.Label(row, text=label + ":", bg=CARD_BG, fg=TEXT_GREY,
                     font=("Courier New", 9), width=18, anchor="w").pack(side="left")
            var = tk.StringVar(value="—")
            self._result_vars[key] = var
            tk.Label(row, textvariable=var, bg=CARD_BG, fg=ACCENT,
                     font=("Courier New", 10, "bold"), anchor="e").pack(side="right")
            if unit:
                tk.Label(row, text=unit, bg=CARD_BG, fg=TEXT_GREY,
                         font=("Courier New", 9), width=5, anchor="w").pack(side="right")

        # Error label
        self._error_var = tk.StringVar(value="")
        self._error_lbl = tk.Label(self._result_card, textvariable=self._error_var,
                                   bg=CARD_BG, fg=ERROR,
                                   font=("Courier New", 9), wraplength=300, justify="left")
        self._error_lbl.pack(fill="x", pady=(4, 0))

    # ── CHART PANEL ───────────────────────────────────────────────────────
    def _build_chart(self, parent):
        self._fig = Figure(figsize=(6, 5), facecolor=CARD_BG)
        self._ax1 = self._fig.add_subplot(211)
        self._ax2 = self._fig.add_subplot(212)
        self._fig.subplots_adjust(hspace=0.45, left=0.12, right=0.95,
                                   top=0.93, bottom=0.10)

        self._canvas = FigureCanvasTkAgg(self._fig, master=parent)
        self._canvas.get_tk_widget().pack(fill="both", expand=True)

    def _update_chart(self, res):
        t  = res["t_arr"]
        T  = res["T_arr"]
        E  = res["E_arr"]

        # ── Temperature subplot ────────────────────────────────────────
        ax1 = self._ax1
        ax1.clear()
        ax1.set_facecolor(CARD_BG)
        ax1.plot(t / 60, T, color=ACCENT, linewidth=2.5, label="Temperature")
        ax1.axhline(res["T_arr"][-1], color=SUCCESS, linewidth=1,
                    linestyle="--", alpha=0.7, label=f"Target {res['T_arr'][-1]:.1f}°C")
        ax1.fill_between(t / 60, T, res["t_arr"][0] * 0 + T[0],
                         alpha=0.15, color=ACCENT)
        ax1.set_xlabel("Time (min)", color=TEXT_GREY, fontsize=9)
        ax1.set_ylabel("Temperature (°C)", color=TEXT_GREY, fontsize=9)
        ax1.set_title("Water Temperature vs Time", color=TEXT_WHITE, fontsize=10, pad=6)
        ax1.tick_params(colors=TEXT_GREY, labelsize=8)
        for spine in ax1.spines.values():
            spine.set_edgecolor(BG_LIGHT)
        ax1.legend(fontsize=8, facecolor=BG_MID, labelcolor=TEXT_WHITE, edgecolor=BG_LIGHT)
        ax1.grid(True, color=BG_MID, linewidth=0.5, linestyle="--")

        # ── Energy subplot ─────────────────────────────────────────────
        ax2 = self._ax2
        ax2.clear()
        ax2.set_facecolor(CARD_BG)
        ax2.plot(t / 60, E, color="#FFB703", linewidth=2.5, label="Energy consumed")
        ax2.fill_between(t / 60, E, alpha=0.15, color="#FFB703")
        ax2.set_xlabel("Time (min)", color=TEXT_GREY, fontsize=9)
        ax2.set_ylabel("Energy (kJ)", color=TEXT_GREY, fontsize=9)
        ax2.set_title("Cumulative Energy Consumed vs Time", color=TEXT_WHITE,
                      fontsize=10, pad=6)
        ax2.tick_params(colors=TEXT_GREY, labelsize=8)
        for spine in ax2.spines.values():
            spine.set_edgecolor(BG_LIGHT)
        ax2.legend(fontsize=8, facecolor=BG_MID, labelcolor=TEXT_WHITE, edgecolor=BG_LIGHT)
        ax2.grid(True, color=BG_MID, linewidth=0.5, linestyle="--")

        self._fig.set_facecolor(CARD_BG)
        self._canvas.draw()

    # ── EVENTS ────────────────────────────────────────────────────────────
    def _on_slider(self, key, val):
        """Slider moved → update the entry field."""
        try:
            v = float(val)
            _, (mn, mx, _, step, _, _) = key, PARAM_RANGES[key]
            # snap to step
            v = round(round(v / step) * step, 6)
            self._vars[key]["entry"].set(f"{v}")
            if key == "mass":
                self._litre_var.set(f"≈ {v:.1f} litres")
        except Exception:
            pass

    def _on_entry(self, key):
        """Entry field changed → update the slider."""
        try:
            raw = self._vars[key]["entry"].get().strip().replace(",", ".")
            v   = float(raw)
            mn, mx, _, _, _, _ = PARAM_RANGES[key]
            v = max(mn, min(mx, v))
            self._vars[key]["slider"].set(v)
            self._vars[key]["entry"].set(f"{v}")
            if key == "mass":
                self._litre_var.set(f"≈ {v:.1f} litres")
        except ValueError:
            # Restore last valid slider value
            self._vars[key]["entry"].set(
                str(round(self._vars[key]["slider"].get(), 4)))

    def _get_values(self):
        vals = {}
        for key in PARAM_RANGES:
            try:
                raw = self._vars[key]["entry"].get().strip().replace(",", ".")
                vals[key] = float(raw)
            except ValueError:
                vals[key] = PARAM_RANGES[key][2]   # fallback to default
        return vals

    def _calculate(self):
        v = self._get_values()
        self._error_var.set("")

        try:
            res = calculate(v["mass"], v["T_init"], v["T_final"], v["power"])
        except ValueError as e:
            self._error_var.set(str(e))
            self._status_var.set("⚠️  Fix the error above and try again.")
            # Clear results
            for var in self._result_vars.values():
                var.set("—")
            return

        # ── Update result labels ───────────────────────────────────────
        rate = res["delta_T"] / max(res["time_min"], 0.0001)
        self._result_vars["heat_kj"].set(f"{res['Q_kJ']:.2f}")
        self._result_vars["heat_kwh"].set(f"{res['Q_kWh']:.4f}")
        self._result_vars["time"].set(fmt_time(res["time_s"]))
        self._result_vars["delta_t"].set(f"{res['delta_T']:.1f}")
        self._result_vars["rate"].set(f"{rate:.3f}")

        self._update_chart(res)

        self._status_var.set(
            f"✅  Q = {res['Q_kJ']:.2f} kJ  |  Time = {fmt_time(res['time_s'])}  "
            f"|  Power = {v['power']:.0f} W  |  Mass = {v['mass']:.1f} kg"
        )

    def _reset(self):
        for key, (mn, mx, default, step, unit, name) in PARAM_RANGES.items():
            self._vars[key]["slider"].set(default)
            self._vars[key]["entry"].set(str(default))
        self._litre_var.set(f"≈ {PARAM_RANGES['mass'][2]:.1f} litres")
        self._calculate()


# ─────────────────────────── STYLE ──────────────────────────────────────────
def apply_style():
    style = ttk.Style()
    style.theme_use("clam")
    style.configure("Horizontal.TScale",
                    background=CARD_BG,
                    troughcolor=BG_MID,
                    slidercolor=ACCENT,
                    bordercolor=BG_LIGHT,
                    lightcolor=ACCENT,
                    darkcolor=ACCENT2)


# ─────────────────────────── ENTRY POINT ────────────────────────────────────
if __name__ == "__main__":
    app = WaterHeaterApp()
    apply_style()
    app.mainloop()
