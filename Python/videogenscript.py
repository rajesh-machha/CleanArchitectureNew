# Faceless Content Automation - OpenRouter Version
# Topic -> Script -> Voiceover -> Video

from openai import OpenAI
import os
from moviepy.editor import *
from gtts import gTTS
from datetime import datetime

import moviepy.config as mpy_config

# Set this to where your `magick.exe` is installed
mpy_config.change_settings({"IMAGEMAGICK_BINARY": r"C:\Program Files\ImageMagick-7.1.2-Q16-HDRI\magick.exe"})

# ========== CONFIGURATION ==========
client = OpenAI(
    api_key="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",  # Replace with your OpenRouter API key
    base_url="https://openrouter.ai/api/v1"
)

ASSETS_DIR = "assets"
OUTPUT_DIR = "output"
FONTS_DIR="fonts"
BACKGROUND_VIDEO = os.path.join(ASSETS_DIR, "background.mp4")
FONT_PATH = os.path.join(FONTS_DIR, "DejaVu/DejaVuSans-Bold.ttf")

# ========== STEP 1: Get Topic ==========
topic = "what is MCP Serverr and is it a hype?"

# ========== STEP 2: Generate Script using OpenRouter (DeepSeek R1 Free) ==========
def generate_script(topic):
    prompt = f"Write a short, 60-second video script in an engaging tone about: {topic}"
    response = client.chat.completions.create(
        model="deepseek/deepseek-r1:free",  # Free tier model on OpenRouter
        messages=[
            {"role": "system", "content": "You are a helpful scriptwriter for short faceless videos."},
            {"role": "user", "content": prompt}
        ]
    )
    return response.choices[0].message.content.strip()

script_text = generate_script(topic)
print("Generated Script:\n", script_text)

# ========== STEP 3: Generate Voiceover ==========
def text_to_speech(text, filename):
    tts = gTTS(text=text, lang='en')
    tts.save(filename)

os.makedirs(OUTPUT_DIR, exist_ok=True)
audio_path = os.path.join(OUTPUT_DIR, "voiceover.mp3")
text_to_speech(script_text, audio_path)

# ========== STEP 4: Create Video ==========
def create_video(background_video, audio_file, script_text, output_file):
    video = VideoFileClip(background_video).subclip(0, 60)
    audio = AudioFileClip(audio_file)
    video = video.set_audio(audio)

    caption = "\n".join(script_text.split(". ")[:2])  # First 2 sentences
    txt_clip = TextClip(caption, fontsize=40, color='white', font=FONT_PATH,
                        size=video.size, method='caption')
    txt_clip = txt_clip.set_position('center').set_duration(10)

    final = CompositeVideoClip([video, txt_clip])
    final.write_videofile(output_file, fps=24)

output_file_path = os.path.join(OUTPUT_DIR, f"video_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4")
create_video(BACKGROUND_VIDEO, audio_path, script_text, output_file_path)
print("Video generated:", output_file_path)