# Faceless Content Automation - Phase 2 (Using Router API)
# Topic -> Script -> Voiceover (Natural) -> B-Roll -> Video

import os
import requests
from moviepy.editor import *
from datetime import datetime

import moviepy.config as mpy_config

# Set this to where your `magick.exe` is installed
mpy_config.change_settings({"IMAGEMAGICK_BINARY": r"C:\Program Files\ImageMagick-7.1.2-Q16-HDRI\magick.exe"})


# ========== CONFIGURATION ==========
ROUTER_API_KEY = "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"
ROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"
ROUTER_MODEL = "deepseek/deepseek-r1:free"

ROUTER_TTS_BASE = "https://api.elevenlabs.io/v1"
ELEVENLABS_API_KEY = "sk_db7988b602d184c01bde108a1c37094a485ad4d87e57eea1"
PEXELS_API_KEY = "ouBtgc4VdhkaPgxrrgAtUkYBdmgzO9UnDDmE1kmzod8mjqzascWd4DDo"
VOICE_ID = "EXAVITQu4vr4xnSDxMaL"

ASSETS_DIR = "assets"
OUTPUT_DIR = "output"
os.makedirs(ASSETS_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ========== STEP 1: Get Topic ==========
topic = "Why AI is transforming education in 2025"

# ========== STEP 2: Generate Script Using OpenRouter + DeepSeek ==========
def generate_script_router(topic):
    headers = {
        "Authorization": f"Bearer {ROUTER_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": ROUTER_MODEL,
        "messages": [
            {"role": "system", "content": "You are a helpful scriptwriter for short faceless videos."},
            {"role": "user", "content": f"Write a short, 60-second video script in an engaging tone about: {topic}. Break it into short sentences for narration."}
        ]
    }
    response = requests.post(ROUTER_API_URL, headers=headers, json=payload)
    if response.status_code == 200:
        result = response.json()
        script = result['choices'][0]['message']['content'].strip()
        return script.split(". ")
    else:
        print("OpenRouter API Error:", response.text)
        return []

script_sentences = generate_script_router(topic)

# ========== STEP 3: Generate Voiceovers with ElevenLabs (Router API) ==========
def generate_voice_router(sentence, index):
    url = f"{ROUTER_TTS_BASE}/text-to-speech/{VOICE_ID}"
    headers = {
        "xi-api-key": ELEVENLABS_API_KEY,
        "Content-Type": "application/json"
    }
    payload = {
        "text": sentence,
        "model_id": "eleven_monolingual_v1",
        "voice_settings": {"stability": 0.5, "similarity_boost": 0.75}
    }
    response = requests.post(url, headers=headers, json=payload)
    if response.status_code == 200:
        filepath = os.path.join(OUTPUT_DIR, f"sentence_{index}.mp3")
        with open(filepath, "wb") as f:
            f.write(response.content)
        return filepath
    else:
        print("Router API Error from ElevenLabs:", response.text)
        return None

# ========== STEP 4: Fetch B-roll using Pexels API ==========
def get_broll_video(query, index):
    headers = {"Authorization": PEXELS_API_KEY}
    params = {"query": query, "per_page": 1}
    response = requests.get("https://api.pexels.com/videos/search", headers=headers, params=params)
    try:
        url = response.json()['videos'][0]['video_files'][0]['link']
        local_file = os.path.join(ASSETS_DIR, f"broll_{index}.mp4")
        r = requests.get(url)
        with open(local_file, "wb") as f:
            f.write(r.content)
        return local_file
    except:
        print(f"No video found for: {query}")
        return os.path.join(ASSETS_DIR, "fallback.mp4")

# ========== STEP 5: Build Clips for Each Sentence ==========
clips = []
for i, sentence in enumerate(script_sentences):
    print(f"Processing sentence {i+1}/{len(script_sentences)}")
    audio_file = generate_voice_router(sentence, i)
    if not audio_file:
        continue

    video_file = get_broll_video(topic, i)
    audio = AudioFileClip(audio_file)
    video = VideoFileClip(video_file).subclip(0, min(audio.duration + 1, 10)).resize(height=720)
    video = video.set_audio(audio)

    # Text Overlay
    txt = TextClip(sentence, fontsize=40, color='white', bg_color='black', size=video.size, method='caption')
    txt = txt.set_duration(audio.duration).set_position('bottom')
    clip = CompositeVideoClip([video, txt])
    clip = clip.set_duration(audio.duration)
    clips.append(clip)

# ========== STEP 6: Concatenate & Export Final Video ==========
if clips:
    final = concatenate_videoclips(clips, method="compose")
    output_path = os.path.join(OUTPUT_DIR, f"final_video_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4")
    final.write_videofile(output_path, fps=24)
    print("Video generated:", output_path)
else:
    print("No valid clips generated.")