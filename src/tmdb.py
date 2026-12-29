import os

import requests
from dotenv import load_dotenv

load_dotenv()


def fetch_poster(movie_id):
    key = os.getenv("TMDB_API_KEY") or os.getenv("API_KEY")
    if not key:
        return None
    try:
        response = requests.get(
            f"https://api.themoviedb.org/3/movie/{movie_id}",
            params={"api_key": key},
            timeout=4,
        )
        response.raise_for_status()
        path = response.json().get("poster_path")
    except (requests.RequestException, ValueError, AttributeError):
        return None
    return f"https://image.tmdb.org/t/p/w500{path}" if path else None
