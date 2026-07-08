"""
GraphService: Queries the Neo4j graph database for movie recommendations.
Implements the Graph Recommendation Engine module described in Assignment 3.

Receives genre/mood tags from DecompressionEngine and traverses the graph
using Cypher queries to find Movie nodes connected to matching Genre nodes.
Returns a deduplicated, ranked list of TMDB movie IDs.

Key design advantage (per Assignment 3 Section 4b):
  Graph traversal discovers non-obvious movie connections across shared actors,
  directors, and themes — something a flat TMDB genre filter cannot do.
"""
import logging

from app.db.neo4j_driver import Neo4jDriver

logger = logging.getLogger(__name__)


class GraphService:
    """
    Queries the Neo4j movie graph to surface relevant TMDB movie IDs.
    Uses BELONGS_TO relationships between Movie and Genre nodes.
    """

    def query_graph(self, tags: list[str], limit_per_tag: int = 10) -> list[int]:
        """
        Traverses the Neo4j graph matching Movie nodes to Genre nodes.

        Args:
            tags: List of genre tag strings from DecompressionEngine.
            limit_per_tag: Max movies to fetch per genre tag.

        Returns:
            Deduplicated list of TMDB movie IDs, ranked by relevance
            (movies appearing in multiple genre matches rank higher).
        """
        driver = Neo4jDriver.get_driver()
        all_results = []

        try:
            with driver.session() as session:
                for tag in tags:
                    # Match movies that belong to this genre — ORDER BY rand() gives variety
                    cypher = """
                    MATCH (m:Movie)-[:BELONGS_TO]->(g:Genre)
                    WHERE toLower(g.name) = toLower($genre_tag)
                    RETURN m.tmdb_id AS tmdb_id, m.title AS title
                    ORDER BY rand()
                    LIMIT $limit
                    """
                    records = session.run(cypher, genre_tag=tag, limit=limit_per_tag)
                    for record in records:
                        tmdb_id = record.get("tmdb_id")
                        title = record.get("title", "")
                        if tmdb_id:
                            all_results.append({"tmdb_id": tmdb_id, "title": title})

            logger.info(f"[GraphService] Found {len(all_results)} raw results for tags={tags}")

        except Exception as e:
            logger.error(f"[GraphService] Neo4j query failed: {e}. Returning empty list.")
            return []

        return self._deduplicate_and_rank(all_results)

    def _deduplicate_and_rank(self, results: list[dict]) -> list[int]:
        """
        Removes duplicate TMDB IDs and ranks by frequency.
        A movie appearing in multiple genre tag matches is more relevant.

        Args:
            results: List of dicts with 'tmdb_id' keys (may have duplicates).

        Returns:
            Sorted list of unique TMDB IDs (most relevant first).
        """
        frequency: dict[int, int] = {}
        for movie in results:
            tid = movie["tmdb_id"]
            frequency[tid] = frequency.get(tid, 0) + 1

        # Sort descending by frequency — more genre matches = more relevant
        ranked = sorted(frequency.keys(), key=lambda x: frequency[x], reverse=True)
        logger.info(f"[GraphService] Ranked {len(ranked)} unique TMDB IDs.")
        return ranked

    def get_movies_by_actor(self, actor_name: str, limit: int = 5) -> list[int]:
        """
        Finds TMDB IDs of movies featuring a specific actor.
        Used as a future extension point — not called in the main mood flow.

        Args:
            actor_name: Actor's full name string.
            limit: Max results.

        Returns:
            List of TMDB movie IDs.
        """
        driver = Neo4jDriver.get_driver()
        results = []
        try:
            with driver.session() as session:
                cypher = """
                MATCH (m:Movie)-[:FEATURES]->(a:Actor)
                WHERE toLower(a.name) CONTAINS toLower($actor_name)
                RETURN m.tmdb_id AS tmdb_id
                LIMIT $limit
                """
                records = session.run(cypher, actor_name=actor_name, limit=limit)
                results = [r["tmdb_id"] for r in records if r.get("tmdb_id")]
        except Exception as e:
            logger.error(f"[GraphService] Actor query failed: {e}")
        return results
