import os
import json
import random
import logging
from groq import Groq
import config

logger = logging.getLogger(__name__)

class ShayariGenerator:
    def __init__(self):
        self.api_key = config.GROQ_API_KEY
        self.client = Groq(api_key=self.api_key) if self.api_key else None
        self.themes = ["love", "mother", "father", "god", "motivation", "friendship"]
        self.last_visual_prompt = None # Stores the prompt from fallback JSON
        self.last_title = None # Stores the title from fallback JSON
        self.last_description = None # Stores the description from fallback JSON

    def _load_fallback(self) -> dict:
        try:
            with open(config.FALLBACK_SHAYARI_PATH, "r", encoding="utf-8") as f:
                shayaris = json.load(f)
                return random.choice(shayaris)
        except Exception as e:
            logger.error(f"Failed to load fallback shayari: {e}")
            return {
                "text": "तेरी मुस्कान से सुधर जाती है तबीयत मेरी,\nबताओ ना तुम इल्ज़ाम हो या इलाज हो मेरा।",
                "category": "A beautiful sunset with a lone figure sitting peacefully",
                "title": "तेरी मुस्कान ❤️ | Romantic Status #shorts"
            }

    def generate(self, theme: str = None) -> str:
        self.last_visual_prompt = None # Reset for each generation
        self.last_title = None # Reset for each generation
        self.last_description = None # Reset for each generation
        if not self.client:
            logger.warning("Groq API key missing. Using fallback shayari.")
            fallback = self._load_fallback()
            self.last_visual_prompt = fallback.get("category") or fallback.get("visual_prompt")
            self.last_title = fallback.get("title")
            self.last_description = fallback.get("description")
            return fallback.get("text")

        if not theme:
            theme = random.choice(self.themes)
        
        prompt = (
            f"Generate a short 2-4 line Hindi shayari about '{theme}'. "
            "Write ONLY the shayari text in Hindi (Devanagari script), without any quotes, english translation, or extra conversational text. "
            "Ensure it has emotional depth, simple words, and rhythmic rhyming. "
            "Add natural emotional tone and avoid repetition."
        )

        try:
            response = self.client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": "You are a classic Hindi poet who expresses deep emotions and wisdom precisely in 2-4 lines."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                model="llama3-8b-8192",
                temperature=0.8,
                max_tokens=150,
            )
            shayari = response.choices[0].message.content.strip()
            
            # Clean up the response just in case the model added quotes or extra spaces
            shayari = shayari.replace('"', '').replace("'", "").strip()
            
            if len(shayari) < 10:  # Validating response is not too short
                raise ValueError("Generated shayari is too short.")
                
            return shayari
        except Exception as e:
            logger.error(f"Groq API generation failed: {e}")
            fallback = self._load_fallback()
            self.last_visual_prompt = fallback.get("category") or fallback.get("visual_prompt")
            self.last_title = fallback.get("title")
            self.last_description = fallback.get("description")
            return fallback.get("text")

    def generate_metadata(self, shayari: str) -> dict:
        """Generates viral title, description and tags for the shayari."""
        keywords = "shayari, hindi poetry, emotional status, mother shayari, father shayari, god devotion, motivational quotes, friendship goals, heart touching shayari, viral shorts, deep words, trending shayari, best hindi shayari, shayari creator, hindi shayari for whatsapp, short video, best poetry, viral hindi shorts, poetry lover, shayri world, amazing shayari, best lines, dil ki baat, poetry videos, shayari for status"
        hashtags = "#shayari #poetry #hindi #emotional #viral #trending #reels #youtubeshorts #foryou #explore #motivation #friendship #mother #father #god"
        
        if not self.client:
            return {
                "title": self.last_title or f"बेहतरीन हिंदी शायरी ✨ | Best Hindi Shayari #shorts",
                "description": self.last_description or f"{shayari}\n\nKeywords:\n{keywords}\n\n{hashtags}",
                "tags": ["shayari", "hindi", "shorts", "poetry", "viral", "trending", "emotional"],
                "visual_prompt": self.last_visual_prompt or "A beautiful sunset with a lone figure sitting peacefully"
            }

        prompt = (
            f"For the following Hindi Shayari: '{shayari}'\n"
            "Generate a JSON object with exactly four fields:\n"
            "1. 'title': A very interesting and catchy YouTube Short title (max 60 chars, include emojis and #shorts). Make it based on the theme or most emotional part of the shayari.\n"
            "2. 'description': An SEO-friendly description. It MUST contain:\n"
            "   - The original shayari text\n"
            "   - A block of 20-25 relevant SEO keywords separated by commas\n"
            "   - A block of 10-15 relevant hashtags starting with #\n"
            "3. 'tags': A list of 10-15 relevant SEO tags.\n"
            "4. 'visual_prompt': A short English description (max 15 words) of a visual scene that matches the shayari's theme.\n"
            "Return ONLY the raw JSON object."
        )

        try:
            response = self.client.chat.completions.create(
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that generates YouTube metadata in JSON format."},
                    {"role": "user", "content": prompt}
                ],
                model="llama3-8b-8192",
                temperature=0.7,
                response_format={"type": "json_object"}
            )
            return json.loads(response.choices[0].message.content)
        except Exception as e:
            logger.error(f"Metadata generation failed: {e}")
            return {
                "title": self.last_title or "बेहतरीन हिंदी शायरी ✨ | Best Hindi Shayari #shorts",
                "description": self.last_description or f"{shayari}\n\nKeywords:\n{keywords}\n\n{hashtags}",
                "tags": ["shayari", "hindi", "shorts", "poetry", "trending", "viral", "emotional"],
                "visual_prompt": self.last_visual_prompt or "A beautiful sunset with a lone figure sitting peacefully"
            }

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    sg = ShayariGenerator()
    print("Generated Shayari:\n", sg.generate())
