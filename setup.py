#!/usr/bin/env python3
"""
Setup Script for AI Surveillance System
Honeywell Campus Connect Hackathon

This script automates the setup process for the AI Surveillance System.
"""

import os
import sys
import subprocess
import platform
from pathlib import Path

def print_banner():
    """Print the setup banner."""
    banner = """
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║           🔒 AI SURVEILLANCE SYSTEM SETUP 🔒                ║
    ║                                                              ║
    ║         Honeywell Campus Connect Hackathon                  ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)

def check_python_version():
    """Check if Python version is compatible."""
    print("🔍 Checking Python version...")
    
    if sys.version_info < (3, 8):
        print(f"❌ Python {sys.version_info.major}.{sys.version_info.minor} detected")
        print("   Python 3.8 or higher is required")
        return False
    
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")
    return True

def create_virtual_environment():
    """Create a virtual environment."""
    print("\n🐍 Creating virtual environment...")
    
    if Path("venv").exists():
        print("✅ Virtual environment already exists")
        return True
    
    try:
        subprocess.run([sys.executable, "-m", "venv", "venv"], check=True)
        print("✅ Virtual environment created successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to create virtual environment: {e}")
        return False

def get_activate_command():
    """Get the appropriate activation command for the OS."""
    system = platform.system().lower()
    
    if system == "windows":
        return "venv\\Scripts\\activate"
    else:
        return "source venv/bin/activate"

def install_requirements():
    """Install required packages."""
    print("\n📦 Installing requirements...")
    
    # Determine the pip command
    if platform.system().lower() == "windows":
        pip_cmd = "venv\\Scripts\\pip"
    else:
        pip_cmd = "venv/bin/pip"
    
    try:
        # Upgrade pip first
        subprocess.run([pip_cmd, "install", "--upgrade", "pip"], check=True)
        
        # Install requirements
        subprocess.run([pip_cmd, "install", "-r", "backend/requirements.txt"], check=True)
        print("✅ Requirements installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install requirements: {e}")
        return False

def create_directories():
    """Create necessary directories."""
    print("\n📁 Creating directories...")
    
    directories = [
        "logs",
        "logs/snapshots", 
        "sample_videos"
    ]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Created: {directory}")

def generate_demo_video():
    """Generate a demo video for testing."""
    print("\n🎬 Generating demo video...")
    
    try:
        # Change to backend directory
        os.chdir("backend")
        
        # Run the demo video generator
        subprocess.run([sys.executable, "generate_demo_video.py"], check=True)
        
        # Change back to root
        os.chdir("..")
        
        print("✅ Demo video generated successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to generate demo video: {e}")
        os.chdir("..")  # Make sure we're back in root
        return False

def print_next_steps():
    """Print next steps for the user."""
    print("\n" + "="*60)
    print("🎉 SETUP COMPLETE!")
    print("="*60)
    
    activate_cmd = get_activate_command()
    
    print("\n📋 Next Steps:")
    print("1. Activate the virtual environment:")
    print(f"   {activate_cmd}")
    
    print("\n2. Run the system:")
    print("   # Option A: Use the startup script")
    print("   python run_system.py")
    print("   ")
    print("   # Option B: Use the batch file (Windows)")
    print("   start_system.bat")
    print("   ")
    print("   # Option C: Manual start")
    print("   cd backend && python main.py")
    print("   cd frontend && streamlit run app.py")
    
    print("\n📚 Documentation:")
    print("   - README.md: Complete setup and usage guide")
    print("   - sample_videos/README.md: Video setup instructions")
    
    print("\n🔧 Troubleshooting:")
    print("   - If you encounter issues, check the README.md")
    print("   - Ensure you have a video file in sample_videos/")
    print("   - The system will auto-detect any video file")
    
    print("\n🚀 Happy Hacking!")

def main():
    """Main setup function."""
    print_banner()
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Create virtual environment
    if not create_virtual_environment():
        sys.exit(1)
    
    # Install requirements
    if not install_requirements():
        sys.exit(1)
    
    # Create directories
    create_directories()
    
    # Generate demo video
    generate_demo_video()
    
    # Print next steps
    print_next_steps()

if __name__ == "__main__":
    main()
