import logging
import json
from shayari_generator import ShayariGenerator

def test_fallback_category_logic():
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    # Force fallback by mocking client to None
    sg = ShayariGenerator()
    sg.client = None 
    
    logger.info("Step 1: Running generate() in fallback mode...")
    shayari_text = sg.generate()
    logger.info(f"Loaded Fallback Text: {shayari_text[:30]}...")
    
    logger.info("Step 2: Checking if visual_prompt was captured...")
    metadata = sg.generate_metadata(shayari_text)
    visual_prompt = metadata.get("visual_prompt")
    
    print(f"\nSUCCESS: Fallback Visual Prompt: '{visual_prompt}'")
    if "father" in visual_prompt.lower() or "sunset" in visual_prompt.lower():
        print("VERIFIED: Successfully extracted category from JSON fallback.")
    else:
        print("FAILED: Did not capture the specific category from JSON.")

if __name__ == "__main__":
    test_fallback_category_logic()
