import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import time
import os
import cv2
from PIL import Image
import numpy as np
import requests
import json

# Page configuration
st.set_page_config(
    page_title="AI Surveillance System Dashboard",
    page_icon="🔒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: bold;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .alert-card {
        background-color: #fff3cd;
        border: 1px solid #ffeaa7;
        border-radius: 0.5rem;
        padding: 1rem;
        margin: 0.5rem 0;
    }
    .critical-alert {
        background-color: #f8d7da;
        border-color: #f5c6cb;
    }
</style>
""", unsafe_allow_html=True)

class SurveillanceDashboard:
    def __init__(self):
        self.log_file = '../logs/alerts.csv'
        self.snapshots_dir = '../logs/snapshots'
        self.api_base_url = "http://localhost:5000"
        self.current_video = None

    def get_available_videos(self):
        """Get list of available videos from backend API."""
        try:
            response = requests.get(f"{self.api_base_url}/list_videos")
            if response.status_code == 200:
                data = response.json()
                if data['success']:
                    return data['videos']
            return []
        except requests.exceptions.RequestException:
            st.sidebar.error("Backend API not available. Please start the backend server.")
            return []

    def set_current_video(self, video_name):
        """Set the current video to process."""
        try:
            response = requests.post(f"{self.api_base_url}/set_video/{video_name}")
            if response.status_code == 200:
                data = response.json()
                if data['success']:
                    self.current_video = video_name
                    st.sidebar.success(f"Video set to: {video_name}")
                else:
                    st.sidebar.error(f"Error: {data['message']}")
            else:
                st.sidebar.error("Failed to set video")
        except requests.exceptions.RequestException:
            st.sidebar.error("Backend API not available")

    def start_processing(self):
        """Start video processing."""
        try:
            response = requests.post(f"{self.api_base_url}/start_processing")
            if response.status_code == 200:
                data = response.json()
                if data['success']:
                    st.sidebar.success(data['message'])
                else:
                    st.sidebar.error(f"Error: {data['message']}")
            else:
                st.sidebar.error("Failed to start processing")
        except requests.exceptions.RequestException:
            st.sidebar.error("Backend API not available")

    def get_current_video_info(self):
        """Get information about the current video."""
        try:
            response = requests.get(f"{self.api_base_url}/current_video")
            if response.status_code == 200:
                data = response.json()
                if data['success']:
                    return data
            return None
        except requests.exceptions.RequestException:
            return None
        
    def load_alerts(self):
        """Load alerts from CSV file."""
        if os.path.exists(self.log_file):
            try:
                df = pd.read_csv(self.log_file)
                # Convert timestamp to datetime for better handling
                df['datetime'] = pd.to_datetime(df['timestamp'], format='%H:%M:%S')
                return df
            except Exception as e:
                st.error(f"Error loading alerts: {e}")
                return pd.DataFrame()
        return pd.DataFrame()
    
    def get_system_stats(self, df):
        """Calculate system statistics."""
        if df.empty:
            return {
                'total_alerts': 0,
                'today_alerts': 0,
                'critical_alerts': 0,
                'last_alert': 'No alerts'
            }
        
        total_alerts = len(df)
        today_alerts = len(df[df['datetime'].dt.date == datetime.now().date()])
        critical_alerts = len(df[df['event'].str.contains('Loitering|Unattended', case=False)])
        
        if not df.empty:
            last_alert = df['timestamp'].iloc[-1]
        else:
            last_alert = 'No alerts'
        
        return {
            'total_alerts': total_alerts,
            'today_alerts': today_alerts,
            'critical_alerts': critical_alerts,
            'last_alert': last_alert
        }
    
    def create_alert_chart(self, df):
        """Create alert frequency chart."""
        if df.empty:
            return None
        
        # Group by hour and count alerts
        df_hourly = df.groupby(df['datetime'].dt.hour).size().reset_index(name='count')
        
        fig = px.bar(
            df_hourly, 
            x='datetime', 
            y='count',
            title='Alert Frequency by Hour',
            labels={'datetime': 'Hour of Day', 'count': 'Number of Alerts'},
            color='count',
            color_continuous_scale='Reds'
        )
        fig.update_layout(
            xaxis=dict(tickmode='linear', tick0=0, dtick=1),
            height=400
        )
        return fig
    
    def create_event_distribution(self, df):
        """Create event type distribution chart."""
        if df.empty:
            return None
        
        event_counts = df['event'].value_counts()
        
        fig = px.pie(
            values=event_counts.values,
            names=event_counts.index,
            title='Alert Types Distribution'
        )
        fig.update_layout(height=400)
        return fig
    
    def display_recent_alerts(self, df, limit=10):
        """Display recent alerts in a table."""
        if df.empty:
            st.info("No alerts detected yet. Start the backend processing to see alerts.")
            return
        
        recent_alerts = df.tail(limit).copy()
        recent_alerts = recent_alerts[['timestamp', 'event', 'confidence']]
        recent_alerts['confidence'] = recent_alerts['confidence'].apply(lambda x: f"{x:.2f}")
        
        st.subheader("Recent Alerts")
        
        for _, alert in recent_alerts.iterrows():
            alert_class = "critical-alert" if "Loitering" in alert['event'] or "Unattended" in alert['event'] else ""
            
            st.markdown(f"""
            <div class="alert-card {alert_class}">
                <strong>{alert['timestamp']}</strong> - {alert['event']} (Confidence: {alert['confidence']})
            </div>
            """, unsafe_allow_html=True)
    
    def display_snapshots(self):
        """Display recent snapshots from alerts."""
        if not os.path.exists(self.snapshots_dir):
            return
        
        snapshot_files = [f for f in os.listdir(self.snapshots_dir) if f.endswith('.jpg')]
        if not snapshot_files:
            return
        
        st.subheader("Recent Alert Snapshots")
        
        # Get the 6 most recent snapshots
        snapshot_files.sort(reverse=True)
        recent_snapshots = snapshot_files[:6]
        
        cols = st.columns(3)
        for i, snapshot_file in enumerate(recent_snapshots):
            with cols[i % 3]:
                try:
                    image_path = os.path.join(self.snapshots_dir, snapshot_file)
                    image = Image.open(image_path)
                    st.image(image, caption=snapshot_file, use_column_width=True)
                except Exception as e:
                    st.error(f"Error loading image: {e}")
    
    def run_dashboard(self):
        """Main dashboard function."""
        
        # Fetch available videos
        available_videos = self.get_available_videos()
        video_names = [video['name'] for video in available_videos]
        
        # Video selection dropdown
        st.sidebar.subheader("Select Video")
        selected_video = st.sidebar.selectbox("Choose a video", video_names)
        
        if st.sidebar.button("Set Video"):
            self.set_current_video(selected_video)
        
        if self.current_video:
            st.sidebar.markdown(f"**Current Video:** {self.current_video}")
            if st.sidebar.button("Start Processing"):
                self.start_processing()
        
        # Header
        st.markdown('<h1 class="main-header">🔒 AI Surveillance System Dashboard</h1>', unsafe_allow_html=True)
        
        # Sidebar
        st.sidebar.title("System Controls")
        
        # Auto-refresh option
        auto_refresh = st.sidebar.checkbox("Auto-refresh (5s)", value=True)
        
        if auto_refresh:
            time.sleep(0.1)  # Small delay for auto-refresh
            st.rerun()
        
        # Manual refresh button
        if st.sidebar.button("🔄 Refresh Data"):
            st.rerun()
        
        # System status
        st.sidebar.subheader("System Status")
        backend_status = "🟢 Running" if os.path.exists(self.log_file) else "🔴 Not Running"
        st.sidebar.markdown(f"**Backend:** {backend_status}")
        
        # Load data
        df = self.load_alerts()
        stats = self.get_system_stats(df)
        
        # Main content area
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(f"""
            <div class="metric-card">
                <h3>Total Alerts</h3>
                <h2>{stats['total_alerts']}</h2>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="metric-card">
                <h3>Today's Alerts</h3>
                <h2>{stats['today_alerts']}</h2>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
            <div class="metric-card">
                <h3>Critical Alerts</h3>
                <h2>{stats['critical_alerts']}</h2>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            st.markdown(f"""
            <div class="metric-card">
                <h3>Last Alert</h3>
                <h4>{stats['last_alert']}</h4>
            </div>
            """, unsafe_allow_html=True)
        
        # Charts section
        st.markdown("---")
        col1, col2 = st.columns(2)
        
        with col1:
            alert_chart = self.create_alert_chart(df)
            if alert_chart:
                st.plotly_chart(alert_chart, use_container_width=True)
            else:
                st.info("No data available for alert frequency chart")
        
        with col2:
            event_chart = self.create_event_distribution(df)
            if event_chart:
                st.plotly_chart(event_chart, use_container_width=True)
            else:
                st.info("No data available for event distribution chart")
        
        # Recent alerts and snapshots
        st.markdown("---")
        col1, col2 = st.columns([2, 1])
        
        with col1:
            self.display_recent_alerts(df)
        
        with col2:
            self.display_snapshots()
        
        # System information
        st.markdown("---")
        st.subheader("System Information")
        
        info_col1, info_col2 = st.columns(2)
        
        with info_col1:
            st.markdown("""
            **Detection Capabilities:**
            - Motion Detection
            - Person Detection
            - Object Detection (bags, backpacks)
            - Loitering Detection
            - Unattended Object Detection
            """)
        
        with info_col2:
            st.markdown("""
            **Alert Types:**
            - Unusual Movement
            - Loitering in Restricted Zones
            - Unattended Objects
            """)
        
        # Footer
        st.markdown("---")
        st.markdown("*AI Surveillance System - Honeywell Campus Connect Hackathon*")

def main():
    """Main function to run the Streamlit app."""
    dashboard = SurveillanceDashboard()
    dashboard.run_dashboard()

if __name__ == "__main__":
    main()
