import os
import json
import urllib.request

BUFFER_GRAPHQL_URL = "https://api.buffer.com/graphql"

def check_post(token: str, post_id: str):
    query = """
    query GetPost($id: RecordID!) {
      post(id: $id) {
        id
        status
        channelService
        error {
          message
        }
        assets {
          ... on VideoAsset {
            url
          }
        }
      }
    }
    """
    req = urllib.request.Request(
        BUFFER_GRAPHQL_URL,
        data=json.dumps({"query": query, "variables": {"id": post_id}}).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            print(json.dumps(data, indent=2))
    except Exception as e:
        print(f"Error: {e}")

def main():
    token = os.getenv("BUFFER_TOKEN")
    if not token:
        print("No token")
        return
    check_post(token, "6b0c3203ccd8867028fda96c")

if __name__ == "__main__":
    main()
