"""
Demo Video Generator for AI Surveillance System
Creates a synthetic video with people and objects for testing
"""

import cv2
import numpy as np
import os
from datetime import datetime

def create_demo_video(output_path="demo_video.mp4", duration=30, fps=30):
    """
    Create a demo video with synthetic people and objects.
    
    Args:
        output_path: Path to save the video
        duration: Video duration in seconds
        fps: Frames per second
    """
    print(f"Creating demo video: {output_path}")
    print(f"Duration: {duration}s, FPS: {fps}")
    
    # Video parameters
    width, height = 640, 480
    total_frames = duration * fps
    
    # Determine video format and codec
    if output_path.lower().endswith('.avi'):
        fourcc = cv2.VideoWriter_fourcc(*'XVID')
    else:
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    
    # Create background
    background = np.ones((height, width, 3), dtype=np.uint8) * 200
    
    # Add some static elements
    cv2.rectangle(background, (50, 50), (150, 150), (100, 100, 100), -1)  # Building
    cv2.rectangle(background, (400, 300), (550, 400), (80, 80, 80), -1)   # Another building
    
    # Person and object positions
    person_pos = [width//2, height//2]
    bag_pos = [width//2 + 100, height//2]
    
    # Movement patterns
    person_movement = np.array([2, 1])  # Pixels per frame
    bag_movement = np.array([0, 0])     # Stationary bag
    
    print("Generating frames...")
    
    for frame_num in range(total_frames):
        # Create frame
        frame = background.copy()
        
        # Update positions
        if frame_num < total_frames // 3:
            # Person walking normally
            person_pos[0] += person_movement[0]
            person_pos[1] += person_movement[1]
            
            # Bounce off edges
            if person_pos[0] < 50 or person_pos[0] > width - 50:
                person_movement[0] *= -1
            if person_pos[1] < 50 or person_pos[1] > height - 50:
                person_movement[1] *= -1
                
        elif frame_num < 2 * total_frames // 3:
            # Person loitering (standing still)
            pass
            
        else:
            # Person leaves, bag remains (unattended object)
            person_pos[0] += person_movement[0] * 2
            person_pos[1] += person_movement[1] * 2
            
            # Keep person in frame for a bit
            if person_pos[0] > width + 100:
                person_pos[0] = -50
        
        # Draw person (simple stick figure)
        person_x, person_y = int(person_pos[0]), int(person_pos[1])
        
        # Head
        cv2.circle(frame, (person_x, person_y - 20), 15, (0, 0, 255), -1)
        
        # Body
        cv2.line(frame, (person_x, person_y - 5), (person_x, person_y + 20), (0, 0, 255), 3)
        
        # Arms
        cv2.line(frame, (person_x - 15, person_y), (person_x + 15, person_y), (0, 0, 255), 3)
        
        # Legs
        cv2.line(frame, (person_x, person_y + 20), (person_x - 10, person_y + 40), (0, 0, 255), 3)
        cv2.line(frame, (person_x, person_y + 20), (person_x + 10, person_y + 40), (0, 0, 255), 3)
        
        # Draw bag (rectangle)
        bag_x, bag_y = int(bag_pos[0]), int(bag_pos[1])
        cv2.rectangle(frame, (bag_x - 20, bag_y - 15), (bag_x + 20, bag_y + 15), (0, 255, 0), -1)
        cv2.rectangle(frame, (bag_x - 20, bag_y - 15), (bag_x + 20, bag_y + 15), (0, 100, 0), 2)
        
        # Add some motion blur effect
        if frame_num > 0 and frame_num < total_frames // 3:
            # Add motion lines
            for i in range(5):
                offset = i * 2
                cv2.line(frame, 
                         (person_x - offset, person_y - offset), 
                         (person_x + offset, person_y + offset), 
                         (0, 0, 255, 50), 1)
        
        # Add timestamp
        timestamp = datetime.now().strftime("%H:%M:%S")
        cv2.putText(frame, f"Demo Video - Frame {frame_num}", (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(frame, timestamp, (10, height - 20), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # Add restricted zone indicator
        cv2.rectangle(frame, (200, 150), (400, 300), (0, 255, 255), 2)
        cv2.putText(frame, "Restricted Zone", (200, 140), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
        
        # Write frame
        out.write(frame)
        
        # Progress indicator
        if frame_num % fps == 0:
            progress = (frame_num / total_frames) * 100
            print(f"Progress: {progress:.1f}%")
    
    # Release video writer
    out.release()
    
    print(f"Demo video created successfully: {output_path}")
    print(f"File size: {os.path.getsize(output_path) / 1024 / 1024:.1f} MB")
    
    return output_path

def main():
    """Main function to generate demo video."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Generate demo videos for AI Surveillance System')
    parser.add_argument('--output', '-o', default='../sample_videos/demo_video.mp4', 
                       help='Output video path')
    parser.add_argument('--duration', '-d', type=int, default=30,
                       help='Video duration in seconds')
    parser.add_argument('--fps', '-f', type=int, default=30,
                       help='Frames per second')
    
    args = parser.parse_args()
    
    print("AI Surveillance System - Demo Video Generator")
    print("=" * 50)
    
    # Create output directory if it doesn't exist
    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    
    try:
        create_demo_video(args.output, duration=args.duration, fps=args.fps)
        print(f"\n✅ Demo video created: {args.output}")
        print("You can now run the surveillance system with this video!")
        
    except Exception as e:
        print(f"❌ Error creating demo video: {e}")

if __name__ == "__main__":
    main()
