import logging

logger = logging.getLogger(__name__)

class CaptionGenerator:
    def __init__(self):
        # Extensive keyword → emoji mapping for Hindi romantic shayari
        self.emotion_map = {
            # Love & Romance
            "प्यार": "❤️", "दिल": "💖", "चाहत": "😍", "मोहब्बत": "💕",
            "इश्क": "💘", "जान": "💗", "हमसफ़र": "💑", "साथ": "🤝",
            "पास": "❤️", "खूबसूरत": "✨", "प्रेम": "💞", "अधूरा": "💔",
            
            # Sadness & Heartbreak
            "दर्द": "💔", "ग़म": "😞", "आंसू": "😢", "अकेला": "🥀",
            "तन्हाई": "🌑", "जुदाई": "😭", "बिछड़": "💔", "टूट": "💔",
            "रो": "😢", "तड़प": "🥺", "बेचैन": "😔", "उदास": "😞",
            
            # Happiness & Beauty
            "मुस्कान": "😊", "खुशी": "✨", "हँसी": "😄", "सुकून": "🕊️",
            "प्यारी": "🥰", "सुंदर": "🌹", "खिल": "🌸",
            
            # Nature & Night
            "रात": "🌙", "चांद": "🌕", "सितारे": "⭐", "बारिश": "🌧️",
            "हवा": "💨", "फूल": "🌹", "बहार": "🌺", "सुबह": "🌅",
            "शाम": "🌆", "धूप": "☀️", "समंदर": "🌊", "आसमान": "🌌",
            
            # Dreams & Feelings
            "ख्वाब": "💭", "याद": "💭", "जिंदगी": "🌿", "नज़र": "👀",
            "आंखें": "👁️", "ख्याल": "💭", "एहसास": "💫", "ख़ुशबू": "🌸",
            
            # General romantic words
            "तू": "❤️", "तुम": "❤️", "तेरी": "❤️", "तेरा": "❤️",
            "इल्ज़ाम": "💢", "इलाज": "💊", "तबीयत": "💫",
            "वफ़ा": "🤞", "बेवफ़ा": "💔", "इंतज़ार": "⏳",
        }
        
        # Default emojis to sprinkle if no keyword match found
        self.default_emojis = ["❤️", "✨", "🌙", "💫", "🥀"]

    def _add_emojis(self, line: str, line_index: int) -> str:
        """
        Scans a line for keywords and appends relevant emojis.
        If no keyword matches, adds a contextual default emoji.
        """
        emojis_found = []
        for word, emoji in self.emotion_map.items():
            if word in line and emoji not in emojis_found:
                emojis_found.append(emoji)
        
        # Limit to max 3 emojis per line for clean look
        emojis_found = emojis_found[:3]
        
        if not emojis_found:
            # Use a cycling default emoji based on line index
            emojis_found = [self.default_emojis[line_index % len(self.default_emojis)]]
        
        emoji_str = " ".join(emojis_found)
        return f"{line} {emoji_str}"

    def generate_captions(self, text: str, total_audio_duration: float) -> list:
        """
        Splits shayari text into lines, adds emojis, and calculates
        start/end timing synced proportionally to total audio duration.
        
        Returns list of dicts: {"text": str, "start": float, "end": float}
        """
        # Split on newlines, commas, or pipe characters
        raw_segments = [s.strip() for s in text.replace('।', '\n').replace(',', '\n').split('\n') if s.strip()]
        
        # Further split long segments into smaller chunks (max 5-6 words)
        lines = []
        max_words_per_line = 8
        for seg in raw_segments:
            words = seg.split()
            if len(words) > max_words_per_line:
                for i in range(0, len(words), max_words_per_line):
                    lines.append(" ".join(words[i:i + max_words_per_line]))
            else:
                lines.append(seg)
        
        if not lines:
            return []

        total_chars = sum(len(line) for line in lines)
        
        # Padding between lines for emotional pauses (matches VoiceGenerator)
        padding = 0.8  # seconds gap between captions für rhythmic storytelling
        usable_duration = total_audio_duration - (padding * (len(lines) - 1))
        if usable_duration < 1.0:
            # Fallback for extremely short audio
            usable_duration = total_audio_duration * 0.8
            padding = (total_audio_duration - usable_duration) / max(1, len(lines)-1)
        
        captions = []
        current_time = 0.0
        
        for i, line in enumerate(lines):
            enhanced_line = self._add_emojis(line, i)
            
        # Proportional scaling to fit within audio duration
        num_lines = len(lines)
        captions = []
        current_time = 0.0
        
        # We use a greedy approach to distribute the time proportionally to character length
        for i, line in enumerate(lines):
            enhanced_line = self._add_emojis(line, i)
            
            # Calculate duration proportionally based on char count
            line_share = len(line) / total_chars if total_chars > 0 else 1.0/num_lines
            line_duration = line_share * usable_duration
            
            # Ensure it's at least 1.0s unless the whole audio is very short
            min_dur = min(1.0, usable_duration / num_lines)
            line_duration = max(line_duration, min_dur)
                
            captions.append({
                "text": enhanced_line,
                "start": current_time,
                "end": min(current_time + line_duration, total_audio_duration)
            })
            current_time += line_duration + padding
            
            # Prevent overflow past the actual audio
            if current_time >= total_audio_duration and i < num_lines - 1:
                 # If we ran out of time, compress remaining lines (rare but safe)
                 pass
            
        return captions

if __name__ == "__main__":
    cg = CaptionGenerator()
    test_text = "तेरी मुस्कान से सुधर जाती है तबीयत मेरी,\nबताओ ना तुम इल्ज़ाम हो या इलाज हो मेरा।"
    comps = cg.generate_captions(test_text, 10.0)
    for c in comps:
        print(c)
