# AI Powered Mood Based Movie Recommendation Engine

## Features
- Mood input -> emotion detection -> personalized trailer feed
- Vertical, swipeable Mood Player with prefetch buffer for smooth playback
- Movie detail pages with cast, ratings, and trailers
- Discover page with trending trailers and genre filtering
- Likes, watchlist, and graph-based recommendations

## Basic Flow
1. User signs up or logs in.
2. User enters a mood description.
3. Backend analyzes emotion, maps it to tags, and builds a movie feed.
4. UI shows a short-form trailer feed; user can like, watchlist, or open details.
5. Profile shows saved lists and graph recommendations.

## Architecture (High Level)
- Presentation: React UI (pages, components, and hooks)
- Application: FastAPI routers orchestrate requests
- Services: emotion analysis, decompression mapping, TMDB/KinoCheck, graph queries
- Data: PostgreSQL for users/sessions/cache/preferences, Neo4j for graph relations

## File Structure (Detailed)
```
Project/
	README.md
	architecture_and_flow.md
	architecture_and_flow.pdf
	design.md
	implementation_plan.md
	plan.md
	user_manual.pdf
	mood-movie-engine/
		start_project.bat
		backend/
			.env
			.env.example
			requirements.txt
			app/
				main.py
				api/
					routes/
						auth.py
						mood.py
						movies.py
						preferences.py
				core/
					config.py
					dependencies.py
					security.py
				db/
					neo4j_driver.py
					postgres.py
				models/
					cache.py
					session.py
					user.py
					user_preference.py
				schemas/
					mood.py
					movie.py
					user.py
				services/
					auth_service.py
					decompression_engine.py
					gemini_service.py
					graph_service.py
					huggingface_service.py
					kinocheck_service.py
					tmdb_service.py
		frontend/
			index.html
			package.json
			vite.config.js
			src/
				App.jsx
				main.jsx
				api/
					client.js
				components/
					auth/           (empty)
					dashboard/
						MovieCard.jsx
					layout/
						Navbar.jsx
					mood/
						MoodInputModal.jsx
						MoodPlayer.jsx
					movie/          (empty)
					search/
						SearchOverlay.jsx
				context/
					AuthContext.jsx
					PreferencesContext.jsx
				hooks/
					useMoodPlayer.js
				pages/
					Discover.jsx
					Home.jsx
					Landing.jsx
					Login.jsx
					MovieDetail.jsx
					Profile.jsx
					Register.jsx
				styles/
					index.css
		scripts/
			check_neo4j.py
			download_model.py
			seed_neo4j.py
```
