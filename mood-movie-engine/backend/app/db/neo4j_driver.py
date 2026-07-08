"""
Neo4j driver singleton for the Mood Movie Engine.
Manages a single driver instance shared across all requests.
The graph database stores Movie, Genre, Actor, and Director nodes
and the relationships between them used by the GraphService.

Also manages User nodes and LIKED/WATCHLIST relationships for
personalized graph-based recommendations.
"""
import logging

from neo4j import GraphDatabase

from app.core.config import settings

logger = logging.getLogger(__name__)


class Neo4jDriver:
    """
    Singleton wrapper for the Neo4j GraphDatabase driver.
    Uses lazy initialization — the driver is only created on first use.
    """
    _driver = None

    @classmethod
    def get_driver(cls):
        """Returns the shared Neo4j driver instance. Creates it on first call."""
        if cls._driver is None:
            cls._driver = GraphDatabase.driver(
                settings.NEO4J_URI,
                auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD)
            )
        return cls._driver

    @classmethod
    def close(cls):
        """Cleanly closes the driver connection. Called on app shutdown."""
        if cls._driver is not None:
            cls._driver.close()
            cls._driver = None

    @classmethod
    def verify_connectivity(cls) -> bool:
        """Tests that the Neo4j connection is alive. Returns True on success."""
        try:
            cls.get_driver().verify_connectivity()
            return True
        except Exception as e:
            logger.warning(f"[Neo4j] Connection failed: {e}")
            return False

    # ── User Graph Management ─────────────────────────────────────────────────

    @classmethod
    def create_user_node(cls, user_id: int, username: str) -> None:
        """
        Creates a User node in Neo4j when a new user registers.
        Uses MERGE so it is idempotent (safe to call multiple times).
        """
        try:
            with cls.get_driver().session() as session:
                session.run(
                    "MERGE (u:User {user_id: $user_id}) SET u.username = $username",
                    user_id=user_id, username=username,
                )
            logger.info(f"[Neo4j] User node created/updated: user_id={user_id}")
        except Exception as e:
            logger.error(f"[Neo4j] create_user_node failed: {e}")

    @classmethod
    def toggle_relationship(cls, user_id: int, tmdb_id: int, rel_type: str) -> bool:
        """
        Toggles a LIKED or WATCHLIST relationship between a User and Movie node.
        Uses MERGE for both User and Movie so nodes are auto-created if missing.

        Returns:
            True  — relationship was CREATED (added).
            False — relationship was DELETED (removed / toggle off).
        """
        try:
            with cls.get_driver().session() as session:
                exists = session.run(
                    f"MATCH (u:User {{user_id: $uid}})-[r:{rel_type}]->(m:Movie {{tmdb_id: $mid}}) "
                    "RETURN count(r) AS cnt",
                    uid=user_id, mid=tmdb_id,
                ).single()["cnt"]

                if exists > 0:
                    session.run(
                        f"MATCH (u:User {{user_id: $uid}})-[r:{rel_type}]->(m:Movie {{tmdb_id: $mid}}) "
                        "DELETE r",
                        uid=user_id, mid=tmdb_id,
                    )
                    logger.info(f"[Neo4j] Removed {rel_type}: user={user_id} movie={tmdb_id}")
                    return False
                else:
                    session.run(
                        f"""
                        MERGE (u:User {{user_id: $uid}})
                        MERGE (m:Movie {{tmdb_id: $mid}})
                        MERGE (u)-[:{rel_type}]->(m)
                        """,
                        uid=user_id, mid=tmdb_id,
                    )
                    logger.info(f"[Neo4j] Added {rel_type}: user={user_id} movie={tmdb_id}")
                    return True
        except Exception as e:
            logger.error(f"[Neo4j] toggle_relationship failed: {e}")
            return False

    @classmethod
    def sync_movie_to_graph(cls, tmdb_raw: dict) -> None:
        """
        Ensures a Movie node is fully wired into the graph.

        Creates/updates:
          - Movie node  (MERGE on tmdb_id, sets title)
          - Genre nodes + BELONGS_TO edges
          - Actor nodes + FEATURES edges  (top 10 cast)
          - Director nodes + DIRECTED_BY edges

        Called in a background thread when a user likes any movie so that
        the graph recommendation engine can traverse it immediately.
        No external HTTP calls — uses only the data already in tmdb_raw.

        Args:
            tmdb_raw: enriched dict from TMDBService.get_movie_detail()
        """
        tmdb_id = tmdb_raw.get("id")
        title   = tmdb_raw.get("title", "")
        if not tmdb_id:
            return

        try:
            with cls.get_driver().session() as session:

                # 1. Upsert Movie node
                session.run(
                    "MERGE (m:Movie {tmdb_id: $id}) SET m.title = $title",
                    id=tmdb_id, title=title,
                )

                # 2. Genre → BELONGS_TO
                for g in (tmdb_raw.get("genres") or []):
                    gname = g.get("name", "").strip()
                    if gname:
                        session.run(
                            """
                            MERGE (g:Genre {name: $name})
                            WITH g
                            MATCH (m:Movie {tmdb_id: $mid})
                            MERGE (m)-[:BELONGS_TO]->(g)
                            """,
                            name=gname, mid=tmdb_id,
                        )

                # 3. Cast → FEATURES  (top 10)
                credits = tmdb_raw.get("credits") or {}
                for person in (credits.get("cast") or [])[:10]:
                    name = person.get("name", "").strip()
                    pid  = person.get("id")
                    if name and pid:
                        session.run(
                            """
                            MERGE (a:Actor {person_id: $pid}) SET a.name = $name
                            WITH a
                            MATCH (m:Movie {tmdb_id: $mid})
                            MERGE (m)-[:FEATURES]->(a)
                            """,
                            pid=pid, name=name, mid=tmdb_id,
                        )

                # 4. Crew → DIRECTED_BY
                for person in (credits.get("crew") or []):
                    if person.get("job") == "Director":
                        name = person.get("name", "").strip()
                        pid  = person.get("id")
                        if name and pid:
                            session.run(
                                """
                                MERGE (d:Director {person_id: $pid}) SET d.name = $name
                                WITH d
                                MATCH (m:Movie {tmdb_id: $mid})
                                MERGE (m)-[:DIRECTED_BY]->(d)
                                """,
                                pid=pid, name=name, mid=tmdb_id,
                            )

            logger.info(f"[Neo4j] Synced movie to graph: tmdb_id={tmdb_id} title='{title}'")

        except Exception as e:
            logger.error(f"[Neo4j] sync_movie_to_graph failed for tmdb_id={tmdb_id}: {e}")

    @classmethod
    def get_graph_recommendations(cls, user_id: int, limit: int = 25) -> list[dict]:
        """
        Graph-based personalized recommendations — per-movie round-robin strategy.

        For EACH liked movie, fetches up to 2 actor/director recs + 1 genre rec.
        This guarantees every liked movie contributes, including searched movies
        that may not have actor connections to the seed data (they still get
        genre-based slots).

        Returns list[dict] with {tmdb_id, because_of_id, because_of_title}.
        """
        try:
            with cls.get_driver().session() as session:

                # Step 1: get all liked movies for this user
                liked_rows = session.run(
                    "MATCH (u:User {user_id: $uid})-[:LIKED]->(m:Movie) "
                    "RETURN m.tmdb_id AS tmdb_id, m.title AS title",
                    uid=user_id,
                ).data()

                if not liked_rows:
                    return []

                recs = []
                seen = set()

                for liked in liked_rows:
                    lid    = liked["tmdb_id"]
                    ltitle = liked["title"] or f"movie #{lid}"

                    # ── Actor / Director recs (up to 2 per liked movie) ───────
                    actor_rows = session.run(
                        """
                        MATCH (liked:Movie {tmdb_id: $mid})-[:FEATURES|DIRECTED_BY]->(person)
                        MATCH (rec:Movie)-[:FEATURES|DIRECTED_BY]->(person)
                        WHERE rec.tmdb_id IS NOT NULL
                          AND rec.tmdb_id <> $mid
                          AND NOT (:User {user_id: $uid})-[:LIKED]->(rec)
                        RETURN rec.tmdb_id AS tmdb_id, count(person) AS score
                        ORDER BY score DESC
                        LIMIT 2
                        """,
                        mid=lid, uid=user_id,
                    ).data()

                    for row in actor_rows:
                        tid = row["tmdb_id"]
                        if tid and tid not in seen:
                            seen.add(tid)
                            recs.append({
                                "tmdb_id":          tid,
                                "because_of_id":    lid,
                                "because_of_title": ltitle,
                            })

                    # ── Genre recs (up to 1 per liked movie, fills gaps) ──────
                    genre_rows = session.run(
                        """
                        MATCH (liked:Movie {tmdb_id: $mid})-[:BELONGS_TO]->(g:Genre)
                        MATCH (rec:Movie)-[:BELONGS_TO]->(g)
                        WHERE rec.tmdb_id IS NOT NULL
                          AND rec.tmdb_id <> $mid
                          AND NOT (:User {user_id: $uid})-[:LIKED]->(rec)
                        RETURN rec.tmdb_id AS tmdb_id, count(g) AS score
                        ORDER BY score DESC
                        LIMIT 1
                        """,
                        mid=lid, uid=user_id,
                    ).data()

                    for row in genre_rows:
                        tid = row["tmdb_id"]
                        if tid and tid not in seen:
                            seen.add(tid)
                            recs.append({
                                "tmdb_id":          tid,
                                "because_of_id":    lid,
                                "because_of_title": ltitle,
                            })

                logger.info(
                    f"[Neo4j] Round-robin recs for user={user_id}: "
                    f"{len(recs)} candidates from {len(liked_rows)} liked movies"
                )
                return recs[:limit]

        except Exception as e:
            logger.error(f"[Neo4j] get_graph_recommendations failed: {e}")
            return []
