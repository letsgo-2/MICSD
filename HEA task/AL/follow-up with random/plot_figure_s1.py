"""Reproduce Supplementary Figure S1 for the HEA initialization case study."""

import argparse
from pathlib import Path
import runpy

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def main():
    followup_dir = Path(__file__).resolve().parent
    al_dir = followup_dir.parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=followup_dir,
        help="Directory for figureS1.pdf and figureS1.png (default: script directory).",
    )
    output_dir = parser.parse_args().output_dir
    output_dir.mkdir(parents=True, exist_ok=True)

    figure_8b = runpy.run_path(str(al_dir / "plot_b.py"))
    n_init = figure_8b["N_INIT"]
    batch_size = figure_8b["BATCH_SIZE"]
    n_rounds = figure_8b["N_ROUNDS"]
    load_curve = figure_8b["load_best_so_far_by_rounds"]

    expert_csv = al_dir / figure_8b["CSV_ARBITRARY_INIT"]
    random_csv = al_dir / figure_8b["CSV_EXPERIENCED_RANDOM"]
    followup_csv = followup_dir / "total_examples_pool.csv"
    traces = (
        (expert_csv, "Expert-guided initialization", "#1f77b4", "-", "o", 1),
        (random_csv, "Random initialization", "#ff7f0e", "-", "o", 1),
        (
            followup_csv,
            "Random initialization follow-up (agent-proposed starts)",
            "#ff7f0e",
            "--",
            "D",
            5,
        ),
    )

    figure_8b["set_paper_style"]()
    plt.rcParams["pdf.fonttype"] = 42
    fig, ax = plt.subplots(figsize=(10, 7))
    for csv_path, label, color, linestyle, marker, interval in traces:
        curve = load_curve(csv_path, n_init, batch_size, n_rounds)
        if len(curve) != n_rounds + 1:
            raise ValueError(f"{csv_path} does not contain all {n_rounds} rounds")
        ax.plot(
            curve["round"],
            curve["best_so_far"],
            label=label,
            color=color,
            linestyle=linestyle,
            marker=marker,
            markevery=interval,
            markersize=4,
            markerfacecolor="white",
            markeredgewidth=1.1,
        )

    ax.set(xlabel="Round", ylabel=r"Best PPD (mW cm$^{-2}$)", xlim=(0, n_rounds))
    ax.legend(frameon=False, loc="lower right", handlelength=3.1)
    fig.tight_layout()
    for suffix in ("png", "pdf"):
        path = output_dir / f"figureS1.{suffix}"
        fig.savefig(path, dpi=300)
        print(path.resolve())
    plt.close(fig)


if __name__ == "__main__":
    main()
