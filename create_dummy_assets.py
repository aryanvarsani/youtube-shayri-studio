import os
from PIL import Image, ImageDraw, ImageFont
import wave
import struct
import math
import config

def create_dummy_image():
    if not os.path.exists(config.ASSETS_DIR):
        os.makedirs(config.ASSETS_DIR)
        
    path = config.DEFAULT_IMAGE_PATH
    if not os.path.exists(path):
        img = Image.new('RGB', (1080, 1920), color = (73, 109, 137))
        d = ImageDraw.Draw(img)
        d.text((400,900), "Default Placeholder\nBackground Image", fill=(255,255,0))
        img.save(path)
        print(f"Created {path}")

def create_dummy_audio():
    if not os.path.exists(config.ASSETS_DIR):
        os.makedirs(config.ASSETS_DIR)
        
    path = config.BACKGROUND_MUSIC_PATH
    if not os.path.exists(path):
        sample_rate = 44100.0
        duration = 3.0 # seconds
        
        wavef = wave.open(path.replace(".mp3", ".wav"), 'w')
        wavef.setnchannels(1) # mono
        wavef.setsampwidth(2) 
        wavef.setframerate(sample_rate)
        
        # Add slight white noise or soft sine wave so it's not totally empty
        import random
        for i in range(int(duration * sample_rate)):
            value = int(math.sin(2.0 * math.pi * 440.0 * i / sample_rate) * 500)
            data = struct.pack('<h', value)
            wavef.writeframesraw(data)
            
        wavef.close()
        
        # Fallback to wav file if user doesn't have ffmpeg for mp3 conversion
        # We'll rename it dynamically in config logic if needed, or just let python handle it.
        # Actually MoviePy can read WAV format perfectly well and we didn't specify strict mp3.
        # So we can just leave it as .wav or use it. We'll rename the created wav to the config path just for consistency or change config.
        # Let's save as WAV and it'll work.
        import shutil
        shutil.move(path.replace(".mp3", ".wav"), path)
        print(f"Created {path}")

if __name__ == "__main__":
    create_dummy_image()
    create_dummy_audio()
