import cv2
import pandas as pd
import os
import sys
import json
from datetime import datetime
from flask import Flask, jsonify, request
from anomaly_detector import AnomalyDetector

# Initialize Flask app
app = Flask(__name__)

# Global variables for video processing
current_video_path = '../sample_videos/test.mp4'
detector = None
log_file = None
processing_active = False

def get_available_videos():
    """Get list of available videos from both sample_videos and UCSD dataset."""
    videos = []
    
    # Check sample_videos directory
    sample_dir = '../sample_videos'
    if os.path.exists(sample_dir):
        for file in os.listdir(sample_dir):
            if file.lower().endswith(('.mp4', '.avi', '.mov', '.mkv')):
                videos.append({
                    'name': file,
                    'path': os.path.join(sample_dir, file),
                    'type': 'sample'
                })
    
    # Check UCSD dataset directory
    ucsd_test_dir = '../datasets/UCSD_Anomaly_Dataset.v1p2/UCSDped1/Test'
    if os.path.exists(ucsd_test_dir):
        for folder in os.listdir(ucsd_test_dir):
            folder_path = os.path.join(ucsd_test_dir, folder)
            if os.path.isdir(folder_path) and folder.startswith('Test'):
                # Look for .avi files in the test folder
                for file in os.listdir(folder_path):
                    if file.lower().endswith('.avi'):
                        videos.append({
                            'name': file,
                            'path': os.path.join(folder_path, file),
                            'type': 'ucsd'
                        })
    
    return videos

def find_video_path(video_name):
    """Find the full path for a given video name."""
    videos = get_available_videos()
    for video in videos:
        if video['name'] == video_name:
            return video['path']
    
    # Also check if it's a UCSD video with full path pattern
    ucsd_pattern = '../datasets/UCSD_Anomaly_Dataset.v1p2/UCSDped1/Test/'
    if video_name.startswith('Test') and video_name.endswith('.avi'):
        potential_path = os.path.join(ucsd_pattern, video_name.replace('.avi', ''), video_name)
        if os.path.exists(potential_path):
            return potential_path
    
    return None

def create_directories():
    """Create necessary directories if they don't exist."""
    directories = ['../logs', '../sample_videos']
    for directory in directories:
        os.makedirs(directory, exist_ok=True)

def initialize_log_file():
    """Initialize the alerts CSV file with headers."""
    log_file = '../logs/alerts.csv'
    if not os.path.exists(log_file):
        df = pd.DataFrame(columns=['timestamp', 'event', 'frame_number', 'confidence'])
        df.to_csv(log_file, index=False)
    return log_file

def log_anomaly(log_file, anomaly):
    """Log an anomaly to the CSV file."""
    df = pd.DataFrame([{
        'timestamp': anomaly['timestamp'],
        'event': anomaly['event'],
        'frame_number': anomaly['frame_number'],
        'confidence': anomaly['confidence']
    }])
    df.to_csv(log_file, mode='a', header=False, index=False)

def save_snapshot(frame, event, timestamp):
    """Save a snapshot of the frame when an anomaly is detected."""
    snapshot_dir = '../logs/snapshots'
    os.makedirs(snapshot_dir, exist_ok=True)
    
    filename = f"{snapshot_dir}/{timestamp.replace(':', '-')}_{event.replace(' ', '_')}.jpg"
    cv2.imwrite(filename, frame)
    return filename

def process_video(video_path, detector, log_file, display_video=True):
    """
    Process a video file for anomaly detection.
    
    Args:
        video_path: Path to the video file
        detector: AnomalyDetector instance
        log_file: Path to the CSV log file
        display_video: Whether to display the video during processing
    """
    # Open video file
    cap = cv2.VideoCapture(video_path)
    
    if not cap.isOpened():
        print(f"Error: Could not open video file {video_path}")
        return
    
    # Get video properties
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    print(f"Processing video: {video_path}")
    print(f"FPS: {fps}, Resolution: {frame_width}x{frame_height}, Total frames: {total_frames}")
    
    frame_number = 0
    anomalies_detected = 0
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        frame_number += 1
        
        # Process frame for anomalies
        results = detector.process_frame(frame, frame_number)
        
        # Log any detected anomalies
        for anomaly in results['anomalies']:
            log_anomaly(log_file, anomaly)
            save_snapshot(frame, anomaly['event'], anomaly['timestamp'])
            anomalies_detected += 1
            
            print(f"Anomaly detected at frame {frame_number}: {anomaly['event']}")
        
        # Display video if requested
        if display_video:
            # Draw detection results on frame
            frame = detector.draw_detections(frame, results)
            
            # Add status text
            status_text = f"Frame: {frame_number}/{total_frames} | Persons: {results['persons_detected']} | Bags: {results['bags_detected']}"
            cv2.putText(frame, status_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            # Show frame
            cv2.imshow('AI Surveillance System', frame)
            
            # Break on 'q' key
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        # Progress update every 100 frames
        if frame_number % 100 == 0:
            progress = (frame_number / total_frames) * 100
            print(f"Progress: {progress:.1f}% | Anomalies detected: {anomalies_detected}")
    
    # Cleanup
    cap.release()
    if display_video:
        cv2.destroyAllWindows()
    
    print(f"Processing complete! Total anomalies detected: {anomalies_detected}")

def main():
    """Main function to run the surveillance system."""
    print("AI Surveillance System - Backend")
    print("=" * 40)
    
    # Create necessary directories
    create_directories()
    
    # Initialize log file
    log_file = initialize_log_file()
    
    # Initialize anomaly detector
    print("Initializing anomaly detector...")
    detector = AnomalyDetector()
    print("Anomaly detector initialized successfully!")
    
    # Check for video file
    video_path = '../sample_videos/test.mp4'
    
    if not os.path.exists(video_path):
        print(f"Warning: Video file {video_path} not found.")
        print("Please place a test video file in the sample_videos directory.")
        print("You can use any MP4 file and rename it to 'test.mp4'")
        
        # Check if there are any video files in the directory
        sample_dir = '../sample_videos'
        if os.path.exists(sample_dir):
            video_files = [f for f in os.listdir(sample_dir) 
                          if f.lower().endswith(('.mp4', '.avi', '.mov', '.mkv'))]
            if video_files:
                video_path = os.path.join(sample_dir, video_files[0])
                print(f"Found video file: {video_path}")
            else:
                print("No video files found in sample_videos directory.")
                return
        else:
            return
    
    # Process video
    try:
        process_video(video_path, detector, log_file, display_video=True)
    except KeyboardInterrupt:
        print("\nProcessing interrupted by user.")
    except Exception as e:
        print(f"Error during processing: {e}")
    
    print(f"Alerts logged to: {log_file}")
    print("Backend processing complete!")

# Flask API Routes
@app.route('/set_video/<video_name>', methods=['POST'])
def set_video(video_name):
    """Set the current video to process."""
    global current_video_path
    
    video_path = find_video_path(video_name)
    if not video_path:
        return jsonify({
            'success': False,
            'message': f'Video {video_name} not found'
        }), 404
    
    if not os.path.exists(video_path):
        return jsonify({
            'success': False,
            'message': f'Video file {video_path} does not exist'
        }), 404
    
    current_video_path = video_path
    return jsonify({
        'success': True,
        'message': f'Video set to {video_name}',
        'path': video_path
    })

@app.route('/list_videos', methods=['GET'])
def list_videos():
    """Get list of all available videos."""
    videos = get_available_videos()
    return jsonify({
        'success': True,
        'videos': videos,
        'count': len(videos)
    })

@app.route('/current_video', methods=['GET'])
def get_current_video():
    """Get the currently selected video."""
    return jsonify({
        'success': True,
        'video': os.path.basename(current_video_path),
        'path': current_video_path
    })

@app.route('/start_processing', methods=['POST'])
def start_processing():
    """Start video processing with the current video."""
    global processing_active, detector, log_file
    
    if processing_active:
        return jsonify({
            'success': False,
            'message': 'Processing is already active'
        }), 400
    
    if not os.path.exists(current_video_path):
        return jsonify({
            'success': False,
            'message': f'Current video {current_video_path} does not exist'
        }), 404
    
    # Initialize if not already done
    if detector is None:
        detector = AnomalyDetector()
    
    if log_file is None:
        log_file = initialize_log_file()
    
    processing_active = True
    
    # Start processing in a separate thread
    import threading
    def process_thread():
        global processing_active
        try:
            process_video(current_video_path, detector, log_file, display_video=True)
        except Exception as e:
            print(f"Processing error: {e}")
        finally:
            processing_active = False
    
    thread = threading.Thread(target=process_thread, daemon=True)
    thread.start()
    
    return jsonify({
        'success': True,
        'message': f'Started processing {os.path.basename(current_video_path)}'
    })

@app.route('/status', methods=['GET'])
def get_status():
    """Get system status."""
    return jsonify({
        'success': True,
        'processing_active': processing_active,
        'current_video': os.path.basename(current_video_path),
        'video_path': current_video_path
    })

def run_api_server():
    """Run the Flask API server."""
    print("Starting AI Surveillance System API Server...")
    print("Available endpoints:")
    print("  GET  /list_videos - List available videos")
    print("  GET  /current_video - Get current video")
    print("  POST /set_video/<name> - Set video to process")
    print("  POST /start_processing - Start processing")
    print("  GET  /status - Get system status")
    print("\nAPI Server running on http://localhost:5000")
    
    app.run(host='0.0.0.0', port=5000, debug=False)

if __name__ == "__main__":
    # Check if we should run API mode or direct processing
    if len(sys.argv) > 1 and sys.argv[1] == 'api':
        run_api_server()
    else:
        main()
