"""Quick Neo4j status checker — run from the mood-movie-engine root directory."""
import os
from pathlib import Path
from neo4j import GraphDatabase

# Load credentials from backend/.env — never hardcode them here
env_path = Path(__file__).parent.parent / "backend" / ".env"
if env_path.exists():
    for line in env_path.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, _, val = line.partition("=")
            os.environ.setdefault(key.strip(), val.strip())

URI      = os.environ.get("NEO4J_URI", "bolt://127.0.0.1:7687")
USER     = os.environ.get("NEO4J_USER", "neo4j")
PASSWORD = os.environ.get("NEO4J_PASSWORD", "")
AUTH     = (USER, PASSWORD)

try:
    driver = GraphDatabase.driver(URI, auth=AUTH)
    driver.verify_connectivity()
    print("CONNECTION: OK\n")
except Exception as e:
    print(f"CONNECTION FAILED: {e}")
    print("Make sure the moodmovie instance is STARTED in Neo4j Desktop.")
    raise SystemExit(1)

with driver.session() as s:

    # --- Node labels + counts ---
    labels = s.run("CALL db.labels() YIELD label RETURN label ORDER BY label").data()
    print("=== NODE LABELS ===")
    if not labels:
        print("  (none — database is empty)")
    for row in labels:
        lbl   = row["label"]
        count = s.run(f"MATCH (n:`{lbl}`) RETURN count(n) AS c").single()["c"]
        print(f"  {lbl:<20} {count:>6} nodes")

    # --- Relationship types + counts ---
    rel_types = s.run("CALL db.relationshipTypes() YIELD relationshipType RETURN relationshipType").data()
    print("\n=== RELATIONSHIP TYPES ===")
    if not rel_types:
        print("  (none)")
    for row in rel_types:
        rt    = row["relationshipType"]
        count = s.run(f"MATCH ()-[r:`{rt}`]->() RETURN count(r) AS c").single()["c"]
        print(f"  {rt:<25} {count:>6} relationships")

    # --- Totals ---
    total_n = s.run("MATCH (n) RETURN count(n) AS c").single()["c"]
    total_r = s.run("MATCH ()-[r]->() RETURN count(r) AS c").single()["c"]
    print(f"\n=== TOTALS ===")
    print(f"  Total nodes:         {total_n}")
    print(f"  Total relationships: {total_r}")

    # --- Sample nodes ---
    print("\n=== SAMPLE DATA ===")
    movie = s.run("MATCH (m:Movie) RETURN m LIMIT 1").data()
    if movie:
        print("Sample Movie node:")
        for k, v in dict(movie[0]["m"]).items():
            val = str(v)[:80]
            print(f"  {k}: {val}")
    else:
        print("No Movie nodes — database has NOT been seeded yet.")
        print("Run: python scripts/seed_neo4j.py   (after starting Neo4j)")

driver.close()
