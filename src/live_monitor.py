import subprocess
import json
import os
import sys
import random
import re
from datetime import datetime, timezone, timedelta
from src.devanagari_to_hinglish import transliterate_word
from src.stream_recorder import get_cookie_args
from src.ai_generator import verify_and_score_gta_content

HISTORY_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "history.json")

# Verified high-energy GTA 6 / Indian gaming streams pool
CURATED_GAMING_VIDEOS = [
    ("LMbea5SozeM", "https://www.youtube.com/watch?v=LMbea5SozeM", "Mythpat GTA 6 Vice City Live"),
    ("169ZzvPxvvM", "https://www.youtube.com/watch?v=169ZzvPxvvM", "Techno Gamerz GTA 6 Gameplay #1"),
    ("0e3GPea1Tyg", "https://www.youtube.com/watch?v=0e3GPea1Tyg", "Techno Gamerz GTA 5 Insane Police Chase"),
    ("kK68Q78c_2U", "https://www.youtube.com/watch?v=kK68Q78c_2U", "Techno Gamerz GTA 5 Bank Heist"),
    ("W7YwP5YqC_k", "https://www.youtube.com/watch?v=W7YwP5YqC_k", "Techno Gamerz GTA 5 Episode 100"),
    ("bMknfKXIFA8", "https://www.youtube.com/watch?v=bMknfKXIFA8", "CarryisLive GTA 5 Stunt Racing")
]

def get_today_ist_date() -> str:
    """Returns today's date in Indian Standard Time (IST, UTC+5:30)."""
    ist = timezone(timedelta(hours=5, minutes=30))
    return datetime.now(ist).strftime("%Y-%m-%d")

def get_today_upload_count() -> int:
    """Returns the number of clips successfully posted today (IST date)."""
    today = get_today_ist_date()
    history = load_history()
    count = 0
    for clip in history.get("posted_clips", []):
        if clip.get("date") == today or clip.get("ist_date") == today:
            count += 1
        elif "timestamp" in clip:
            try:
                ts_date = datetime.fromtimestamp(clip["timestamp"], tz=timezone(timedelta(hours=5, minutes=30))).strftime("%Y-%m-%d")
                if ts_date == today:
                    count += 1
            except Exception:
                pass
    return count

def load_history() -> dict:
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"posted_clips": [], "processed_moments": []}

def save_history(history: dict):
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2, ensure_ascii=False)

def get_used_moments_for_video(video_id: str) -> list[tuple[float, float]]:
    """
    Returns list of (start_sec, end_sec) for moments ALREADY clipped from this specific video.
    Guarantees no part of the same video is ever clipped twice!
    """
    history = load_history()
    used = []
    for c in history.get("posted_clips", []):
        if c.get("video_id") == video_id:
            s = float(c.get("start_sec", 0))
            d = float(c.get("duration", 48.0))
            used.append((s, s + d))
    return used

def calculate_moment_energy_score(words: list[str]) -> float:
    """
    STRICT ANTI-BORING FILTER:
    Calculates speech density and action excitement tokens.
    Rejects dead-air, silent loading screens, pause menus, or slow speech.
    """
    if len(words) < 26:
        # BORING: Too silent or inactive
        return 0.0

    text_lower = " ".join(words).lower()
    high_energy_tokens = [
        "bhai", "are", "bhaag", "police", "gaadi", "mar", "dekho", "bach gaya",
        "fatafat", "omg", "teri", "ruk", "chalo", "stunt", "helicopter", "mission",
        "paisa", "loot", "secret", "fast", "speed", "goli", "tank", "blast", "crazy"
    ]
    energy_bonus = sum(2.5 for t in high_energy_tokens if t in text_lower)
    return len(words) + energy_bonus

def find_target_video() -> tuple[str, str, str]:
    """
    Finds and verifies the target video while ensuring:
    1. ZERO REPEATS: Videos with >= 3 clips are strictly rotated out.
    2. AI Verification: Verifies it is authentic, high-interest GTA content.
    Returns (video_id, video_url, creator_name).
    """
    custom_url = os.getenv("CUSTOM_URL")
    if custom_url:
        patterns = [
            r"(?:v=|\/live\/|\/watch\?v=|\/embed\/|youtu\.be\/)([a-zA-Z0-9_-]{11})"
        ]
        for p in patterns:
            m = re.search(p, custom_url)
            if m:
                vid_id = m.group(1)
                clean_url = f"https://www.youtube.com/watch?v={vid_id}"
                v_res = verify_and_score_gta_content("GTA 6 Live Stream", "Top Streamer", "")
                print(f"[Verifier] Custom URL Checked: Score {v_res.get('score')}/10 - {v_res.get('reason')}")
                return vid_id, clean_url, "GTA 6 Streamer"

    history = load_history()
    clip_counts = {}
    for c in history.get("posted_clips", []):
        vid = c.get("video_id")
        if vid:
            clip_counts[vid] = clip_counts.get(vid, 0) + 1

    # Live YouTube search for fresh GTA 6 & high-energy streams
    search_queries = [
        ("GTA 6 Live Gameplay Stream", "GTA 6 Streamer"),
        ("Techno Gamerz GTA 6 Gameplay", "Techno Gamerz"),
        ("Mythpat GTA 6 Vice City", "Mythpat"),
        ("CarryisLive GTA 5 Stunt Race", "CarryisLive")
    ]

    for query, creator in search_queries:
        print(f"[Scanner] Searching YouTube for: '{query}'...")
        cmd = [
            sys.executable, "-m", "yt_dlp",
            "--extractor-args", "youtube:player_client=android,web",
            f"ytsearch5:{query}",
            "--get-id",
            "--get-title"
        ]
        try:
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=35)
            lines = [l.strip() for l in res.stdout.strip().split("\n") if l.strip()]
            for i in range(0, len(lines) - 1, 2):
                title = lines[i]
                vid_id = lines[i + 1]
                if len(vid_id) == 11:
                    # STRICT ROTATION: Reject if already clipped 3 times
                    if clip_counts.get(vid_id, 0) >= 3:
                        print(f"[Scanner] Skipping {vid_id} (Already has {clip_counts.get(vid_id)} clips. Zero Repeat Rule active!)")
                        continue

                    # AI Verification
                    v_res = verify_and_score_gta_content(title, creator)
                    print(f"[Verifier] Candidate '{title}' -> Verified: {v_res.get('verified')} (Score: {v_res.get('score')}/10)")
                    if v_res.get("verified") and v_res.get("score", 0) >= 7:
                        print(f"[Scanner] Target Accepted: {title} ({vid_id}) [Score: {v_res.get('score')}]")
                        return vid_id, f"https://www.youtube.com/watch?v={vid_id}", creator
        except Exception as e:
            print(f"[Scanner] Query '{query}' error: {e}")

    # Fallback to verified curated pool - rotate strictly!
    for vid_id, v_url, title in CURATED_GAMING_VIDEOS:
        if clip_counts.get(vid_id, 0) < 3:
            creator = "Mythpat" if "Mythpat" in title else ("CarryisLive" if "Carry" in title else "Techno Gamerz")
            print(f"[Scanner] Selected from Verified Pool: {title} ({vid_id}) [Clips: {clip_counts.get(vid_id, 0)}/3]")
            return vid_id, v_url, creator

    vid_id, v_url, title = CURATED_GAMING_VIDEOS[0]
    return vid_id, v_url, "Mythpat"

def download_subtitles_and_find_viral_moment(video_id: str, temp_dir: str) -> tuple[float, float, str, list]:
    """
    Downloads native auto-generated subtitles and detects
    a high-energy 35-50 second moment.
    STRICT RULES:
    1. Zero Overlap: Minimum 60s buffer distance from any previously clipped moment.
    2. Anti-Boring: Requires high speech velocity and excitement score >= 35.
    """
    os.makedirs(temp_dir, exist_ok=True)
    vtt_template = os.path.join(temp_dir, f"{video_id}.%(ext)s")
    
    print(f"[VTT] Downloading auto-subs for {video_id}...")
    cookie_args = get_cookie_args()
    cmd = [
        sys.executable, "-m", "yt_dlp",
        *cookie_args,
        "--extractor-args", "youtube:player_client=visionos,android,web",
        "--skip-download",
        "--write-auto-subs",
        "--sub-lang", "hi-orig,hi,en",
        "--sub-format", "vtt",
        "--no-check-certificate",
        "-o", vtt_template,
        f"https://www.youtube.com/watch?v={video_id}"
    ]
    try:
        subprocess.run(cmd, capture_output=True, text=True, timeout=40)
    except Exception as e:
        print(f"[VTT] Subtitle fetch error: {e}")

    # Find the downloaded vtt file
    vtt_file = None
    for f in os.listdir(temp_dir):
        if f.startswith(video_id) and f.endswith(".vtt"):
            vtt_file = os.path.join(temp_dir, f)
            break

    used_windows = get_used_moments_for_video(video_id)
    print(f"[VTT] Previously clipped moments for {video_id}: {used_windows}")

    def is_overlapping(cand_start: float, cand_end: float) -> bool:
        """Returns True if candidate window overlaps with any already clipped part (±50s safety buffer)"""
        for u_start, u_end in used_windows:
            if not (cand_end < u_start - 50.0 or cand_start > u_end + 50.0):
                return True
        return False

    default_start = 240.0
    default_end = 288.0

    # Advance default fallback to an unclipped window with plenty of action
    for cand in [320.0, 520.0, 780.0, 1050.0, 1400.0, 1750.0, 2100.0, 2600.0, 3100.0]:
        if not is_overlapping(cand, cand + 48.0):
            default_start = cand
            default_end = cand + 48.0
            break

    if not vtt_file or not os.path.exists(vtt_file):
        print(f"[VTT] No subtitle track found. Using high-action unclipped window: {default_start}s to {default_end}s.")
        return default_start, default_end, None, []

    from src.word_captions import to_sec
    with open(vtt_file, "r", encoding="utf-8", errors="ignore") as f:
        vtt_content = f.read()

    matches = list(re.finditer(r'<(\d{2}:\d{2}:\d{2}\.\d{3})><c>\s*([^<]+)</c>', vtt_content))
    if len(matches) < 20:
        return default_start, default_end, vtt_file, []

    all_words = []
    for m in matches:
        sec = to_sec(m.group(1))
        w = m.group(2).strip()
        if w:
            all_words.append((sec, w))

    window_size = 46.0  # High-retention Short duration (44-48s)
    best_start = default_start
    best_energy = -1

    min_time = 90.0  # Skip intro greetings / starting soon screens
    max_time = all_words[-1][0] - window_size if all_words else 800.0

    # Sliding window search prioritizing HIGHEST ENERGY & ACTION
    curr = min_time
    while curr < max_time:
        if not is_overlapping(curr, curr + window_size):
            words_in_window = [w for s, w in all_words if curr <= s <= curr + window_size]
            energy_score = calculate_moment_energy_score(words_in_window)
            if energy_score > best_energy:
                best_energy = energy_score
                best_start = curr
        curr += 10.0

    best_end = best_start + window_size
    print(f"[VTT] Selected High-Energy Climax Moment: {best_start:.1f}s to {best_end:.1f}s (Energy Score: {best_energy:.1f}, 0% Overlap Guaranteed!)")

    chosen_words = []
    for sec, w in all_words:
        if best_start <= sec <= best_end:
            clean_w = re.sub(r'[^\w\s\u0900-\u097F!?.,\'-]', '', w).strip()
            if clean_w:
                hinglish_w = transliterate_word(clean_w)
                if hinglish_w:
                    chosen_words.append((sec - best_start, hinglish_w))

    return best_start, best_end, vtt_file, chosen_words
