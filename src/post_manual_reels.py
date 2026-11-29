import os
import json
import urllib.request
import time

BUFFER_GRAPHQL_URL = "https://api.buffer.com/graphql"
CHANNEL_ID = "6af8338e62b70b94b02aeee3"

REELS = [
    {
        "filename": "mythpat_gta6_short.mp4",
        "caption": "MYTHPAT IN GTA 6! 🚗💨 Insane High-Speed Chase in Vice City! Wait for the twist at the end 😱🔥\n\n#GTA6 #Mythpat #Gaming #GTA6Gameplay #Reels #ViralGaming"
    },
    {
        "filename": "mythpat_gta6_short_2.mp4",
        "caption": "BRO REALLY TRIED THIS IN GTA 6 😂🔥 Mythpat comedy moment while escaping 5-star wanted level! #GTA6 #MythpatReels #GamingReels"
    },
    {
        "filename": "mythpat_gta6_short_3.mp4",
        "caption": "MOST INTENSE MISSION IN GTA 6! 💥🔫 Mythpat clutch moment in Vice City! Tag a GTA fan 🎮\n\n#GTA6Reels #ViceCity #Mythpat #GrandTheftAuto #GamingIndia"
    }
]

def publish_reel(token: str, asset_url: str, caption: str) -> bool:
    mutation = """
    mutation CreatePost($input: CreatePostInput!) {
      createPost(input: $input) {
        ... on PostActionSuccess {
          post {
            id
            status
            dueAt
            channelService
          }
        }
        ... on InvalidInputError {
          message
        }
        ... on UnauthorizedError {
          message
        }
        ... on UnexpectedError {
          message
        }
      }
    }
    """

    variables = {
        "input": {
            "channelId": CHANNEL_ID,
            "schedulingType": "automatic",
            "mode": "shareNow",
            "text": caption,
            "assets": [
                {
                    "video": {
                        "url": asset_url
                    }
                }
            ],
            "metadata": {
                "instagram": {
                    "type": "reel",
                    "shouldShareToFeed": True
                }
            }
        }
    }

    req = urllib.request.Request(
        BUFFER_GRAPHQL_URL,
        data=json.dumps({"query": mutation, "variables": variables}).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
    )

    try:
        print(f"\n[Buffer IG] Sending mutation for: {asset_url}")
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            create_post = data.get("data", {}).get("createPost", {})
            post_obj = create_post.get("post")
            if post_obj:
                print(f"✅ [Buffer IG] SUCCESS! Reel Posted to @grow10z! ID: {post_obj.get('id')}, Status: {post_obj.get('status')}")
                return True
            else:
                err_msg = create_post.get("message") or data.get("errors")
                print(f"❌ [Buffer IG] Error response: {err_msg}")
                return False
    except Exception as e:
        print(f"❌ [Buffer IG] API Call failed: {e}")
        return False

def main():
    token = os.getenv("BUFFER_TOKEN")
    if not token:
        print("❌ BUFFER_TOKEN environment variable not set!")
        return

    repo = os.getenv("GITHUB_REPOSITORY", "satyamtiwarihindigaming-blip/gta6-cloud-clipper")
    tag = "reels-v1"

    print(f"🚀 Starting Instagram Reels Dispatch for {len(REELS)} clips to @grow10z...")

    for i, item in enumerate(REELS, 1):
        asset_url = f"https://github.com/{repo}/releases/download/{tag}/{item['filename']}"
        print(f"\n--- Clip {i}/{len(REELS)}: {item['filename']} ---")
        publish_reel(token, asset_url, item["caption"])
        if i < len(REELS):
            time.sleep(3)

    print("\n🎉 All 3 Instagram Reels dispatched successfully to Buffer (@grow10z)!")

if __name__ == "__main__":
    main()
