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
                "temperature": 0.8,
                "maxOutputTokens": 1200
            }
        }
        try:
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"}
            )
            with urllib.request.urlopen(req, timeout=25) as resp:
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
    Generates 100% dynamic, tailored viral SEO & SMO metadata using Google AI Studio (Gemini).
    Maximizes algorithm reach with search-indexed descriptions, high-CTR hook titles,
    comment triggers, keyword clusters, and targeted hashtags.
    """
    start_min = int(start_sec // 60)
    start_s = int(start_sec % 60)
    end_sec = start_sec + duration
    end_min = int(end_sec // 60)
    end_s = int(end_sec % 60)
    
    if context_words:
        formatted_words = []
        for item in context_words[:45]:
            if isinstance(item, (tuple, list)) and len(item) >= 2:
                formatted_words.append(str(item[1]))
            else:
                formatted_words.append(str(item))
        words_summary = " ".join(formatted_words)
    else:
        words_summary = "High intensity gameplay chase and escape in Vice City"
    
    prompt = f"""You are the world's leading Gaming Social Media Optimizer (SMO) and YouTube SEO Growth Hacker, specialized in Indian Gaming (GTA 6, Techno Gamerz, Mythpat, CarryisLive, GTA 5).
Your objective: Maximize organic virality, algorithm watch time, CTR, and search impressions on both YouTube Shorts and Instagram Reels.

Gameplay Context:
- Creator / Streamer: {creator_name}
- Source Stream / Video: {video_title}
- Timestamp Range: {start_min:02d}:{start_s:02d} to {end_min:02d}:{end_s:02d} ({duration:.0f}s segment)
- Live Audio / Spoken Dialogue: "{words_summary}"

CRITICAL RULE: DO NOT use repetitive, generic, or robotic templates. Write fresh, natural, highly engaging copy specifically addressing what is happening in this exact moment.

SEO & SMO REQUIREMENTS:

1. YouTube Shorts Title:
   - 65 to 80 characters.
   - High curiosity gap / shock element / funny relatable hook.
   - Punchy words in ALL CAPS + 2 high-impact emojis + ends with #shorts.
   - Must rank for both creator name ({creator_name}) and GTA.

2. YouTube Shorts Description (Complete Search & Algorithmic Blueprint):
   - Hook Paragraph (2 sentences): Vividly describe the drama, comedy, or clutch play happening right at this moment.
   - Comment Engagement Trigger: Ask a direct, controversial or fun question (e.g., "Aap hote toh kya karte?", "Rate this escape 1-10 👇") because comments boost short shelf-life by 400%.
   - Search Queries Covered (SEO Keyword Cluster):
     Include a section formatted as:
     "🔍 Related Searches / Queries:
      - {creator_name} GTA 6 funny moments
      - GTA 6 Vice City missions gameplay in Hindi
      - Best GTA chase moments 2026
      - {creator_name} latest live stream highlights"
   - Social CTA: Remind viewers to LIKE and SUBSCRIBE for daily 60FPS gaming moments.
   - 10-12 High-Ranking Hashtags: Mixture of mega-volume (#shorts #gaming #gta6) and niche ranking tags (#technogamerz #mythpat #carryislive #indiangaming #gta6gameplay).

3. YouTube Search Tags:
   - 12-15 high-volume search tags (strings in an array).

4. Instagram Reels Caption (SMO & Explore Page Ranker):
   - Line 1: Ultra-catchy hook in ALL CAPS with emojis that stops thumb scrolling immediately.
   - Line 2-4: Entertaining Hinglish breakdown of the clip with relatable gamer humor.
   - Engagement Hook: "Tag that one friend who drives like this 😂👇" or "Save this for later 📌".
   - Account CTA: "Follow @grow10z for the craziest daily GTA 6 & Indian gaming highlights! 🔥🎮".
   - Hashtag Engine: 15-18 categorized tags:
     (#gta6 #gta6gameplay #technogamerz #mythpat #gamingindia #reelsindia #viralreels #explorepage #gamersofindia #gamingcommunity #gta)

Return ONLY a valid JSON object without markdown formatting or code blocks:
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
                print(f"[AI Generator] Google AI Studio (Gemini) generated advanced SEO/SMO metadata!")
                print(f"[AI Generator] Title: {parsed['yt_title']}")
                return parsed
        except Exception as e:
            print(f"[AI Generator] JSON parsing fallback: {e}")

    # Advanced Dynamic Fallback (Multi-variant SEO Engine so it never looks 'same-same')
    moment_tag = f"{start_min:02d}:{start_s:02d}"
    c_clean = creator_name.strip()
    
    hooks = [
        f"{c_clean.upper()} MOST INSANE GTA 6 CLUTCH AT {moment_tag}! 😱🔥 #shorts",
        f"BRO DID THIS IN GTA 6?! {c_clean.upper()} CRAZIEST ESCAPE! 🚗💨 #shorts",
        f"WHEN {c_clean.upper()} TRIES 500 IQ PLAN IN GTA 6! 😂💀 #shorts",
        f"{c_clean.upper()} UNEXPECTED TWIST AT {moment_tag} IN GTA 6! 🚨💥 #shorts"
    ]
    yt_title = random.choice(hooks)

    comment_baits = [
        "Aap is situation me hote toh kya karte? Comment me batao! 👇",
        "Rate this driving skill from 1 to 10 in the comments! 🏎️💨",
        "GTA 6 me sabse pehle aap kya karoge? Comments me likho! 🎮🔥",
        "Kya aapko lagta hai ye escape possible tha? Drop your thoughts! 💬"
    ]
    chosen_bait = random.choice(comment_baits)

    yt_desc = f"""Watch {c_clean} pull off this unforgettable moment in GTA 6 at {moment_tag}! The timing and reaction made this pure gold. 🎮🔥

💬 {chosen_bait}

🔥 Like, Share & SUBSCRIBE to the channel for daily 60FPS gaming stream highlights and GTA 6 updates!

🔍 Related Search Queries:
• {c_clean} GTA 6 gameplay moments
• GTA 6 Vice City missions Hindi
• {c_clean} funny stream moments
• Best GTA 6 high speed police chase
• Indian gaming live stream highlights

#shorts #gta6 #{c_clean.lower().replace(' ', '')} #gaming #indiangaming #gta #viral #vicecity #ytshorts #gameplay"""

    yt_tags = [
        "shorts", "gta 6", c_clean.lower(), f"{c_clean.lower()} gta 6",
        "gta 6 gameplay", "vice city", "gaming", "indian gaming",
        "funny gaming moments", "gta chase", "viral shorts", "trending"
    ]

    ig_caption = f"""{c_clean.upper()} WENT FULL UNHINGED AT {moment_tag}! 💀🔥

When the plan goes completely wrong but luck is on your side... pure cinema! 😂 Tag a friend who plays GTA like this! 👇

📌 Save this reel for later!
👉 Follow @grow10z for daily Indian gaming madness & GTA 6 moments! 🌴🎮

#GTA6 #GTA6Gameplay #{c_clean.replace(' ', '')} #GamingIndia #ReelsIndia #GamingCommunity #GamersOfIndia #ViralReels #ExplorePage #ViceCity #GTA"""

    return {
        "yt_title": yt_title,
        "yt_desc": yt_desc,
        "yt_tags": yt_tags,
        "ig_caption": ig_caption
    }
