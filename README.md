# PoeticAI Shorts Studio 🎬

PoeticAI Shorts Studio is an automated pipeline that creates viral YouTube Shorts from scratch. It generates emotional Hindi Shayari, converts it into a poetic voiceover, pairs it with an AI-generated background image, and assembles the final video with animated captions and background music.

## ✨ Features
- **Smart Category Selection:** Choose from themes like Love, Mother, Father, God, Motivation, and Friendship.
- **AI Shayari Generation:** Powered by Groq/Llama3 for deep, emotive Hindi poetry.
- **Poetic Voiceover:** High-quality TTS with expressive delivery.
- **AI Image Generation:** Thematic background images generated based on the shayari's context.
- **Dynamic Captions:** Styled Hindi subtitles with shadows and strokes.
- **Step-by-Step Dashboard:** A premium Streamlit UI to review, regenerate, and approve every stage of the process.
- **Auto-Upload:** Seamlessly upload finished videos to YouTube with SEO-optimized titles, tags, and descriptions.

## 🛠️ Tech Stack
- **Frontend:** Streamlit
- **AI Models:** Groq (Llama3), Sarvam AI (Text-to-Speech), Flux/Stable Diffusion (Images)
- **Video Editing:** MoviePy, OpenCV
- **Upload:** YouTube Data API v3

## 🚀 Installation

1. **Clone the repository:**
   ```bash
   git clone <your-repo-url>
   cd youtube-shayri
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up Environment Variables:**
   Create a `.env` file in the root directory and add your API keys:
   ```env
   GROQ_API_KEY=your_groq_key
   SARVAM_API_KEY=your_sarvam_key
   ```

4. **YouTube Credentials:**
   Place your `client_secret.json` in the root directory to enable YouTube uploads.

## 💻 Usage

Run the Streamlit dashboard:
```bash
streamlit run app.py
```

## 📂 Project Structure
- `app.py`: The main Streamlit dashboard.
- `shayari_generator.py`: Logic for generating shayari and metadata.
- `voice_generator.py`: TTS integration.
- `image_generator.py`: AI image generation.
- `video_creator.py`: Video assembly and captioning.
- `youtube_uploader.py`: YouTube API integration.
- `assets/`: Contains fonts, default images, and background music.

---
Created with ❤️ by PoeticAI
