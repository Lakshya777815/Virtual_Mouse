import cv2
import mediapipe as mp
import pyautogui
import numpy as np
import time
import math
from typing import Tuple, List

class VirtualMouse:
    """
    A professional-grade Virtual Mouse system using Computer Vision.
    Features: LERP smoothing, gesture-based interactions, and frame-clamping for edge reachability.
    """
    def __init__(self, cam_id: int = 0, smoothening: int = 7):
        # 1. Performance & Safety Initialization
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0  # Reduce PyAutoGUI internal delay for responsiveness
        
        # 2. MediaPipe Hand Tracking Setup
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7
        )
        self.mp_draw = mp.solutions.drawing_utils
        
        # 3. Resolution & Scaling Configuration
        self.w_cam, self.h_cam = 640, 480
        self.w_scr, self.h_scr = pyautogui.size()
        
        # Clamping Zone (Bounding Box) to ensure easy edge reachability
        self.frame_reduction = 100 
        
        # 4. Smoothing Parameters (LERP)
        self.smoothening = smoothening
        self.ploc_x, self.ploc_y = 0, 0
        self.cloc_x, self.cloc_y = 0, 0
        
        # 5. Gesture Constants
        self.click_threshold = 30
        
        # Camera Capture Setup
        self.cap = cv2.VideoCapture(cam_id)
        self.cap.set(3, self.w_cam)
        self.cap.set(4, self.h_cam)

    def _get_distance(self, p1: int, p2: int, landmarks, w: int, h: int) -> Tuple[float, int, int]:
        """Calculates Euclidean distance between two landmarks and returns the midpoint."""
        x1, y1 = int(landmarks[p1].x * w), int(landmarks[p1].y * h)
        x2, y2 = int(landmarks[p2].x * w), int(landmarks[p2].y * h)
        cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
        distance = math.hypot(x2 - x1, y2 - y1)
        return distance, cx, cy

    def _is_finger_up(self, landmarks) -> List[int]:
        """Determines finger extension states. Index Tip=8, PIP=6; Middle Tip=12, PIP=10, etc."""
        fingers = []
        # Thumb: Horizontal comparison (assuming right hand/mirrored view)
        if landmarks[4].x < landmarks[3].x:
            fingers.append(1)
        else:
            fingers.append(0)
            
        # Fingers: Index, Middle, Ring, Pinky
        tip_ids = [8, 12, 16, 20]
        for tip in tip_ids:
            if landmarks[tip].y < landmarks[tip - 2].y: # Tip is above PIP joint
                fingers.append(1)
            else:
                fingers.append(0)
        return fingers

    def run(self):
        """Main execution loop for hand tracking and cursor control."""
        print(f"Virtual Mouse Active. Resolution: {self.w_scr}x{self.h_scr}. Press 'q' to quit.")
        prev_time = 0
        
        while self.cap.isOpened():
            success, img = self.cap.read()
            if not success:
                break
            
            # Flip frame for mirror effect
            img = cv2.flip(img, 1)
            img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            results = self.hands.process(img_rgb)
            
            current_mode = "STANDBY"
            
            if results.multi_hand_landmarks:
                for hand_lms in results.multi_hand_landmarks:
                    # Draw visual landmarks
                    self.mp_draw.draw_landmarks(img, hand_lms, self.mp_hands.HAND_CONNECTIONS)
                    
                    lms = hand_lms.landmark
                    fingers = self._is_finger_up(lms)
                    
                    # 1. Target Coordinate Extraction (Index Tip)
                    x1, y1 = lms[8].x * self.w_cam, lms[8].y * self.h_cam
                    
                    # 2. Frame Clamping & Coordinate Mapping
                    # Map the raw camera coords to the full screen resolution within the clamping box
                    target_x = np.interp(x1, (self.frame_reduction, self.w_cam - self.frame_reduction), (0, self.w_scr))
                    target_y = np.interp(y1, (self.frame_reduction, self.h_cam - self.frame_reduction), (0, self.h_scr))
                    
                    # 3. LERP Smoothing (Linear Interpolation)
                    # Current = Previous + (Target - Previous) / SmoothingFactor
                    self.cloc_x = self.ploc_x + (target_x - self.ploc_x) / self.smoothening
                    self.cloc_y = self.ploc_y + (target_y - self.ploc_y) / self.smoothening
                    
                    # 4. Mode: Moving (Index up, Middle down)
                    if fingers[1] == 1 and fingers[2] == 0:
                        pyautogui.moveTo(self.cloc_x, self.cloc_y)
                        cv2.circle(img, (int(x1), int(y1)), 10, (255, 0, 255), cv2.FILLED)
                        current_mode = "MOVING"
                    
                    # 5. Gesture: Left Click (Index + Thumb Pinch)
                    dist_l, cx, cy = self._get_distance(4, 8, lms, self.w_cam, self.h_cam)
                    if dist_l < self.click_threshold:
                        cv2.circle(img, (cx, cy), 15, (0, 255, 0), cv2.FILLED)
                        pyautogui.click()
                        current_mode = "LEFT CLICK"
                        time.sleep(0.15) # Prevention of double-triggering
                        
                    # 6. Gesture: Right Click (Middle + Thumb Pinch)
                    dist_r, cx, cy = self._get_distance(4, 12, lms, self.w_cam, self.h_cam)
                    if dist_r < self.click_threshold:
                        cv2.circle(img, (cx, cy), 15, (0, 0, 255), cv2.FILLED)
                        pyautogui.click(button='right')
                        current_mode = "RIGHT CLICK"
                        time.sleep(0.15)

                    # Update previous location for next frame LERP calculation
                    self.ploc_x, self.ploc_y = self.cloc_x, self.cloc_y

            # Performance Metrics & UI
            curr_time = time.time()
            fps = 1 / (curr_time - prev_time)
            prev_time = curr_time
            
            cv2.rectangle(img, (self.frame_reduction, self.frame_reduction), 
                         (self.w_cam - self.frame_reduction, self.h_cam - self.frame_reduction), 
                         (255, 0, 255), 2)
            cv2.putText(img, f'FPS: {int(fps)}', (20, 40), cv2.FONT_HERSHEY_DUPLEX, 0.7, (255, 0, 0), 1)
            cv2.putText(img, f'MODE: {current_mode}', (20, 80), cv2.FONT_HERSHEY_DUPLEX, 0.7, (0, 255, 255), 2)

            cv2.imshow("AI Virtual Mouse - Senior Edition", img)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
                
        self.cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    # Optimal smoothening factor is usually between 5-10
    mouse = VirtualMouse(smoothening=7)
    mouse.run()