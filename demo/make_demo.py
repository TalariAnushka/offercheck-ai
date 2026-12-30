#!/usr/bin/env python3
import subprocess, math, textwrap
from PIL import Image, ImageDraw, ImageFont

W,H,FPS=1280,720,24
DUR=58
FB="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
def f(sz,bold=True): return ImageFont.truetype(FB if bold else FR,sz)
BG=(24,10,38); PINK=(255,105,180); LAV=(180,140,255); WHITE=(255,255,255)
MUT=(215,200,235); CARD=(255,255,255); DARK=(35,20,55); RED=(220,38,60); GREEN=(22,163,74); AMBER=(245,158,11)

def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def wrap(d,text,font,maxw):
    words=text.split(); lines=[]; cur=""
    for w in words:
        t=(cur+" "+w).strip()
        if d.textlength(t,font=font)<=maxw: cur=t
        else: lines.append(cur); cur=w
    if cur: lines.append(cur)
    return lines
def text(d,xy,s,font,fill=WHITE,anchor="la",spacing=6):
    d.multiline_text(xy,s,font=font,fill=fill,anchor=anchor,spacing=spacing)
def center(d,y,s,font,fill=WHITE):
    d.text((W//2,y),s,font=font,fill=fill,anchor="ma")
def rr(d,box,r,fill,outline=None,width=1):
    d.rounded_rectangle(box,radius=r,fill=fill,outline=outline,width=width)
def base(t):
    img=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img,"RGBA")
    for i in range(H):
        c=(int(24+18*i/H),int(10+8*i/H),int(38+30*i/H)); d.line([(0,i),(W,i)],fill=c)
    for i in range(28):
        x=(i*173+int(t*18*(1+i%3)))%W; y=(i*97+40)%H; r=2+(i%3)
        d.ellipse([x-r,y-r,x+r,y+r],fill=(255,170,220,70))
    # top bar
    d.text((48,32),"OfferCheck AI",font=f(26),fill=PINK)
    d.text((W-48,36),"by Anushka Talari",font=f(20,False),fill=MUT,anchor="ra")
    # progress
    rr(d,[48,H-34,W-48,H-26],4,(255,255,255,45))
    rr(d,[48,H-34,48+max(10,(W-96)*t/DUR),H-26],4,PINK)
    return img,d
def caption(d,s):
    rr(d,[190,H-108,W-190,H-48],18,(0,0,0,165))
    center(d,H-94,s,f(27),WHITE)
def card(d,box,title,body,accent=PINK,body_size=25):
    x0,y0,x1,y1=box
    rr(d,[x0+8,y0+10,x1+8,y1+10],26,(0,0,0,90))
    rr(d,box,26,CARD)
    rr(d,[x0,y0,x1,y0+58],26,accent); d.rectangle([x0,y0+32,x1,y0+58],fill=accent)
    d.text((x0+28,y0+14),title,font=f(25),fill=WHITE)
    y=y0+82
    for line in wrap(d,body,f(body_size,False),x1-x0-56):
        d.text((x0+28,y),line,font=f(body_size,False),fill=DARK); y+=body_size+9
    return y
def fade_slide(d,t,start):
    return ease((t-start)/0.6)

SCAM="CONGRATULATIONS!!! You are SELECTED for Amazon work from home job. No interview, direct joining. Earn Rs 5000 per day. Pay Rs 999 registration fee on UPI immediately! Send Aadhaar card and bank details on WhatsApp. Contact: amazon.hr.jobs@gmail.com  Apply: bit.ly/amazon-job"
LEGIT="Hello Anushka, I am Priya from Exotel Talent team. Your profile matches our AI Support Engineer role in Bengaluru. We invite you for a first interview this week. Reply to priya@exotel.com or see exotel.com/careers. No fee at any stage."

def frame(t):
    img,d=base(t)
    if t<6:  # title
        p=ease(t/1.0); y=210-int(30*(1-p))
        center(d,y,"Is this job real,",f(64)); center(d,y+78,"or is it a scam?",f(64),PINK)
        center(d,y+175,"Paste any job message. Get proof in seconds.",f(30,False),MUT)
        rr(d,[440,520,840,592],36,PINK); center(d,538,"OfferCheck AI  demo",f(30))
        caption(d,"A real project for every job seeker")
    elif t<14:  # paste scam typing
        p=(t-6)/7; shown=SCAM[:int(len(SCAM)*min(1,p*1.15))]
        center(d,88,"1. Paste the suspicious message",f(42))
        card(d,[150,165,1130,545],"Recruiter message",shown+"|",RED,27)
        caption(d,"This message came on WhatsApp...")
    elif t<19:  # checking
        center(d,110,"2. OfferCheck checks every red flag",f(42))
        checks=["Fee / UPI ask?","Free email?","Fake domain?","No interview?","Document ask?","Urgent pressure?"]
        for i,c in enumerate(checks):
            x=180+(i%3)*330; y=230+(i//3)*150; on=t-14>i*0.65
            rr(d,[x,y,x+290,y+105],22,(255,255,255,235) if on else (255,255,255,55))
            d.text((x+145,y+22),("✓ " if on else "… ")+c,font=f(24),fill=DARK if on else MUT,anchor="ma")
            if on: d.text((x+145,y+58),"checking proof",font=f(19,False),fill=(120,100,140),anchor="ma")
        caption(d,"Every point shows the exact proof words")
    elif t<30:  # RED result
        center(d,82,"3. Result: likely scam",f(42))
        # score circle-ish badge
        rr(d,[120,165,470,545],28,(255,235,238))
        center_x=295
        d.text((center_x,215),"100 / 100",font=f(56),fill=RED,anchor="ma")
        d.text((center_x,292),"RED",font=f(58),fill=RED,anchor="ma")
        d.text((center_x,368),"Do not pay.\nDo not send\ndocuments.",font=f(26),fill=DARK,anchor="ma",align="center")
        flags=[("Pay money to get job","+45  “Pay Rs 999 on UPI”"),("Documents early","+30  Aadhaar + bank"),("Selected, no interview","+25  “direct joining”"),("Free email","amazon.hr.jobs@gmail.com"),("Shortened link","bit.ly hides real site"),("Urgent pressure","“immediately!”")]
        for i,(a,b) in enumerate(flags):
            if t-19 < i*1.25: continue
            y=165+i*64
            rr(d,[510,y,1160,y+54],14,(255,255,255,240))
            d.text((535,y+14),"✕  "+a,font=f(23),fill=RED)
            d.text((1135,y+15),b,font=f(20,False),fill=DARK,anchor="ra")
        caption(d,"Proof, not just a score")
    elif t<38:  # legit
        p=(t-30)/7; shown=LEGIT[:int(len(LEGIT)*min(1,p*1.15))]
        center(d,88,"4. Now a real company message",f(42))
        card(d,[150,165,1130,545],"Exotel Talent team",shown+"|",GREEN,27)
        caption(d,"Company email, interview, no fee")
    elif t<45:  # GREEN
        center(d,82,"5. Result: no strong red flags",f(42))
        rr(d,[120,165,470,545],28,(232,250,238))
        d.text((295,205),"0 / 100",font=f(66),fill=GREEN,anchor="ma")
        d.text((295,292),"GREEN",font=f(54),fill=GREEN,anchor="ma")
        d.text((295,368),"Still verify on the\nofficial careers page.",font=f(27),fill=DARK,anchor="ma",align="center")
        goods=["Company domain email: priya@exotel.com","Real interview process","Official careers link","Clearly says: no fee"]
        for i,g in enumerate(goods):
            if t-38 < i*1.1: continue
            y=185+i*86; rr(d,[510,y,1160,y+68],16,(255,255,255,240))
            d.text((540,y+20),"✓  "+g,font=f(25),fill=DARK)
        caption(d,"Green means safer — always verify")
    elif t<52:  # scoring
        center(d,88,"How scoring works",f(46))
        rows=[("Fee / UPI ask","+45",RED),("Aadhaar / PAN / bank early","+30",RED),("Selected without interview","+25",AMBER),("Fake domain, free email, pressure","more points",AMBER)]
        for i,(a,b,c) in enumerate(rows):
            y=190+i*82; rr(d,[190,y,1090,y+64],16,(255,255,255,240))
            d.text((225,y+17),a,font=f(27),fill=DARK); d.text((1055,y+17),b,font=f(27),fill=c,anchor="ra")
        center(d,535,"40+ RED   ·   15–39 YELLOW   ·   under 15 GREEN",f(30),PINK)
        caption(d,"Simple rules. Fully explainable. 7 tests pass.")
    else:  # end
        center(d,150,"OfferCheck AI",f(72),PINK)
        center(d,245,"Built by Anushka Talari",f(36))
        center(d,315,"Software Developer · AI/ML Engineer · Bengaluru",f(27,False),MUT)
        rr(d,[290,400,990,478],39,(255,255,255,240))
        center(d,422,"github.com/TalariAnushka/offercheck-ai",f(28),DARK)
        center(d,520,"Never pay a fee to get a job.",f(32),WHITE)
        caption(d,"Try it. Share it. Stay safe.")
    return img

out="/home/hatch/workspace/projects/offercheck-ai/demo/offercheck-demo.mp4"
cmd=["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),
     "-i","-","-an","-c:v","libx264","-pix_fmt","yuv420p","-crf","20","-preset","medium",
     "-movflags","+faststart",out]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=subprocess.PIPE)
for i in range(DUR*FPS):
    p.stdin.write(frame(i/FPS).tobytes())
p.stdin.close(); err=p.stderr.read().decode(); p.wait()
print("ffmpeg rc",p.returncode); print(err[-500:])
