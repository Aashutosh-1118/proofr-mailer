"""Checks the Gmail login from .env. Never prints the password.

Run from the backend folder:
    python smtp_check.py
"""
import os
import smtplib
from pathlib import Path

from dotenv import find_dotenv, load_dotenv

path = find_dotenv()
print("Using .env file:", path or "NOT FOUND")
load_dotenv()

user_raw = os.getenv("SMTP_USER")
pwd_raw = os.getenv("SMTP_APP_PASSWORD")
print("SMTP_USER read as:", repr(user_raw))
print("Password length as typed:", len(pwd_raw) if pwd_raw else 0)

if not user_raw or not pwd_raw:
    raise SystemExit("One of the two values is missing. Check the names and that the file is saved as .env, not .env.txt")

user = user_raw.strip().strip('"').strip("'")
pwd = pwd_raw.replace(" ", "").strip().strip('"').strip("'")
print("Password length after cleaning:", len(pwd), "(an app password should be 16)")
if not pwd.isascii() or not pwd.isalpha():
    print("WARNING: the password has characters that are not plain letters. Copy it again.")
if "@" not in user:
    print("WARNING: SMTP_USER does not look like an email address.")

for label, port, ssl in [("587 STARTTLS", 587, False), ("465 SSL", 465, True)]:
    print(f"\nTrying {label} ...")
    try:
        s = smtplib.SMTP_SSL("smtp.gmail.com", port, timeout=20) if ssl else smtplib.SMTP("smtp.gmail.com", port, timeout=20)
        s.ehlo()
        if not ssl:
            s.starttls()
            s.ehlo()
        s.login(user, pwd)
        print("LOGIN OK. Gmail accepted the address and app password.")
        s.quit()
        break
    except smtplib.SMTPAuthenticationError as e:
        print("Gmail rejected the login:", e.smtp_code, "- wrong address or wrong/expired app password.")
    except Exception as e:
        print("Failed:", type(e).__name__, e)
