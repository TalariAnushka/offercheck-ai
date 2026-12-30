import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from checker import check

SCAM = """CONGRATULATIONS!!! You are SELECTED for Amazon work from home data entry job.
No interview, direct joining. Earn Rs 5000 per day. Pay Rs 999 registration fee on UPI
immediately, limited seats! Send Aadhaar card on WhatsApp.
Contact: amazon.hr.jobs@gmail.com Apply: https://bit.ly/amazon-job"""
LEGIT = """Hello, I am Priya from Exotel Talent team. We invite you for a first interview
round for AI Support Engineer, Bengaluru. Reply to priya@exotel.com or see
https://exotel.com/careers . No fee at any stage."""

def test_scam_is_red():
    r = check(SCAM); assert r["colour"] == "red" and r["score"] >= 40
    titles = " ".join(f["title"] for f in r["flags"])
    assert "pay money" in titles and "free email" in titles

def test_legit_is_green():
    r = check(LEGIT); assert r["colour"] == "green", r
    assert any("exotel.com" in p for p in r["positives"])

def test_lookalike_domain():
    r = check("Google offer! Mail hr@goog1e-careers.xyz and apply https://goog1e-careers.xyz/apply urgently")
    assert r["colour"] == "red"
    assert any("Lookalike" in f["title"] for f in r["flags"])

def test_fee_alone_is_red():
    assert check("Pay processing fee of Rs 500 to confirm your job.")["colour"] == "red"

def test_empty_raises():
    try:
        check("   "); assert False
    except ValueError:
        pass

def test_yellow_verify():
    r = check("Hi, hiring for data entry, contact on WhatsApp only, urgent joining.")
    assert r["colour"] in ("yellow", "red") and r["safe_next_steps"]

def test_db_roundtrip():
    os.environ["OFFERCHECK_DB"] = tempfile.mktemp(suffix=".db")
    import importlib, db; importlib.reload(db)
    r = check(SCAM); i = db.save(SCAM, r)
    assert i >= 1 and db.history()[0]["colour"] == "red"
