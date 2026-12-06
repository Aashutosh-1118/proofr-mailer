"""Founder email finding and checking with free tools only.

Steps:
1. Build likely addresses from name + company domain.
2. Check the domain has MX records (cheap, no email sent).
3. Ask the mail server with SMTP RCPT TO (no email is sent) to see if the mailbox exists.
4. Probe a random mailbox to spot catch-all domains (those accept anything, so a "yes" means nothing).

Notes:
- Many cloud hosts block outbound port 25. Run this from your own laptop or home network.
- Gmail / Google Workspace and Microsoft 365 often hide the real answer, so the status is "risky".
- Only run this on a small sample and never send real emails during the assignment.
"""
import random
import smtplib
import string
import sys

import dns.resolver

PATTERNS = ["{first}", "{first}.{last}", "{first}{last}", "{f}{last}", "{first}{l}", "{last}"]


def candidates(name: str, domain: str) -> list:
    parts = name.lower().split()
    if len(parts) < 2:
        return [f"{parts[0]}@{domain}"] if parts else []
    first, last = parts[0], parts[-1]
    out = []
    for p in PATTERNS:
        addr = p.format(first=first, last=last, f=first[0], l=last[0]) + "@" + domain
        if addr not in out:
            out.append(addr)
    return out


def mx_host(domain: str):
    try:
        answers = dns.resolver.resolve(domain, "MX")
        return str(sorted(answers, key=lambda r: r.preference)[0].exchange).rstrip(".")
    except Exception:
        return None


def smtp_check(address: str, host: str, sender: str = "check@example.com", timeout: int = 10) -> int:
    try:
        with smtplib.SMTP(host, 25, timeout=timeout) as s:
            s.helo("example.com")
            s.mail(sender)
            code, _ = s.rcpt(address)
            return code
    except Exception:
        return -1


def verify(name: str, domain: str) -> dict:
    host = mx_host(domain)
    if not host:
        return {"email": None, "status": "no_mx"}
    junk = "".join(random.choices(string.ascii_lowercase, k=14)) + "@" + domain
    catch_all = smtp_check(junk, host) == 250
    for addr in candidates(name, domain):
        code = smtp_check(addr, host)
        if code == 250:
            return {"email": addr, "status": "risky_catch_all" if catch_all else "valid"}
        if code == -1:
            return {"email": None, "status": "smtp_unreachable"}
    return {"email": None, "status": "not_found"}


if __name__ == "__main__":
    # python emailfinder.py "Jane Doe" example.com
    print(verify(sys.argv[1], sys.argv[2]))
