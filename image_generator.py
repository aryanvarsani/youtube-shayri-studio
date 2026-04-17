import os
import requests
import random
import logging
import config

logger = logging.getLogger(__name__)

class ImageGenerator:
    def __init__(self):
        self.account_id = config.CLOUDFLARE_ACCOUNT_ID
        self.api_token = config.CLOUDFLARE_API_TOKEN
        self.model = "@cf/stabilityai/stable-diffusion-xl-base-1.0"
        self.themes = [
            "romantic rainy night, couple silhouette, wet streets",
            "starry night, moon, lone figure, melancholic",
            "beautiful sunrise, couple holding hands, aesthetic",
            "coffee shop window, rain outside, moody lighting",
            "rose petals on snow, cinematic, dramatic lighting"
        ]

    def _get_api_url(self):
        return f"https://api.cloudflare.com/client/v4/accounts/{self.account_id}/ai/run/{self.model}"

    def generate(self, output_path: str = "output_image.png", prompt: str = None) -> str:
        """
        Generates an aesthetic image using Cloudflare Workers AI.
        Falls back to default image if it fails.
        """
        if not self.account_id or not self.api_token:
            logger.warning("Cloudflare credentials missing. Using default image.")
            return config.DEFAULT_IMAGE_PATH

        if prompt:
            theme = prompt
            logger.info(f"Using context-aware prompt: {theme}")
        else:
            theme = random.choice(self.themes)
            logger.info(f"Using random theme: {theme}")

        full_prompt = f"{theme}, soft lighting, ultra aesthetic, 4k, vertical, 9:16 aspect ratio"

        headers = {
            "Authorization": f"Bearer {self.api_token}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "prompt": full_prompt
        }

        try:
            logger.info("Generating background image...")
            response = requests.post(self._get_api_url(), headers=headers, json=payload)
            
            if response.status_code == 200:
                with open(output_path, "wb") as f:
                    f.write(response.content)
                logger.info(f"Image successfully generated and saved to {output_path}")
                return output_path
            else:
                logger.error(f"Failed to generate image. Status: {response.status_code}, Error: {response.text}")
                return config.DEFAULT_IMAGE_PATH
        except Exception as e:
            logger.error(f"Exception during image generation: {e}")
            return config.DEFAULT_IMAGE_PATH

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    ig = ImageGenerator()
    ig.generate("test_image.png")
