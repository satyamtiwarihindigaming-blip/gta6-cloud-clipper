import subprocess
import os
import sys

def get_cookie_args():
    """Returns --cookies flag if cookies.txt exists and is valid."""
    for candidate in ["cookies.txt", "youtube_cookies.txt"]:
        if os.path.exists(candidate) and os.path.getsize(candidate) > 50:
            return ["--cookies", candidate]
    return []

def record_slice_segment(stream_url: str, output_path: str, start_sec: float, duration: float = 48.0) -> bool:
    """
    Downloads precision 1080p HD highlight slice using python -m yt_dlp.
    Tries multiple client architectures (visionOS, POT Web, Android, TV).
    """
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    end_sec = start_sec + duration

    start_m = int(start_sec // 60)
    start_s = int(start_sec % 60)
    end_m = int(end_sec // 60)
    end_s = int(end_sec % 60)

    section_str = f"*{start_m:02d}:{start_s:02d}-{end_m:02d}:{end_s:02d}"
    print(f"[Downloader] Downloading 1080p HD stream slice ({section_str}) from {stream_url}...")

    base_no_ext = os.path.splitext(output_path)[0]
    out_template = f"{base_no_ext}.%(ext)s"
    target_mp4 = f"{base_no_ext}.mp4"
    cookie_args = get_cookie_args()

    # (strategy_name, extra_args, use_cookies)
    strategies = [
        ("visionOS Client (Bypass Bot Check)", [
            "--extractor-args", "youtube:player_client=visionos,android",
            "-f", "bestvideo[height<=1080]+bestaudio/best[height<=1080]/best"
        ], False),
        ("Android & Web Client", [
            "--extractor-args", "youtube:player_client=android,web",
            "-f", "bestvideo[height<=1080]+bestaudio/best[height<=1080]/best"
        ], False),
        ("POT Provider Sidecar (Web Client)", [
            "--extractor-args", "youtubepot-bgutilhttp:base_url=http://127.0.0.1:4416",
            "--extractor-args", "youtube:player_client=web",
            "--js-runtimes", "deno",
            "-f", "bestvideo[height<=1080]+bestaudio/best[height<=1080]/best"
        ], True),
        ("TV & Web Embedded Client", [
            "--extractor-args", "youtube:player_client=tv,web_embedded;player_skip=webpage",
            "-f", "bestvideo[height<=1080]+bestaudio/best[height<=1080]/best"
        ], False),
        ("iOS Client (No Cookies)", [
            "--extractor-args", "youtube:player_client=ios",
            "-f", "bestvideo[height<=1080]+bestaudio/best[height<=1080]/best"
        ], False),
        ("Web Client with Cookies", [
            "--extractor-args", "youtube:player_client=web",
            "-f", "bestvideo[height<=1080]+bestaudio/best[height<=1080]/best"
        ], True)
    ]

    for name, extra_args, use_cookies in strategies:
        c_args = cookie_args if (use_cookies and cookie_args) else []
        cmd = [
            sys.executable, "-m", "yt_dlp",
            *c_args,
            *extra_args,
            "--download-sections", section_str,
            "--force-keyframes-at-cuts",
            "--merge-output-format", "mp4",
            "--no-check-certificate",
            "-o", out_template,
            stream_url
        ]
        try:
            print(f"[Downloader] Trying: {name} (Cookies: {'Yes' if c_args else 'No'})...")
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
            
            # Check for output mp4 or any format merged to mp4
            candidates = [target_mp4, f"{base_no_ext}.mkv", f"{base_no_ext}.webm"]
            for cand in candidates:
                if os.path.exists(cand) and os.path.getsize(cand) > 100000:
                    if cand != output_path:
                        # Convert to mp4 if needed
                        if not cand.endswith(".mp4"):
                            subprocess.run(["ffmpeg", "-y", "-i", cand, "-c", "copy", output_path], capture_output=True)
                            os.remove(cand)
                        else:
                            os.replace(cand, output_path)
                    print(f"[Downloader] SUCCESS ({name}): Saved to {output_path} ({os.path.getsize(output_path)} bytes)")
                    return True

            err_snippet = res.stderr[-200:].replace('\n', ' ') if res.stderr else "No output"
            print(f"[Downloader] {name} failed: {err_snippet}")
        except Exception as e:
            print(f"[Downloader] {name} exception: {e}")

    return False
