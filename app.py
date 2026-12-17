import streamlit as st
import pandas as pd
import sqlite3
import os
import sys

# Project root path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Add project root to Python path
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# Import DatabaseManager
from database.db_manager import DatabaseManager
DB_FILE = os.path.join(
    os.path.dirname(__file__),
    "..",
    "database",
    "iiot_telemetry.db"
)

st.set_page_config(
    page_title="IIoT Machine Dashboard",
    page_icon="🏭",
    layout="wide"
)

st.title("🏭 IIoT Edge Agent Dashboard")
st.subheader("Real-Time Machine Monitoring")


def load_data():

    connection = sqlite3.connect(DB_FILE)

    query = """
        SELECT *
        FROM telemetry
        ORDER BY id DESC
    """

    df = pd.read_sql_query(query, connection)
    connection.close()

    return df


# Dashboard controls
col1, col2 = st.columns(2)

with col1:
    if st.button("🔄 Refresh Data"):
        st.rerun()

with col2:
    if st.button("🗑️ Reset Dashboard"):

        # Actual database reset
        db_manager = DatabaseManager()
        db_manager.clear_all_data()

        st.success("All old telemetry records deleted!")
        st.rerun()


try:

    df = load_data()

    if df.empty:

        st.info(
            "No telemetry data found. "
            "Waiting for machine data..."
        )

    else:

        latest = df.iloc[0]

        # Machine Metrics
        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Machine State",
            latest["machine_state"]
        )

        col2.metric(
            "Cycle Count",
            int(latest["cycle_count"])
        )

        col3.metric(
            "Temperature",
            f'{latest["temperature"]} °C'
        )

        st.divider()

        chart_df = df.sort_values("timestamp")

        # Temperature Monitoring
        st.subheader("🌡️ Temperature Monitoring")

        st.line_chart(
            chart_df.set_index("date_time")["temperature"]
        )

        # Cycle Count Monitoring
        st.subheader("⚙️ Cycle Count Monitoring")

        st.line_chart(
            chart_df.set_index("date_time")["cycle_count"]
        )

        # Recent Machine Telemetry
        st.subheader("📋 Recent Machine Telemetry")

        st.write(f"Total Records: {len(df)}")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

except Exception as error:

    st.error(f"Dashboard Error: {error}")
