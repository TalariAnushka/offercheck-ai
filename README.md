# OfferCheck AI 🛡️

**Is this job real, or is it a scam?** Paste a job / offer / recruiter message
(text, email, links) and OfferCheck finds red flags, shows the proof in simple
English, and gives a GREEN / YELLOW / RED verdict with safe next steps.

![OfferCheck demo](demo/offercheck-demo.gif)

Built for job seekers in India, where fake "work from home, pay registration
fee on UPI" offers are everywhere.

## How it works (honest: explainable rules, no fake AI)
A transparent rule engine (`checker.py`) — every point in the score is shown
to the user with the exact words that triggered it:

| Check | Why |
|---|---|
| Fee / UPI / deposit ask | Real companies never charge candidates |
| Aadhaar / PAN / OTP / bank details early | Identity theft |
| Selected without interview | Real hiring has interviews |
| Urgent pressure ("today only") | Scammers rush you |
| Salary too high for easy work | Classic hook |
| Free email (gmail) for a big company | Real recruiters use company domain |
| Lookalike domain (`goog1e-careers.xyz`) | Spelling-distance check vs known companies |
| Shortened / suspicious links | Hides the real site |
| Email vs link domain mismatch | Inconsistent identity |
| WhatsApp/Telegram-only contact | Avoids official channels |
| Crypto / gift-card payment | Irreversible payment |

Score ≥40 RED (likely scam) · 15–39 YELLOW (verify) · <15 GREEN (no strong
flags — still verify on the official careers page).

## Run
```bash
docker compose up --build     # http://localhost:8000
# or, no Docker (Python 3.10+, stdlib only, nothing to install):
python3 app.py                # http://localhost:8000
```
Try the built-in **scam sample** and **real sample** buttons, or paste
`samples/scam.txt` / `samples/legit.txt`. Past checks are saved in SQLite
and shown as history.

## API
- `POST /api/check` `{"text": "..."}` → score, verdict, flags with proof, safe next steps
- `GET /api/history` · `GET /api/health`

## Tests
```bash
python3 -m pytest tests/ -q   # or run each test_* function directly
```

## Limits
Rule-based, not a guarantee: a clever scam can score green, and a sloppy real
recruiter can score yellow. Always verify on the official company website.
Never pay a fee to get a job.
