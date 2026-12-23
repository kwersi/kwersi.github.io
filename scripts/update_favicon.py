
import hashlib
import json
import os
import re
import urllib.parse
import urllib.request

STEAM_ID = "76561198354031646"
API_KEY = os.environ["STEAM_API_KEY"]

params = urllib.parse.urlencode({
    "key": API_KEY,
    "steamids": STEAM_ID
})

api_url = (
    "https://api.steampowered.com/ISteamUser/"
    f"GetPlayerSummaries/v2/?{params}"
)

with urllib.request.urlopen(api_url) as response:
    data = json.loads(response.read())

players = data["response"]["players"]

if not players:
    raise RuntimeError("Steam profile not found")

avatar_url = players[0]["avatarfull"]

with urllib.request.urlopen(avatar_url) as response:
    avatar = response.read()

version = hashlib.sha256(avatar).hexdigest()[:12]

with open("favicon.jpg", "wb") as file:
    file.write(avatar)

with open("index.html", "r", encoding="utf-8") as file:
    html = file.read()

favicon_tag = (
    f'<link rel="icon" type="image/jpeg" '
    f'href="/favicon.jpg?v={version}" />'
)

pattern = r'<link rel="icon"[^>]*>'

if re.search(pattern, html):
    html = re.sub(pattern, favicon_tag, html)
else:
    html = html.replace(
        '<link rel="canonical"',
        favicon_tag + '\n<link rel="canonical"',
        1
    )

with open("index.html", "w", encoding="utf-8") as file:
    file.write(html)

print(f"Updated favicon: {version}")
