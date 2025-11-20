import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Water Quality Dashboard", layout="wide")
st.title("💧 Water Quality Monitoring Dashboard")

@st.cache_data
def load_data():
    df = pd.read_csv("water_quality.csv", parse_dates=["Date"])
    df["Month"] = df["Date"].dt.month
    df["MonthName"] = df["Date"].dt.strftime("%b")
    return df

df = load_data()

with st.sidebar:
    st.header("🔎 Filters")
    zones = ["All"] + sorted(df["Zone"].unique().tolist())
    zone_sel = st.selectbox("Select Zone", zones)
    treat_sel = st.multiselect("Treatment Type", df["Treatment_Status"].unique(), default=df["Treatment_Status"].unique())
    date_range = st.date_input("Date Range", [df["Date"].min(), df["Date"].max()])

mask = df["Treatment_Status"].isin(treat_sel)
if zone_sel != "All":
    mask &= (df["Zone"] == zone_sel)
start_date, end_date = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
mask &= (df["Date"] >= start_date) & (df["Date"] <= end_date)
filtered = df[mask]

st.subheader("📊 Key Indicators")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Samples", filtered.shape[0])
c2.metric("Avg Contaminant", round(filtered["Contaminant_Level"].mean(), 2))
c3.metric("Avg Turbidity", round(filtered["Turbidity"].mean(), 2))
c4.metric("Avg pH", round(filtered["pH"].mean(), 2))

st.subheader("📈 Contaminant Trend Over Time")
fig = px.line(filtered.sort_values("Date"), x="Date", y="Contaminant_Level", color="Zone", markers=True)
st.plotly_chart(fig, use_container_width=True)

st.subheader("⚖ Treated vs Untreated Contamination Levels")
fig2 = px.box(filtered, x="Treatment_Status", y="Contaminant_Level", points="all")
st.plotly_chart(fig2, use_container_width=True)

threshold = st.number_input("Set Threshold", value=50.0)
exceed = filtered[filtered["Contaminant_Level"] > threshold]
st.subheader(f"🚨 Samples Above Threshold ({len(exceed)})")
st.dataframe(exceed.sort_values("Contaminant_Level", ascending=False))

csv = filtered.to_csv(index=False)
st.download_button("⬇ Download Filtered Data", data=csv, file_name="filtered_data.csv")
# debug info (temporary - remove after debugging)
st.write("Filtered rows:", len(filtered))
st.write("Contaminant col type:", filtered['Contaminant_Level'].dtype)
if not filtered.empty:
    st.write("Min, Max Contaminant:", filtered['Contaminant_Level'].min(), filtered['Contaminant_Level'].max())
st.dataframe(filtered.head(10))

df['Contaminant_Level'] = pd.to_numeric(df['Contaminant_Level'], errors='coerce')
# optional: drop rows where value is missing
df = df.dropna(subset=['Contaminant_Level'])
