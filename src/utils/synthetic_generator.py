"""
Synthetic Video Generator using GANs for Edge Case Scenarios
This module provides basic synthetic video generation capabilities for testing
rare surveillance scenarios that are difficult to capture in real-world data.
"""

import numpy as np
import cv2
import random
from typing import Tuple, List, Optional
import os

class SyntheticVideoGenerator:
    """
    Basic synthetic video generator for creating edge case scenarios
    Note: This is a simplified implementation. For production use,
    consider using advanced GAN models like StyleGAN or similar.
    """
    
    def __init__(self, output_dir: str = "data/synthetic"):
        self.output_dir = output_dir
        self.frame_width = 640
        self.frame_height = 480
        self.fps = 30
        
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        
        # Define colors for different objects
        self.colors = {
            'person': (0, 255, 0),      # Green
            'suitcase': (255, 0, 0),    # Blue
            'backpack': (0, 0, 255),    # Red
            'background': (128, 128, 128) # Gray
        }
        
    def generate_background(self) -> np.ndarray:
        """Generate a synthetic background"""
        # Create a simple indoor background
        background = np.ones((self.frame_height, self.frame_width, 3), dtype=np.uint8) * 128
        
        # Add some texture (walls, floor)
        for i in range(0, self.frame_width, 50):
            cv2.line(background, (i, 0), (i, self.frame_height), (100, 100, 100), 1)
        
        for i in range(0, self.frame_height, 50):
            cv2.line(background, (0, i), (self.frame_width, i), (100, 100, 100), 1)
            
        return background
    
    def draw_person(self, frame: np.ndarray, position: Tuple[int, int], size: int = 40) -> np.ndarray:
        """Draw a simple person representation"""
        x, y = position
        
        # Draw body (rectangle)
        cv2.rectangle(frame, (x-size//2, y-size//2), (x+size//2, y+size//2), self.colors['person'], -1)
        
        # Draw head (circle)
        cv2.circle(frame, (x, y-size//2-10), 15, self.colors['person'], -1)
        
        # Draw arms
        cv2.line(frame, (x-size//2, y), (x-size//2-20, y-20), self.colors['person'], 3)
        cv2.line(frame, (x+size//2, y), (x+size//2+20, y-20), self.colors['person'], 3)
        
        return frame
    
    def draw_object(self, frame: np.ndarray, position: Tuple[int, int], obj_type: str, size: int = 30) -> np.ndarray:
        """Draw a simple object representation"""
        x, y = position
        color = self.colors.get(obj_type, (255, 255, 255))
        
        if obj_type == 'suitcase':
            # Draw suitcase (rectangle)
            cv2.rectangle(frame, (x-size//2, y-size//2), (x+size//2, y+size//2), color, -1)
            # Add handle
            cv2.rectangle(frame, (x-5, y-size//2-10), (x+5, y-size//2), color, -1)
        elif obj_type == 'backpack':
            # Draw backpack (rounded rectangle approximation)
            cv2.rectangle(frame, (x-size//2, y-size//2), (x+size//2, y+size//2), color, -1)
            # Add straps
            cv2.line(frame, (x-size//2, y-size//2), (x-size//2-10, y-size//2-20), color, 2)
            cv2.line(frame, (x+size//2, y-size//2), (x+size//2+10, y-size//2-20), color, 2)
        
        return frame
    
    def generate_loitering_scenario(self, duration: int = 10) -> str:
        """
        Generate synthetic video showing loitering behavior
        Person stays in a small area for extended period
        """
        output_path = os.path.join(self.output_dir, "loitering_scenario.avi")
        fourcc = cv2.VideoWriter_fourcc(*'XVID')
        out = cv2.VideoWriter(output_path, fourcc, self.fps, (self.frame_width, self.frame_height))
        
        # Person starting position
        person_x, person_y = self.frame_width // 2, self.frame_height // 2
        loitering_area = 50  # Small area for loitering
        
        for frame_num in range(duration * self.fps):
            # Generate background
            frame = self.generate_background()
            
            # Add small random movement within loitering area
            person_x += random.randint(-5, 5)
            person_y += random.randint(-5, 5)
            
            # Keep person within loitering area
            person_x = max(loitering_area, min(self.frame_width - loitering_area, person_x))
            person_y = max(loitering_area, min(self.frame_height - loitering_area, person_y))
            
            # Draw person
            frame = self.draw_person(frame, (person_x, person_y))
            
            # Add timestamp
            cv2.putText(frame, f"Frame: {frame_num}", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.putText(frame, "Loitering Scenario", (10, 60), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            out.write(frame)
        
        out.release()
        return output_path
    
    def generate_abandonment_scenario(self, duration: int = 15) -> str:
        """
        Generate synthetic video showing object abandonment
        Person leaves object and doesn't return
        """
        output_path = os.path.join(self.output_dir, "abandonment_scenario.avi")
        fourcc = cv2.VideoWriter_fourcc(*'XVID')
        out = cv2.VideoWriter(output_path, fourcc, self.fps, (self.frame_width, self.frame_height))
        
        # Initial positions
        person_x, person_y = 100, self.frame_height // 2
        object_x, object_y = 200, self.frame_height // 2
        object_type = random.choice(['suitcase', 'backpack'])
        
        abandonment_frame = self.fps * 5  # Abandon object after 5 seconds
        
        for frame_num in range(duration * self.fps):
            frame = self.generate_background()
            
            if frame_num < abandonment_frame:
                # Person approaches object
                person_x += 2
                if person_x > object_x - 50:
                    person_x = object_x - 50
            else:
                # Person leaves (abandons object)
                person_x += 3
                if person_x > self.frame_width + 100:
                    person_x = self.frame_width + 100
            
            # Draw person
            frame = self.draw_person(frame, (person_x, person_y))
            
            # Draw abandoned object
            frame = self.draw_object(frame, (object_x, object_y), object_type)
            
            # Add timestamp and scenario info
            cv2.putText(frame, f"Frame: {frame_num}", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.putText(frame, "Abandonment Scenario", (10, 60), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            if frame_num >= abandonment_frame:
                cv2.putText(frame, "OBJECT ABANDONED", (10, 90), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            
            out.write(frame)
        
        out.release()
        return output_path
    
    def generate_unusual_movement_scenario(self, duration: int = 8) -> str:
        """
        Generate synthetic video showing unusual movement
        Person moves very quickly across the scene
        """
        output_path = os.path.join(self.output_dir, "unusual_movement_scenario.avi")
        fourcc = cv2.VideoWriter_fourcc(*'XVID')
        out = cv2.VideoWriter(output_path, fourcc, self.fps, (self.frame_width, self.frame_height))
        
        # Person starting position
        person_x, person_y = 50, self.frame_height // 2
        
        for frame_num in range(duration * self.fps):
            frame = self.generate_background()
            
            # Rapid movement across screen
            person_x += 15  # Fast movement
            
            # Draw person
            frame = self.draw_person(frame, (person_x, person_y))
            
            # Add movement trail
            for i in range(1, 6):
                trail_x = person_x - (i * 15)
                if trail_x > 0:
                    cv2.circle(frame, (trail_x, person_y), 5, (255, 255, 0), -1)
            
            # Add timestamp and scenario info
            cv2.putText(frame, f"Frame: {frame_num}", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.putText(frame, "Unusual Movement Scenario", (10, 60), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.putText(frame, "FAST MOVEMENT", (10, 90), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
            
            out.write(frame)
        
        out.release()
        return output_path
    
    def generate_mixed_scenario(self, duration: int = 20) -> str:
        """
        Generate synthetic video with multiple scenarios
        Combines loitering, abandonment, and unusual movement
        """
        output_path = os.path.join(self.output_dir, "mixed_scenario.avi")
        fourcc = cv2.VideoWriter_fourcc(*'XVID')
        out = cv2.VideoWriter(output_path, fourcc, self.fps, (self.frame_width, self.frame_height))
        
        # Multiple objects and people
        person1_x, person1_y = 100, 150  # Loitering person
        person2_x, person2_y = 400, 300  # Fast moving person
        object_x, object_y = 300, 200    # Abandoned object
        
        abandonment_frame = self.fps * 8
        fast_movement_start = self.fps * 12
        
        for frame_num in range(duration * self.fps):
            frame = self.generate_background()
            
            # Person 1: Loitering behavior
            person1_x += random.randint(-3, 3)
            person1_y += random.randint(-3, 3)
            person1_x = max(50, min(200, person1_x))
            person1_y = max(100, min(200, person1_y))
            
            # Person 2: Fast movement
            if frame_num >= fast_movement_start:
                person2_x += 20
                if person2_x > self.frame_width + 100:
                    person2_x = -100
            
            # Draw people
            frame = self.draw_person(frame, (person1_x, person1_y))
            frame = self.draw_person(frame, (person2_x, person2_y))
            
            # Draw abandoned object after abandonment frame
            if frame_num >= abandonment_frame:
                frame = self.draw_object(frame, (object_x, object_y), 'suitcase')
            
            # Add scenario information
            cv2.putText(frame, f"Frame: {frame_num}", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.putText(frame, "Mixed Scenario", (10, 60), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            if frame_num >= abandonment_frame:
                cv2.putText(frame, "OBJECT ABANDONED", (10, 90), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            
            if frame_num >= fast_movement_start:
                cv2.putText(frame, "FAST MOVEMENT", (10, 120), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
            
            out.write(frame)
        
        out.release()
        return output_path
    
    def generate_all_scenarios(self) -> List[str]:
        """Generate all synthetic scenarios"""
        print("🎬 Generating synthetic video scenarios...")
        
        scenarios = []
        
        # Generate individual scenarios
        scenarios.append(self.generate_loitering_scenario())
        print(f"✅ Loitering scenario: {scenarios[-1]}")
        
        scenarios.append(self.generate_abandonment_scenario())
        print(f"✅ Abandonment scenario: {scenarios[-1]}")
        
        scenarios.append(self.generate_unusual_movement_scenario())
        print(f"✅ Unusual movement scenario: {scenarios[-1]}")
        
        scenarios.append(self.generate_mixed_scenario())
        print(f"✅ Mixed scenario: {scenarios[-1]}")
        
        print(f"🎉 Generated {len(scenarios)} synthetic video scenarios")
        return scenarios

# Example usage
if __name__ == "__main__":
    generator = SyntheticVideoGenerator()
    videos = generator.generate_all_scenarios()
    
    print("\n📁 Generated videos:")
    for video in videos:
        print(f"  - {video}")
