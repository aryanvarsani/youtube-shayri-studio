import os
import logging
import numpy as np
import vharfbuzz
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont
from moviepy.editor import ImageClip, AudioFileClip, CompositeVideoClip, CompositeAudioClip, vfx, ImageSequenceClip
import config
from caption_generator import CaptionGenerator

logger = logging.getLogger(__name__)

# ── Fonts ──
EMOJI_FONT_PATH = r"C:\Windows\Fonts\seguiemj.ttf"
HINDI_FONT_PATH = config.FONT_PATH  # NotoSansDevanagari


class VideoCreator:
    def __init__(self):
        self.caption_gen = CaptionGenerator()
        # Initialize shaping engines
        try:
            self.hindi_shaper = vharfbuzz.Vharfbuzz(HINDI_FONT_PATH)
            self.ttfont = TTFont(HINDI_FONT_PATH)
        except Exception as e:
            logger.error(f"Failed to initialize shaping engine: {e}")
            self.hindi_shaper = None
            self.ttfont = None

    # ------------------------------------------------------------------ #
    #  Ken Burns slow-zoom
    # ------------------------------------------------------------------ #
    def _zoom_in_effect(self, clip, zoom_ratio=0.04):
        """Applies a slow zoom-in (Ken Burns) to an ImageClip."""
        def effect(get_frame, t):
            img = get_frame(t)
            h, w = img.shape[:2]
            factor = 1.0 + (zoom_ratio * (t / clip.duration))
            new_h, new_w = int(h / factor), int(w / factor)
            y1 = (h - new_h) // 2
            x1 = (w - new_w) // 2
            cropped = img[y1:y1 + new_h, x1:x1 + new_w]

            import cv2
            resized = cv2.resize(cropped, (w, h), interpolation=cv2.INTER_LINEAR)
            return resized

        return clip.fl(effect)

    # ------------------------------------------------------------------ #
    #  Pillow-Harfbuzz Shaped Text Rendering (No Raqm workaround)
    # ------------------------------------------------------------------ #
    def _draw_shaped_text(self, draw, text, x_start, y_start, font_size, fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), outline_width=4):
        """
        Uses vharfbuzz to shape the text and fontTools to draw glyphs manually.
        This provides perfect Devanagari output without needing libraqm.
        """
        if not self.hindi_shaper:
            # Fallback to default if shaper failed to init
            draw.text((x_start, y_start), text, fill=fill, stroke_width=outline_width, stroke_fill=outline)
            return

        # 1. Shape text
        buffer = self.hindi_shaper.shape(text)
        
        # 2. Extract glyphs & draw
        # Units per EM (typically 2048 or 1000)
        upem = self.ttfont['head'].unitsPerEm
        scale = font_size / upem

        curr_x = x_start
        curr_y = y_start
        
        from fontTools.pens.basePen import BasePen
        
        class PillowPolygonPen(BasePen):
            def __init__(self, glyphSet):
                BasePen.__init__(self, glyphSet)
                self.polygons = []
                self.curr_poly = []

            def _moveTo(self, pt):
                self._endPath()
                self.curr_poly = [pt]

            def _lineTo(self, pt):
                self.curr_poly.append(pt)

            def _curveToOne(self, pt1, pt2, pt3):
                # Cubic Bezier interpolation (10 segments)
                p0 = self.curr_poly[-1]
                for i in range(1, 11):
                    t = i / 10
                    x = (1-t)**3 * p0[0] + 3*(1-t)**2*t*pt1[0] + 3*(1-t)*t**2*pt2[0] + t**3*pt3[0]
                    y = (1-t)**3 * p0[1] + 3*(1-t)**2*t*pt1[1] + 3*(1-t)*t**2*pt2[1] + t**3*pt3[1]
                    self.curr_poly.append((x, y))

            def _qCurveToOne(self, pt1, pt2):
                # Quadratic Bezier interpolation (8 segments)
                p0 = self.curr_poly[-1]
                for i in range(1, 9):
                    t = i / 8
                    x = (1-t)**2 * p0[0] + 2*(1-t)*t*pt1[0] + t**2 * pt2[0]
                    y = (1-t)**2 * p0[1] + 2*(1-t)*t*pt1[1] + t**2 * pt2[1]
                    self.curr_poly.append((x, y))

            def _closePath(self):
                if len(self.curr_poly) > 2:
                    self.polygons.append(self.curr_poly)
                self.curr_poly = []

            def _endPath(self):
                self._closePath()

        glyph_set = self.ttfont.getGlyphSet()
        
        all_glyphs_polys = []
        
        for info, pos in zip(buffer.glyph_infos, buffer.glyph_positions):
            # Try 'font' then 'hbfont' depending on vharfbuzz version
            font_obj = getattr(self.hindi_shaper, 'font', getattr(self.hindi_shaper, 'hbfont', None))
            glyph_name = font_obj.glyph_to_string(info.codepoint)
            
            # Draw outline and then fill
            pen = PillowPolygonPen(glyph_set)
            glyph_set[glyph_name].draw(pen)
            
            # Offset and scale polygons
            # Note: Harfbuzz Y is up, Pillow is down. We invert Y.
            glyph_polygons = []
            for poly in pen.polygons:
                scaled_poly = [
                    (curr_x + (p[0] + pos.x_offset) * scale, 
                     curr_y - (p[1] + pos.y_offset) * scale + (font_size * 0.8)) # 0.8 is baseline adjustment
                    for p in poly
                ]
                glyph_polygons.append(np.array(scaled_poly, dtype=np.int32).reshape((-1, 1, 2)))
                
            if glyph_polygons:
                all_glyphs_polys.append(glyph_polygons)
            
            curr_x += pos.x_advance * scale
            curr_y -= pos.y_advance * scale

        if all_glyphs_polys:
            import cv2
            target_img = draw._image
            W, H = target_img.size
            # Create a transparent numpy layer covering the whole image
            layer = np.zeros((H, W, 4), dtype=np.uint8)

            # 1. Draw outline for all glyphs first
            if outline_width > 0:
                for glyph_polys in all_glyphs_polys:
                    cv2.polylines(layer, glyph_polys, isClosed=True, color=outline, thickness=outline_width, lineType=cv2.LINE_AA)

            # 2. Draw fill for all glyphs on top of outlines
            for glyph_polys in all_glyphs_polys:
                cv2.fillPoly(layer, glyph_polys, color=fill, lineType=cv2.LINE_AA)

            # 3. Composite over the background image
            layer_img = Image.fromarray(layer, "RGBA")
            target_img.alpha_composite(layer_img)

        return curr_x - x_start # Return width used

    # ------------------------------------------------------------------ #
    #  Pillow-based caption rendering (supports Hindi + Emoji)
    # ------------------------------------------------------------------ #
    def _render_caption_image(self, text: str, width: int, height: int) -> np.ndarray:
        """
        Renders a transparent-background image with centered Hindi text
        and emoji using Pillow. Returns an RGBA numpy array.
        """
        img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        font_size = 68  # Increased size as requested
        try:
            hindi_font = ImageFont.truetype(HINDI_FONT_PATH, font_size)
        except Exception:
            hindi_font = ImageFont.load_default()

        try:
            emoji_font = ImageFont.truetype(EMOJI_FONT_PATH, font_size)
        except Exception:
            emoji_font = hindi_font  # fall back – emojis may not render

        # ── Split text into segments of normal chars vs emoji ──
        segments = self._split_text_and_emoji(text)

        # Measure total text width for centering
        total_w = 0
        seg_metrics = []
        for seg_text, is_emoji in segments:
            font = emoji_font if is_emoji else hindi_font
            bbox = draw.textbbox((0, 0), seg_text, font=font)
            sw = bbox[2] - bbox[0]
            sh = bbox[3] - bbox[1]
            seg_metrics.append((seg_text, font, sw, sh, is_emoji))
            total_w += sw

        # If text is too wide, wrap it (simplified: scale font down)
        max_text_w = width - 80
        if total_w > max_text_w:
            scale = max_text_w / total_w
            font_size = max(int(font_size * scale), 28)
            try:
                hindi_font = ImageFont.truetype(HINDI_FONT_PATH, font_size)
            except Exception:
                pass
            try:
                emoji_font = ImageFont.truetype(EMOJI_FONT_PATH, font_size)
            except Exception:
                pass
            # re-measure
            total_w = 0
            seg_metrics = []
            for seg_text, is_emoji in segments:
                font = emoji_font if is_emoji else hindi_font
                bbox = draw.textbbox((0, 0), seg_text, font=font)
                sw = bbox[2] - bbox[0]
                sh = bbox[3] - bbox[1]
                seg_metrics.append((seg_text, font, sw, sh, is_emoji))
                total_w += sw

        # Draw centered
        x = (width - total_w) // 2
        max_h = max((m[3] for m in seg_metrics), default=font_size)
        y = (height - max_h) // 2

        # Measured using vharfbuzz for Hindi
        total_w = 0
        seg_data = [] # List of (segment_text, is_emoji, width)
        
        for seg_text, is_emoji in segments:
            if is_emoji:
                bbox = draw.textbbox((0, 0), seg_text, font=emoji_font)
                w = bbox[2] - bbox[0]
                seg_data.append((seg_text, True, w))
                total_w += w + 5
            else:
                # Shape with Harfbuzz just to measure
                buf = self.hindi_shaper.shape(seg_text)
                scale = font_size / self.ttfont['head'].unitsPerEm
                w = sum(p.x_advance for p in buf.glyph_positions) * scale
                seg_data.append((seg_text, False, w))
                total_w += w

        # Draw centered
        x = (width - total_w) // 2
        y = (height - font_size) // 2 + 10 # approximate vertical centering
        
        for seg_text, is_emoji, w in seg_data:
            if is_emoji:
                draw.text((x, y), seg_text, font=emoji_font, fill=(255, 255, 255, 255))
                x += w + 5
            else:
                self._draw_shaped_text(draw, seg_text, x, y, font_size)
                x += w

        return np.array(img)

    @staticmethod
    def _split_text_and_emoji(text: str):
        """
        Splits a string into [(substring, is_emoji), ...].
        Detects common emoji Unicode ranges.
        """
        import re
        # Pattern matches most emoji characters
        emoji_pattern = re.compile(
            "["
            "\U0001F600-\U0001F64F"  # emoticons
            "\U0001F300-\U0001F5FF"  # symbols & pictographs
            "\U0001F680-\U0001F6FF"  # transport & map
            "\U0001F1E0-\U0001F1FF"  # flags
            "\U00002702-\U000027B0"
            "\U000024C2-\U0001F251"
            "\U0001F900-\U0001F9FF"  # supplemental
            "\U0001FA00-\U0001FA6F"
            "\U0001FA70-\U0001FAFF"
            "\u200d"                 # zero width joiner
            "\uFE0F"                 # variation selector
            "\u2600-\u26FF"
            "\u2700-\u27BF"
            "]+", re.UNICODE
        )

        segments = []
        last_end = 0
        for m in emoji_pattern.finditer(text):
            if m.start() > last_end:
                segments.append((text[last_end:m.start()], False))
            segments.append((m.group(), True))
            last_end = m.end()
        if last_end < len(text):
            segments.append((text[last_end:], False))
        return segments

    # ------------------------------------------------------------------ #
    #  Main video assembly
    # ------------------------------------------------------------------ #
    def create_video(self, text: str, image_path: str, voice_path: str, output_path: str):
        """
        Assembles the vertical video:
          ● background image with Ken Burns zoom
          ● TTS voice + looped low-volume background music
          ● Pillow-rendered captions with Hindi text + emojis
        """
        logger.info(f"Starting video assembly. Image: {image_path}, Voice: {voice_path}")

        # ── Audio ──────────────────────────────────────────────────────── #
        voice_audio = AudioFileClip(voice_path)
        # Add 1.0s safety buffer to duration to ensure the end isn't cut off
        duration = voice_audio.duration + 1.0

        final_audio = voice_audio
        if os.path.exists(config.BACKGROUND_MUSIC_PATH):
            try:
                bg_music = AudioFileClip(config.BACKGROUND_MUSIC_PATH)
                if bg_music.duration < duration:
                    bg_music = vfx.loop(bg_music, duration=duration)
                else:
                    bg_music = bg_music.subclip(0, duration)
                bg_music = bg_music.volumex(0.15)  # slightly increased volume
                final_audio = CompositeAudioClip([bg_music, voice_audio])
            except Exception as e:
                logger.warning(f"Could not load background music: {e}")

        # ── Background image ──────────────────────────────────────────── #
        bg_clip = ImageClip(image_path)
        bg_clip = bg_clip.resize(height=config.VIDEO_HEIGHT)
        if bg_clip.w < config.VIDEO_WIDTH:
            bg_clip = bg_clip.resize(width=config.VIDEO_WIDTH)

        w, h = bg_clip.size
        x_center = w / 2
        bg_clip = bg_clip.crop(
            x1=x_center - config.VIDEO_WIDTH / 2,
            y1=0,
            x2=x_center + config.VIDEO_WIDTH / 2,
            y2=config.VIDEO_HEIGHT,
        )
        bg_clip = bg_clip.set_duration(duration)

        try:
            bg_clip = self._zoom_in_effect(bg_clip)
        except Exception as e:
            logger.warning(f"Zoom effect skipped: {e}")

        # ── Caption clips (Pillow rendered) ───────────────────────── #
        caption_data = self.caption_gen.generate_captions(text, duration)
        caption_clips = []
        
        # Position captions at the middle area (about 900px from top)
        caption_y = 900
        caption_strip_h = 150

        for cap in caption_data:
            try:
                frame = self._render_caption_image(
                    cap["text"],
                    config.VIDEO_WIDTH,
                    caption_strip_h,
                )
                cap_clip = (
                    ImageClip(frame, ismask=False, transparent=True)
                    .set_start(cap["start"])
                    .set_end(cap["end"])
                    .set_position(("center", caption_y))
                    .crossfadein(0.2)
                    .crossfadeout(0.2)
                )
                caption_clips.append(cap_clip)
            except Exception as e:
                logger.error(f"Caption render failed for '{cap['text']}': {e}")

        # ── Compose ────────────────────────────────────────────────── #
        video = CompositeVideoClip(
            [bg_clip] + caption_clips,
            size=(config.VIDEO_WIDTH, config.VIDEO_HEIGHT),
        )
        video = video.set_audio(final_audio)

        logger.info(f"Writing final video to {output_path}...")
        video.write_videofile(
            output_path,
            fps=config.FPS,
            codec="libx264",
            audio_codec="aac",
            preset="ultrafast",
            threads=4,
        )
        logger.info("Video creation complete.")
        return output_path


if __name__ == "__main__":
    pass
