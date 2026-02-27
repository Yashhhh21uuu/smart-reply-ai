# AI Auto-Response SDK

This Python SDK provides human-like AI responses for any text input using the Gemini API from Google.
It supports questions, emotions, multilingual text, and phonetic text.

## Installation
1. Download or clone the SDK folder (AI_AutoResponse_SDK).
2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Get Gemini API Key
Follow these steps:
1. Create a Google Cloud Project.
2. Enable Gemini API (Generative Language API).
3. Create API Key and copy it.
4. Set environment variable:
Windows CMD: set GEMINI_API_KEY="your_api_key_here"
Linux/macOS: export GEMINI_API_KEY="your_api_key_here"

## Usage
```python
from ai_autoresponse_sdk import get_suggestions

user_message = "Hi, how are you?"
responses = get_suggestions(user_message)

print("AI Suggestions:", responses)
```

## Notes
- Keep API key private.
- No caching; responses are live.
- Fallback responses included if API fails.
