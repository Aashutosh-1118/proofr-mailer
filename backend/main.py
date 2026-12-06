import os
import smtplib
import tempfile
from email.message import EmailMessage

from dotenv import load_dotenv
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

import cvparse
import emailgen
import matching
from db import get_conn, init_db

load_dotenv()
init_db()


def ensure_data():
    """If the database is empty, load data/startups.csv so the app never starts blank."""
    conn = get_conn()
    count = conn.execute("SELECT COUNT(*) FROM founders").fetchone()[0]
    conn.close()
    if count == 0:
        import seed
        seed.main(seed.DEFAULT)


ensure_data()

app = FastAPI(title="Proofr Mailer")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

STATUSES = ["drafted", "sent", "replied", "no_reply", "meeting_booked"]


class Profile(BaseModel):
    name: str = ""
    college: str = ""
    city: str = ""
    past_companies: list[str] = []
    skills: list[str] = []
    interests: list[str] = []


class DraftRequest(BaseModel):
    profile: Profile
    founder_id: int


class EditRequest(BaseModel):
    subject: str
    body: str


class StatusRequest(BaseModel):
    status: str


# 1. Add background -------------------------------------------------------
@app.post("/profile/upload")
async def upload_cv(file: UploadFile = File(...)):
    suffix = os.path.splitext(file.filename or "")[1] or ".txt"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await file.read())
    try:
        return cvparse.parse_cv(cvparse.read_text(tmp.name))
    finally:
        os.unlink(tmp.name)


# 2. Ranked people --------------------------------------------------------
@app.post("/matches")
def matches(profile: Profile, limit: int = 100):
    conn = get_conn()
    rows = conn.execute(
        "SELECT f.*, s.name AS startup_name, s.description, s.sector, s.stage, s.city, s.why_interesting "
        "FROM founders f JOIN startups s ON s.id = f.startup_id"
    ).fetchall()
    out = []
    for r in rows:
        r = dict(r)
        startup = {"description": r["description"], "sector": r["sector"], "city": r["city"]}
        res = matching.score_founder(profile.model_dump(), r, startup)
        out.append({
            "founder_id": r["id"], "name": r["name"], "role": r["role"],
            "startup": r["startup_name"], "score": res["score"], "city": r["city"],
            "connection": next((x["fact"] for x in res["reasons"] if x["type"] != "city"), r["sector"]),
            "why_relevant": matching.reason_text(res["reasons"]),
        })
    out.sort(key=lambda x: x["score"], reverse=True)
    return out[:limit]


# 3. Profile view ---------------------------------------------------------
@app.get("/founders/{founder_id}")
def founder_profile(founder_id: int):
    conn = get_conn()
    row = conn.execute(
        "SELECT f.*, s.name AS startup_name, s.description, s.sector, s.stage, s.city, s.domain, s.why_interesting, s.source_url "
        "FROM founders f JOIN startups s ON s.id = f.startup_id WHERE f.id = ?", (founder_id,)
    ).fetchone()
    if not row:
        raise HTTPException(404, "Founder not found")
    return dict(row)


# 4. Review and send ------------------------------------------------------
@app.post("/draft")
def draft(req: DraftRequest):
    f = founder_profile(req.founder_id)
    conn = get_conn()
    # Reopening a person returns the same draft (with the user's edits) instead of making a new one.
    old = conn.execute(
        "SELECT * FROM outreach WHERE founder_id=? ORDER BY id DESC LIMIT 1", (req.founder_id,)
    ).fetchone()
    if old:
        return {"outreach_id": old["id"], "subject": old["subject"], "body": old["body"]}
    startup = {"name": f["startup_name"], "description": f["description"], "sector": f["sector"], "city": f["city"]}
    res = matching.score_founder(req.profile.model_dump(), f, startup)
    mail = emailgen.build_email(req.profile.model_dump(), f, startup, res["reasons"])
    cur = conn.execute("INSERT INTO outreach (founder_id, subject, body) VALUES (?,?,?)", (req.founder_id, mail["subject"], mail["body"]))
    conn.commit()
    return {"outreach_id": cur.lastrowid, **mail}


@app.put("/outreach/{outreach_id}")
def edit(outreach_id: int, req: EditRequest):
    conn = get_conn()
    conn.execute("UPDATE outreach SET subject=?, body=?, updated_at=CURRENT_TIMESTAMP WHERE id=?", (req.subject, req.body, outreach_id))
    conn.commit()
    return {"ok": True}


@app.post("/outreach/{outreach_id}/send-test")
def send_test(outreach_id: int):
    """Sends ONLY to the sender's own address. Real founders are never emailed."""
    user = (os.getenv("SMTP_USER") or "").strip()
    pwd = (os.getenv("SMTP_APP_PASSWORD") or "").replace(" ", "").strip()
    if not user or not pwd:
        raise HTTPException(400, "Set SMTP_USER and SMTP_APP_PASSWORD in .env first")
    conn = get_conn()
    row = conn.execute("SELECT * FROM outreach WHERE id=?", (outreach_id,)).fetchone()
    if not row:
        raise HTTPException(404, "Draft not found")
    msg = EmailMessage()
    msg["From"], msg["To"], msg["Subject"] = user, user, "[TEST] " + (row["subject"] or "")
    msg.set_content(row["body"] or "")
    try:
        # Port 587 with STARTTLS. Some networks and antivirus tools break the port 465 connection.
        with smtplib.SMTP("smtp.gmail.com", 587, timeout=25) as s:
            s.ehlo()
            s.starttls()
            s.ehlo()
            s.login(user, pwd)
            s.send_message(msg)
    except smtplib.SMTPAuthenticationError:
        raise HTTPException(400, "Gmail rejected the login. Check SMTP_USER and make a fresh app password (16 letters, no spaces).")
    except Exception as e:
        raise HTTPException(400, f"Could not send the test email: {e}")
    conn.execute("UPDATE outreach SET status='sent', updated_at=CURRENT_TIMESTAMP WHERE id=?", (outreach_id,))
    conn.commit()
    return {"ok": True, "sent_to": user}


@app.get("/outreach/{outreach_id}/eml")
def download_eml(outreach_id: int):
    """The reviewed email as a .eml file, for when live sending is not possible."""
    conn = get_conn()
    row = conn.execute("SELECT * FROM outreach WHERE id=?", (outreach_id,)).fetchone()
    if not row:
        raise HTTPException(404, "Draft not found")
    me = (os.getenv("SMTP_USER") or "me@example.com").strip()
    msg = EmailMessage()
    msg["From"], msg["To"], msg["Subject"] = me, me, "[TEST] " + (row["subject"] or "")
    msg.set_content(row["body"] or "")
    conn.execute("UPDATE outreach SET status='sent', updated_at=CURRENT_TIMESTAMP WHERE id=?", (outreach_id,))
    conn.commit()
    return Response(
        msg.as_bytes(),
        media_type="message/rfc822",
        headers={"Content-Disposition": f'attachment; filename="draft-{outreach_id}.eml"'},
    )


# 5. Track outreach -------------------------------------------------------
@app.get("/outreach")
def tracker():
    conn = get_conn()
    rows = conn.execute(
        "SELECT o.id, o.subject, o.status, o.updated_at, f.name AS founder, s.name AS startup "
        "FROM outreach o JOIN founders f ON f.id=o.founder_id JOIN startups s ON s.id=f.startup_id ORDER BY o.updated_at DESC"
    ).fetchall()
    return [dict(r) for r in rows]


@app.patch("/outreach/{outreach_id}/status")
def set_status(outreach_id: int, req: StatusRequest):
    if req.status not in STATUSES:
        raise HTTPException(400, f"Status must be one of {STATUSES}")
    conn = get_conn()
    conn.execute("UPDATE outreach SET status=?, updated_at=CURRENT_TIMESTAMP WHERE id=?", (req.status, outreach_id))
    conn.commit()
    return {"ok": True}
