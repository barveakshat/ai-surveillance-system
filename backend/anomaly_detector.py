import cv2
import numpy as np
from ultralytics import YOLO
import time
from datetime import datetime
import os

class AnomalyDetector:
    def __init__(self):
        """Initialize the anomaly detector with background subtractor and YOLO model."""
        # Initialize background subtractor for motion detection
        self.bg_subtractor = cv2.createBackgroundSubtractorMOG2(
            history=500, 
            varThreshold=50, 
            detectShadows=False
        )
        
        # Load YOLOv8n model for object detection
        try:
            self.yolo_model = YOLO('yolov8n.pt')
        except Exception as e:
            print(f"Warning: Could not load YOLO model: {e}")
            print("Running in motion-only mode (no object detection)")
            self.yolo_model = None
        
        # Anomaly detection parameters
        self.motion_threshold = 5000  # Minimum contour area for motion detection
        self.loitering_threshold = 10  # Seconds for loitering detection
        self.unattended_distance = 100  # Pixels for unattended object detection
        
        # Tracking variables
        self.person_positions = {}  # Track person positions over time
        self.bag_positions = {}     # Track bag positions
        self.last_anomaly_time = {}  # Prevent spam alerts
        
        # Restricted zones (example: center of frame)
        self.restricted_zones = [
            {'x': 200, 'y': 150, 'width': 200, 'height': 150, 'name': 'Center Zone'}
        ]
        
    def process_frame(self, frame, frame_number):
        """
        Process a single frame for anomaly detection.
        
        Args:
            frame: Input frame (BGR format)
            frame_number: Current frame number
            
        Returns:
            dict: Anomaly detection results
        """
        anomalies = []
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # Convert frame to grayscale for motion detection
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Apply background subtraction
        fg_mask = self.bg_subtractor.apply(gray)
        
        # Find motion contours
        contours, _ = cv2.findContours(fg_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Check for unusual movement
        large_motion = False
        for contour in contours:
            area = cv2.contourArea(contour)
            if area > self.motion_threshold:
                large_motion = True
                break
        
        if large_motion:
            anomalies.append({
                'anomaly': True,
                'event': 'Unusual Movement',
                'timestamp': timestamp,
                'frame_number': frame_number,
                'confidence': 0.8
            })
        
        # YOLO object detection
        if self.yolo_model is not None:
            results = self.yolo_model(frame, verbose=False)
        else:
            results = []
        
        # Process YOLO results
        persons = []
        bags = []
        
        for result in results:
            boxes = result.boxes
            if boxes is not None:
                for box in boxes:
                    # Get box coordinates
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
                    
                    # Get class and confidence
                    cls = int(box.cls[0].cpu().numpy())
                    conf = float(box.conf[0].cpu().numpy())
                    
                    # Get class name
                    class_name = self.yolo_model.names[cls]
                    
                    # Track persons and bags
                    center_x = (x1 + x2) // 2
                    center_y = (y1 + y2) // 2
                    
                    if class_name == 'person' and conf > 0.5:
                        persons.append({
                            'bbox': (x1, y1, x2, y2),
                            'center': (center_x, center_y),
                            'confidence': conf
                        })
                        self.person_positions[frame_number] = (center_x, center_y)
                    
                    elif class_name in ['backpack', 'handbag', 'suitcase'] and conf > 0.5:
                        bags.append({
                            'bbox': (x1, y1, x2, y2),
                            'center': (center_x, center_y),
                            'confidence': conf
                        })
                        self.bag_positions[frame_number] = (center_x, center_y)
        
        # Check for loitering in restricted zones
        for person in persons:
            center_x, center_y = person['center']
            for zone in self.restricted_zones:
                if (zone['x'] <= center_x <= zone['x'] + zone['width'] and
                    zone['y'] <= center_y <= zone['y'] + zone['height']):
                    
                    # Check if person has been in zone for too long
                    loitering_key = f"loitering_{zone['name']}"
                    if loitering_key not in self.last_anomaly_time:
                        self.last_anomaly_time[loitering_key] = frame_number
                    elif frame_number - self.last_anomaly_time[loitering_key] > 300:  # ~10 seconds at 30fps
                        anomalies.append({
                            'anomaly': True,
                            'event': f'Loitering in {zone["name"]}',
                            'timestamp': timestamp,
                            'frame_number': frame_number,
                            'confidence': 0.9
                        })
                        self.last_anomaly_time[loitering_key] = frame_number
        
        # Check for unattended objects
        for bag in bags:
            bag_center = bag['center']
            person_nearby = False
            
            for person in persons:
                person_center = person['center']
                distance = np.sqrt((bag_center[0] - person_center[0])**2 + 
                                 (bag_center[1] - person_center[1])**2)
                
                if distance < self.unattended_distance:
                    person_nearby = True
                    break
            
            if not person_nearby:
                unattended_key = f"unattended_{bag_center}"
                if unattended_key not in self.last_anomaly_time:
                    self.last_anomaly_time[unattended_key] = frame_number
                elif frame_number - self.last_anomaly_time[unattended_key] > 150:  # ~5 seconds
                    anomalies.append({
                        'anomaly': True,
                        'event': 'Unattended Object Detected',
                        'timestamp': timestamp,
                        'frame_number': frame_number,
                        'confidence': 0.7
                    })
                    self.last_anomaly_time[unattended_key] = frame_number
        
        # Clean up old tracking data
        if frame_number % 300 == 0:  # Every 10 seconds
            self._cleanup_old_data(frame_number)
        
        return {
            'anomalies': anomalies,
            'persons_detected': len(persons),
            'bags_detected': len(bags),
            'motion_detected': large_motion
        }
    
    def _cleanup_old_data(self, current_frame):
        """Clean up old tracking data to prevent memory issues."""
        frames_to_keep = 900  # Keep last 30 seconds at 30fps
        
        # Clean person positions
        keys_to_remove = [k for k in self.person_positions.keys() 
                         if current_frame - k > frames_to_keep]
        for key in keys_to_remove:
            del self.person_positions[key]
        
        # Clean bag positions
        keys_to_remove = [k for k in self.bag_positions.keys() 
                         if current_frame - k > frames_to_keep]
        for key in keys_to_remove:
            del self.bag_positions[key]
        
        # Clean anomaly timestamps
        keys_to_remove = [k for k in self.last_anomaly_time.keys() 
                         if current_frame - self.last_anomaly_time[k] > frames_to_keep]
        for key in keys_to_remove:
            del self.last_anomaly_time[key]
    
    def draw_detections(self, frame, results):
        """Draw detection results on frame for visualization."""
        # Draw restricted zones
        for zone in self.restricted_zones:
            cv2.rectangle(frame, 
                         (zone['x'], zone['y']), 
                         (zone['x'] + zone['width'], zone['y'] + zone['height']),
                         (0, 255, 255), 2)
            cv2.putText(frame, zone['name'], 
                       (zone['x'], zone['y'] - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 2)
        
        return frame
