from fastapi import FastAPI
from pydantic import BaseModel
import yt_dlp
from groq import Groq
import os

app = FastAPI()

# Groq API Key-ஐ Render-ன் Environment Variables-ல் சேர்க்கவும்
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

class VideoRequest(BaseModel):
    url: str

@app.get("/")
def home():
    return {"status": "FastAPI Server is running!"}

@app.post("/process-video")
def process_video(data: VideoRequest):
    # YouTube வீடியோவின் தலைப்பை (Title) எடுக்கும் அடிப்படை கோட்
    ydl_opts = {'quiet': True}
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(data.url, download=False)
        title = info.get('title', 'No title')

    # Groq AI மூலம் பதில் பெறுதல்
    chat_completion = client.chat.completions.create(
        messages=[
            {"role": "user", "content": f"Summarize or explain this video topic: {title}"}
        ],
        model="llama3-8b-8192",
    )
    
    return {
        "video_title": title,
        "ai_response": chat_completion.choices[0].message.content
  }
