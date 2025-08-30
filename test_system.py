#!/usr/bin/env python3
"""
Test script for AI Surveillance System
Tests basic functionality without starting the full dashboard
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test if all required modules can be imported"""
    print("🧪 Testing module imports...")
    
    try:
        from src.detection.object_detector import ObjectDetector
        print("✅ ObjectDetector imported successfully")
    except Exception as e:
        print(f"❌ Failed to import ObjectDetector: {e}")
        return False
    
    try:
        from src.detection.tracker import ObjectTracker
        print("✅ ObjectTracker imported successfully")
    except Exception as e:
        print(f"❌ Failed to import ObjectTracker: {e}")
        return False
    
    try:
        from src.utils.video_utils import VideoStream
        print("✅ VideoStream imported successfully")
    except Exception as e:
        print(f"❌ Failed to import VideoStream: {e}")
        return False
    
    try:
        from src.utils.dataset_loader import AvenueDataset
        print("✅ AvenueDataset imported successfully")
    except Exception as e:
        print(f"❌ Failed to import AvenueDataset: {e}")
        return False
    
    return True

def test_object_detector():
    """Test object detector initialization"""
    print("\n🧪 Testing ObjectDetector...")
    
    try:
        from src.detection.object_detector import ObjectDetector
        detector = ObjectDetector(model_path="yolov8n.pt", conf_threshold=0.5)
        print("✅ ObjectDetector initialized successfully")
        return True
    except Exception as e:
        print(f"❌ ObjectDetector test failed: {e}")
        return False

def test_tracker():
    """Test object tracker"""
    print("\n🧪 Testing ObjectTracker...")
    
    try:
        from src.detection.tracker import ObjectTracker
        tracker = ObjectTracker()
        
        # Test basic functionality
        test_detections = [
            {'bbox': [100, 100, 200, 200], 'class_name': 'person', 'confidence': 0.9},
            {'bbox': [300, 300, 400, 400], 'class_name': 'car', 'confidence': 0.8}
        ]
        
        tracks = tracker.update(test_detections)
        print(f"✅ Tracker processed {len(tracks)} objects")
        
        # Test get_tracks method
        current_tracks = tracker.get_tracks()
        track_count = tracker.get_track_count()
        print(f"✅ Current tracks: {track_count}")
        
        return True
    except Exception as e:
        print(f"❌ Tracker test failed: {e}")
        return False

def test_video_stream():
    """Test video stream initialization"""
    print("\n🧪 Testing VideoStream...")
    
    try:
        from src.utils.video_utils import VideoStream
        stream = VideoStream(source=0, use_dataset=False)
        print("✅ VideoStream initialized successfully")
        
        # Test webcam mode
        try:
            stream.start()
            print("✅ VideoStream started successfully")
            stream.release()
            print("✅ VideoStream released successfully")
        except Exception as e:
            print(f"⚠️ VideoStream start/release test failed (expected on headless systems): {e}")
        
        return True
    except Exception as e:
        print(f"❌ VideoStream test failed: {e}")
        return False

def test_dataset_loader():
    """Test dataset loader"""
    print("\n🧪 Testing AvenueDataset...")
    
    try:
        from src.utils.dataset_loader import AvenueDataset
        dataset = AvenueDataset()
        
        print(f"✅ Dataset initialized with {len(dataset.training_videos)} training videos")
        print(f"✅ Dataset initialized with {len(dataset.testing_videos)} testing videos")
        
        # Test video info loading
        if dataset.testing_videos:
            try:
                video_info = dataset.get_video_info(0, 'testing')
                if video_info:
                    print(f"✅ Video info loaded: {video_info['name']}")
                else:
                    print("⚠️ Video info not available (expected if no videos)")
            except Exception as e:
                print(f"⚠️ Video info test failed: {e}")
        
        return True
    except Exception as e:
        print(f"❌ Dataset test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 AI Surveillance System - Component Tests")
    print("=" * 50)
    
    tests = [
        test_imports,
        test_object_detector,
        test_tracker,
        test_video_stream,
        test_dataset_loader
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! System is ready to run.")
        return True
    else:
        print("⚠️ Some tests failed. Check the errors above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
