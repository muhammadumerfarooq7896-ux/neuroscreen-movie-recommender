import streamlit as st
from engine import (
    get_movie_details, 
    search_movie, 
    get_trending_movies, 
    get_recommendations,
    filter_by_genre,
    GENRE_MAP
)

# =============================
# Page Config
# =============================
st.set_page_config(
    page_title="NeuroScreen - AI Movie Recommender", 
    page_icon="🧠", 
    layout="wide"
)

# =============================
# Custom CSS
# =============================
st.markdown("""
<style>
    .main-header {
        font-size: 3.5rem;
        font-weight: 900;
        text-align: center;
        background: linear-gradient(135deg, #00f2fe, #4facfe, #7b2ffc);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0;
        letter-spacing: 2px;
        text-shadow: 0 0 40px rgba(79, 172, 254, 0.3);
    }
    .main-header .neuron {
        background: linear-gradient(135deg, #00f2fe, #7b2ffc);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .sub-header {
        text-align: center;
        color: #94a3b8;
        font-size: 1.1rem;
        margin-bottom: 2rem;
        font-weight: 300;
        letter-spacing: 1px;
    }
    .sub-header span {
        color: #4facfe;
        font-weight: 600;
    }
    .movie-title {
        font-weight: 600;
        margin-top: 10px;
        color: #e2e8f0;
        font-size: 0.95rem;
        text-align: center;
    }
    .movie-year {
        color: #94a3b8;
        font-size: 0.85rem;
        text-align: center;
    }
    .stButton > button {
        background: linear-gradient(135deg, #4facfe, #7b2ffc);
        color: white;
        border: none;
        font-weight: 600;
        border-radius: 8px;
        transition: all 0.3s;
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 25px rgba(79, 172, 254, 0.5);
    }
    .badge {
        display: inline-block;
        background: rgba(79, 172, 254, 0.2);
        color: #4facfe;
        padding: 2px 12px;
        border-radius: 12px;
        font-size: 0.75rem;
        margin-top: 5px;
        margin-right: 5px;
    }
    .badge-ai {
        background: linear-gradient(135deg, rgba(79, 172, 254, 0.3), rgba(123, 47, 252, 0.3));
        color: #a78bfa;
        border: 1px solid rgba(123, 47, 252, 0.3);
    }
    .trailer-container {
        position: relative;
        padding-bottom: 56.25%;
        height: 0;
        overflow: hidden;
        border-radius: 12px;
        margin-top: 15px;
        background: #000;
        box-shadow: 0 8px 30px rgba(0,0,0,0.6);
    }
    .trailer-container iframe {
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        border: none;
    }
    .trailer-placeholder {
        text-align: center;
        padding: 40px;
        background: rgba(0,0,0,0.3);
        border-radius: 12px;
        margin-top: 15px;
        color: #94a3b8;
        border: 1px dashed rgba(79, 172, 254, 0.3);
    }
    .developer-credit {
        text-align: center;
        color: #94a3b8;
        font-size: 0.85rem;
        margin-top: 2rem;
        padding-top: 1rem;
        border-top: 1px solid rgba(255,255,255,0.1);
    }
    .developer-name {
        background: linear-gradient(135deg, #4facfe, #7b2ffc);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: bold;
        font-size: 1.1rem;
    }
    .details-card {
        background: rgba(255,255,255,0.03);
        border-radius: 20px;
        padding: 25px;
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255,255,255,0.05);
    }
    .section-title {
        color: #e2e8f0;
        font-weight: 700;
        font-size: 1.5rem;
        margin-bottom: 1rem;
    }
    .section-title span {
        background: linear-gradient(135deg, #4facfe, #7b2ffc);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .sidebar-brand {
        text-align: center;
        padding: 10px 0;
        margin-bottom: 10px;
    }
    .sidebar-brand .brand-name {
        font-size: 1.5rem;
        font-weight: 800;
        background: linear-gradient(135deg, #00f2fe, #4facfe, #7b2ffc);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .sidebar-brand .brand-sub {
        color: #94a3b8;
        font-size: 0.8rem;
    }
    .genre-filter-label {
        color: #e2e8f0;
        font-weight: 600;
        margin-bottom: 10px;
    }
    .no-poster-warning {
        text-align: center;
        color: #94a3b8;
        font-size: 0.8rem;
        margin-top: 5px;
    }
</style>
""", unsafe_allow_html=True)

# =============================
# Session State
# =============================
if "selected_movie" not in st.session_state:
    st.session_state.selected_movie = None
if "search_results" not in st.session_state:
    st.session_state.search_results = None
if "show_trailer" not in st.session_state:
    st.session_state.show_trailer = False

# =============================
# Header
# =============================
st.markdown("""
<h1 class='main-header'>
    <span class='neuron'>🧠 NeuroScreen</span>
</h1>
<p class='sub-header'>
    AI-powered movie discovery • <span>Neural recommendations</span> • Watch trailers
</p>
""", unsafe_allow_html=True)

# =============================
# Sidebar
# =============================
with st.sidebar:
    # NeuroScreen Branding in Sidebar
    st.markdown("""
    <div class='sidebar-brand'>
        <div class='brand-name'>🧠 NeuroScreen</div>
        <div class='brand-sub'>AI Movie Recommender</div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    st.markdown("## 🎯 Controls")
    
    if st.button("🏠 Home", use_container_width=True):
        st.session_state.selected_movie = None
        st.session_state.search_results = None
        st.rerun()
    
    st.markdown("---")
    st.markdown("### 🔥 Trending")
    st.caption("Click a movie to see details")
    
    # Show trending in sidebar (only with posters)
    trending = get_trending_movies()
    poster_count = 0
    for movie in trending:
        if movie.get('has_poster', False):
            poster_count += 1
            if st.button(f"🎬 {movie['title']} ({movie['year']})", key=f"side_{movie['id']}", use_container_width=True):
                st.session_state.selected_movie = movie['id']
                st.session_state.search_results = None
                st.rerun()
        if poster_count >= 5:
            break
    
    st.markdown("---")
    st.markdown("### 🎭 Genre Filters")
    st.caption("Filter search results by genre")
    
    # Genre filter options
    genre_options = list(GENRE_MAP.keys())
    selected_genres = st.multiselect(
        "Select genres to filter",
        genre_options,
        default=[]
    )
    
    if selected_genres:
        st.caption(f"Filtering by: {', '.join(selected_genres)}")
    
    st.markdown("---")
    st.markdown("### 🧠 About NeuroScreen")
    st.caption("Powered by advanced AI algorithms to find your next favorite movie.")
    
    st.markdown("---")
    st.markdown(f"""
    <div class='developer-credit'>
        Developed by:<br>
        <span class='developer-name'>Umer Farooq</span>
    </div>
    """, unsafe_allow_html=True)

# =============================
# Main Content
# =============================

# ---- Search Section ----
st.markdown("### 🔍 Search for a Movie")
col1, col2 = st.columns([4, 1])
with col1:
    search_query = st.text_input("", placeholder="Enter movie title (e.g., Inception, The Dark Knight...)", label_visibility="collapsed")
with col2:
    search_btn = st.button("🔍 Search", use_container_width=True)

# If search is performed
if search_query and (search_btn or search_query):
    with st.spinner("Searching..."):
        results = search_movie(search_query)
        
        # Apply genre filters
        if selected_genres:
            results = filter_by_genre(results, selected_genres)
        
        st.session_state.search_results = results

# Show search results (only show movies with posters)
if st.session_state.search_results:
    st.markdown(f"### 📋 Search Results for '{search_query}'")
    if selected_genres:
        st.markdown(f"*Filtered by: {', '.join(selected_genres)}*")
    
    results = st.session_state.search_results
    
    # Filter out movies without posters
    results_with_poster = [m for m in results if m.get('has_poster', False)]
    
    if results_with_poster:
        cols = st.columns(5)
        for idx, movie in enumerate(results_with_poster):
            with cols[idx % 5]:
                with st.container():
                    if movie['poster']:
                        st.image(movie['poster'], use_container_width=True)
                    st.markdown(f"<div class='movie-title'>{movie['title']}</div>", unsafe_allow_html=True)
                    st.markdown(f"<div class='movie-year'>{movie['year']}</div>", unsafe_allow_html=True)
                    if st.button("View", key=f"search_{movie['id']}_{idx}"):
                        st.session_state.selected_movie = movie['id']
                        st.session_state.search_results = None
                        st.rerun()
        
        # Show count of hidden movies
        hidden_count = len(results) - len(results_with_poster)
        if hidden_count > 0:
            st.caption(f"🫥 {hidden_count} movie(s) hidden (no poster available)")
    else:
        st.info("No movies with posters found. Try a different search term.")

# ---- Movie Details Section ----
if st.session_state.selected_movie:
    movie_id = st.session_state.selected_movie
    
    with st.spinner("Loading movie details..."):
        movie = get_movie_details(movie_id)
    
    if movie:
        st.markdown("---")
        
        # Movie details layout
        col1, col2 = st.columns([1, 2])
        
        with col1:
            if movie['poster']:
                st.image(movie['poster'], use_container_width=True)
            else:
                st.markdown("🎬 No poster available")
        
        with col2:
            st.markdown(f"## {movie['title']}")
            
            # Info row
            info = []
            if movie['release_date'] and movie['release_date'] != "Unknown":
                info.append(f"📅 {movie['release_date']}")
            if movie['runtime'] and movie['runtime'] != "Unknown":
                info.append(f"⏱️ {movie['runtime']} min")
            if movie['rating'] > 0:
                info.append(f"⭐ {movie['rating']:.1f} ({movie['votes']} votes)")
            
            if info:
                st.markdown(" | ".join(info))
            
            # Genres
            if movie['genres']:
                genre_badges = " ".join([f"<span class='badge'>{g}</span>" for g in movie['genres']])
                st.markdown(genre_badges, unsafe_allow_html=True)
            
            # Tagline
            if movie['tagline']:
                st.markdown(f"*\"{movie['tagline']}\"*")
            
            # Overview
            st.markdown("### 📖 Overview")
            st.write(movie['overview'])
            
            # ---- TRAILER SECTION ----
            st.markdown("### 🎬 Watch Trailer")
            
            if movie.get('trailer'):
                st.markdown(f"""
                <div class='trailer-container'>
                    <iframe 
                        src="{movie['trailer']}" 
                        allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" 
                        allowfullscreen>
                    </iframe>
                </div>
                """, unsafe_allow_html=True)
                
                if movie.get('trailer_key'):
                    st.markdown(f"📺 [Watch on YouTube](https://www.youtube.com/watch?v={movie['trailer_key']})")
            else:
                st.markdown("""
                <div class='trailer-placeholder'>
                    🎥 No trailer available for this movie
                </div>
                """, unsafe_allow_html=True)
        
        # ---- Recommendations ----
        st.markdown("---")
        st.markdown("<div class='section-title'>🧠 <span>NeuroScreen AI Recommendations</span></div>", unsafe_allow_html=True)
        st.caption("Movies similar to what you're watching (only movies with posters shown)")
        
        with st.spinner("Finding recommendations..."):
            recs = get_recommendations(movie['title'], n=12)
        
        if recs:
            cols = st.columns(4)
            displayed = 0
            for idx, rec in enumerate(recs):
                if displayed >= 12:
                    break
                with cols[idx % 4]:
                    # Search for the movie to get poster
                    search_result = search_movie(rec['title'])
                    if search_result and search_result[0].get('has_poster', False):
                        rec_movie = search_result[0]
                        with st.container():
                            if rec_movie['poster']:
                                st.image(rec_movie['poster'], use_container_width=True)
                            st.markdown(f"<div class='movie-title'>{rec['title']}</div>", unsafe_allow_html=True)
                            st.markdown(f"<div class='movie-year'>🧠 {rec['score']:.2%} match</div>", unsafe_allow_html=True)
                            if st.button("View", key=f"rec_{rec_movie['id']}_{idx}_{movie_id}"):
                                st.session_state.selected_movie = rec_movie['id']
                                st.rerun()
                            displayed += 1
            
            if displayed == 0:
                st.info("No recommendations with posters found for this movie.")
        else:
            st.info("No recommendations found for this movie.")
    else:
        st.error("Could not load movie details. Please try again.")

# ---- Trending Section (when no movie is selected) ----
else:
    st.markdown("---")
    st.markdown("<div class='section-title'>🔥 <span>Trending Movies</span></div>", unsafe_allow_html=True)
    st.caption("Click 'View' on any movie to see details, trailers, and AI recommendations")
    
    trending = get_trending_movies()
    
    # Filter out movies without posters
    trending_with_poster = [m for m in trending if m.get('has_poster', False)]
    
    if trending_with_poster:
        cols = st.columns(5)
        for idx, movie in enumerate(trending_with_poster):
            with cols[idx % 5]:
                with st.container():
                    if movie['poster']:
                        st.image(movie['poster'], use_container_width=True)
                    st.markdown(f"<div class='movie-title'>{movie['title']}</div>", unsafe_allow_html=True)
                    st.markdown(f"<div class='movie-year'>{movie['year']}</div>", unsafe_allow_html=True)
                    if st.button("View", key=f"trend_{movie['id']}_{idx}"):
                        st.session_state.selected_movie = movie['id']
                        st.rerun()
        
        # Show count of hidden movies
        hidden_count = len(trending) - len(trending_with_poster)
        if hidden_count > 0:
            st.caption(f"🫥 {hidden_count} movie(s) hidden (no poster available)")
    else:
        st.info("Could not load trending movies with posters.")