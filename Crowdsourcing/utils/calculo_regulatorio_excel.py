df = pd.read_csv(
    r"C:\Users\Sara\Documents\Crowdsourcing_backup_server\sumapaz.csv",
    sep=";"
)
df.columns = (
    df.columns
    .str.strip()
    .str.lower()
    .str.replace(" ", "_")
)
df["date"] = pd.to_datetime(df["date"])
df["year_month"] = df["date"].dt.to_period("M")

kpis = {
    "downloadspeed": "dl_percentile",
    "uploadspeed": "ul_percentile",
    "ping": "pg_percentile",
    "jitter": "jt_percentile",
    "packetloss": "pl_percentile"
}

valid_value = '["MPG:><"]'
results = {}

for kpi, col in kpis.items():
    daily = (
        df[df[col] == valid_value]
        .groupby([df["date"].dt.date, "year_month"])[kpi]
        .agg(["mean", "count"])
        .reset_index()
    )

    monthly = (
        daily.groupby("year_month")
        .apply(lambda x: np.average(x["mean"], weights=x["count"]))
        .reset_index(name=kpi)
        .sort_values("year_month")
    )

    monthly["samples"] = (
        daily.groupby("year_month")["count"].sum().values
    )

    kpi_avg = []
    for i in range(len(monthly)):
        start = max(0, i - 2)
        window = monthly.iloc[start:i+1]

        weighted_avg = np.average(window[kpi], weights=window["samples"])
        kpi_avg.append(weighted_avg)

    monthly[f"{kpi}_avg"] = kpi_avg

    results[kpi] = monthly[["year_month", f"{kpi}_avg"]]

df_results = results["downloadspeed"]
for kpi in list(kpis.keys())[1:]:
    df_results = df_results.merge(results[kpi], on="year_month", how="outer")

st.write(df_results)