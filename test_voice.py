import logging
from voice_generator import VoiceGenerator

logging.basicConfig(level=logging.INFO)

if __name__ == "__main__":
    vg = VoiceGenerator()
    short_shayari = "मंज़िलें क्या हैं, रास्ता क्या है? हौसला हो तो, फ़ासला क्या है?"
    output_filename = "test_voice_shubh.wav"
    print(f"Generating voice for: {short_shayari}")
    vg.generate(short_shayari, output_filename)
    print(f"Test complete. Audio saved to {output_filename}")
