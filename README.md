# Proofr Mailer

A small cold-emailing tool for people who want to work at startups in India.
Add your background, get a ranked list of founders with a reason for each, review a personalised email, send a test to yourself, and track what happened.

No paid APIs. No keys in the repo.

## Setup

```bash
cd backend
pip install -r requirements.txt
python seed.py ../data/sample_startups.csv   # test data. Use ../data/startups.csv for the real list
uvicorn main:app --reload
```

Open http://127.0.0.1:8000/docs to try every endpoint.

Frontend (in a second terminal):

```bash
cd frontend
npm install
npm run dev
```

Open the address it prints (usually http://localhost:5173). To point it at a hosted backend, set `VITE_API` to that URL.

For test sends, copy `.env.example` to `.env` and add a Gmail app password. Emails only ever go to your own address.

## Flow

1. `POST /profile/upload` with a CV (PDF or text) gives back a profile, or build the profile yourself
2. `POST /matches` ranks founders and explains why each one is relevant
3. `GET /founders/{id}` shows the founder and startup details
4. `POST /draft` writes an email from shared facts only, `PUT /outreach/{id}` edits it, `POST /outreach/{id}/send-test` sends it to you
5. `GET /outreach` and `PATCH /outreach/{id}/status` track the outcome

## Founder emails

`backend/emailfinder.py` builds likely addresses, checks MX records, probes the mail server, and flags catch-all domains.
Run it from your own network, since many hosts block port 25.

```bash
python emailfinder.py "Jane Doe" company.com
```

## Data

`data/startups.csv` is the real database (one row per founder). Every row links to its public source in `source_url`, and any detail the source did not state is left blank. `data/sample_startups.csv` is fake data for testing only.
