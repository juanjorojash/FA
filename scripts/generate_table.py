import pandas as pd
from pathlib import Path
from functions import exchange_to_CRC, usd_to_crc_day_rate, get_CRC_to_present

root = Path(__file__).resolve().parent.parent
output_dir = root / "output"
output_dir.mkdir(exist_ok=True)

# Load data
shareholders = pd.read_csv(root / "data" / "shareholders.csv")
contributions = pd.read_csv(root / "data" / "contributions.csv")

# Add amountCRC column: convert USD rows using exchange_to_CRC, keep CRC as-is
contributions["amountCRC"] = contributions.apply(
    lambda row: exchange_to_CRC(row["amount"], row["date"])
    if str(row["currency"]).upper() == "USD"
    else float(row["amount"]),
    axis=1,
)

# Add exchange rate column used for the conversion (USD rows get the day's rate, CRC rows get 1)
contributions["exchangeRate"] = contributions.apply(
    lambda row: usd_to_crc_day_rate(row["date"])
    if str(row["currency"]).upper() == "USD"
    else 1.0,
    axis=1,
)

# Add present-value columns using CPI adjustment (value and CPI date used)
present_values = contributions.apply(
    lambda row: get_CRC_to_present(row["amountCRC"], row["date"]),
    axis=1,
)
contributions[["presentValueCRC", "presentValueDate"]] = pd.DataFrame(
    present_values.tolist(), index=contributions.index
)

# Reorder so presentValue columns come right after currency
ordered_cols = [
    "shareholderId",
    "date",
    "invoice",
    "amount",
    "currency",
    "presentValueCRC",
    "description",
    "amountCRC",
    "exchangeRate",
    "presentValueDate",
]
contributions = contributions.reindex(columns=[c for c in ordered_cols if c in contributions.columns])

# Write enriched contributions table
contrib_out = output_dir / "contributions_enriched.csv"
contributions.to_csv(contrib_out, index=False)

# Sum present-value contributions per shareholder (include shareholders with no contributions)
present_totals = (
    contributions.groupby("shareholderId")["presentValueCRC"].sum().reset_index()
)
present_totals = present_totals.rename(columns={"presentValueCRC": "presentValueTotalCRC"})
shareholder_ids = shareholders[["id"]].rename(columns={"id": "shareholderId"})
shareholder_totals = shareholder_ids.merge(
    present_totals, on="shareholderId", how="left"
).fillna({"presentValueTotalCRC": 0})
shareholder_totals["presentValueTotalCRC"] = shareholder_totals["presentValueTotalCRC"].round(2)
total_present = shareholder_totals["presentValueTotalCRC"].sum()
shareholder_totals["presentValuePercent"] = (
    shareholder_totals["presentValueTotalCRC"] / total_present * 100 if total_present else 0
).round(2)

# Write totals table
totals_out = output_dir / "shareholder_present_totals.csv"
shareholder_totals.to_csv(totals_out, index=False)

if __name__ == "__main__":
    print(f"Enriched contributions written to: {contrib_out}")
    print(f"Shareholder present-value totals written to: {totals_out}")
