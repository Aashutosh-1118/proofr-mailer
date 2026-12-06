"""Build a short cold email using ONLY facts present in the profile and the founder row.

No LLM is needed for the base draft, so nothing can be invented. An open model
(for example a small one through Ollama) can optionally polish the wording later.
"""


def first_name(full: str) -> str:
    return (full or "there").split()[0]


def build_email(profile: dict, founder: dict, startup: dict, reasons: list) -> dict:
    me = profile.get("name") or "a final-year student"
    hook = ""
    for r in reasons:
        if r["type"] == "college":
            hook = f"I noticed we both studied at {r['fact']}."
            break
        if r["type"] == "company":
            hook = f"I saw that you worked at {r['fact']}, where I have also worked."
            break
    if not hook:
        hook = f"I have been following what {startup['name']} is building."

    what = startup.get("description") or ""
    skills = next((r["fact"] for r in reasons if r["type"] == "skills"), "")

    lines = [
        f"Hi {first_name(founder['name'])},",
        "",
        hook,
        f"{startup['name']} caught my attention. {what.rstrip('.') + '.' if what else 'I like the problem you are working on.'}",
    ]
    if skills:
        lines.append(f"I have hands-on experience with {skills}, and I would like to help on something like this.")
    lines += [
        "",
        "Would you be open to a 15 minute chat, or to pointing me to the right person on your team?",
        "",
        f"Thanks,\n{me}",
    ]
    subject = f"Question about {startup['name']}"
    if reasons and reasons[0]["type"] == "college":
        subject = f"Fellow {founder.get('college', '').split(',')[0]} student, question about {startup['name']}"
    return {"subject": subject, "body": "\n".join(lines)}
