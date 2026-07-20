import pandas as pd
import numpy as np
import pickle
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import requests
import streamlit as st

# =============================
# TMDB API Key
# =============================
TMDB_API_KEY = "6d8c694f688c85d7636d5acb51da3d00"
TMDB_BASE = "https://api.themoviedb.org/3"
TMDB_IMG = "https://image.tmdb.org/t/p/w500"

# =============================
# Load Models
# =============================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

@st.cache_resource
def load_models():
    """Load the trained models"""
    try:
        df = pd.read_pickle(os.path.join(BASE_DIR, "df.pkl"))
        tfidf_matrix = pickle.load(open(os.path.join(BASE_DIR, "tfidf_matrix.pkl"), "rb"))
        indices = pickle.load(open(os.path.join(BASE_DIR, "indices.pkl"), "rb"))
        return df, tfidf_matrix, indices
    except FileNotFoundError:
        st.error("⚠️ Model files not found! Please run the data preparation script first.")
        return None, None, None

df, tfidf_matrix, indices = load_models()

# =============================
# TMDB API Functions
# =============================
def get_movie_details(movie_id):
    """Get movie details including trailer from TMDB"""
    try:
        # Get movie details
        url = f"{TMDB_BASE}/movie/{movie_id}"
        params = {"api_key": TMDB_API_KEY, "language": "en-US"}
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
        
        # Get trailer
        trailer_url = None
        trailer_key = None
        
        video_url = f"{TMDB_BASE}/movie/{movie_id}/videos"
        video_params = {"api_key": TMDB_API_KEY, "language": "en-US"}
        
        try:
            video_response = requests.get(video_url, params=video_params, timeout=10)
            videos = video_response.json()
            
            if videos and videos.get("results"):
                # Look for official trailer first
                for video in videos["results"]:
                    if video.get("type") == "Trailer" and video.get("site") == "YouTube":
                        trailer_key = video.get("key")
                        break
                
                # If no trailer, look for any YouTube video
                if not trailer_key:
                    for video in videos["results"]:
                        if video.get("site") == "YouTube":
                            trailer_key = video.get("key")
                            break
                
                # Build URL if we found a key
                if trailer_key:
                    trailer_url = f"https://www.youtube.com/embed/{trailer_key}?autoplay=0&rel=0"
        except:
            pass
        
        return {
            "title": data.get("title", ""),
            "overview": data.get("overview", "No overview available."),
            "release_date": data.get("release_date", "Unknown"),
            "genres": [g["name"] for g in data.get("genres", [])],
            "poster": f"{TMDB_IMG}{data.get('poster_path')}" if data.get("poster_path") else None,
            "backdrop": f"{TMDB_IMG}{data.get('backdrop_path')}" if data.get("backdrop_path") else None,
            "rating": data.get("vote_average", 0),
            "votes": data.get("vote_count", 0),
            "runtime": data.get("runtime", "Unknown"),
            "tagline": data.get("tagline", ""),
            "trailer": trailer_url,
            "trailer_key": trailer_key
        }
    except Exception as e:
        print(f"Error getting movie details: {e}")
        return None

def search_movie(query):
    """Search for a movie by title"""
    try:
        url = f"{TMDB_BASE}/search/movie"
        params = {"api_key": TMDB_API_KEY, "query": query, "language": "en-US"}
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
        
        results = []
        for movie in data.get("results", [])[:20]:  # Get more results for filtering
            # Check if movie has a poster
            poster = f"{TMDB_IMG}{movie.get('poster_path')}" if movie.get("poster_path") else None
            results.append({
                "id": movie.get("id"),
                "title": movie.get("title", ""),
                "year": movie.get("release_date", "")[:4] if movie.get("release_date") else "",
                "poster": poster,
                "has_poster": poster is not None,
                "genre_ids": movie.get("genre_ids", [])  # For genre filtering
            })
        return results
    except Exception as e:
        print(f"Error searching movies: {e}")
        return []

def get_trending_movies():
    """Get trending movies"""
    try:
        url = f"{TMDB_BASE}/trending/movie/day"
        params = {"api_key": TMDB_API_KEY, "language": "en-US"}
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
        
        results = []
        for movie in data.get("results", [])[:20]:
            poster = f"{TMDB_IMG}{movie.get('poster_path')}" if movie.get("poster_path") else None
            results.append({
                "id": movie.get("id"),
                "title": movie.get("title", ""),
                "year": movie.get("release_date", "")[:4] if movie.get("release_date") else "",
                "poster": poster,
                "has_poster": poster is not None,
                "genre_ids": movie.get("genre_ids", [])
            })
        return results
    except Exception as e:
        print(f"Error getting trending movies: {e}")
        return []

# =============================
# Genre Filter Helper
# =============================
# TMDB Genre ID mapping
GENRE_MAP = {
    "Action": 28,
    "Adventure": 12,
    "Animation": 16,
    "Comedy": 35,
    "Crime": 80,
    "Documentary": 99,
    "Drama": 18,
    "Family": 10751,
    "Fantasy": 14,
    "History": 36,
    "Horror": 27,
    "Music": 10402,
    "Mystery": 9648,
    "Romance": 10749,
    "Science Fiction": 878,
    "Thriller": 53,
    "War": 10752,
    "Western": 37
}

def filter_by_genre(movies, selected_genres):
    """Filter movies by selected genres"""
    if not selected_genres:
        return movies
    
    # Get the genre IDs for selected genres
    genre_ids = [GENRE_MAP[g] for g in selected_genres if g in GENRE_MAP]
    
    if not genre_ids:
        return movies
    
    filtered = []
    for movie in movies:
        # Check if movie has any of the selected genres
        if movie.get("genre_ids") and any(g in movie["genre_ids"] for g in genre_ids):
            filtered.append(movie)
    
    return filtered

# =============================
# Recommendation Functions
# =============================
def get_recommendations(movie_title, n=10):
    """Get content-based recommendations using TF-IDF"""
    # Check if models loaded successfully
    if df is None or tfidf_matrix is None or indices is None:
        return []
    
    try:
        # Find the movie in our dataset
        movie_title_lower = movie_title.lower()
        found_title = None
        
        for title in indices.index:
            if movie_title_lower in title.lower() or title.lower() in movie_title_lower:
                found_title = title
                break
        
        # If movie not found in our dataset, try to search TMDB
        if not found_title:
            search_results = search_movie(movie_title)
            if search_results:
                tmdb_title = search_results[0]['title']
                for title in indices.index:
                    if tmdb_title.lower() in title.lower() or title.lower() in tmdb_title.lower():
                        found_title = title
                        break
            
            if not found_title:
                return []
        
        # Get the index of the movie
        idx = indices[found_title]
        
        # Calculate similarity
        similarity_scores = cosine_similarity(tfidf_matrix[idx], tfidf_matrix).flatten()
        
        # Get top N similar movies
        similar_indices = similarity_scores.argsort()[::-1][1:n+5]  # Get extra to filter
        
        recommendations = []
        for i in similar_indices:
            title = df.iloc[i]["title"]
            score = similarity_scores[i]
            
            # Search TMDB to check if this movie has a poster
            search_result = search_movie(title)
            has_poster = False
            if search_result:
                has_poster = search_result[0].get('has_poster', False)
            
            # Only include movies that have posters
            if has_poster:
                recommendations.append({
                    "title": title,
                    "score": float(score)
                })
            
            # Stop once we have enough recommendations
            if len(recommendations) >= n:
                break
        
        return recommendations
    except Exception as e:
        print(f"Error getting recommendations: {e}")
        return []