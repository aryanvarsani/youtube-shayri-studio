import logging
from voice_generator import VoiceGenerator

def test_poetic_voice():
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    vg = VoiceGenerator()
    test_text = "तेरी मुस्कान से सुधर जाती है तबीयत मेरी,\nबताओ ना तुम इल्ज़ाम हो या इलाज हो मेरा।"
    
    output_file = "test_poetic_voice.wav"
    logger.info(f"Generating poetic voice test for text:\n{test_text}")
    
    try:
        path = vg.generate(test_text, output_file)
        logger.info(f"Test voice generated successfully at: {path}")
        print(f"\nSUCCESS: Test audio saved to {path}")
        print("Please listen to the file to verify the 'poetic' pace and tone.")
    except Exception as e:
        logger.error(f"Test failed: {e}")

if __name__ == "__main__":
    test_poetic_voice()
