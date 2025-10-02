import pandas as pd
import matplotlib.pyplot as plt

# === Choose the country you want to visualize ===
country = "US"  # change to "UK", "EU", "US" as needed
prefix = country.lower()

# === Load exported CSVs from step 2 ===
top_2024 = pd.read_csv(f"{prefix}_top10_2024.csv", index_col=0)
sub_rev_2024 = pd.read_csv(f"{prefix}_subfamily_2024.csv", names=["SubFamily", "Revenue"], header=None, index_col=0)
comparison = pd.read_csv(f"{prefix}_comparison_2024_2025.csv", index_col=0)

# === PLOT 1: Top 10 Best Sellers (2024) ===
plt.figure(figsize=(10, 6))
plt.barh(top_2024.index[::-1], top_2024["Net Amount"][::-1], color="#8B4513")
plt.title(f"🏆 Top 10 Best Sellers ({country} 2024)", fontsize=14)
plt.xlabel("Revenue (€)")
plt.ylabel("Product Name")
plt.tight_layout()
plt.savefig(f"{prefix}_top10_bestsellers_2024.png", dpi=300)
plt.show()
print(f"✅ Saved: {prefix}_top10_bestsellers_2024.png")

# === PLOT 2: Revenue Share by SubFamily (2024) ===
plt.figure(figsize=(8, 6))
sub_rev_2024.plot(kind="pie", y="Revenue", autopct="%1.1f%%", legend=False, colormap="tab20")
plt.title(f"🍫 Revenue Share by SubFamily ({country} 2024)")
plt.ylabel("")
plt.tight_layout()
plt.savefig(f"{prefix}_subfamily_share_2024.png", dpi=300)
plt.show()
print(f"✅ Saved: {prefix}_subfamily_share_2024.png")

# === PLOT 3: Year-to-Year Revenue Growth (2025 vs 2024) ===
comparison_sorted = comparison.sort_values("Δ Revenue", ascending=False).head(10)
plt.figure(figsize=(10, 6))
plt.barh(comparison_sorted.index[::-1], comparison_sorted["Δ Revenue"][::-1], color="#228B22")
plt.title(f"📈 Top 10 Products by Revenue Growth ({country} 2025 vs 2024)", fontsize=14)
plt.xlabel("Δ Revenue (€)")
plt.ylabel("Product Name")
plt.tight_layout()
plt.savefig(f"{prefix}_growth_top10_2025vs2024.png", dpi=300)
plt.show()
print(f"✅ Saved: {prefix}_growth_top10_2025vs2024.png")

# === PLOT 4: Year-to-Year Decline (Optional) ===
decline_sorted = comparison.sort_values("Δ Revenue", ascending=True).head(10)
plt.figure(figsize=(10, 6))
plt.barh(decline_sorted.index[::-1], decline_sorted["Δ Revenue"][::-1], color="#B22222")
plt.title(f"📉 Top 10 Declining Products ({country} 2025 vs 2024)", fontsize=14)
plt.xlabel("Δ Revenue (€)")
plt.ylabel("Product Name")
plt.tight_layout()
plt.savefig(f"{prefix}_decline_top10_2025vs2024.png", dpi=300)
plt.show()
print(f"✅ Saved: {prefix}_decline_top10_2025vs2024.png")
