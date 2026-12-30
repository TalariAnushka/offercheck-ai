"""OfferCheck AI - explainable rule engine. No ML/AI claims: transparent rules."""
import re
from urllib.parse import urlparse

FREE_EMAIL = {"gmail.com","yahoo.com","yahoo.in","hotmail.com","outlook.com","rediffmail.com","protonmail.com","icloud.com","aol.com","ymail.com","live.com"}
# well-known company -> real domain(s)
KNOWN = {
 "google":"google.com","microsoft":"microsoft.com","amazon":"amazon.com","meta":"meta.com",
 "facebook":"facebook.com","apple":"apple.com","netflix":"netflix.com","infosys":"infosys.com",
 "tcs":"tcs.com","wipro":"wipro.com","accenture":"accenture.com","deloitte":"deloitte.com",
 "flipkart":"flipkart.com","swiggy":"swiggy.in","zomato":"zomato.com","paytm":"paytm.com",
 "phonepe":"phonepe.com","razorpay":"razorpay.com","cred":"cred.club","zepto":"zeptonow.com",
 "groww":"groww.in","hdfc":"hdfcbank.com","sbi":"sbi.co.in","icici":"icicibank.com",
 "exotel":"exotel.com","linkedin":"linkedin.com","naukri":"naukri.com","indeed":"indeed.com",
}
SHORTENERS = {"bit.ly","tinyurl.com","t.co","goo.gl","rb.gy","cutt.ly","shorturl.at","is.gd","ow.ly"}
SUSPICIOUS_TLD = {".xyz",".top",".click",".buzz",".work",".live",".site",".online",".fun",".icu"}

def _emails(text): return re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
def _urls(text): return re.findall(r"https?://[^\s)>\]\"']+|www\.[^\s)>\]\"']+", text)
def _domain(url):
    u = url if url.startswith("http") else "https://" + url
    return (urlparse(u).hostname or "").lower().removeprefix("www.")
def _lev(a,b):
    if abs(len(a)-len(b))>3: return 99
    dp=list(range(len(b)+1))
    for i,ca in enumerate(a,1):
        prev,dp[0]=dp[0],i
        for j,cb in enumerate(b,1):
            cur=dp[j]; dp[j]=min(dp[j]+1,dp[j-1]+1,prev+(ca!=cb)); prev=cur
    return dp[-1]

def check(text):
    if not text or not text.strip():
        raise ValueError("Paste the job / offer / recruiter message first.")
    t=text; low=t.lower(); flags=[]  # (points, severity, title, proof, advice)
    def add(p,sev,title,proof,advice): flags.append(dict(points=p,severity=sev,title=title,proof=proof,advice=advice))

    # 1 money ask - strongest signal
    money = re.search(r"(registration fee|processing fee|security deposit|refundable deposit|training fee|pay (?:rs\.?|inr|₹)?\s*[\d,]+|send money|upi|gpay|phonepe|paytm|bank transfer|payment link|pay now|deposit of)", low)
    if money:
        add(45,"red","Asks you to pay money",f"Found: '{money.group(0)}'. Real companies never charge candidates to get a job.",
            "Do not pay. Stop talking and report the number / email.")
    # 2 personal documents early
    doc = re.search(r"(aadhaar|aadhar|pan card|passport copy|bank account (?:number|details)|otp|atm pin|cvv|password)", low)
    if doc:
        add(30,"red","Asks for personal documents / secrets early",f"Found: '{doc.group(0)}'. These are asked only after a real offer, through official HR systems - never OTP/PIN/CVV/password.",
            "Do not share. Never share OTP, PIN, CVV or password with anyone.")
    # 3 no interview / direct selection
    if re.search(r"(no interview|direct (?:selection|joining|offer)|selected without interview|offer letter attached|you are selected|shortlisted without)", low):
        add(25,"red","Selected without a real interview","Message claims selection / direct offer without a proper interview process.",
            "Real companies interview first. Ask for a video interview with company email.")
    # 4 urgent pressure
    urg = re.search(r"(urgent|immediately|within (?:1|2|24) (?:hour|hours)|today only|limited seats|offer expires|last chance|act now|hurry)", low)
    if urg:
        add(15,"yellow","Urgent pressure",f"Found: '{urg.group(0)}'. Scammers rush you so you do not check.",
            "Slow down. Take 1 day, verify the company yourself.")
    # 5 salary too high / easy money
    sal = re.search(r"(₹|rs\.?|inr)\s*([\d,]{4,})", low)
    per = re.search(r"per (day|week)", low)
    if sal and per:
        amt=int(sal.group(2).replace(",",""))
        if (per.group(1)=="day" and amt>=3000) or (per.group(1)=="week" and amt>=15000):
            add(20,"yellow","Salary looks too high for easy work",f"Found {sal.group(0)} per {per.group(1)}. Very high pay for simple / part-time work is a common scam hook.",
                "Compare with real job sites. If pay is 3x market, be careful.")
    if re.search(r"(work from home.{0,40}(earn|income)|part.?time.{0,30}(earn|₹)|easy money|no experience.{0,30}high salary|data entry.{0,30}₹)", low, re.S):
        add(15,"yellow","Easy-money job pattern","Work-from-home / part-time + high earning language matches common job scams.",
            "Check the company on LinkedIn and its official careers page.")
    # 6 WhatsApp / Telegram only
    if re.search(r"(whatsapp|telegram)", low) and not _emails(t):
        add(15,"yellow","Only WhatsApp / Telegram contact","No company email given, only chat apps. Real recruiters use company email.",
            "Ask for an email from the company domain and a LinkedIn profile.")
    elif re.search(r"(contact (?:on|via) whatsapp|message (?:on|us on) whatsapp|whatsapp (?:me|us|number))", low):
        add(8,"yellow","Pushes WhatsApp contact","Recruiter wants to move to WhatsApp quickly, away from official channels.",
            "Keep talk on email until you verify the company.")
    # 7 emails: free email + lookalike
    emails=_emails(t); email_domains=[]
    for e in emails:
        d=e.split("@")[-1].lower(); email_domains.append(d)
        if d in FREE_EMAIL:
            add(20,"yellow","Recruiter uses a free email",f"'{e}' is a free email ({d}), not a company domain.",
                "Ask them to mail from their official company email.")
        for name,real in KNOWN.items():
            if name in low and d!=real and not d.endswith("."+real):
                # lookalike if domain contains name or close spelling
                base=d.split(".")[0]
                if name in base or any(_lev(p,name)<=2 for p in base.split("-")):
                    add(35,"red","Lookalike email domain",f"Message mentions {name.title()} but email domain is '{d}', not '{real}'.",
                        f"Real {name.title()} mail comes from @{real}. Do not trust this sender.")
                elif d in FREE_EMAIL:
                    add(10,"yellow","Big company name, free email",f"Message mentions {name.title()} but sender uses free email '{e}'.",
                        f"Verify on {real} careers page directly.")
    # 8 links
    urls=_urls(t); link_domains=[]
    for u in urls:
        d=_domain(u); link_domains.append(d)
        if d in SHORTENERS:
            add(15,"yellow","Shortened link hides the real site",f"'{u}' uses {d}, so you cannot see where it really goes.",
                "Do not open / do not enter details. Ask for the full official link.")
        if any(d.endswith(tld) for tld in SUSPICIOUS_TLD):
            add(15,"yellow","Suspicious website ending",f"Link domain '{d}' uses an ending often used by fake sites.",
                "Open the company site yourself by typing it, not from this link.")
        for name,real in KNOWN.items():
            base=d.split(".")[0]
            if d!=real and not d.endswith("."+real) and (name in base or any(len(p)>4 and _lev(p,name)<=2 for p in base.split("-"))):
                add(35,"red","Lookalike website link",f"Link '{d}' looks like {name.title()} but real domain is '{real}'.",
                    "Do not login or pay on that site.")
    # 9 email vs link domain mismatch
    company_emails=[d for d in email_domains if d not in FREE_EMAIL]
    if company_emails and link_domains:
        if not any(ld==ed or ld.endswith("."+ed) or ed.endswith("."+ld) for ed in company_emails for ld in link_domains):
            add(15,"yellow","Email and link domains do not match",f"Email domain {company_emails} but link domain {link_domains}.",
                "Check both on the official company website.")
    # 10 grammar / shouting (weak signal, capped)
    caps=len(re.findall(r"\b[A-Z]{4,}\b", t)); excl=t.count("!")
    if caps>=4 or excl>=3:
        add(5,"yellow","Unprofessional writing",f"{caps} ALL-CAPS words, {excl} exclamation marks. Real HR mail is calm and clear.",
            "Weak signal alone, but with other flags it matters.")
    # 11 crypto / gift card
    if re.search(r"(crypto|bitcoin|gift card|prepaid card)", low):
        add(30,"red","Payment by crypto / gift card","Real employers never ask payment this way - it cannot be reversed.",
            "Stop. Do not send anything.")

    score=min(100,sum(f["points"] for f in flags))
    if score>=40: verdict,colour="RED - High risk. Likely scam.","red"
    elif score>=15: verdict,colour="YELLOW - Be careful. Verify before trusting.","yellow"
    else: verdict,colour="GREEN - No strong red flags found.","green"
    steps=[]
    if colour=="red":
        steps=["Do not pay money, do not share documents / OTP.","Stop replying. Block and report the number / email.","Tell a friend / family member so they do not fall for it."]
    elif colour=="yellow":
        steps=["Ask for mail from official company domain.","Check the job on the company's official careers page (type the site yourself).","Ask for a video interview and the recruiter's LinkedIn.","Never pay any fee, even 'refundable'."]
    else:
        steps=["Still verify: open the official careers page yourself and find this job.","Keep talk on company email.","Never pay a fee to get a job - that rule never changes."]
    positives=[]
    if company_emails: positives.append(f"Company-domain email used: {', '.join(sorted(set(company_emails)))}")
    if re.search(r"(interview|round \d|assessment|hiring manager)", low) and not re.search(r"no interview", low):
        positives.append("Mentions a real interview process.")
    if link_domains and not any(d in SHORTENERS for d in link_domains):
        positives.append("Links show full domains (not shortened).")
    return dict(score=score,verdict=verdict,colour=colour,flags=flags,positives=positives,
                safe_next_steps=steps,emails=emails,links=urls,
                note="Rule-based check, not a guarantee. Always verify on the official company site.")
