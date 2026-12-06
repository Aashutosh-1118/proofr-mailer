"""Load the startup/founder CSV into SQLite.

Usage (from the backend folder):
    python seed.py                      # loads ../data/startups.csv
    python seed.py ../data/sample_startups.csv
"""
import csv
import sys
from pathlib import Path

from db import get_conn, init_db

DEFAULT = Path(__file__).parent.parent / "data" / "startups.csv"


def main(path: Path):
    init_db()
    conn = get_conn()
    conn.executescript("DELETE FROM outreach; DELETE FROM founders; DELETE FROM startups;")
    ids = {}
    count = 0
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            key = row["startup_name"].strip()
            if key not in ids:
                cur = conn.execute(
                    "INSERT INTO startups (name, domain, description, sector, stage, city, why_interesting, source_url) VALUES (?,?,?,?,?,?,?,?)",
                    (key, row["domain"], row["description"], row["sector"], row["stage"], row["city"], row["why_interesting"], row["source_url"]),
                )
                ids[key] = cur.lastrowid
            conn.execute(
                "INSERT INTO founders (startup_id, name, role, college, past_companies, interests, public_profile_url, email, email_status) VALUES (?,?,?,?,?,?,?,?,?)",
                (ids[key], row["founder_name"], row["founder_role"], row["founder_college"], row["founder_past_companies"],
                 row["founder_interests"], row["founder_profile_url"], row["founder_email"] or None, row["email_status"] or "unverified"),
            )
            count += 1
    conn.commit()
    print(f"Loaded {len(ids)} startups and {count} founders from {path}")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT)
