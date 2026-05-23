"""AI Judge System — Vision Tests"""
import asyncio, sys
sys.path.insert(0, '/home/claude/AI_Judge_System')

def run(c): return asyncio.get_event_loop().run_until_complete(c)

def test_image_analyzer():
    from vision.image_analysis import ImageAnalyzer
    ia = ImageAnalyzer()
    result = run(ia.analyze(b"fake_image_data", context="Test"))
    assert result.confidence > 0
    print("✓ ImageAnalyzer test o'tdi")

def test_object_detector():
    from vision.object_detection import ObjectDetector
    od = ObjectDetector()
    result = run(od.detect(b"fake_frame"))
    assert result.confidence >= 0
    print("✓ ObjectDetector test o'tdi")

def test_face_detector():
    from vision.face_detector import FaceDetector
    fd = FaceDetector()
    faces = run(fd.detect(b"fake_image"))
    assert isinstance(faces, list)
    print("✓ FaceDetector test o'tdi")

def test_fingerprint():
    from vision.fingerprint_detector import FingerprintDetector
    fp = FingerprintDetector()
    result = run(fp.analyze(b"fake_fingerprint"))
    assert result.quality > 0
    print("✓ FingerprintDetector test o'tdi")

if __name__ == "__main__":
    print("\n=== Vision Tests ===\n")
    for t in [test_image_analyzer, test_object_detector, test_face_detector, test_fingerprint]:
        try: t()
        except Exception as e: print(f"✗ {t.__name__}: {e}")
