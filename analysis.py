import pandas as pd

# === Load datasets ===
file1 = "dataset 1.xlsx"
excel1 = pd.read_excel(file1, sheet_name=None)

# === Define helper function for analysis ===
def analyze_country(country):
    print(f"\n================= {country} =================")
    df_2024 = excel1[f"{country} 2024"]
    df_2025 = excel1[f"{country} 2025"]

    # Clean data
    df_2024 = df_2024.dropna(subset=["Product Name", "Net Amount"])
    df_2025 = df_2025.dropna(subset=["Product Name", "Net Amount"])

    # --- TOP 10 BEST SELLERS 2024 ---
    top_2024 = df_2024.groupby("Product Name")[["QTY ordered", "Net Amount"]].sum().sort_values("Net Amount", ascending=False).head(10)
    print("\n🏆 Top 10 Best Sellers (2024):")
    print(top_2024)

    # --- BOTTOM 10 WORST SELLERS 2024 ---
    bottom_2024 = df_2024.groupby("Product Name")[["QTY ordered", "Net Amount"]].sum().sort_values("Net Amount", ascending=True).head(10)
    print("\n📉 Bottom 10 Worst Sellers (2024):")
    print(bottom_2024)

    # --- SUBFAMILY REVENUE ---
    sub_rev_2024 = df_2024.groupby("SubFamily")["Net Amount"].sum().sort_values(ascending=False)
    print("\n💸 Revenue by SubFamily (2024):")
    print(sub_rev_2024)

    # --- CAMPAIGN REVENUE ---
    campaign_rev_2024 = df_2024.groupby("Campaign")["Net Amount"].sum().sort_values(ascending=False)
    print("\n📆 Revenue by Campaign (2024):")
    print(campaign_rev_2024)

    # --- YEAR-TO-YEAR COMPARISON ---
    merged = (
        pd.concat([
            df_2024.groupby("Product Name")[["Net Amount"]].sum().rename(columns={"Net Amount": "Revenue 2024"}),
            df_2025.groupby("Product Name")[["Net Amount"]].sum().rename(columns={"Net Amount": "Revenue 2025"})
        ], axis=1)
        .fillna(0)
    )
    merged["Δ Revenue"] = merged["Revenue 2025"] - merged["Revenue 2024"]
    growth = merged.sort_values("Δ Revenue", ascending=False).head(10)
    decline = merged.sort_values("Δ Revenue", ascending=True).head(10)

    print("\n📈 Top 10 Growing Products (2025 vs 2024):")
    print(growth)

    print("\n📉 Top 10 Declining Products (2025 vs 2024):")
    print(decline)

    # === EXPORT KEY DATASETS TO CSV ===
    output_prefix = country.lower()
    top_2024.to_csv(f"{output_prefix}_top10_2024.csv")
    bottom_2024.to_csv(f"{output_prefix}_bottom10_2024.csv")
    sub_rev_2024.to_csv(f"{output_prefix}_subfamily_2024.csv")
    campaign_rev_2024.to_csv(f"{output_prefix}_campaign_2024.csv")
    merged.to_csv(f"{output_prefix}_comparison_2024_2025.csv")


# === Run analysis for each region ===
for c in ["IT", "UK", "EU", "US"]:
    analyze_country(c)
