#!/usr/bin/env python3
"""Create a silent, vertical Happy New Year 2027 cartoon dance video."""
import math, os, random, subprocess
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, SECONDS = 720, 1280, 24, 8
OUT = "happy-new-year-2027-silent.mp4"
random.seed(2027)

def font(size, bold=False):
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]
    for p in paths:
        if os.path.exists(p): return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def draw_frame(t):
    im = Image.new("RGB", (W,H), (10,12,42))
    d = ImageDraw.Draw(im)
    # Festive gradient-like background
    for y in range(H):
        k=y/H
        col=(int(12+20*k), int(15+5*k), int(48+35*k))
        d.line((0,y,W,y), fill=col)
    # stars
    for i in range(85):
        x=(i*97+int(t*11))%W; y=(i*173)%H
        r=2+(i%3)
        d.ellipse((x-r,y-r,x+r,y+r), fill=(255,220,120))
    # Firework bursts
    for cx,cy,phase,col in [(110,280,0,(255,90,150)),(600,350,1.7,(80,220,255)),(560,720,3.1,(255,205,70))]:
        p=(t*1.2+phase)%2.5
        radius=18+65*abs(math.sin(p*math.pi/2))
        for j in range(16):
            a=2*math.pi*j/16
            x=cx+math.cos(a)*radius; y=cy+math.sin(a)*radius
            d.line((cx,cy,x,y), fill=col, width=4)
            d.ellipse((x-4,y-4,x+4,y+4), fill=(255,255,220))
    # Greeting
    title="HAPPY NEW YEAR"
    f=font(48,True); bb=d.textbbox((0,0),title,font=f)
    d.text(((W-(bb[2]-bb[0]))/2,105),title,font=f,fill=(255,235,145),stroke_width=2,stroke_fill=(120,55,20))
    f2=font(112,True); year="2027"; bb=d.textbbox((0,0),year,font=f2)
    d.text(((W-(bb[2]-bb[0]))/2,165),year,font=f2,fill=(255,255,255),stroke_width=3,stroke_fill=(30,90,150))
    # Dancing cartoon character: rhythmic bounce, tilt and swinging arms
    bounce=abs(math.sin(t*math.pi*2))*28
    tilt=math.sin(t*math.pi*2)*0.10
    cx, cy = W//2, 820-int(bounce)
    # shadow
    d.ellipse((cx-145,1060,cx+145,1100),fill=(5,8,25))
    # legs
    leg_s=math.sin(t*math.pi*2)*38
    d.line((cx-45,cy+160,cx-75+leg_s,cy+270),fill=(35,45,95),width=34)
    d.line((cx+45,cy+160,cx+75-leg_s,cy+270),fill=(35,45,95),width=34)
    d.ellipse((cx-125+leg_s,cy+245,cx-45+leg_s,cy+285),fill=(255,190,75))
    d.ellipse((cx+45-leg_s,cy+245,cx+125-leg_s,cy+285),fill=(255,190,75))
    # body
    d.rounded_rectangle((cx-105,cy+15,cx+105,cy+190),radius=55,fill=(255,125,55),outline=(255,225,160),width=7)
    # arms swing
    arm=math.sin(t*math.pi*2)*55
    d.line((cx-85,cy+55,cx-175,cy+5+arm),fill=(255,190,120),width=30)
    d.line((cx+85,cy+55,cx+175,cy+5-arm),fill=(255,190,120),width=30)
    for x,y in [(cx-175,cy+5+arm),(cx+175,cy+5-arm)]:
        d.ellipse((x-24,y-24,x+24,y+24),fill=(255,205,145),outline=(120,65,40),width=3)
    # head + hair
    d.ellipse((cx-112,cy-155,cx+112,cy+65),fill=(255,205,150),outline=(100,55,35),width=6)
    d.arc((cx-115,cy-175,cx+115,cy+45),180,350,fill=(55,35,30),width=24)
    # eyes, brows, grin
    d.ellipse((cx-55,cy-65,cx-30,cy-35),fill=(35,30,35))
    d.ellipse((cx+30,cy-65,cx+55,cy-35),fill=(35,30,35))
    d.arc((cx-55,cy-25,cx+55,cy+45),0,180,fill=(120,35,45),width=8)
    d.ellipse((cx-90,cy-5,cx-65,cy+12),fill=(255,120,120))
    d.ellipse((cx+65,cy-5,cx+90,cy+12),fill=(255,120,120))
    # party hat
    d.polygon([(cx-70,cy-145),(cx+70,cy-145),(cx,cy-260)],fill=(70,210,170),outline=(255,255,255))
    d.ellipse((cx-12,cy-275,cx+12,cy-251),fill=(255,220,80))
    # confetti
    for i in range(35):
        x=(i*83+int(t*90*(1+i%3)))%W
        y=(i*131+int(t*125))%H
        color=[(255,90,130),(90,230,255),(255,220,70),(120,255,150)][i%4]
        d.rectangle((x,y,x+8,y+18),fill=color)
    footer="¡QUE TENGAS UN AÑO INCREÍBLE!"
    ff=font(24,True); bb=d.textbbox((0,0),footer,font=ff)
    d.text(((W-(bb[2]-bb[0]))/2,1165),footer,font=ff,fill=(255,255,255))
    return im

raw="frames.rgb"
with open(raw,"wb") as f:
    for n in range(FPS*SECONDS):
        draw_frame(n/FPS).save(f,format="PNG") if False else None
        f.write(draw_frame(n/FPS).tobytes())
subprocess.run(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i",raw,"-an","-c:v","libx264","-preset","medium","-crf","20","-pix_fmt","yuv420p","-movflags","+faststart",OUT],check=True)
os.remove(raw)
print(f"Created silent video: {OUT}")
