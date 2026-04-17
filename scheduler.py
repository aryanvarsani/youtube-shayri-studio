import schedule
import time
import logging
from main import run_pipeline

logger = logging.getLogger("Scheduler")
logging.basicConfig(level=logging.INFO)

def job():
    logger.info("Triggering scheduled pipeline job...")
    # Change upload_to_youtube to True when ready
    run_pipeline(upload_to_youtube=False, privacy_status="private")

if __name__ == "__main__":
    logger.info("Starting Scheduler...")
    
    # Run 2 times a day, for example at 10 AM and 6 PM
    schedule.every().day.at("10:00").do(job)
    schedule.every().day.at("18:00").do(job)
    
    # Uncomment to test every 5 minutes
    # schedule.every(5).minutes.do(job)
    
    logger.info("Jobs scheduled. Waiting for time events...")
    
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)
    except KeyboardInterrupt:
        logger.info("Scheduler stopped by user.")
