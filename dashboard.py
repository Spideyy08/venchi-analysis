import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# === Page setup ===
st.set_page_config(page_title="Venchi Sales Dashboard", layout="wide")
st.title("Venchi Sales Dashboard (2024–2025)")
st.write("Interactive dashboard for Venchi's sales performance by country, year, subfamily, campaign, and monthly trends.")

# === Sidebar filters ===
country = st.sidebar.selectbox("Select Country", ["IT", "UK", "EU", "US"])
year = st.sidebar.selectbox("Select Year", ["2024", "2025"])
prefix = country.lower()

# === Venchi Color Palette ===
venchi_colors = [
    "#4B2E07", "#8B4513", "#C8A165", "#5F7154",
    "#D46A1F", "#E8B7A3", "#503322", "#F5EBD0"
]

# === Load base data ===
try:
    top_2024 = pd.read_csv(f"{prefix}_top10_2024.csv", index_col=0)
    sub_rev_2024 = pd.read_csv(f"{prefix}_subfamily_2024.csv", names=["SubFamily", "Revenue"], header=None, index_col=0)
    comparison = pd.read_csv(f"{prefix}_comparison_2024_2025.csv", index_col=0)
except FileNotFoundError:
    st.error("Missing CSV files. Please run analysis.py first to generate them.")
    st.stop()

# === Load full dataset for KPIs ===
try:
    df_full = pd.read_excel("dataset 1.xlsx", sheet_name=f"{country} {year}")
except Exception as e:
    st.error(f"Could not load {country} {year} data: {e}")
    st.stop()

df_full["Net Amount"] = pd.to_numeric(df_full["Net Amount"], errors="coerce")
df_full["QTY ordered"] = pd.to_numeric(df_full["QTY ordered"], errors="coerce")

# === Load monthly datasets for trend + H1 comparison ===
monthly_2024 = monthly_2025 = None
try:
    df_2024_m = pd.read_excel("dataset 3.xlsx", sheet_name=f"{country} 2024")
    df_2025_m = pd.read_excel("dataset 3.xlsx", sheet_name=f"{country} 2025")

    # Rename for consistency
    df_2024_m.rename(columns={"Net Amount": "NetAmount"}, inplace=True)
    df_2025_m.rename(columns={"Net Amount": "NetAmount"}, inplace=True)

    # Convert month names to numbers
    month_map = {
        "January": 1, "February": 2, "March": 3,
        "April": 4, "May": 5, "June": 6,
        "July": 7, "August": 8, "September": 9,
        "October": 10, "November": 11, "December": 12
    }
    df_2024_m["MonthNum"] = df_2024_m["Month"].map(month_map)
    df_2025_m["MonthNum"] = df_2025_m["Month"].map(month_map)

    # Convert to numeric and clean
    df_2024_m["NetAmount"] = pd.to_numeric(df_2024_m["NetAmount"], errors="coerce")
    df_2025_m["NetAmount"] = pd.to_numeric(df_2025_m["NetAmount"], errors="coerce")
    df_2024_m.dropna(subset=["MonthNum", "NetAmount"], inplace=True)
    df_2025_m.dropna(subset=["MonthNum", "NetAmount"], inplace=True)

    # Group by month
    monthly_2024 = df_2024_m.groupby("MonthNum")["NetAmount"].sum()
    monthly_2025 = df_2025_m.groupby("MonthNum")["NetAmount"].sum()

except Exception as e:
    st.warning(f"Could not load monthly data: {e}")

# === KPI Calculations ===
total_revenue = df_full["Net Amount"].sum()
total_qty = df_full["QTY ordered"].sum()
aov = total_revenue / total_qty if total_qty > 0 else 0

sku_count = df_full["SKU"].nunique()
sub_rev = df_full.groupby("SubFamily")["Net Amount"].sum().sort_values(ascending=False)
top_subfamily = sub_rev.index[0]
top_share = sub_rev.iloc[0] / total_revenue * 100 if total_revenue > 0 else 0

# === True YoY Growth (H1) ===
yoy_growth, H1_2024_revenue, H1_2025_revenue = None, None, None
if year == "2025" and monthly_2024 is not None and monthly_2025 is not None:
    H1_2024_revenue = monthly_2024[monthly_2024.index <= 6].sum()
    H1_2025_revenue = monthly_2025[monthly_2025.index <= 6].sum()
    yoy_growth = ((H1_2025_revenue - H1_2024_revenue) / H1_2024_revenue * 100) if H1_2024_revenue > 0 else None

# === KPI Display ===
st.subheader(f"Key Performance Indicators — {country} {year}")

if yoy_growth is not None:
    col1, col2, col3, col4 = st.columns(4)
else:
    col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Revenue", f"€{total_revenue:,.0f}")

if yoy_growth is not None:
    with col2:
        st.metric("YoY Growth (H1)", f"{yoy_growth:.1f}%", delta=f"{yoy_growth:.1f}%")
        st.caption(f"H1 2025: €{H1_2025_revenue:,.0f} vs H1 2024: €{H1_2024_revenue:,.0f}")
    with col3:
        st.metric("Average Order Value (AOV)", f"€{aov:,.2f}")
    with col4:
        st.metric("SKUs Sold", f"{sku_count}")
else:
    with col2:
        st.metric("Average Order Value (AOV)", f"€{aov:,.2f}")
    with col3:
        st.metric("SKUs Sold", f"{sku_count}")

st.metric("Top SubFamily", f"{top_subfamily}", f"{top_share:.1f}% of revenue")
st.divider()

# === Monthly Trend Chart ===
if monthly_2024 is not None and monthly_2025 is not None:
    st.subheader(f"Monthly Revenue Trend — {country}")

    fig_line, ax_line = plt.subplots(figsize=(10, 5))
    ax_line.plot(monthly_2024.index, monthly_2024.values, marker='o', color=venchi_colors[1], label="2024")
    ax_line.plot(monthly_2025.index, monthly_2025.values, marker='o', color=venchi_colors[2], label="2025")
    ax_line.set_xticks(range(1, 13))
    ax_line.set_xticklabels(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
    ax_line.set_xlabel("Month")
    ax_line.set_ylabel("Revenue (€)")
    ax_line.set_title(f"Monthly Revenue Trend ({country})")
    ax_line.legend()
    plt.grid(True, alpha=0.3)
    st.pyplot(fig_line)
    st.divider()

# === Top 10 Best Sellers ===
st.subheader(f"Top 10 Best Sellers ({country} {year})")
if year == "2024":
    data = top_2024
    revenue_column = "Net Amount"
else:
    data = comparison.sort_values("Revenue 2025", ascending=False).head(10)
    revenue_column = "Revenue 2025"

fig1, ax1 = plt.subplots(figsize=(10, 6))
ax1.barh(data.index[::-1], data[revenue_column][::-1], color=venchi_colors[1])
ax1.set_title(f"Top 10 Best Sellers ({country} {year})")
ax1.set_xlabel("Revenue (€)")
st.pyplot(fig1)

# === Revenue Share by SubFamily ===
st.subheader(f"Revenue Share by SubFamily ({country} {year})")
df_pie = sub_rev.to_frame("Revenue")
df_pie["Share"] = df_pie["Revenue"] / total_revenue
filtered = df_pie[df_pie["Share"] >= 0.02].copy()
others = df_pie[df_pie["Share"] < 0.02]["Revenue"].sum()
if others > 0:
    filtered.loc["Others"] = [others, others / total_revenue]
fig2, ax2 = plt.subplots(figsize=(7, 7))
filtered.plot(kind="pie", y="Revenue", autopct="%1.1f%%", legend=False, ax=ax2, colors=venchi_colors[:len(filtered)])
ax2.set_ylabel("")
ax2.set_title(f"Revenue Share by SubFamily ({country} {year}) — <2% grouped as 'Others'")
st.pyplot(fig2)

# === Revenue by Campaign ===
try:
    campaign_df = df_full.groupby("Campaign")["Net Amount"].sum().sort_values(ascending=False)
    if not campaign_df.empty:
        st.subheader(f"Revenue by Campaign ({country} {year})")
        fig_c, ax_c = plt.subplots(figsize=(10, 5))
        ax_c.bar(campaign_df.index, campaign_df.values, color=venchi_colors[2])
        ax_c.set_xlabel("Campaign")
        ax_c.set_ylabel("Revenue (€)")
        plt.xticks(rotation=45, ha="right")
        st.pyplot(fig_c)
except:
    pass

# === Growth & Decline (2025 only) ===
if year == "2025":
    comparison["Δ Revenue"] = comparison["Revenue 2025"] - comparison["Revenue 2024"]
    growth = comparison.sort_values("Δ Revenue", ascending=False).head(10)
    decline = comparison.sort_values("Δ Revenue", ascending=True).head(10)
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Top 10 Growing Products")
        fig3, ax3 = plt.subplots(figsize=(8, 6))
        ax3.barh(growth.index[::-1], growth["Δ Revenue"][::-1], color=venchi_colors[3])
        st.pyplot(fig3)
    with col2:
        st.subheader("Top 10 Declining Products")
        fig4, ax4 = plt.subplots(figsize=(8, 6))
        ax4.barh(decline.index[::-1], decline["Δ Revenue"][::-1], color=venchi_colors[4])
        st.pyplot(fig4)
