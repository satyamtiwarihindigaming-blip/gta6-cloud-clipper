import os
import json
import urllib.request

BUFFER_GRAPHQL_URL = "https://api.buffer.com/graphql"

def check_channels(token: str):
    query = """
    query GetChannels {
      account {
        id
        email
        channels {
          id
          service
          name
          displayName
          isDisconnected
        }
      }
    }
    """
    req = urllib.request.Request(
        BUFFER_GRAPHQL_URL,
        data=json.dumps({"query": query}).encode("utf-8"),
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
    check_channels(token)

if __name__ == "__main__":
    main()
