import logging
from image_generator import ImageGenerator

logging.basicConfig(level=logging.INFO)

if __name__ == "__main__":
    ig = ImageGenerator()
    prompt = "Lord Shiva, Mahadev, divine, peaceful, meditating, majestic, mahakal devotion, spiritual power, strong bhakti vibe"
    
    output_filename = "test_mahadev.png"
    print(f"Generating image for prompt: {prompt}")
    
    # We pass the prompt to the generator
    ig.generate(output_path=output_filename, prompt=prompt)
    
    print(f"Test complete. Image should be saved to {output_filename}")
