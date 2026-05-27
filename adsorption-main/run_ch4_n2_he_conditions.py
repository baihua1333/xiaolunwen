from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


FEED = {
    "CH4": {"y": 0.90, "mw_g_mol": 16.043},
    "N2": {"y": 0.09, "mw_g_mol": 28.0134},
    "He": {"y": 0.01, "mw_g_mol": 4.002602},
}

ADSORPTION = {"pressure_bar": 5.0, "temperature_K": 300.0}
DESORPTION = {"pressure_bar": 0.8, "temperature_K": 25.0 + 273.15}
R_L_BAR = 0.08314462618


def gas_state_table():
    rows = []
    for stage, state in [
        ("adsorption", ADSORPTION),
        ("desorption", DESORPTION),
    ]:
        total_c_mol_l = state["pressure_bar"] / (R_L_BAR * state["temperature_K"])
        for name, props in FEED.items():
            c_mol_l = props["y"] * total_c_mol_l
            rows.append(
                {
                    "stage": stage,
                    "component": name,
                    "mole_fraction": props["y"],
                    "total_pressure_bar": state["pressure_bar"],
                    "temperature_K": state["temperature_K"],
                    "partial_pressure_bar": props["y"] * state["pressure_bar"],
                    "molar_concentration_mol_L": c_mol_l,
                    "mass_concentration_g_L": c_mol_l * props["mw_g_mol"],
                    "mass_concentration_mg_L": c_mol_l * props["mw_g_mol"] * 1000.0,
                }
            )
    return pd.DataFrame(rows)


def extract_product_blocks(workbook_path):
    raw = pd.read_excel(workbook_path, sheet_name="Sheet1", header=None)
    blocks = []
    for start in range(raw.shape[1] - 3):
        value = raw.iat[0, start]
        if not (isinstance(value, str) and value.strip() == "Time"):
            continue
        sub = raw.iloc[:, start : start + 4].copy()
        sub.columns = ["time_s", "y_ch4", "y_he", "y_n2"]
        sub = sub.apply(pd.to_numeric, errors="coerce").dropna(how="any")
        if len(sub) < 3:
            continue
        sub = sub.drop_duplicates().sort_values("time_s")
        sub["block"] = f"cols_{start}_{start + 3}"
        blocks.append(sub.reset_index(drop=True))
    return blocks


def crossing_time(block, purity):
    data = block.sort_values("time_s")
    he = data["y_he"].to_numpy(dtype=float)
    time = data["time_s"].to_numpy(dtype=float)
    below = np.where(he < purity)[0]
    if len(below) == 0:
        return np.nan
    i = below[0]
    if i == 0:
        return time[0]
    x0, x1 = time[i - 1], time[i]
    y0, y1 = he[i - 1], he[i]
    if y1 == y0:
        return x1
    return x0 + (purity - y0) * (x1 - x0) / (y1 - y0)


def summarize_blocks(blocks):
    rows = []
    for block in blocks:
        label = block["block"].iloc[0]
        qualified = block[block["y_he"] >= 0.99]
        if len(qualified):
            avg = qualified[["y_ch4", "y_he", "y_n2"]].mean()
            qualified_duration_s = qualified["time_s"].max() - qualified["time_s"].min()
        else:
            avg = pd.Series({"y_ch4": np.nan, "y_he": np.nan, "y_n2": np.nan})
            qualified_duration_s = 0.0
        rows.append(
            {
                "block": label,
                "n_points": len(block),
                "time_start_s": block["time_s"].min(),
                "time_end_s": block["time_s"].max(),
                "he_max": block["y_he"].max(),
                "he_min": block["y_he"].min(),
                "he_enrichment_max_vs_feed": block["y_he"].max() / FEED["He"]["y"],
                "first_time_he_below_0.99_s": crossing_time(block, 0.99),
                "first_time_he_below_0.95_s": crossing_time(block, 0.95),
                "first_time_he_below_0.90_s": crossing_time(block, 0.90),
                "first_time_he_below_0.50_s": crossing_time(block, 0.50),
                "qualified_he_ge_0.99_duration_s": qualified_duration_s,
                "avg_y_he_when_he_ge_0.99": avg["y_he"],
                "avg_y_ch4_when_he_ge_0.99": avg["y_ch4"],
                "avg_y_n2_when_he_ge_0.99": avg["y_n2"],
            }
        )
    return pd.DataFrame(rows)


def plot_blocks(blocks, output_path):
    fig, axes = plt.subplots(3, 1, figsize=(8, 8), dpi=220, sharex=False)
    colors = plt.cm.tab10(np.linspace(0, 1, max(len(blocks), 1)))
    for color, block in zip(colors, blocks):
        label = block["block"].iloc[0]
        axes[0].plot(block["time_s"], block["y_he"], color=color, lw=1.2, label=label)
        axes[1].plot(block["time_s"], block["y_ch4"], color=color, lw=1.2, label=label)
        axes[2].plot(block["time_s"], block["y_n2"], color=color, lw=1.2, label=label)
    axes[0].axhline(0.99, color="black", lw=0.8, ls="--")
    axes[0].axhline(0.95, color="black", lw=0.8, ls=":")
    axes[0].set_ylabel("He mole fraction")
    axes[1].set_ylabel("CH4 mole fraction")
    axes[2].set_ylabel("N2 mole fraction")
    axes[2].set_xlabel("Time (s)")
    for ax in axes:
        ax.grid(ls=":", alpha=0.6)
    axes[0].legend(loc="best", fontsize=7)
    fig.tight_layout()
    fig.savefig(output_path, bbox_inches="tight")
    plt.close(fig)


def main():
    root = Path(__file__).resolve().parent
    workbook = root.parent / "CH4N2He.xlsx"
    out_dir = root / "outputs"
    out_dir.mkdir(exist_ok=True)

    gas = gas_state_table()
    gas_path = out_dir / "ch4_n2_he_condition_summary.csv"
    gas.to_csv(gas_path, index=False, encoding="utf-8-sig")

    blocks = extract_product_blocks(workbook)
    summary = summarize_blocks(blocks)
    summary_path = out_dir / "ch4_n2_he_curve_summary.csv"
    summary.to_csv(summary_path, index=False, encoding="utf-8-sig")

    plot_path = out_dir / "ch4_n2_he_product_profiles.png"
    plot_blocks(blocks, plot_path)

    print("Operating condition summary")
    print(gas.to_string(index=False))
    print()
    print("Product curve summary")
    print(summary.to_string(index=False))
    print()
    print(f"Wrote: {gas_path}")
    print(f"Wrote: {summary_path}")
    print(f"Wrote: {plot_path}")


if __name__ == "__main__":
    main()
