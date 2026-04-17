import os
import requests
import base64
import logging
import time
from typing import List
from moviepy.editor import concatenate_audioclips, AudioFileClip, AudioClip
import config

logger = logging.getLogger(__name__)

class VoiceGenerator:
    def __init__(self):
        self.api_key = config.SARVAM_API_KEY
        self.endpoint = "https://api.sarvam.ai/text-to-speech"
        
    def _split_text(self, text: str) -> List[str]:
        """Splits the text into logical sentences or lines for better synthesis."""
        import re
        chunks = re.split(r'[\n।?!]', text)
        return [c.strip() for c in chunks if c.strip()]

    def generate(self, text: str, output_path: str = "output.wav") -> str:
        """
        Synthesizes text to speech using Sarvam API.
        Inserts intentional pauses (0.8s) between lines for emotional storytelling.
        """
        if not self.api_key:
            logger.error("Sarvam API key is missing. Cannot generate voice.")
            raise ValueError("Sarvam API key is missing.")

        chunks = self._split_text(text)
        logger.info(f"Splitting text into {len(chunks)} chunks for storytelling.")
        
        temp_files = []
        headers = {
            "api-subscription-key": self.api_key,
            "Content-Type": "application/json"
        }
        
        try:
            for i, chunk in enumerate(chunks):
                temp_chunk_path = f"tmp_chunk_{i}_{int(time.time())}.wav"
                
                payload = {
                    "inputs": [chunk],
                    "target_language_code": "hi-IN",
                    "speaker": "shubh", 
                    "pace": 0.75,         # slower pace for poetic storytelling
                    "speech_sample_rate": 22050,
                    "enable_preprocessing": True,
                    "model": "bulbul:v3"
                }

                logger.info(f"Synthesizing chunk {i+1}/{len(chunks)}...")
                response = requests.post(self.endpoint, json=payload, headers=headers)
                
                if response.status_code == 200:
                    response_json = response.json()
                    if "audios" in response_json and len(response_json["audios"]) > 0:
                        audio_base64 = response_json["audios"][0]
                        with open(temp_chunk_path, "wb") as f:
                            f.write(base64.b64decode(audio_base64))
                        temp_files.append(temp_chunk_path)
                    else:
                        logger.error(f"Failed to get audio for chunk {i+1}")
                else:
                    logger.error(f"API Error {response.status_code} for chunk {i+1}: {response.text}")
            
            if not temp_files:
                raise ValueError("No audio chunks were successfully synthesized.")

            # Interleave silence (0.8s) between chunks
            logger.info(f"Merging {len(temp_files)} chunks with storytelling pauses...")
            clips = []
            pause_dur = 1.2 # 1.2 seconds pause for deeper poetic impact
            silence = AudioClip(lambda t: 0, duration=pause_dur).set_fps(22050)
            
            for i, f in enumerate(temp_files):
                clip = AudioFileClip(f)
                if i == len(temp_files) - 1:
                    # Make last line softer ending
                    fade_dur = min(1.0, clip.duration / 2) if clip.duration > 0 else 0
                    clip = clip.volumex(0.7).audio_fadeout(fade_dur)
                clips.append(clip)
                if i < len(temp_files) - 1:
                    clips.append(silence)
            
            final_clip = concatenate_audioclips(clips)
            final_clip.write_audiofile(output_path, fps=22050, verbose=False, logger=None)
            
            # Clean up temp chunks
            for f in temp_files:
                try: os.remove(f)
                except: pass
                
            logger.info(f"Emotional voice audio saved to {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"Voice generation failed: {e}")
            import shutil
            if os.path.exists(config.BACKGROUND_MUSIC_PATH):
                shutil.copy(config.BACKGROUND_MUSIC_PATH, output_path)
            return output_path

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    vg = VoiceGenerator()
    try:
        vg.generate("नमस्ते, आप कैसे हैं?", "test_voice.wav")
    except Exception as e:
        print("Error:", e)
