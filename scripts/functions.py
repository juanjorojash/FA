import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent.parent

def load_FA_data(root: Path):
    output_dir = root / "output"
    data_dir = root / "data"
    presidente = pd.read_csv(data_dir / "presidente.csv")
    presidente = presidente[["cantondistrito", "totalconabs", "total", "FRENTE AMPLIO"]]
    diputados = pd.read_csv(data_dir / "diputados.csv")
    diputados = diputados[["cantondistrito", "totalconabs", "total", "FRENTE AMPLIO"]]
    return presidente, diputados


def plot_csv_bars(
    csv_path: Path,
    value_col: str,
    label_col: str = "cantondistrito",
    title: str | None = None,
    output_path: Path | None = None,
):
    df = pd.read_csv(csv_path)
    if label_col not in df.columns:
        raise ValueError(f"Missing label column: {label_col}")
    if value_col not in df.columns:
        raise ValueError(f"Missing value column: {value_col}")

    labels = df[label_col].astype(str)
    values = pd.to_numeric(df[value_col], errors="coerce").fillna(0)
    total_value = values.iloc[0] if len(values) else 0
    labels = labels.iloc[1:]
    values = values.iloc[1:]

    fig, ax = plt.subplots(figsize=(8.5, 11))
    bars = ax.bar(labels, values)
    ax.set_xlabel("")
    ax.set_ylabel("")
    if title:
        ax.set_title(title)
    ax.tick_params(axis="x", labelrotation=90, labelsize=6)
    ax.bar_label(bars, padding=2, fontsize=6, fmt="%.0f", rotation=90)
    ax.text(
        0.01,
        0.99,
        f"Total provincia: {total_value:,.0f}",
        transform=ax.transAxes,
        ha="left",
        va="top",
        fontsize=9,
    )
    fig.tight_layout()

    if output_path is None:
        output_path = csv_path.with_suffix(".png")
    fig.savefig(output_path, dpi=300)
    plt.close(fig)

    return output_path




if __name__ == "__main__":
    print("Testing load data...")
    print(load_FA_data(root))
    print("Testing presidente plot...")
    plot_csv_bars(
        root / "data" / "presidente.csv",
        value_col="FRENTE AMPLIO",
        label_col="cantondistrito",
        title="Votos para presidente en Cartago para el Frente Amplio por cantón y distrito",
        output_path=root / "output" / "presidente_FA_votes.png",
    )
    print("Testing diputados plot...")
    plot_csv_bars(
        root / "data" / "diputados.csv",
        value_col="FRENTE AMPLIO",
        label_col="cantondistrito",
        title="Votos para diputados en Cartago para el Frente Amplio por cantón y distrito",
        output_path=root / "output" / "diputados_FA_votes.png",
    )
    # print("Testing CPI for June 2024...")
    # print(month_CPI(2024, 6))
    # print("Testing CRC value of 20USD spent on 27/12/2025")
    # print(exchange_to_CRC("20","10/12/2024"))
    # print("Testing present value of 10000CRC spent on 27/12/2020")
    # print(get_CRC_to_present(10000,"27/12/2020"))
