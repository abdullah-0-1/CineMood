# AI Powered Mood Based Movie Recommendation Engine
## Architecture and End-to-End Flow (Evaluation Guide)

Team: Muhammad Abdullah Shafique (BSAI-24060), Hamza Zeeshan (BSAI-24022)
Version: 1.0

---

## 1. Architecture Overview (Layered / N-Tier)
This implementation follows a layered architecture:
- Presentation layer: React UI, routes, and UI state.
- Application layer: FastAPI routers that orchestrate the workflow.
- Service layer: domain logic and external API wrappers.
- Data layer: PostgreSQL (users, sessions, cache, preferences) + Neo4j (movie graph + user relationships).

The layers communicate downward (UI -> API -> Services -> Data), with the React app never touching databases directly.

## 1.1 Symbolic Architecture Diagram (Layered)

```
  +-------------------------------------------------------------------+
  |                         Presentation Layer                        |
  |   React Pages + Components + Context + Hooks                       |
  |   Landing, Home, Discover, Profile, MoodInputModal, MoodPlayer     |
  +-------------------------------+-----------------------------------+
                       |
                       v
  +-------------------------------------------------------------------+
  |                         Application Layer                         |
  |   FastAPI Routers (HTTP Orchestration)                             |
  |   /auth, /mood, /movies, /preferences                              |
  +-------------------------------+-----------------------------------+
                       |
                       v
  +-------------------------------------------------------------------+
  |                           Service Layer                            |
  |   HuggingFace | Decompression | Gemini | TMDB | KinoCheck | Graph  |
  +--------------------+--------------------+-------------------------+
                |                    |
                v                    v
  +-----------------------------+   +-------------------------------+
  |     Data Layer (SQL)        |   |     Data Layer (Graph)         |
  |     PostgreSQL              |   |     Neo4j                      |
  |     users, sessions, cache, |   |     Movie-Genre-Actor-Director |
  |     preferences             |   |     + User relations           |
  +-----------------------------+   +-------------------------------+
```

## 1.2 Runtime Request Pipeline (Generic)

```
User Action
  |
  v
React UI -> Axios client -> FastAPI router -> Service chain
  |                               |              |
  |                               |              +-> External APIs (HF, Gemini, TMDB, KinoCheck)
  |                               |              +-> PostgreSQL cache / tables
  |                               |              +-> Neo4j graph
  |                               |
  +<------------------------------+--------------+
       JSON response -> UI render
```

---

## 2. Layer Mapping to Code

### Presentation Layer (React)
- App shell, routing, and state: [mood-movie-engine/frontend/src/App.jsx](mood-movie-engine/frontend/src/App.jsx)
- Auth flow and global auth state: [mood-movie-engine/frontend/src/context/AuthContext.jsx](mood-movie-engine/frontend/src/context/AuthContext.jsx)
- Preferences state (likes/watchlist): [mood-movie-engine/frontend/src/context/PreferencesContext.jsx](mood-movie-engine/frontend/src/context/PreferencesContext.jsx)
- Main pages:
  - Landing: [mood-movie-engine/frontend/src/pages/Landing.jsx](mood-movie-engine/frontend/src/pages/Landing.jsx)
  - Login/Register: [mood-movie-engine/frontend/src/pages/Login.jsx](mood-movie-engine/frontend/src/pages/Login.jsx), [mood-movie-engine/frontend/src/pages/Register.jsx](mood-movie-engine/frontend/src/pages/Register.jsx)
  - Home and Mood flow: [mood-movie-engine/frontend/src/pages/Home.jsx](mood-movie-engine/frontend/src/pages/Home.jsx)
  - Discover: [mood-movie-engine/frontend/src/pages/Discover.jsx](mood-movie-engine/frontend/src/pages/Discover.jsx)
  - Movie detail: [mood-movie-engine/frontend/src/pages/MovieDetail.jsx](mood-movie-engine/frontend/src/pages/MovieDetail.jsx)
  - Profile: [mood-movie-engine/frontend/src/pages/Profile.jsx](mood-movie-engine/frontend/src/pages/Profile.jsx)
- Mood input and player UI:
  - Mood modal: [mood-movie-engine/frontend/src/components/mood/MoodInputModal.jsx](mood-movie-engine/frontend/src/components/mood/MoodInputModal.jsx)
  - Mood player: [mood-movie-engine/frontend/src/components/mood/MoodPlayer.jsx](mood-movie-engine/frontend/src/components/mood/MoodPlayer.jsx)
- 3-item lazy prefetch buffer logic: [mood-movie-engine/frontend/src/hooks/useMoodPlayer.js](mood-movie-engine/frontend/src/hooks/useMoodPlayer.js)

### Application Layer (FastAPI Routers)
- App entry and router wiring: [mood-movie-engine/backend/app/main.py](mood-movie-engine/backend/app/main.py)
- Auth endpoints: [mood-movie-engine/backend/app/api/routes/auth.py](mood-movie-engine/backend/app/api/routes/auth.py)
- Mood analysis pipeline: [mood-movie-engine/backend/app/api/routes/mood.py](mood-movie-engine/backend/app/api/routes/mood.py)
- Movie endpoints (trending, discover, search, prefetch, detail): [mood-movie-engine/backend/app/api/routes/movies.py](mood-movie-engine/backend/app/api/routes/movies.py)
- Preferences and graph recs endpoints: [mood-movie-engine/backend/app/api/routes/preferences.py](mood-movie-engine/backend/app/api/routes/preferences.py)

### Service Layer
- Emotion classification: [mood-movie-engine/backend/app/services/huggingface_service.py](mood-movie-engine/backend/app/services/huggingface_service.py)
- Decompression mapping: [mood-movie-engine/backend/app/services/decompression_engine.py](mood-movie-engine/backend/app/services/decompression_engine.py)
- Graph query orchestration: [mood-movie-engine/backend/app/services/graph_service.py](mood-movie-engine/backend/app/services/graph_service.py)
- TMDB API + cache wrapper: [mood-movie-engine/backend/app/services/tmdb_service.py](mood-movie-engine/backend/app/services/tmdb_service.py)
- Gemini title suggestion (extra service): [mood-movie-engine/backend/app/services/gemini_service.py](mood-movie-engine/backend/app/services/gemini_service.py)
- KinoCheck clips/trailers (extra service): [mood-movie-engine/backend/app/services/kinocheck_service.py](mood-movie-engine/backend/app/services/kinocheck_service.py)
- Auth logic (hashing + JWT): [mood-movie-engine/backend/app/services/auth_service.py](mood-movie-engine/backend/app/services/auth_service.py)

### Data Layer
- Postgres connection + Base: [mood-movie-engine/backend/app/db/postgres.py](mood-movie-engine/backend/app/db/postgres.py)
- Neo4j driver + graph operations: [mood-movie-engine/backend/app/db/neo4j_driver.py](mood-movie-engine/backend/app/db/neo4j_driver.py)
- ORM models:
  - Users: [mood-movie-engine/backend/app/models/user.py](mood-movie-engine/backend/app/models/user.py)
  - Mood sessions: [mood-movie-engine/backend/app/models/session.py](mood-movie-engine/backend/app/models/session.py)
  - TMDB cache: [mood-movie-engine/backend/app/models/cache.py](mood-movie-engine/backend/app/models/cache.py)
  - Preferences: [mood-movie-engine/backend/app/models/user_preference.py](mood-movie-engine/backend/app/models/user_preference.py)
- Graph seeding + utilities:
  - Seed: [mood-movie-engine/scripts/seed_neo4j.py](mood-movie-engine/scripts/seed_neo4j.py)
  - Check: [mood-movie-engine/scripts/check_neo4j.py](mood-movie-engine/scripts/check_neo4j.py)
  - HF model download: [mood-movie-engine/scripts/download_model.py](mood-movie-engine/scripts/download_model.py)

---

## 3. End-to-End Flow (Start to Finish)

### 3.1 Startup and Initialization
1. Start Postgres, FastAPI, and React (local dev): [mood-movie-engine/start_project.bat](mood-movie-engine/start_project.bat)
2. FastAPI boots and creates tables on startup, then warms the HuggingFace model: [mood-movie-engine/backend/app/main.py](mood-movie-engine/backend/app/main.py)

### 3.2 Registration and Login Flow
1. User submits registration on frontend.
2. Frontend calls `POST /auth/register`.
3. Auth router delegates to `AuthService` which hashes password and writes user to Postgres.
4. Neo4j user node is created for graph recs.
5. Login returns JWT; frontend stores token and user profile.

Key files:
- [mood-movie-engine/backend/app/api/routes/auth.py](mood-movie-engine/backend/app/api/routes/auth.py)
- [mood-movie-engine/backend/app/services/auth_service.py](mood-movie-engine/backend/app/services/auth_service.py)
- [mood-movie-engine/frontend/src/pages/Register.jsx](mood-movie-engine/frontend/src/pages/Register.jsx)
- [mood-movie-engine/frontend/src/pages/Login.jsx](mood-movie-engine/frontend/src/pages/Login.jsx)

### 3.3 Mood Analysis Pipeline (Core Feature)
1. User opens Mood Matcher and submits text from the modal.
2. Frontend sends `POST /mood/analyze` with the text and seen IDs.
3. Backend runs:
   - HuggingFace emotion classification.
   - Decompression mapping to genre tags.
   - Gemini generates specific movie titles.
   - TMDB searches those titles and builds movie items.
   - Graph fallback (Neo4j) and TMDB discover fallback fill missing items.
4. Session is saved in Postgres.
5. Response returns movies + emotion + tags to frontend.
6. Mood Player opens and begins trailer feed.

### 3.3.1 Mood Analysis Sequence (Symbolic)

```
User
  |
  v
React UI (MoodInputModal)
  |
  | POST /mood/analyze
  v
FastAPI mood router
  |
  +--> HuggingFaceService.classify_emotion(text)
  |         |
  |         +--> emotion_scores
  |
  +--> DecompressionEngine.map_to_tags(emotion_scores)
  |         |
  |         +--> genre_tags
  |
  +--> GeminiService.get_movie_titles(text, emotion)
  |         |
  |         +--> [title_1..title_6]
  |
  +--> TMDBService.search_movie_by_title(title_n)
  |         |
  |         +--> movie_details + trailer_url
  |
  +--> GraphService.query_graph(genre_tags)   (fallback if < 8)
  |         |
  |         +--> tmdb_ids
  |
  +--> TMDBService.get_movie_detail(tmdb_id)  (fallback fill)
  |
  +--> Postgres: INSERT user_sessions
  |
  v
JSON response -> React UI -> MoodPlayer
```

### 3.3.2 Mood Analysis Fallback Logic (Symbolic)

```
HuggingFace timeout or error
  |
  v
emotion_scores = {"neutral": 1.0}
  |
  v
DecompressionEngine -> default tags
  |
  v
Graph/TMDB fallback fills feed
```

Key files:
- [mood-movie-engine/frontend/src/components/mood/MoodInputModal.jsx](mood-movie-engine/frontend/src/components/mood/MoodInputModal.jsx)
- [mood-movie-engine/frontend/src/pages/Home.jsx](mood-movie-engine/frontend/src/pages/Home.jsx)
- [mood-movie-engine/backend/app/api/routes/mood.py](mood-movie-engine/backend/app/api/routes/mood.py)
- [mood-movie-engine/backend/app/services/huggingface_service.py](mood-movie-engine/backend/app/services/huggingface_service.py)
- [mood-movie-engine/backend/app/services/decompression_engine.py](mood-movie-engine/backend/app/services/decompression_engine.py)
- [mood-movie-engine/backend/app/services/gemini_service.py](mood-movie-engine/backend/app/services/gemini_service.py)
- [mood-movie-engine/backend/app/services/graph_service.py](mood-movie-engine/backend/app/services/graph_service.py)
- [mood-movie-engine/backend/app/services/tmdb_service.py](mood-movie-engine/backend/app/services/tmdb_service.py)

### 3.4 Mood Player Lazy Loading (Prefetch Buffer)
1. Mood Player renders the first clip immediately.
2. `useMoodPlayer` detects current index changes.
3. It calls `GET /movies/prefetch?ids=...` to prefetch the next 3 movies.
4. Backend enriches those movies and returns them to update the client buffer.

### 3.4.1 Prefetch Buffer Flow (Symbolic)

```
MoodPlayer
  |
  v
useMoodPlayer state
  |
  +--> currentIndex changes
  |
  +--> compute next 3 tmdb_ids
  |
  +--> GET /movies/prefetch?ids=1,2,3
  |         |
  |         +--> TMDBService.get_movie_detail(id)
  |         +--> TMDBService.extract_video_url(...)
  |         +--> return enriched MovieItem list
  |
  +--> merge results into local buffer
  |
  v
instant swipe with no loading screen
```

Key files:
- [mood-movie-engine/frontend/src/hooks/useMoodPlayer.js](mood-movie-engine/frontend/src/hooks/useMoodPlayer.js)
- [mood-movie-engine/backend/app/api/routes/movies.py](mood-movie-engine/backend/app/api/routes/movies.py)

### 3.5 Discover Page Flow
1. User opens Discover, selects an optional genre.
2. Frontend calls `GET /movies/discover?genres=...`.
3. Backend fetches TMDB trending/discover results, enriches trailers, returns list.
4. Clicking a card opens YouTube trailer or navigates to detail page.

### 3.5.1 Discover Request Diagram (Symbolic)

```
Discover Page -> GET /movies/discover?genres=Action
  |
  v
FastAPI movies router
  |
  +--> TMDBService.get_trending() or fetch_movies_by_genres()
  +--> TMDBService.get_movie_detail(id) [parallel]
  +--> extract YouTube trailer keys
  |
  v
JSON { videos: [...] } -> UI grid
```

Key files:
- [mood-movie-engine/frontend/src/pages/Discover.jsx](mood-movie-engine/frontend/src/pages/Discover.jsx)
- [mood-movie-engine/backend/app/api/routes/movies.py](mood-movie-engine/backend/app/api/routes/movies.py)

### 3.6 Search Flow
1. User opens search overlay and types a query.
2. Frontend calls `GET /movies/search?q=...` (debounced).
3. Backend queries TMDB search and caches the result.

Key files:
- [mood-movie-engine/frontend/src/components/search/SearchOverlay.jsx](mood-movie-engine/frontend/src/components/search/SearchOverlay.jsx)
- [mood-movie-engine/backend/app/api/routes/movies.py](mood-movie-engine/backend/app/api/routes/movies.py)

### 3.7 Movie Detail Flow
1. Frontend routes to `/movies/:id` and calls `GET /movies/{id}`.
2. Backend returns a full enriched movie response (details, cast, trailer).
3. User can like or watchlist the movie (preferences endpoints).

### 3.7.1 Movie Detail Diagram (Symbolic)

```
MovieDetail Page -> GET /movies/{id}
  |
  v
TMDBService.get_movie_detail(id)
  |
  +--> build_detail_response
  |
  v
MovieDetail UI (poster, cast, trailer)
```

Key files:
- [mood-movie-engine/frontend/src/pages/MovieDetail.jsx](mood-movie-engine/frontend/src/pages/MovieDetail.jsx)
- [mood-movie-engine/backend/app/api/routes/movies.py](mood-movie-engine/backend/app/api/routes/movies.py)
- [mood-movie-engine/backend/app/services/tmdb_service.py](mood-movie-engine/backend/app/services/tmdb_service.py)

### 3.8 Likes, Watchlist, and Graph Recommendations
1. User toggles Like/Watchlist from cards or detail page.
2. Backend writes to Postgres, toggles Neo4j relationships, and syncs graph data.
3. Profile page loads all preferences and can request graph-based recommendations.

### 3.8.1 Preferences + Graph Recs (Symbolic)

```
User clicks Like/Watchlist
  |
  v
POST /preferences/like/{id} or /watchlist/{id}
  |
  +--> Postgres: insert/delete user_preferences
  +--> Neo4j: toggle LIKED/WATCHLIST edge
  +--> TMDBService.get_movie_detail(id)
  +--> Neo4j sync: Movie/Actor/Director nodes (background)
  |
  v
Profile -> GET /preferences/recommendations
  |
  +--> Neo4j traversal (actors/directors/genres)
  +--> TMDBService.get_movie_detail(recommended_id)
  |
  v
Profile UI grid + reason text
```

Key files:
- [mood-movie-engine/backend/app/api/routes/preferences.py](mood-movie-engine/backend/app/api/routes/preferences.py)
- [mood-movie-engine/backend/app/db/neo4j_driver.py](mood-movie-engine/backend/app/db/neo4j_driver.py)
- [mood-movie-engine/frontend/src/pages/Profile.jsx](mood-movie-engine/frontend/src/pages/Profile.jsx)

---

## 4. Data Model Summary

### PostgreSQL Tables
- `users`: login credentials and profile info.
- `user_sessions`: mood analysis history.
- `tmdb_cache`: cached external API payloads with TTL.
- `user_preferences`: like/watchlist toggles.

Model files:
- [mood-movie-engine/backend/app/models/user.py](mood-movie-engine/backend/app/models/user.py)
- [mood-movie-engine/backend/app/models/session.py](mood-movie-engine/backend/app/models/session.py)
- [mood-movie-engine/backend/app/models/cache.py](mood-movie-engine/backend/app/models/cache.py)
- [mood-movie-engine/backend/app/models/user_preference.py](mood-movie-engine/backend/app/models/user_preference.py)

### Neo4j Graph
- Nodes: Movie, Genre, Actor, Director, User.
- Relationships: BELONGS_TO, FEATURES, DIRECTED_BY, LIKED, WATCHLIST.
- Seeded via the TMDB-based seeding script.

Graph files:
- [mood-movie-engine/backend/app/db/neo4j_driver.py](mood-movie-engine/backend/app/db/neo4j_driver.py)
- [mood-movie-engine/scripts/seed_neo4j.py](mood-movie-engine/scripts/seed_neo4j.py)

## 4.1 Data Model Diagram (Symbolic)

```
PostgreSQL (Relational)

users (id, username, email, hashed_password, created_at)
  |
  | 1-to-many
  v
user_sessions (id, user_id, mood_input, detected_emotion, emotion_scores, genre_tags, created_at)

users (id)
  |
  | 1-to-many
  v
user_preferences (id, user_id, tmdb_id, action, created_at)

tmdb_cache (id, cache_key, response_data, cached_at, expires_at)

Neo4j (Graph)

(User)-[:LIKED]->(Movie)
(User)-[:WATCHLIST]->(Movie)
(Movie)-[:BELONGS_TO]->(Genre)
(Movie)-[:FEATURES]->(Actor)
(Movie)-[:DIRECTED_BY]->(Director)
```

---

## 5. External Services and APIs
- HuggingFace emotion model (local pipeline): used for emotion classification.
- Gemini (Google GenAI): generates context-aware movie titles.
- TMDB: movie metadata, images, credits, and trailers.
- KinoCheck: curated short clips and trailers (fallback and reels quality).

Service files:
- [mood-movie-engine/backend/app/services/huggingface_service.py](mood-movie-engine/backend/app/services/huggingface_service.py)
- [mood-movie-engine/backend/app/services/gemini_service.py](mood-movie-engine/backend/app/services/gemini_service.py)
- [mood-movie-engine/backend/app/services/tmdb_service.py](mood-movie-engine/backend/app/services/tmdb_service.py)
- [mood-movie-engine/backend/app/services/kinocheck_service.py](mood-movie-engine/backend/app/services/kinocheck_service.py)

## 5.1 External API Call Map (Symbolic)

```
HuggingFace (local pipeline)
  - classify_emotion(text)

Gemini API
  - generate_content(prompt) -> 6 movie titles

TMDB API
  - /search/movie (title search)
  - /movie/{id}?append_to_response=credits,videos,images
  - /trending/movie/week
  - /discover/movie?with_genres=...

KinoCheck API
  - /movies?tmdb_id=... (clips, trailers)
  - /trailers/trending (optional)
```

---

## 6. Performance, Reliability, and Fallbacks
- Prefetch buffer (3 videos) ensures near-instant trailer transitions.
- TMDB caching reduces external API latency and rate-limit pressure.
- HuggingFace fallback returns neutral if model times out.
- Gemini failure falls back to Graph + TMDB discover path.
- Trailer selection falls back to YouTube search if TMDB provides no video.

## 6.1 Failure and Fallback Diagram (Symbolic)

```
HuggingFace fails/slow
  -> emotion_scores = neutral
  -> decompression default tags
  -> graph + TMDB discover fill

Gemini fails
  -> skip title suggestions
  -> graph + TMDB discover fill

KinoCheck fails
  -> TMDB /videos fallback
  -> YouTube search fallback if no trailer
```

---

## 7. Diagram Alignment (What Matches and What Changed)

Matches the diagrams well:
- Layered architecture with UI -> API -> services -> data.
- Core services (emotion, decompression, graph, TMDB) map directly to code.
- Data layer split between Postgres and Neo4j.

Differences and extensions:
- Gemini and KinoCheck are additional service-layer integrations not shown in the diagrams.
- HuggingFace is local (pipeline), not a remote API call.
- Preferences and profile flows extend the original scope with graph-based recs.
- TMDB response cache is implemented as a Postgres table (not a separate cache store).

---

## 8. Evaluation Walkthrough (Suggested Demo Order)
1. Launch stack and hit `/health`.
2. Register and log in.
3. Show Home dashboard and Trending rows.
4. Open Mood Matcher, submit text, and show Mood Player feed.
5. Swipe to show instant transitions (prefetch).
6. Like a movie and open its detail page.
7. Open Profile and show likes + graph recommendations.
8. Open Discover and show official trailer links.

---

## 9. Key Technical Trade-offs (Explain During Viva)
- Single FastAPI app for simplicity; can be split later if scaling.
- Postgres cache instead of Redis for simplicity.
- Local HuggingFace model for offline inference and zero API cost, at the expense of higher RAM usage.
- Neo4j for graph traversal speed and flexibility versus a single relational DB.

---

## 10. Summary Statement (One Line)
This implementation follows the layered architecture in the design, with a React presentation layer, FastAPI application layer, modular service layer (emotion, decompression, TMDB, graph), and a dual data layer (Postgres + Neo4j), delivering an end-to-end mood-to-recommendation flow that matches the SRS and diagrams while adding Gemini and KinoCheck as quality enhancements.
