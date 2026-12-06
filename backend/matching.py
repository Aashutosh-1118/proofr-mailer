"""Rank founders for a user profile. Every score has a human readable reason."""
import re


def tokens(text: str) -> set:
    return set(re.findall(r"[a-z0-9\+\#\.]{2,}", (text or "").lower()))


def split_list(value) -> list:
    if isinstance(value, list):
        return [v.strip() for v in value if v and v.strip()]
    return [v.strip() for v in re.split(r"[;,|]", value or "") if v.strip()]


def same_org(a: str, b: str) -> bool:
    """Loose college / company match, e.g. 'MANIT Bhopal' vs 'NIT Bhopal (MANIT)'."""
    generic = {"of", "and", "the", "institute", "technology", "nit", "iit", "iiit", "iim", "university", "college", "school"}
    ta, tb = tokens(a) - generic, tokens(b) - generic
    return bool(ta and tb and len(ta & tb) >= 1 and (len(ta & tb) / min(len(ta), len(tb)) >= 0.5))


def score_founder(profile: dict, founder: dict, startup: dict) -> dict:
    score, reasons = 0.0, []

    # 1. Same college (strongest signal for cold outreach)
    if profile.get("college") and founder.get("college") and same_org(profile["college"], founder["college"]):
        score += 4
        reasons.append({"type": "college", "fact": founder["college"]})

    # 2. Shared past company
    mine = split_list(profile.get("past_companies"))
    theirs = split_list(founder.get("past_companies"))
    for m in mine:
        for t in theirs:
            if same_org(m, t):
                score += 3
                reasons.append({"type": "company", "fact": t})

    # 3. Skill overlap with the startup's description
    startup_text = " ".join([startup.get("description") or "", startup.get("sector") or "", founder.get("interests") or ""])
    skills = [s for s in split_list(profile.get("skills")) if tokens(s) & tokens(startup_text)]
    if skills:
        score += min(3, len(skills) * 0.75)
        reasons.append({"type": "skills", "fact": ", ".join(skills[:4])})

    # 4. Shared interests
    my_int = split_list(profile.get("interests"))
    their_int = tokens(founder.get("interests"))
    shared = [i for i in my_int if tokens(i) & their_int]
    if shared:
        score += min(2, len(shared))
        reasons.append({"type": "interest", "fact": ", ".join(shared[:3])})

    # 5. Same city as a small tie breaker
    if profile.get("city") and startup.get("city") and profile["city"].lower() == startup["city"].lower():
        score += 0.5
        reasons.append({"type": "city", "fact": startup["city"]})

    return {"score": round(score, 2), "reasons": reasons}


def reason_text(reasons: list) -> str:
    if not reasons:
        return "Related to your interest in startups"
    parts = []
    for r in reasons:
        t, f = r["type"], r["fact"]
        parts.append({
            "college": f"Studied at {f}",
            "company": f"Also worked at {f}",
            "skills": f"Your skills match their work ({f})",
            "interest": f"Shared interest: {f}",
            "city": f"Based in {f}",
        }[t])
    return "; ".join(parts)
