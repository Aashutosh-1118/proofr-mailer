"""Run the founder email finder on a sample from data/startups.csv and save the results.

Run from the backend folder, on your own computer (not a cloud server):
    python emailfinder_batch.py 15

The number is how many founders to check (default 15). Nothing is ever sent to anyone.
Results are saved to ../data/email_results.csv and a summary is printed.

Statuses:
  valid                  the mail server confirmed the mailbox exists
  risky_catch_all        the domain accepts every address, so the answer means nothing
  not_found              none of the likely addresses was accepted
  no_mx                  the domain has no mail server
  domain_ok_smtp_blocked the domain has a mail server, but your network blocks the mailbox check (port 25)
"""
import csv
import sys
from collections import Counter
from pathlib import Path

import emailfinder

DATA = Path(__file__).parent.parent / "data"


def main(limit: int):
    rows = list(csv.DictReader(open(DATA / "startups.csv", encoding="utf-8")))[:limit]
    out, counts = [], Counter()
    for r in rows:
        name, domain = r["founder_name"], r["domain"]
        res = emailfinder.verify(name, domain)
        if res["status"] == "smtp_unreachable":
            res["status"] = "domain_ok_smtp_blocked" if emailfinder.mx_host(domain) else "no_mx"
        counts[res["status"]] += 1
        out.append({"startup": r["startup_name"], "founder": name, "domain": domain,
                    "email": res["email"] or "", "status": res["status"]})
        print(f"{name:<24} {domain:<22} {res['status']:<24} {res['email'] or ''}")

    path = DATA / "email_results.csv"
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["startup", "founder", "domain", "email", "status"])
        w.writeheader()
        w.writerows(out)

    print(f"\nChecked {len(out)} founders. Saved to {path}")
    for status, n in counts.most_common():
        print(f"  {status}: {n}")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 15)