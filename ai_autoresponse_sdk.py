import json
import os
import random
import asyncio
import httpx
from langdetect import detect
import nest_asyncio
import re

# -------------------------------
# Apply nest_asyncio
# -------------------------------
nest_asyncio.apply()

# -------------------------------
# API Setup
# -------------------------------
API_KEY = os.getenv("GEMINI_API_KEY", "YOUR_GEMINI_API_KEY")
API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-lite:generateContent"

if not API_KEY:
    raise ValueError("No Gemini API key found. Set GEMINI_API_KEY environment variable.")

# -------------------------------
# Transliteration dictionary
# -------------------------------
transliteration_dict = {
    "hi": ["tum","kaise","ho","main","thik","kya","hai","acha","nahi","mera","naam","kaun","kab","kyun","kaam","dhanyavaad","shukriya","pyaar","mujhe","tumhe","achha","sab","bahut","sundar","ghar","dost","khushi","udaas","maaf"],
    "mr": ["tu","kase","aahes","mi","barobar","kay","nai","majha","nav","kasa","kahi","ho","tumhi","mala","tula","chhan","sang","thoda","ghar","dost","majha","khushi","dukha","shukriya","maaf","prem"],
    "te": ["meeru","ela","unnaaru","naa","bagunnanu","emiti","naaku","maku","evvaru","ekkada","elaa","chala","manchi","meeku","nenu","mee","dhanyavadalu","prema","chusthunna","santosham","kopam","madhuram","maaku","nee","tana","chinna","pedda"],
    "es": ["hola","como","estas","buenos","dias","buenas","noches","gracias","amigo","amiga","bien","mal","por","favor","lo","siento","te","quiero","mucho","adios","hasta","luego","que","tal","si","no","bienvenido","feliz","triste","amor"]
}

# -------------------------------
# Helper functions
# -------------------------------
def detect_language(text: str) -> str:
    try:
        lang = detect(text)
        if lang in ["en", "es", "hi", "mr", "te"]:
            return lang
    except:
        pass
    words = text.lower().split()
    for code, word_list in transliteration_dict.items():
        if any(word in word_list for word in words):
            return code
    return "unknown"

def is_phonetic(text: str) -> bool:
    return all(c.isascii() for c in text.replace(" ",""))

def has_emotion(text: str) -> bool:
    emotion_words = ["happy","sad","love","lol","excited","angry","😊","😢","😍","😎","😂","😭","😅","😲"]
    text_lower = text.lower()
    return any(word in text_lower for word in emotion_words)

def is_question(text: str) -> bool:
    text_lower = text.strip().lower()
    question_starters = [
        "can", "could", "will", "would", "shall", "should",
        "is", "are", "am", "was", "were", "do", "does", "did",
        "have", "has", "had", "may", "might", "must"
    ]
    question_words = ["who","what","when","where","why","how","which","whom","whose"]
    return (
        text.strip().endswith("?") or
        any(text_lower.startswith(word + " ") for word in question_starters) or
        any(word in text_lower.split() for word in question_words)
    )

# -------------------------------
# Gemini API Call
# -------------------------------
async def call_gemini_api_async(prompt, max_retries=3):
    payload = {"contents":[{"parts":[{"text":prompt}]}],"generationConfig":{"responseMimeType":"application/json"}}
    async with httpx.AsyncClient(timeout=20) as client:
        for i in range(max_retries):
            try:
                response = await client.post(f"{API_URL}?key={API_KEY}", json=payload)
                response.raise_for_status()
                result = response.json()
                content = result['candidates'][0]['content']['parts'][0]['text']
                try:
                    data = json.loads(content)
                    suggestions = data.get("suggestions",[])
                except json.JSONDecodeError:
                    match = re.search(r'\[.*?\]', content)
                    if match:
                        suggestions = json.loads(match.group())
                    else:
                        suggestions = [line.strip() for line in content.split("\n") if line.strip()]
                return suggestions[:3]
            except Exception as e:
                continue
    return []

# -------------------------------
# Generate Responses
# -------------------------------
async def generate_responses_async(message: str):
    lang = detect_language(message)
    phonetic = is_phonetic(message)
    emoji_rule = ("At least one reply can be emoji-only if emotion detected."
                  if has_emotion(message) else "No emoji-only reply required.")
    
    if is_question(message):
        prompt_text = f"""
You are a human assistant chatting naturally. The user asked:
"{message}"

Instructions:
1️⃣ Reply 1: Positive, friendly, casual.
2️⃣ Reply 2: Negative, but polite.
3️⃣ Reply 3: Neutral, natural.
4️⃣ Replies should be short (2–6 words or emoji), human-like.
5️⃣ Maintain user's language: {lang} and phonetic style: {phonetic}.
6️⃣ Include emojis naturally if appropriate.
7️⃣ Format as JSON: {{"suggestions": ["reply1","reply2","reply3"]}}
"""
    else:
        prompt_text = f"""
You are a human-like assistant. The user said:
"{message}"

Rules:
- Replies must be short (2–6 words), polite, and human-like.
- Use emojis naturally.
- {emoji_rule}
- Replies must match user's language: {lang}.
- Preserve phonetic style if input is typed in English letters.
- Give exactly 3 human-feeling replies.
- Format as JSON: {{"suggestions": ["reply1","reply2","reply3"]}}
"""
    suggestions = await call_gemini_api_async(prompt_text)
    
    # Fallback if API fails
    while len(suggestions) < 3:
        suggestions.append(random.choice(["Got it! 😎", "Hmm, okay...", "Alright!", "Sure thing! 😊"]))
    return suggestions[:3]

# -------------------------------
# Public SDK function
# -------------------------------
def get_suggestions(message: str):
    loop = asyncio.get_event_loop()
    return loop.run_until_complete(generate_responses_async(message))
