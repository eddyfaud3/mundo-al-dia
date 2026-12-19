#!/usr/bin/env python3
"""Create a Spanish vertical product promo using the real Temu listing photos."""
import json, re, subprocess, urllib.request
from pathlib import Path
from html import unescape
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO

W,H=1080,1920
OUT=Path("output-product-promo")
ASSETS=OUT/"fotos_producto"
PRODUCT_URL="https://www.temu.com/power-bank-20000mah-20w-fast-charging-portable-charger-with-built-in-cables-usb-c-battery-pack--portable-phone-charger-backup-battery-for-all-phones-tablets-g-601100163474458.html"
AFFILIATE_URL="https://www.temu.com/ul/kuiper/uk1.html?subj=koc-coupon-un&_bg_fs=1&_p_jump_id=1222&_x_vst_scene=adg&adg_ctx=a-b324506a&goods_id=601100163474458&_p_rfs=1&_x_ads_channel=koc&_x_campaign=affiliate&_x_ads_csite=facebook_share&_x_ns_gid=601100163474458&show_goods_detail=1&_x_ads_sub_channel=koc_opo_facebook&_x_cid=6012995551kol_affiliate"

SCENES=[
("¿TE QUEDAS SIN BATERÍA?","Cuando más necesitas tu teléfono, quedarte sin batería puede complicarte el día."),
("CABLES INTEGRADOS","Este modelo muestra cables incorporados para facilitar la conexión de dispositivos compatibles."),
("HASTA 20.000 mAh","La ficha del producto anuncia una capacidad de 20.000 mAh. La energía útil real puede variar."),
("CARGA PARA VARIOS DISPOSITIVOS","El vendedor anuncia varias conexiones y la posibilidad de cargar hasta seis dispositivos. Comprueba las condiciones y compatibilidad."),
("COMPACTO PARA LLEVAR","Su diseño portátil está pensado para acompañarte en viajes, clases, trabajo o salidas."),
("PANTALLA DIGITAL","Incluye un indicador digital para consultar el nivel de batería restante."),
("REVISA Y COMPRA CON INFORMACIÓN","Consulta las especificaciones, compatibilidad, opiniones, precio y envío en la página del producto.")
]
VOICE=[
"¿Te quedas sin batería justo cuando más necesitas tu teléfono? Hoy te mostramos una opción portátil que puede ayudarte a mantenerte conectado.",
"Este modelo incorpora cables en el propio dispositivo, según las imágenes de la publicación. Así puedes tener conexiones a mano sin depender siempre de llevar varios cables separados.",
"El vendedor anuncia una capacidad de veinte mil miliamperios hora. Recuerda que la energía que llega realmente a tu teléfono depende de las conversiones, el cable y el dispositivo.",
"La publicación también muestra varias salidas y anuncia carga simultánea de hasta seis dispositivos. Antes de comprar, revisa qué conexiones admite y si esa función es adecuada para tus equipos.",
"Su formato compacto permite guardarlo en una mochila o bolso y llevarlo al trabajo, a clases o de viaje.",
"Además, cuenta con una pantalla digital que muestra el nivel de batería, para que puedas consultar la carga disponible.",
"¿Te interesa? Entra al enlace de esta publicación para ver el producto en Temu. Comprueba las especificaciones, la compatibilidad, las opiniones recientes, el precio y las condiciones de envío. Mundo al Día: descubre, compara y decide."
]

def run(cmd): subprocess.run(cmd,check=True)
def get_font(size,bold=False):
    p="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(p,size)
def wrap(draw,text,font,width):
    out=[]; cur=""
    for word in text.split():
        t=(cur+" "+word).strip()
        if draw.textbbox((0,0),t,font=font)[2] <= width: cur=t
        else:
            if cur: out.append(cur)
            cur=word
    if cur: out.append(cur)
    return out

def scrape_images():
    req=urllib.request.Request(PRODUCT_URL,headers={"User-Agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/122 Safari/537.36"})
    html=urllib.request.urlopen(req,timeout=30).read().decode("utf-8","ignore")
    urls=[]
    for m in re.findall(r'https?:\\?/\\?/[^"\\\\<> ]+',html):
        u=unescape(m).replace("\\/","/")
        if ("kwcdn.com" in u or "temu.com" in u) and re.search(r'\\.(?:jpg|jpeg|png|webp)(?:[?#]|$)',u,re.I):
            u=u.split("\\u0026")[0].replace("&amp;","&")
            if u not in urls: urls.append(u)
    for m in re.findall(r'<meta[^>]+property="og:image"[^>]+content="([^"]+)',html,re.I):
        if m not in urls: urls.insert(0,unescape(m))
    if not urls: raise RuntimeError("No se pudieron obtener fotos del producto desde la ficha de Temu.")
    ASSETS.mkdir(parents=True,exist_ok=True)
    saved=[]
    for u in urls[:12]:
        try:
            rq=urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"})
            data=urllib.request.urlopen(rq,timeout=25).read()
            im=Image.open(BytesIO(data)).convert("RGB")
            if im.width<250 or im.height<250: continue
            p=ASSETS/f"producto_{len(saved)+1:02d}.jpg"
            im.save(p,"JPEG",quality=90,optimize=True)
            saved.append(p)
        except Exception: pass
    if not saved: raise RuntimeError("La ficha respondió, pero no fue posible descargar sus fotos.")
    return saved

def make_frame(photo,idx,title,body,path,total):
    im=Image.new("RGB",(W,H),(7,17,34)); d=ImageDraw.Draw(im)
    # Full-width photographic crop, with a dark lower gradient panel.
    pic=Image.open(photo).convert("RGB")
    pic.thumbnail((W,1120))
    bg=Image.new("RGB",(W,1120),(10,20,35))
    bg.paste(pic,((W-pic.width)//2,(1120-pic.height)//2))
    im.paste(bg,(0,210))
    overlay=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(overlay)
    od.rectangle((0,0,W,210),fill=(5,16,32,255))
    od.rectangle((0,1120,W,H),fill=(5,16,32,245))
    od.rectangle((0,0,W,16),fill=(37,210,220,255))
    im=Image.alpha_composite(im.convert("RGBA"),overlay).convert("RGB"); d=ImageDraw.Draw(im)
    d.text((65,65),"MUNDO AL DÍA",font=get_font(35,True),fill="white")
    d.text((65,130),"RECOMENDACIÓN DE PRODUCTO",font=get_font(22,True),fill=(190,220,235))
    y=1220; f=get_font(54,True)
    for line in wrap(d,title,f,940)[:2]:
        d.text((65,y),line,font=f,fill="white"); y+=72
    d.rounded_rectangle((65,y+12,250,y+24),radius=6,fill=(37,210,220)); y+=65
    bf=get_font(32)
    for line in wrap(d,body,bf,930)[:5]:
        d.text((70,y),line,font=bf,fill=(235,242,250)); y+=48
    d.text((70,1815),"Consulta el enlace y verifica los detalles antes de comprar.",font=get_font(20),fill=(190,210,225))
    d.text((1010,1850),f"{idx:02d}/{total:02d}",font=get_font(24,True),fill=(37,210,220),anchor="ra")
    im.save(path,quality=94)

def main():
    OUT.mkdir(exist_ok=True)
    local_dir=Path("promociones/power-bank-20000/images")
    local_photos=sorted([p for p in local_dir.glob("*") if p.suffix.lower() in {".jpg",".jpeg",".png",".webp"}])
    photos=local_photos if local_photos else scrape_images()
    voice="es-MX-JorgeNeural"
    clips=[]; audios=[]; durations=[]
    for i,(scene,narration) in enumerate(zip(SCENES,VOICE),1):
        photo=photos[min(i-1,len(photos)-1)]
        frame=OUT/f"escena_{i:02d}.jpg"; make_frame(photo,i,scene[0],scene[1],frame,len(SCENES))
        audio=OUT/f"voz_{i:02d}.mp3"
        run(["edge-tts","--voice",voice,"--rate=-5%","--pitch=-1Hz","--text",narration,"--write-media",str(audio)])
        dur=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(audio)],text=True).strip())
        clip=OUT/f"clip_{i:02d}.mp4"; frames=max(1,round(dur*30))
        run(["ffmpeg","-hide_banner","-loglevel","error","-y","-loop","1","-i",str(frame),"-vf",f"zoompan=z='min(1+0.0007*on,1.035)':d=1:s={W}x{H}:fps=30,format=yuv420p","-frames:v",str(frames),"-an","-c:v","libx264","-preset","veryfast","-crf","22",str(clip)])
        clips.append(clip); audios.append(audio); durations.append(dur)
    for name,items in [("audios.txt",audios),("clips.txt",clips)]:
        (OUT/name).write_text("".join(f"file '{p.resolve()}'\\n" for p in items),encoding="utf-8")
    narration=OUT/"narracion_es.mp3"
    run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat","-safe","0","-i",str(OUT/"audios.txt"),"-c","copy",str(narration)])
    silent=OUT/"video_sin_audio.mp4"
    run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat","-safe","0","-i",str(OUT/"clips.txt"),"-c","copy",str(silent)])
    final=OUT/"mundo-al-dia-power-bank-promo.mp4"
    run(["ffmpeg","-hide_banner","-loglevel","error","-y","-i",str(silent),"-i",str(narration),"-c:v","copy","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",str(final)])
    (OUT/"video-metadata.json").write_text(json.dumps({"title":"¿Te quedas sin batería? Conoce este Power Bank portátil","product":"Power Bank 20.000 mAh, 20W anunciado por el vendedor","product_page":PRODUCT_URL,"affiliate_link":AFFILIATE_URL,"voice":voice,"format":"1080x1920 MP4","images":"Fotos descargadas de la ficha exacta del producto en Temu","publishing":"No publicado automáticamente. Incluir el enlace de afiliado en la descripción y revelar que es un enlace de afiliado."},ensure_ascii=False,indent=2)+"\\n",encoding="utf-8")
    (OUT/"guion_y_narracion.txt").write_text("\\n\\n".join(VOICE)+"\\n",encoding="utf-8")
    print(f"VIDEO_GENERADO={final}")
    print(f"DURACION_SEGUNDOS={sum(durations):.1f}")
    print(f"FOTOS_USADAS={len(photos)}")
    print(f"VOZ={voice}")
if __name__=="__main__": main()
