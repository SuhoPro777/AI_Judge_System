"""AI Judge System — Audio Tests"""
import asyncio, sys
sys.path.insert(0, '/home/claude/AI_Judge_System')

def run(c): return asyncio.get_event_loop().run_until_complete(c)

def test_speech_analysis():
    from audio.speech_analysis import SpeechAnalyzer
    sa = SpeechAnalyzer()
    result = run(sa.analyze(b"fake_audio", transcript="Salom, bu test"))
    assert result.confidence > 0
    print("✓ SpeechAnalyzer test o'tdi")

def test_keyword_detector():
    from audio.keyword_detector import KeywordDetector
    kd = KeywordDetector()
    result = kd.detect_in_text("Bu faylda o'g'irlik va firibgarlik haqida ma'lumot bor")
    assert len(result.matches) > 0
    print("✓ KeywordDetector test o'tdi")

def test_audio_cleaner():
    from audio.audio_cleaner import AudioCleaner
    ac = AudioCleaner()
    result = run(ac.clean(b"fake_audio_data"))
    assert result.improved
    print("✓ AudioCleaner test o'tdi")

if __name__ == "__main__":
    print("\n=== Audio Tests ===\n")
    for t in [test_speech_analysis, test_keyword_detector, test_audio_cleaner]:
        try: t()
        except Exception as e: print(f"✗ {t.__name__}: {e}")
