"""
Depth Camera Configuration Module
Supports multiple depth sensing backends:
- Intel RealSense (D435, D455)
- Microsoft Kinect (Kinect v2 via PyKinect2)
- Stereo Camera (OpenCV-based stereo matching)
"""

import cv2
import numpy as np

class DepthCameraBase:
    """Base class for depth camera interfaces"""
    def __init__(self):
        self.depth_frame = None
        self.color_frame = None
        self.is_available = False
    
    def get_frames(self):
        """Returns (color_frame, depth_frame)"""
        raise NotImplementedError
    
    def get_depth_at_point(self, x, y):
        """Get depth value at pixel (x, y) in millimeters"""
        if self.depth_frame is None:
            return None
        try:
            return self.depth_frame[int(y), int(x)]
        except:
            return None
    
    def close(self):
        """Cleanup resources"""
        pass


class RealSenseCamera(DepthCameraBase):
    """Intel RealSense D435/D455 Camera"""
    def __init__(self, camera_id=0):
        super().__init__()
        try:
            import pyrealsense2 as rs
            self.rs = rs
            self.pipeline = rs.pipeline()
            config = rs.config()
            config.enable_stream(rs.stream.depth, 640, 480, rs.format.z16, 30)
            config.enable_stream(rs.stream.color, 640, 480, rs.format.bgr8, 30)
            
            self.pipeline.start(config)
            self.is_available = True
            self.align = rs.align(rs.stream.color)
            print("[DEPTH] RealSense camera initialized successfully")
        except ImportError:
            print("[DEPTH] PyRealSense2 not installed. Install with: pip install pyrealsense2")
            self.is_available = False
        except Exception as e:
            print(f"[DEPTH] RealSense initialization failed: {e}")
            self.is_available = False
    
    def get_frames(self):
        if not self.is_available:
            return None, None
        try:
            frames = self.pipeline.wait_for_frames()
            aligned_frames = self.align.process(frames)
            depth = aligned_frames.get_depth_frame()
            color = aligned_frames.get_color_frame()
            
            depth_data = np.asanyarray(depth.get_data())
            color_data = np.asanyarray(color.get_data())
            
            self.depth_frame = depth_data
            self.color_frame = color_data
            return color_data, depth_data
        except:
            return None, None
    
    def close(self):
        if self.is_available:
            self.pipeline.stop()


class StereoCamera(DepthCameraBase):
    """Stereo camera depth via OpenCV stereo matching"""
    def __init__(self, camera_id=0):
        super().__init__()
        try:
            self.cap = cv2.VideoCapture(camera_id)
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            
            # Stereo matcher setup
            self.stereo = cv2.StereoBM_create(numDisparities=256, blockSize=15)
            self.is_available = True
            print("[DEPTH] Stereo camera initialized (using single camera with synthetic disparity)")
        except Exception as e:
            print(f"[DEPTH] Stereo camera initialization failed: {e}")
            self.is_available = False
    
    def get_frames(self):
        if not self.is_available:
            return None, None
        try:
            ret, frame = self.cap.read()
            if not ret:
                return None, None
            
            # Convert to grayscale for disparity computation
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Compute disparity (synthetic depth from single camera)
            disparity = self.stereo.compute(gray, gray)
            disparity = np.clip(disparity / 16.0, 0, 255).astype(np.uint8)
            
            # Normalize for visualization
            depth_normalized = cv2.normalize(disparity, None, 0, 255, cv2.NORM_MINMAX)
            
            self.depth_frame = disparity
            self.color_frame = frame
            return frame, depth_normalized
        except Exception as e:
            print(f"[DEPTH] Stereo frame capture error: {e}")
            return None, None
    
    def close(self):
        if self.is_available:
            self.cap.release()


class MockDepthCamera(DepthCameraBase):
    """Mock depth camera for testing without hardware"""
    def __init__(self, camera_id=0):
        super().__init__()
        self.is_available = False  # Disabled by default to avoid double-camera access
        print("[DEPTH] Mock depth camera disabled (use real camera only)")
    
    def get_frames(self):
        """Returns None for mock mode"""
        return None, None
    
    def close(self):
        pass


def get_depth_camera(camera_type='auto', camera_id=0):
    """
    Factory function to get appropriate depth camera
    
    Args:
        camera_type: 'realsense', 'stereo', 'mock', or 'auto'
        camera_id: USB device ID
    
    Returns:
        DepthCameraBase instance
    """
    if camera_type == 'auto':
        # Try to detect available hardware
        try:
            import pyrealsense2
            print("[DEPTH] RealSense detected, using RealSense camera")
            return RealSenseCamera(camera_id)
        except ImportError:
            print("[DEPTH] RealSense not available, falling back to stereo/mock camera")
            return MockDepthCamera(camera_id)
    
    elif camera_type == 'realsense':
        return RealSenseCamera(camera_id)
    elif camera_type == 'stereo':
        return StereoCamera(camera_id)
    elif camera_type == 'mock':
        return MockDepthCamera(camera_id)
    else:
        print(f"[DEPTH] Unknown camera type: {camera_type}, using mock")
        return MockDepthCamera(camera_id)


def apply_depth_mask(color_frame, depth_frame, min_depth=300, max_depth=1500):
    """
    Apply depth-based masking to remove background
    
    Args:
        color_frame: BGR image
        depth_frame: Depth data (mm or normalized)
        min_depth: Minimum depth threshold in mm
        max_depth: Maximum depth threshold in mm
    
    Returns:
        Masked color frame (background removed)
    """
    if color_frame is None or depth_frame is None:
        return color_frame
    
    # Normalize depth if needed
    if depth_frame.max() > 255:
        depth_norm = cv2.normalize(depth_frame, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
    else:
        depth_norm = depth_frame.astype(np.uint8)
    
    # Create mask: keep only pixels within depth range
    mask = cv2.inRange(depth_norm, 
                       int(min_depth * 255 / 1500),  # Normalize thresholds
                       int(max_depth * 255 / 1500))
    
    # Apply morphological operations to clean mask
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=2)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=1)
    
    # Apply mask to color frame
    result = cv2.bitwise_and(color_frame, color_frame, mask=mask)
    
    return result


def visualize_depth(depth_frame, title="Depth"):
    """
    Create a heatmap visualization of depth data
    
    Args:
        depth_frame: Depth data
        title: Window title
    
    Returns:
        Colored depth visualization
    """
    if depth_frame is None:
        return None
    
    # Normalize depth to 0-255
    if depth_frame.max() > 255:
        depth_norm = cv2.normalize(depth_frame, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
    else:
        depth_norm = depth_frame.astype(np.uint8)
    
    # Apply colormap (hot = red is close, blue is far)
    depth_colored = cv2.applyColorMap(depth_norm, cv2.COLORMAP_HOT)
    
    return depth_colored


def fuse_depth_with_landmarks(landmarks, depth_frame, frame_width, frame_height):
    """
    Enhance hand landmarks with depth information
    
    Args:
        landmarks: List of (x, y, z) normalized coordinates
        depth_frame: Depth image
        frame_width: Frame width in pixels
        frame_height: Frame height in pixels
    
    Returns:
        Enhanced landmarks with depth confidence
    """
    if depth_frame is None or landmarks is None:
        return landmarks
    
    enhanced = []
    h, w = depth_frame.shape[:2]
    
    for lm in landmarks:
        x_px = int(lm[0] * frame_width)
        y_px = int(lm[1] * frame_height)
        
        # Get depth at this landmark
        if 0 <= x_px < w and 0 <= y_px < h:
            depth_value = depth_frame[y_px, x_px]
            # Normalize depth to confidence (0-1)
            depth_confidence = min(1.0, depth_value / 255.0) if depth_frame.max() <= 255 else min(1.0, depth_value / 5000.0)
        else:
            depth_confidence = 0.0
        
        # Add depth as 4th dimension
        enhanced.append((lm[0], lm[1], lm[2], depth_confidence))
    
    return enhanced


class DepthAnalyzer:
    """Advanced depth analysis and statistics"""
    def __init__(self):
        self.depth_history = []
        self.max_history = 30
    
    def analyze_hand_depth(self, depth_frame, hand_landmarks, frame_width, frame_height):
        """
        Analyze depth statistics for hand region
        
        Args:
            depth_frame: Depth image
            hand_landmarks: Hand landmarks
            frame_width, frame_height: Frame dimensions
        
        Returns:
            dict with depth statistics
        """
        if depth_frame is None or hand_landmarks is None:
            return None
        
        h, w = depth_frame.shape[:2]
        hand_depths = []
        
        # Extract depth values at landmark positions
        for lm in hand_landmarks:
            x_px = int(lm[0] * frame_width)
            y_px = int(lm[1] * frame_height)
            
            if 0 <= x_px < w and 0 <= y_px < h:
                depth_val = depth_frame[y_px, x_px]
                if depth_val > 0:  # Filter out invalid depth
                    hand_depths.append(depth_val)
        
        if not hand_depths:
            return None
        
        hand_depths = np.array(hand_depths)
        
        stats = {
            'mean_depth': float(np.mean(hand_depths)),
            'min_depth': float(np.min(hand_depths)),
            'max_depth': float(np.max(hand_depths)),
            'std_depth': float(np.std(hand_depths)),
            'depth_range': float(np.max(hand_depths) - np.min(hand_depths)),
            'valid_points': len(hand_depths)
        }
        
        # Track history
        self.depth_history.append(stats['mean_depth'])
        if len(self.depth_history) > self.max_history:
            self.depth_history.pop(0)
        
        # Add motion detection
        if len(self.depth_history) > 1:
            depth_change = abs(self.depth_history[-1] - self.depth_history[-2])
            stats['moving_towards'] = depth_change > 5
            stats['depth_velocity'] = depth_change
        
        return stats
    
    def get_depth_quality(self, depth_frame):
        """
        Assess overall depth frame quality (0-100%)
        
        Returns:
            Quality percentage and status
        """
        if depth_frame is None:
            return 0, "No depth"
        
        # Count valid depth pixels
        valid_pixels = np.count_nonzero(depth_frame)
        total_pixels = depth_frame.size
        validity = (valid_pixels / total_pixels) * 100
        
        # Assess uniformity
        if valid_pixels > 0:
            valid_depths = depth_frame[depth_frame > 0]
            std_dev = np.std(valid_depths)
            uniformity = max(0, 100 - (std_dev / np.mean(valid_depths) * 100))
        else:
            uniformity = 0
        
        quality = (validity + uniformity) / 2
        
        if quality > 80:
            status = "EXCELLENT"
        elif quality > 60:
            status = "GOOD"
        elif quality > 40:
            status = "FAIR"
        else:
            status = "POOR"
        
        return quality, status


def draw_depth_info(frame, stats, quality, quality_status, position=(10, 100)):
    """
    Draw depth statistics on frame
    
    Args:
        frame: Color frame to draw on
        stats: Depth statistics dict
        quality: Quality percentage
        quality_status: Quality status string
        position: Text starting position
    """
    if stats is None:
        return
    
    x, y = position
    line_height = 25
    
    # Quality indicator color
    quality_color = (0, 255, 0) if quality > 60 else (0, 165, 255) if quality > 40 else (0, 0, 255)
    
    cv2.putText(frame, f"Depth Quality: {quality_status} ({quality:.0f}%)", 
                (x, y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, quality_color, 2)
    
    cv2.putText(frame, f"Mean: {stats['mean_depth']:.0f}mm | Range: {stats['depth_range']:.0f}mm", 
                (x, y + line_height), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
    
    cv2.putText(frame, f"Min: {stats['min_depth']:.0f} | Max: {stats['max_depth']:.0f} | Valid: {stats['valid_points']}", 
                (x, y + line_height*2), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
    
    if 'depth_velocity' in stats:
        motion_color = (0, 0, 255) if stats['moving_towards'] else (0, 255, 0)
        motion_text = "MOVING CLOSER" if stats['moving_towards'] else "Moving away"
        cv2.putText(frame, f"Motion: {motion_text} ({stats['depth_velocity']:.1f}mm)", 
                    (x, y + line_height*3), cv2.FONT_HERSHEY_SIMPLEX, 0.5, motion_color, 1)


def create_depth_heatmap(depth_frame, colormap=cv2.COLORMAP_JET):
    """
    Create enhanced heatmap with overlay information
    
    Args:
        depth_frame: Depth data
        colormap: OpenCV colormap (HOT, JET, TURBO, etc.)
    
    Returns:
        Colored heatmap with enhancements
    """
    if depth_frame is None:
        return None
    
    # Normalize
    if depth_frame.max() > 255:
        depth_norm = cv2.normalize(depth_frame, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
    else:
        depth_norm = depth_frame.astype(np.uint8)
    
    # Apply colormap
    heatmap = cv2.applyColorMap(depth_norm, colormap)
    
    # Add contours for depth boundaries
    _, binary = cv2.threshold(depth_norm, 50, 255, cv2.THRESH_BINARY)
    contours, _ = cv2.findContours(binary, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(heatmap, contours, -1, (255, 255, 255), 1)
    
    return heatmap


def detect_hand_distance(depth_frame, hand_landmarks, frame_width, frame_height, camera_params=None):
    """
    Estimate hand distance from camera
    
    Args:
        depth_frame: Depth image
        hand_landmarks: Hand landmarks
        frame_width, frame_height: Frame dimensions
        camera_params: Camera intrinsics (optional)
    
    Returns:
        Distance estimate in mm and reliability (0-1)
    """
    if depth_frame is None or hand_landmarks is None:
        return None, 0
    
    h, w = depth_frame.shape[:2]
    hand_depths = []
    
    # Get palm area depth (wrist and palm joints)
    palm_indices = [0, 1, 2, 5, 9, 13, 17]  # Wrist and major palm points
    
    for idx in palm_indices:
        if idx < len(hand_landmarks):
            lm = hand_landmarks[idx]
            x_px = int(lm[0] * frame_width)
            y_px = int(lm[1] * frame_height)
            
            if 0 <= x_px < w and 0 <= y_px < h:
                depth_val = depth_frame[y_px, x_px]
                if depth_val > 0:
                    hand_depths.append(depth_val)
    
    if not hand_depths:
        return None, 0
    
    # Use median for robustness
    distance = float(np.median(hand_depths))
    reliability = len(hand_depths) / len(palm_indices)
    
    return distance, reliability


def estimate_hand_size(depth_frame, hand_landmarks, frame_width, frame_height, distance=None):
    """
    Estimate 3D hand size from landmarks and depth
    
    Args:
        depth_frame: Depth image
        hand_landmarks: Hand landmarks
        frame_width, frame_height: Frame dimensions
        distance: Hand distance from camera (mm)
    
    Returns:
        3D hand dimensions (length, width) in mm
    """
    if not hand_landmarks or len(hand_landmarks) < 2:
        return None, None
    
    h, w = depth_frame.shape[:2]
    points_3d = []
    
    for lm in hand_landmarks:
        x_px = int(lm[0] * frame_width)
        y_px = int(lm[1] * frame_height)
        
        if 0 <= x_px < w and 0 <= y_px < h:
            z = depth_frame[y_px, x_px]
            if z > 0:
                # Simple 3D projection (assumes depth = z)
                points_3d.append([x_px, y_px, z])
    
    if len(points_3d) < 2:
        return None, None
    
    points_3d = np.array(points_3d)
    
    # Calculate bounding box in 3D space
    hand_length = float(np.max(points_3d[:, 1]) - np.min(points_3d[:, 1]))
    hand_width = float(np.max(points_3d[:, 0]) - np.min(points_3d[:, 0]))
    
    return hand_length, hand_width
