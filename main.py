import os
import time
import logging
import uuid
import config

from shayari_generator import ShayariGenerator
from voice_generator import VoiceGenerator
from image_generator import ImageGenerator
from video_creator import VideoCreator
from youtube_uploader import YouTubeUploader

# Configure logging
if not os.path.exists(config.LOGS_DIR):
    os.makedirs(config.LOGS_DIR)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    handlers=[
        logging.FileHandler(f"{config.LOGS_DIR}/pipeline.log", encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("MainPipeline")

def run_pipeline(category: str = None, upload_to_youtube=False, privacy_status: str = "public", publish_at: str = None):
    session_id = str(uuid.uuid4())[:8]
    logger.info(f"Starting new pipeline session: {session_id}")
    
    result = {
        "success": False,
        "shayari": "",
        "video_path": "",
        "metadata": None,
        "uploaded": False
    }

    try:
        # Step 1: Shayari Generation
        sg = ShayariGenerator()
        shayari_text = sg.generate(theme=category)
        result["shayari"] = shayari_text
        logger.info(f"Generated Shayari:\n{shayari_text}")
        
        # New Step 1.5: Metadata Generation
        metadata = sg.generate_metadata(shayari_text)
        result["metadata"] = metadata
        logger.info(f"Generated Metadata: {metadata}")

        # Step 2: Voice Generation
        vg = VoiceGenerator()
        temp_voice_path = f"tmp_voice_{session_id}.wav"
        voice_path = vg.generate(shayari_text, temp_voice_path)
        
        # Step 3: Image Generation
        ig = ImageGenerator()
        temp_image_path = f"tmp_image_{session_id}.png"
        visual_prompt = metadata.get("visual_prompt")
        image_path = ig.generate(temp_image_path, prompt=visual_prompt)
        
        # Step 4: Video Creation
        vc = VideoCreator()
        output_video = os.path.join(config.OUTPUT_DIR, f"shayari_short_{session_id}.mp4")
        if not os.path.exists(config.OUTPUT_DIR):
            os.makedirs(config.OUTPUT_DIR)
            
        final_video_path = vc.create_video(shayari_text, image_path, voice_path, output_video)
        result["video_path"] = final_video_path
        logger.info(f"Video generated at: {final_video_path}")
        
        # Step 5: YouTube Upload
        if upload_to_youtube:
            uploader = YouTubeUploader()
            logger.info("Initiating YouTube upload...")
            success = uploader.upload(
                final_video_path, 
                metadata["title"], 
                metadata["description"], 
                metadata["tags"], 
                privacy_status,
                publish_at
            )
            result["uploaded"] = success
            if success:
                logger.info("Pipeline completed and video uploaded successfully.")
            else:
                logger.error("Video created but failed to upload.")
        
        result["success"] = True
        return result
            
    except Exception as e:
        logger.error(f"Pipeline failed: {e}", exc_info=True)
        return result
    finally:
        # Cleanup temporary files (optional, we keep images for now)
        logger.info("Cleaning up session files...")
        if 'temp_voice_path' in locals() and os.path.exists(temp_voice_path):
            try: os.remove(temp_voice_path)
            except: pass
        logger.info(f"Session {session_id} ended.")

if __name__ == "__main__":
    res = run_pipeline(upload_to_youtube=False, privacy_status="public")
    print(res)
