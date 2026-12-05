"""
Artificial Hard-Rock AA-CAES Thermodynamic, Geomechanical & Economic Benchmark
Anchored on Yuanchu No. 1 (300 MW / 1,800 MWh, Yumen, Gansu, Nov 2026) and
BOTAS Tuz Golu Underground Storage Benchmarks.
"""

import math
import os
import numpy as np


def z_factor_air(p_mpa: float, t_k: float) -> float:
    """Peng-Robinson EOS compressibility factor Z for dry air (NIST Tc=132.53K, Pc=3.786MPa)."""
    tc = 132.53
    pc = 3.786
    omega = 0.0335
    kappa = 0.37464 + 1.54226 * omega - 0.26992 * (omega ** 2)
    tr = t_k / tc
    pr = p_mpa / pc
    alpha = (1.0 + kappa * (1.0 - math.sqrt(tr))) ** 2
    A = 0.45724 * alpha * pr / (tr ** 2)
    B = 0.07780 * pr / tr
    coeffs = [1.0, -(1.0 - B), (A - 3.0 * B * B - 2.0 * B), -(A * B - B * B - B ** 3)]
    roots = np.roots(coeffs)
    real_roots = [float(r.real) for r in roots if abs(r.imag) < 1e-8 and r.real > B]
    return max(real_roots)


def run_all_benchmarks(save_plots: bool = True, docs_dir: str = "docs") -> dict:
    v_cav = 200_000.0
    p_design = 18.0
    p_max = 17.0
    p_min = 11.0
    r_air = 287.05
    cp_air = 1020.0
    gamma = 1.40
    k_exp = (gamma - 1.0) / gamma
    t_in = 315.0 + 273.15
    t_cav_c = 42.0
    t_cav = t_cav_c + 273.15
    eta_t = 0.88
    eta_gen = 0.98

    # Discharge trajectory (170 bar -> 110 bar over 6.0 hours at 300 MW)
    n_pts = 121
    hours = np.linspace(0.0, 6.0, n_pts)
    p_grid = np.linspace(p_max, p_min, n_pts)
    z_grid = np.array([z_factor_air(float(p), t_cav) for p in p_grid])
    rho_grid = (p_grid * 1e6) / (z_grid * r_air * t_cav)
    mass_released_kt = ((rho_grid[0] - rho_grid) * v_cav) / 1e6

    pr_total = p_min / 0.105
    pr_stage = math.sqrt(pr_total)
    t_after_hp = t_in * (1.0 - eta_t * (1.0 - pr_stage ** (-k_exp)))
    w_spec = 2.0 * cp_air * t_in * eta_t * (1.0 - pr_stage ** (-k_exp))
    cum_mwh = (mass_released_kt * 1e6 * w_spec * eta_gen) / 3.6e9

    dm_total_kt = float(mass_released_kt[-1])
    total_mwh = float(cum_mwh[-1])
    q_tes_gwh_th = float((dm_total_kt * 1e6 * (cp_air * (t_in - t_cav) + cp_air * (t_in - t_after_hp))) / 3.6e12)

    # Rock overburden stress at 110 m (rho_rock ~ 2,650 kg/m3)
    sigma_v_mpa = (2650.0 * 9.81 * 110.0) / 1e6
    overburden_ratio = p_design / sigma_v_mpa

    # Duration cost curve sensitivity (China local AA-CAES vs Ember/LFP 2025 all-in)
    dur_hours = [4, 6, 8, 12, 24]
    caes_capex = [round(900.0 / h + 54.4, 1) for h in dur_hours]
    lfp_cn_capex = [round(120.0 / h + 105.0, 1) for h in dur_hours]
    lfp_us_capex = [round(430.0 / h + 210.0, 1) for h in dur_hours]

    if save_plots:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        os.makedirs(docs_dir, exist_ok=True)
        plt.style.use("dark_background")

        fig, ax = plt.subplots(figsize=(9, 4.8), dpi=160)
        ax.plot(hours, cum_mwh, color="#38bdf8", linewidth=2.6, label="Peng-Robinson Output (MWh)")
        ax.axhline(1800.0, color="#fde047", linestyle="--", linewidth=1.6, label="Nameplate 1,800 MWh")
        ax.set_title("Yuanchu No. 1 Discharge Trajectory (170 -> 110 bar | 200,000 m3)")
        ax.set_xlabel("Discharge Time (hours)")
        ax.set_ylabel("Cumulative Electricity Output (MWh)")
        ax.grid(alpha=0.22)
        ax.legend()
        fig.tight_layout()
        fig.savefig(os.path.join(docs_dir, "peng_robinson_discharge.png"))
        plt.close(fig)

        fig, ax = plt.subplots(figsize=(9, 4.8), dpi=160)
        ax.plot(dur_hours, caes_capex, "o-", color="#38bdf8", linewidth=2.4, label="Hard-Rock AA-CAES (Yuanchu Anchor)")
        ax.plot(dur_hours, lfp_cn_capex, "s-", color="#4ade80", linewidth=2.4, label="China/Global All-in LFP (Ember 2025 Anchor)")
        ax.plot(dur_hours, lfp_us_capex, "^--", color="#fb923c", linewidth=2.0, label="US All-in LFP (ESI/Lazard 2026 Anchor)")
        ax.set_title("Duration Sensitivity: Why CAES Requires Long Hours (>10h)")
        ax.set_xlabel("Storage Duration (hours)")
        ax.set_ylabel("Illustrative CAPEX ($/kWh)")
        ax.grid(alpha=0.22)
        ax.legend()
        fig.tight_layout()
        fig.savefig(os.path.join(docs_dir, "duration_capex_sensitivity.png"))
        plt.close(fig)

    return {
        "hours": [float(x) for x in hours],
        "p_bar": [float(x * 10.0) for x in p_grid],
        "cum_mwh": [float(x) for x in cum_mwh],
        "dm_kt": round(dm_total_kt, 2),
        "total_mwh": round(total_mwh, 1),
        "q_tes_gwh_th": round(q_tes_gwh_th, 2),
        "sigma_v_mpa": round(sigma_v_mpa, 2),
        "overburden_ratio": round(overburden_ratio, 2),
        "dur_hours": dur_hours,
        "caes_capex": caes_capex,
        "lfp_cn_capex": lfp_cn_capex,
        "lfp_us_capex": lfp_us_capex,
    }


if __name__ == "__main__":
    res = run_all_benchmarks(save_plots=True, docs_dir=os.path.join(os.path.dirname(os.path.dirname(__file__)), "docs"))
    print(f"Mass cycled: {res['dm_kt']} kt | Output: {res['total_mwh']} MWh | TES: {res['q_tes_gwh_th']} GWh_th | Ratio: {res['overburden_ratio']}x")
