import streamlit as st
import pandas as pd
import sqlite3
import time
import os

# Page Config
st.set_page_config(
    page_title="SysOps Monitor",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Database Connection
DB_PATH = "sysops.db"

def get_connection():
    return sqlite3.connect(DB_PATH)

def load_data():
    conn = get_connection()
    try:
        servers = pd.read_sql("SELECT * FROM servers", conn)
        metrics = pd.read_sql("SELECT * FROM metrics ORDER BY timestamp DESC LIMIT 100", conn)
        logs = pd.read_sql("SELECT * FROM logs ORDER BY timestamp DESC LIMIT 50", conn)
        alerts = pd.read_sql("SELECT * FROM alerts ORDER BY timestamp DESC LIMIT 20", conn)
    except Exception as e:
        return pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), pd.DataFrame()
    finally:
        conn.close()
    return servers, metrics, logs, alerts

# Sidebar
st.sidebar.title("SysOps Monitor")
refresh_rate = st.sidebar.slider("Refresh Rate (seconds)", 2, 60, 5)

if st.sidebar.button("Refresh Now"):
    st.rerun()

# Main Content
st.title("🚀 System Operations Dashboard")

# Auto-refresh logic placeholder (Streamlit reruns script on interaction, 
# but for auto-refresh we usually rely on st.empty() loop or simple manual refresh for MVP)
# To keep it simple and performant, we'll just load once per run, 
# but we can add a loop if requested. For now, manual/periodic.

servers, metrics, logs, alerts = load_data()

if servers.empty:
    st.warning("No data found. waiting for agents...")
else:
    # Server Overview
    st.subheader("Servers Status")
    cols = st.columns(len(servers))
    
    for idx, row in servers.iterrows():
        with cols[idx % 3]:
            status_color = "🟢" if row['status'] == 'online' else "🔴"
            st.metric(
                label=f"{status_color} {row['hostname']}",
                value=row['ip_address'],
                delta=f"Last seen: {row['last_heartbeat']}"
            )

    # Tabs
    tab1, tab2, tab3 = st.tabs(["📈 Metrics", "📝 Logs", "🚨 Alerts"])

    with tab1:
        st.subheader("System Metrics")
        if not metrics.empty:
            # Dropdown to select server
            server_names = servers['hostname'].unique()
            selected_server = st.selectbox("Select Server", server_names)
            
            # Get ID
            server_id = servers[servers['hostname'] == selected_server].iloc[0]['id']
            
            # Filter metrics
            server_metrics = metrics[metrics['server_id'] == server_id].copy()
            server_metrics['timestamp'] = pd.to_datetime(server_metrics['timestamp'])
            server_metrics = server_metrics.sort_values('timestamp')

            # Charts
            st.line_chart(server_metrics, x='timestamp', y=['cpu_percent', 'memory_percent', 'disk_percent'])
        else:
            st.info("No metric data yet.")

    with tab2:
        st.subheader("Recent Logs (Error/Exception)")
        if not logs.empty:
            st.dataframe(logs[['timestamp', 'level', 'message', 'source_file']])
        else:
            st.info("No logs detected.")

    with tab3:
        st.subheader("Active Alerts")
        if not alerts.empty:
             for _, alert in alerts.iterrows():
                 if not alert['resolved']:
                     st.error(f"**{alert['timestamp']}** | Server {alert['server_id']} | {alert['message']}")
                 else:
                     st.success(f"**{alert['timestamp']}** | Resolved | {alert['message']}")
        else:
            st.success("No active alerts.")

# Auto-refresh loop
time.sleep(refresh_rate)
st.rerun()
