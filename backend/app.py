from flask import Flask, request, jsonify
import requests
import re

app = Flask(__name__)

# Replace with your Genius API token
GENIUS_API_TOKEN = "YOUR_GENIUS_ACCESS_TOKEN"
BASE_URL = "https://api.genius.com"

# Common R&B adlibs
ADLIBS = ["ooh", "yeah", "baby", "uh-huh", "girl", "mmm", "oh no", "whoa"]

def search_song(song_title):
    """Search for a song on Genius and return the song ID."""
    headers = {"Authorization": f"Bearer {GENIUS_API_TOKEN}"}
    response = requests.get(f"{BASE_URL}/search", headers=headers, params={"q": song_title})
    data = response.json()
    hits = data["response"]["hits"]
    if hits:
        return hits[0]["result"]["id"]
    return None

def get_lyrics_url(song_id):
    """Fetch song URL (lyrics page). Genius API doesn’t give full lyrics directly."""
    headers = {"Authorization": f"Bearer {GENIUS_API_TOKEN}"}
    response = requests.get(f"{BASE_URL}/songs/{song_id}", headers=headers)
    data = response.json()
    return data["response"]["song"]["url"]

def fetch_lyrics_from_page(url):
    """Scrape lyrics text (simple regex scraping)."""
    page = requests.get(url).text
    # This regex is hacky but works for MVP
    lyrics = re.findall(r'<div.*?Lyrics__Container.*?>(.*?)</div>', page, re.S)
    lyrics_text = " ".join(lyrics)
    clean = re.sub(r"<.*?>", "", lyrics_text)  # strip HTML
    return clean.lower()

def detect_adlibs(lyrics):
    """Count adlibs in lyrics text."""
    counts = {adlib: lyrics.count(adlib) for adlib in ADLIBS}
    total = sum(counts.values())
    return counts, total

@app.route("/classify", methods=["POST"])
def classify_song():
    data = request.get_json()
    song_title = data.get("song")
    song_id = search_song(song_title)
    if not song_id:
        return jsonify({"error": "Song not found"}), 404
    
    lyrics_url = get_lyrics_url(song_id)
    lyrics = fetch_lyrics_from_page(lyrics_url)
    counts, total = detect_adlibs(lyrics)
    
    result = {
        "song": song_title,
        "lyrics_url": lyrics_url,
        "adlib_counts": counts,
        "total_adlibs": total,
        "classification": "Likely R&B" if total >= 3 else "Unlikely R&B"
    }
    return jsonify(result)

if __name__ == "__main__":
    app.run(debug=True)
