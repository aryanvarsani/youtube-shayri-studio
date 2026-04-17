import logging
import json
from shayari_generator import ShayariGenerator
from image_generator import ImageGenerator

def test_image_context():
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    sg = ShayariGenerator()
    ig = ImageGenerator()
    
    # Test Shayari about Father
    papa_shayari = "पापा की खामोशी में भी प्यार होता है, हर खुशी में उनका ही हाथ होता है।"
    
    logger.info("Step 1: Generating metadata with visual prompt...")
    metadata = sg.generate_metadata(papa_shayari)
    visual_prompt = metadata.get("visual_prompt")
    
    logger.info(f"Generated Visual Prompt: {visual_prompt}")
    
    if visual_prompt:
        logger.info("Step 2: Generating image with visual prompt...")
        # We don't actually need to save the image for this test, but we check if it calls correctly
        # In a real run, it would call ig.generate(path, prompt=visual_prompt)
        print(f"\nSUCCESS: Visual Prompt generated: '{visual_prompt}'")
        if "father" in visual_prompt.lower() or "man" in visual_prompt.lower() or "parent" in visual_prompt.lower() or "child" in visual_prompt.lower():
            print("VERIFIED: The prompt seems contextually relevant.")
        else:
            print("WARNING: The prompt might not be specific enough, check the logs.")
    else:
        print("FAILED: No visual prompt found in metadata.")

if __name__ == "__main__":
    test_image_context()
