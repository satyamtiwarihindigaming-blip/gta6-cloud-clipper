import os
import re
import json
import random
import urllib.request

def get_gemini_api_key() -> str:
    """Retrieves Google AI Studio Gemini API key from env or local config."""
    key = os.getenv("GEMINI_API_KEY")
    if key and len(key.strip()) > 20:
        return key.strip()
    try:
        import sys
        sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
        import config
        key = getattr(config, "GEMINI_API_KEY", "")
        if key and len(key.strip()) > 20:
            return key.strip()
    except Exception:
        pass
    return ""

def call_gemini_api(prompt: str) -> str:
    """Calls Google AI Studio Gemini REST API (gemini-2.5-flash with gemini-1.5-flash fallback)."""
    api_key = get_gemini_api_key()
    if not api_key:
        return ""

    for model in ["gemini-2.5-flash", "gemini-1.5-flash"]:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": 0.7,
                "maxOutputTokens": 600
            }
        }
        try:
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"}
            )
            with urllib.request.urlopen(req, timeout=20) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                text = data["candidates"][0]["content"]["parts"][0]["text"].strip()
                if text:
                    return text
        except Exception as e:
            print(f"[AI Generator] Gemini model {model} attempt note: {e}")

    return ""

def verify_and_score_gta_content(title: str, creator_name: str, sample_text: str = "") -> dict:
    """
    Strict AI verification of GTA 6 / GTA missions & high-interest moments.
    Ensures:
    1. Video is authentic GTA content (missions, high-energy gameplay, vice city, legit streamer gameplay).
    2. Rejects low-effort, static, or fake clickbait.
    3. Scores entertainment/virality rating from 1 to 10.
    """
    prompt = f"""You are a content authenticity and virality verifier for GTA 6 and top gaming highlights.
Evaluate this video candidate:
- Title: {title}
- Creator / Streamer: {creator_name}
- Context / Speech: {sample_text[:400] if sample_text else "Gameplay broadcast"}

Task:
1. Verify if this is genuine, exciting GTA gameplay / mission / stream highlight (or top Indian creator GTA stream like Techno Gamerz, Mythpat, CarryisLive).
2. Rate virality and entertainment interest on a scale from 1 to 10 (10 = insane stunt, mission climax, crazy police chase, funny reaction).
3. If it is boring, pure clickbait with no gameplay, or fake thumbnail scam, mark verified: false.

Respond ONLY with valid JSON:
{{
  "verified": true,
  "score": 8,
  "theme": "Police Chase Climax",
  "reason": "High speed chase with funny commentary"
}}"""

    raw = call_gemini_api(prompt)
    if raw:
        try:
            clean = re.sub(r'```json\s*', '', raw)
            clean = re.sub(r'```\s*', '', clean).strip()
            res = json.loads(clean)
            if "verified" in res and "score" in res:
                return res
        except Exception:
            pass

    # Algorithmic fallback: Check for proven high-energy keywords
    t_lower = title.lower()
    keywords = ["gta", "vice city", "chase", "mission", "heist", "police", "escape", "stunt", "techno", "mythpat", "carry"]
    matches = sum(1 for k in keywords if k in t_lower)
    score = min(6 + matches, 9)
    return {
        "verified": matches >= 1,
        "score": score,
        "theme": "Action Gameplay",
        "reason": f"Matched {matches} high-energy GTA keywords"
    }

def generate_dual_metadata(
    creator_name: str = "Techno Gamerz",
    video_title: str = "GTA 6 Gameplay",
    start_sec: float = 0.0,
    duration: float = 48.0,
    context_words: list = None
) -> dict:
    """
    Generates 100% dynamic, tailored viral metadata using Google AI Studio (Gemini).
    Ensures every clip gets unique high-CTR titles, descriptions, and hashtags for YouTube Shorts & Instagram Reels.
    """
    start_min = int(start_sec // 60)
    start_s = int(start_sec % 60)
    end_sec = start_sec + duration
    end_min = int(end_sec // 60)
    end_s = int(end_sec % 60)
    
    if context_words:
        formatted_words = []
        for item in context_words[:35]:
            if isinstance(item, (tuple, list)) and len(item) >= 2:
                formatted_words.append(str(item[1]))
            else:
                formatted_words.append(str(item))
        words_summary = " ".join(formatted_words)
    else:
        words_summary = "High intensity gameplay chase and escape"
    
    prompt = f"""You are an elite viral strategist for YouTube Shorts and Instagram Reels (Indian Gaming Niche).
Analyze this specific gameplay moment:
- Streamer / Creator: {creator_name}
- Source Video: {video_title}
- Timestamp: {start_min:02d}:{start_s:02d} to {end_min:02d}:{end_s:02d} ({duration:.0f}s clip)
- Dialogue / Gameplay Context: {words_summary}

Craft viral, high-CTR metadata tailored specifically to what happens in this clip so it blows up on the algorithm on BOTH platforms.

RULES:
1. YouTube Shorts Title:
   - Max 75-85 characters.
   - High curiosity hook + ALL CAPS punchy words + 2 relevant emojis + ends with #shorts.
   - Never duplicate previous generic titles.
   
2. YouTube Description:
   - 2-3 sentence high-energy summary of this exact moment.
   - Call to action to like & subscribe.
   - 8-10 trending gaming hashtags (#shorts #gta6 #technogamerz etc.).

3. YouTube Tags:
   - Array of 8-10 relevant search tags.

4. Instagram Reels Caption:
   - Line 1: Explosive hook line in ALL CAPS with emojis.
   - Line 2-3: Engaging conversational Hinglish / English breakdown of the scene.
   - Call to follow @grow10z for daily stream moments.
   - 12-15 high-reach explore hashtags (#viralreels #gaming #gta6 #technogamerz #explorepage etc.).

Output ONLY valid JSON without markdown fences:
{{
  "yt_title": "...",
  "yt_desc": "...",
  "yt_tags": ["..."],
  "ig_caption": "..."
}}"""

    ai_raw = call_gemini_api(prompt)
    if ai_raw:
        clean_json = re.sub(r'```json\s*', '', ai_raw)
        clean_json = re.sub(r'```\s*', '', clean_json).strip()
        try:
            parsed = json.loads(clean_json)
            if "yt_title" in parsed and "ig_caption" in parsed:
                print(f"[AI Generator] Google AI Studio (Gemini) generated dynamic viral metadata!")
                print(f"[AI Generator] YouTube: {parsed['yt_title']}")
                return parsed
        except Exception as e:
            print(f"[AI Generator] JSON parsing fallback: {e}")

    # Dynamic fallback with unique timestamp identifiers
    moment_tag = f"{start_min:02d}:{start_s:02d}"
    c_lower = creator_name.lower()
    if "carry" in c_lower:
        yt_title = f"CARRY CRAZIEST GTA ESCAPE AT {moment_tag}! 💀🔥 (BAL BAL BACHE) #shorts"
        yt_desc = f"CarryisLive attempts the wildest stunts and police chases in GTA! Timestamp: {moment_tag}.\n\nLike & SUBSCRIBE for daily high-energy stream highlights!\n\n#shorts #carryminati #carryislive #gta5 #gta #gaming #viral #ytshorts"
        yt_tags = ["shorts", "carryminati", "carryislive", "gta5", "gta", "gaming", "viral"]
        ig_caption = f"CARRY CRAZIEST ESCAPE AT {moment_tag}! 💀🔥\n\nWhen CarryisLive takes on the cops in GTA... pure comedy! 😂🎮\n\nFollow @grow10z for daily clips!\n\n#carryminati #carryislive #gta #gamingreels #viralreels #explorepage"
    elif "mythpat" in c_lower:
        yt_title = f"MYTHPAT UNREAL GTA 6 MOMENT AT {moment_tag}! 😱🔥 #shorts"
        yt_desc = f"Mythpat experiences peak GTA 6 Vice City action at {moment_tag}!\n\nSubscribe for daily clips!\n\n#shorts #mythpat #gta6 #gaming #viral"
        yt_tags = ["shorts", "mythpat", "gta6", "gaming", "viral"]
        ig_caption = f"MYTHPAT GTA 6 REACTION AT {moment_tag}! 😱🔥\n\nBro was completely speechless! Follow @grow10z for daily moments!\n\n#gta6 #mythpat #gaming #viralreels"
    else:
        yt_title = f"{creator_name.upper()} INSANE GTA 6 CHASE AT {moment_tag}! 🏎️💨 #shorts"
        yt_desc = f"{creator_name} gets caught in an insane Vice City chase at {moment_tag}! 🚨🎮\n\nWatch the full 60FPS action! Like & SUBSCRIBE for daily Indian gaming stream moments!\n\n#shorts #technogamerz #gta6 #gaming #ytshorts #vicecity #viral"
        yt_tags = ["shorts", "technogamerz", "gta6", "gaming", "ytshorts", "vicecity", "viral"]
        ig_caption = f"{creator_name.upper()} IN VICE CITY AT {moment_tag}! 🚨 INSANE ESCAPE! 🔥\n\nWhen the alarm goes off and cops pull up... epic escape! 💀🎮\n\nFollow @grow10z for daily stream moments! 🌴\n\n#gta6 #technogamerz #gaming #reels #vicecity #viralreels #explorepage"

    return {
        "yt_title": yt_title,
        "yt_desc": yt_desc,
        "yt_tags": yt_tags,
        "ig_caption": ig_caption
    }
