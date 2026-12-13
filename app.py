import streamlit as st
import pandas as pd
import plotly.express as px

# Page Configuration
st.set_page_config(
    page_title="Food Delivery Orders Analytics",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for clean light styling
st.markdown("""
    <style>
    .main {
        background-color: #FFFFFF;
    }
    div[data-testid="metric-container"] {
        background-color: #F8FAFC;
        border: 1px solid #E2E8F0;
        padding: 16px;
        border-radius: 6px;
    }
    </style>
""", unsafe_allow_html=True)

@st.cache_data
def load_and_clean_data(filepath):
    df = pd.read_csv(filepath)
    
    # Standardize text columns (fixed missing parentheses from notebook)
    df["City"] = df["City"].astype(str).str.strip().str.upper()
    df["Time_Slot"] = df["Time_Slot"].astype(str).str.strip().str.upper()
    df["Status"] = df["Status"].astype(str).str.strip().str.upper()
    
    # Remove duplicate records
    df = df.drop_duplicates()
    
    # Handle missing numerical values cleanly for analytics
    df["Delivery_Min"] = pd.to_numeric(df["Delivery_Min"], errors="coerce")
    df["Delivery_Min"] = df["Delivery_Min"].fillna(df["Delivery_Min"].median())
    
    df["Order_Amount"] = pd.to_numeric(df["Order_Amount"], errors="coerce")
    df["Order_Amount"] = df["Order_Amount"].fillna(df["Order_Amount"].median())
    
    return df

# Header
st.title("Food Delivery Orders Dashboard")
st.markdown("Operational overview of order volume, revenue, and delivery performance.")
st.divider()

# Load Data (supports default path or file uploader)
default_path = "/content/food_delivery_orders (1).csv"
uploaded_file = st.sidebar.file_uploader("Upload CSV (Optional)", type=["csv"])

try:
    if uploaded_file is not None:
        df = load_and_clean_data(uploaded_file)
    else:
        df = load_and_clean_data(default_path)
except FileNotFoundError:
    st.error(f"Dataset not found at {default_path}. Please upload the CSV file in the sidebar.")
    st.stop()

# Sidebar Filters
st.sidebar.header("Filter Data")

cities = sorted(df["City"].unique().tolist())
selected_cities = st.sidebar.multiselect("Select City", cities, default=cities)

time_slots = sorted(df["Time_Slot"].unique().tolist())
selected_slots = st.sidebar.multiselect("Select Time Slot", time_slots, default=time_slots)

statuses = sorted(df["Status"].unique().tolist())
selected_statuses = st.sidebar.multiselect("Select Order Status", statuses, default=statuses)

# Apply Filters
filtered_df = df[
    (df["City"].isin(selected_cities)) &
    (df["Time_Slot"].isin(selected_slots)) &
    (df["Status"].isin(selected_statuses))
]

if filtered_df.empty:
    st.warning("No records match the selected filters. Adjust your filter criteria.")
    st.stop()

# Top KPI Metrics
col1, col2, col3, col4 = st.columns(4)

total_orders = len(filtered_df)
total_revenue = filtered_df["Order_Amount"].sum()
avg_delivery = filtered_df["Delivery_Min"].mean()
delivered_count = len(filtered_df[filtered_df["Status"] == "DELIVERED"])
completion_rate = (delivered_count / total_orders) * 100

col1.metric("Total Orders", f"{total_orders:,}")
col2.metric("Total Revenue", f"PKR {total_revenue:,.0f}")
col3.metric("Avg Delivery Time", f"{avg_delivery:.1f} min")
col4.metric("Completion Rate", f"{completion_rate:.1f}%")

st.divider()

# Charts Section
chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.subheader("Revenue by City")
    city_rev = filtered_df.groupby("City", as_index=False)["Order_Amount"].sum().sort_values("Order_Amount", ascending=False)
    fig_city = px.bar(
        city_rev,
        x="City",
        y="Order_Amount",
        template="plotly_white",
        color_discrete_sequence=["#2563EB"],
        labels={"Order_Amount": "Total Revenue (PKR)", "City": "City"}
    )
    fig_city.update_layout(margin=dict(t=20, b=20, l=20, r=20))
    st.plotly_chart(fig_city, use_container_width=True)

with chart_col2:
    st.subheader("Orders by Time Slot")
    slot_counts = filtered_df.groupby("Time_Slot", as_index=False).size().rename(columns={"size": "Order_Count"})
    fig_slot = px.bar(
        slot_counts,
        x="Time_Slot",
        y="Order_Count",
        template="plotly_white",
        color_discrete_sequence=["#0EA5E9"],
        labels={"Order_Count": "Number of Orders", "Time_Slot": "Time Slot"}
    )
    fig_slot.update_layout(margin=dict(t=20, b=20, l=20, r=20))
    st.plotly_chart(fig_slot, use_container_width=True)

chart_col3, chart_col4 = st.columns(2)

with chart_col3:
    st.subheader("Order Status Breakdown")
    status_counts = filtered_df["Status"].value_counts().reset_index()
    status_counts.columns = ["Status", "Count"]
    fig_status = px.pie(
        status_counts,
        names="Status",
        values="Count",
        hole=0.4,
        template="plotly_white",
        color_discrete_sequence=["#2563EB", "#94A3B8", "#EF4444"]
    )
    fig_status.update_layout(margin=dict(t=20, b=20, l=20, r=20))
    st.plotly_chart(fig_status, use_container_width=True)

with chart_col4:
    st.subheader("Delivery Time Distribution")
    fig_hist = px.histogram(
        filtered_df,
        x="Delivery_Min",
        nbins=15,
        template="plotly_white",
        color_discrete_sequence=["#3B82F6"],
        labels={"Delivery_Min": "Delivery Time (Minutes)", "count": "Order Frequency"}
    )
    fig_hist.update_layout(margin=dict(t=20, b=20, l=20, r=20))
    st.plotly_chart(fig_hist, use_container_width=True)

st.divider()

# Cleaned Dataset Table
st.subheader("Cleaned Order Records")
st.dataframe(filtered_df, use_container_width=True, hide_index=True)
