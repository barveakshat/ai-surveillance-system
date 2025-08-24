#!/usr/bin/env python3
"""
AI Surveillance System - Startup Script
Honeywell Campus Connect Hackathon

This script helps you start the AI Surveillance System components.
"""

import os
import sys
import subprocess
import time
import threading
from pathlib import Path

def print_banner():
    """Print the system banner."""
    banner = """
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║           🔒 AI SURVEILLANCE SYSTEM 🔒                      ║
    ║                                                              ║
    ║         Honeywell Campus Connect Hackathon                  ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)

def check_prerequisites():
    """Check if all prerequisites are met."""
    print("🔍 Checking prerequisites...")
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        return False
    
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")
    
    # Check if virtual environment is activated
    if hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("✅ Virtual environment detected")
    else:
        print("⚠️  Virtual environment not detected (recommended)")
    
    # Check if requirements are installed
    try:
        import cv2
        import ultralytics
        import streamlit
        import pandas
        print("✅ All required packages are installed")
    except ImportError as e:
        print(f"❌ Missing package: {e}")
        print("Please run: pip install -r backend/requirements.txt")
        return False
    
    # Check if sample video exists
    video_path = Path("sample_videos/test.mp4")
    if video_path.exists():
        print("✅ Sample video found")
    else:
        print("⚠️  No test.mp4 found in sample_videos/")
        print("   The system will auto-detect any video file")
    
    return True

def create_directories():
    """Create necessary directories."""
    directories = ['logs', 'logs/snapshots', 'sample_videos']
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
    print("✅ Directories created/verified")

def run_backend():
    """Run the backend processing system."""
    print("\n🚀 Starting Backend Processing...")
    print("   - Video analysis and anomaly detection")
    print("   - Press 'q' in the video window to stop")
    print("   - Alerts will be logged to logs/alerts.csv")
    
    try:
        # Change to backend directory and run main.py
        os.chdir("backend")
        subprocess.run([sys.executable, "main.py"], check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Backend error: {e}")
    except KeyboardInterrupt:
        print("\n⏹️  Backend stopped by user")
    finally:
        os.chdir("..")

def run_frontend():
    """Run the Streamlit frontend dashboard."""
    print("\n🌐 Starting Frontend Dashboard...")
    print("   - Web interface will open in your browser")
    print("   - Dashboard URL: http://localhost:8501")
    print("   - Press Ctrl+C to stop")
    
    try:
        # Change to frontend directory and run Streamlit
        os.chdir("frontend")
        subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py"], check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Frontend error: {e}")
    except KeyboardInterrupt:
        print("\n⏹️  Frontend stopped by user")
    finally:
        os.chdir("..")

def main():
    """Main function."""
    print_banner()
    
    # Check prerequisites
    if not check_prerequisites():
        print("\n❌ Prerequisites not met. Please fix the issues above.")
        return
    
    # Create directories
    create_directories()
    
    # Show menu
    print("\n" + "="*60)
    print("🎯 Choose an option:")
    print("1. Run Backend Only (Video Processing)")
    print("2. Run Frontend Only (Dashboard)")
    print("3. Run Both (Backend + Frontend)")
    print("4. Exit")
    print("="*60)
    
    while True:
        try:
            choice = input("\nEnter your choice (1-4): ").strip()
            
            if choice == "1":
                run_backend()
                break
            elif choice == "2":
                run_frontend()
                break
            elif choice == "3":
                print("\n🔄 Starting both components...")
                print("   Backend will run in background")
                print("   Frontend will open in browser")
                
                # Start backend in a separate thread
                backend_thread = threading.Thread(target=run_backend, daemon=True)
                backend_thread.start()
                
                # Wait a moment for backend to initialize
                time.sleep(3)
                
                # Start frontend
                run_frontend()
                break
            elif choice == "4":
                print("👋 Goodbye!")
                break
            else:
                print("❌ Invalid choice. Please enter 1, 2, 3, or 4.")
                
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
