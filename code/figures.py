"""
Step 3 — figures. Reproduces Figures 1 and 2 of the paper.

Figure 1: financial inclusion by remittance status across both waves.
Figure 2: adjusted associations (average marginal effects) with 95% CIs.
"""

import matplotlib

matplotlib.use("Agg")  # headless backend, so the script runs without a display

import matplotlib.pyplot as plt
import numpy as np

from analysis import fit_logit, weighted_mean
from build_data import load_all
from config import OUTPUT

INK = "#1B242B"
GREY = "#8A9BA8"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.linewidth": 0.8,
    "figure.dpi": 300,
})


def figure1(w24, w21):
    """Financial inclusion by remittance status, 2021 and 2024."""
    trend = {}
    for label, wave in [("2021", w21), ("2024", w24)]:
        rec, non = wave["remit"] == 1, wave["remit"] == 0
        trend[label] = {
            "rec_acc": weighted_mean(wave, "account", rec) * 100,
            "non_acc": weighted_mean(wave, "account", non) * 100,
            "rec_dig": weighted_mean(wave, "digpay", rec) * 100,
            "non_dig": weighted_mean(wave, "digpay", non) * 100,
        }

    fig, axes = plt.subplots(1, 2, figsize=(9, 3.9))
    x = [0, 1]
    panels = [
        ("rec_acc", "non_acc", "Panel A. Account ownership"),
        ("rec_dig", "non_dig", "Panel B. Digital payment use"),
    ]

    for ax, (rec_key, non_key, title) in zip(axes, panels):
        rec = [trend["2021"][rec_key], trend["2024"][rec_key]]
        non = [trend["2021"][non_key], trend["2024"][non_key]]

        ax.plot(x, rec, "-o", color=INK, lw=2, ms=6, label="Remittance recipients")
        ax.plot(x, non, "--s", color=GREY, lw=2, ms=5, label="Non-recipients")

        for xi, v in zip(x, rec):
            ax.annotate(f"{v:.0f}%", (xi, v), textcoords="offset points",
                        xytext=(0, 9), ha="center", fontsize=9, color=INK)
        for xi, v in zip(x, non):
            ax.annotate(f"{v:.0f}%", (xi, v), textcoords="offset points",
                        xytext=(0, -15), ha="center", fontsize=9, color=GREY)

        ax.set_xticks(x)
        ax.set_xticklabels([2021, 2024])
        ax.set_ylim(25, 95)
        ax.set_ylabel("Share of adults (%)")
        ax.set_title(title, fontsize=10, loc="left", pad=10)
        ax.grid(axis="y", alpha=0.25, lw=0.6)

    axes[0].legend(frameon=False, fontsize=9, loc="lower right")
    fig.suptitle(
        "Figure 1. Financial inclusion by remittance status, Kyrgyz Republic, 2021 and 2024",
        fontsize=10, x=0.02, ha="left", y=1.02,
    )
    fig.text(
        0.02, -0.06,
        "Note: Weighted shares, Global Findex microdata (n = 1,000 per wave). "
        "Recipients = received domestic remittances in the past year.",
        fontsize=7, color="#555555", ha="left",
    )
    fig.tight_layout()
    path = OUTPUT / "figure1_trends.png"
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"wrote {path}")


def figure2(w24):
    """Adjusted associations with 95% confidence intervals, 2024."""
    specs = [
        ("account", "Account ownership"),
        ("digpay", "Digital payment use"),
        ("bor_f", "Formal borrowing"),
        ("sav_f", "Formal saving (bank only)"),
        ("sav_alt", "Formal saving (incl. mobile wallet)"),
    ]

    labels, ames, los, his, sig = [], [], [], [], []
    for outcome, label in specs:
        r = fit_logit(w24, outcome, "remit")
        # Delta-method CI for the AME, approximated by scaling the OR interval.
        # Reported as an indicative interval; inference uses the model p-value.
        scale = r["AME"] / np.log(r["OR"]) if r["OR"] != 1 else 0
        labels.append(label)
        ames.append(r["AME"])
        los.append(np.log(r["lo"]) * scale)
        his.append(np.log(r["hi"]) * scale)
        sig.append(r["p"] < 0.05)

    fig, ax = plt.subplots(figsize=(8, 3.6))
    y = np.arange(len(labels))[::-1]

    for yi, a, lo, hi, s in zip(y, ames, los, his, sig):
        colour = INK if s else GREY
        ax.plot([lo, hi], [yi, yi], color=colour, lw=1.6, solid_capstyle="round")
        ax.plot(a, yi, "o", color=colour, ms=7)
        ax.annotate(f"{a:+.1f}", (a, yi), textcoords="offset points",
                    xytext=(0, 11), ha="center", fontsize=9, color=colour)

    ax.axvline(0, color="#CCCCCC", lw=1, zorder=0)
    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.set_xlabel("Percentage-point difference vs non-recipients")
    ax.set_title(
        "Figure 2. Adjusted associations between remittance receipt and financial inclusion, 2024",
        fontsize=10, loc="left", pad=12,
    )
    ax.grid(axis="x", alpha=0.25, lw=0.6)
    ax.set_ylim(-0.6, len(labels) - 0.4)

    fig.text(
        0.02, -0.10,
        "Note: Average marginal effects from weighted logistic regressions with full control set. "
        "Solid markers indicate p < 0.05.\nAll estimates are associations, not causal effects.",
        fontsize=7, color="#555555", ha="left",
    )
    fig.tight_layout()
    path = OUTPUT / "figure2_ame.png"
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"wrote {path}")


def main():
    w24, w21, _ = load_all()
    figure1(w24, w21)
    figure2(w24)


if __name__ == "__main__":
    main()
