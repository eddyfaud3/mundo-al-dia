#!/usr/bin/env python3
"""Build a 60-second vertical Mundo al Día Reel using openly licensed Wikimedia Commons photos."""
import json, subprocess, textwrap, time
from pathlib import Path
import requests
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
import cairosvg

W, H = 1080, 1920
OUT = Path("video-selective-service")
OUT.mkdir(exist_ok=True)
NAVY = (5, 18, 42)
WHITE = (255, 255, 255)
CYAN = (45, 205, 224)
API = "https://commons.wikimedia.org/w/api.php"
HEADERS = {"User-Agent": "MundoAlDiaReelBot/1.0 (editorial video draft)"}

SCENES = [
    {
        "file": "Capitol washington dc.jpg",
        "duration": 10,
        "eyebrow": "ÚLTIMA HORA · ESTADOS UNIDOS",
        "headline": "CAMBIA EL REGISTRO MILITAR",
        "body": "Un nuevo sistema de inscripción automática entra en implementación.",
    },
    {
        "file": "A group of male volunteers.jpg",
        "duration": 15,
        "eyebrow": "¿A QUIÉNES ALCANZA?",
        "headline": "HOMBRES DE 18 A 25 AÑOS",
        "body": "El sistema Selective Service utilizará datos federales para registrar a los hombres elegibles.",
    },
    {
        "file": "Recruit being trained.jpg",
        "duration": 20,
        "eyebrow": "ACLARACIÓN IMPORTANTE",
        "headline": "REGISTRARSE NO ES SER RECLUTADO",
        "body": "La inscripción no significa que una persona vaya a ingresar al Ejército. EE. UU. no tiene actualmente un reclutamiento obligatorio activo.",
    },
    {
        "file": "United States Flag.jpg",
        "duration": 15,
        "eyebrow": "MUNDO AL DÍA",
        "headline": "¿QUÉ OPINAS DE ESTA MEDIDA?",
        "body": "Infórmate. Comparte y deja tu opinión en los comentarios. El mundo, al día.",
    },
]

NARRATION = (
    "Atención, Estados Unidos prepara un cambio importante en su sistema de registro militar. "
    "Los hombres elegibles de entre 18 y 25 años serán inscritos automáticamente en el sistema Selective Service. "
    "El gobierno utilizará información de bases de datos federales para realizar el registro, sin que cada joven tenga que completar personalmente el trámite. "
    "Pero atención: registrarse no significa ser reclutado ni que una persona vaya a ser enviada a la guerra. "
    "Estados Unidos no tiene actualmente un servicio militar obligatorio activo. "
    "Para restablecerlo sería necesario un proceso legal adicional. "
    "¿Qué opinas de esta medida? Sigue a Mundo al Día para más información. El mundo, al día."
)

def run(cmd):
    subprocess.run(cmd, check=True)

def font(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def wrap(draw, text, fnt, max_width):
    words, lines, line = text.split(), [], ""
    for word in words:
        trial = (line + " " + word).strip()
        if draw.textbbox((0, 0), trial, font=fnt)[2] <= max_width:
            line = trial
        else:
            if line: lines.append(line)
            line = word
    if line: lines.append(line)
    return lines

def allowed_license(meta):
    value = (meta.get("LicenseShortName", {}).get("value", "") + " " +
             meta.get("UsageTerms", {}).get("value", "")).lower()
    return any(x in value for x in ["public domain", "cc0", "cc by", "cc-by", "cc by-sa", "cc-by-sa"])

def find_commons_image(file_title, index):
    params = {
        "action": "query", "format": "json", "titles": f"File:{file_title}",
        "prop": "imageinfo", "iiprop": "url|extmetadata", "iiurlwidth": 1600,
    }
    response = requests.get(API, params=params, headers=HEADERS, timeout=30)
    response.raise_for_status()
    pages = response.json().get("query", {}).get("pages", {})
    for page in pages.values():
        info = (page.get("imageinfo") or [{}])[0]
        meta = info.get("extmetadata", {})
        if not allowed_license(meta):
            raise RuntimeError(f"La licencia no está permitida para la imagen: {file_title}")
        url = info.get("thumburl") or info.get("url")
        if not url:
            continue
        # Strip tracking parameters and retry politely if Wikimedia throttles the runner.
        url = url.split("?", 1)[0]
        data = None
        for attempt in range(6):
            try:
                response = requests.get(url, headers={**HEADERS, "Referer": info.get("descriptionurl", "https://commons.wikimedia.org/")}, timeout=40)
                if response.status_code == 429:
                    time.sleep(min(8 * (attempt + 1), 40))
                    continue
                response.raise_for_status()
                data = response
                break
            except requests.RequestException:
                if attempt == 5:
                    raise
                time.sleep(min(5 * (attempt + 1), 25))
        if data is None:
            raise RuntimeError(f"No se pudo descargar la imagen después de varios intentos: {file_title}")
        path = OUT / f"commons_scene_{index}.jpg"
        path.write_bytes(data.content)
        with Image.open(path) as im:
            im.verify()
        with Image.open(path) as im:
            if im.width < 500 or im.height < 300:
                raise RuntimeError(f"La imagen es demasiado pequeña: {file_title}")
        return {
            "file": page.get("title"),
            "url": info.get("descriptionurl"),
            "image_url": url,
            "license": meta.get("LicenseShortName", {}).get("value", "Consultar ficha"),
            "artist": meta.get("Artist", {}).get("value", "Consultar ficha"),
            "path": str(path),
        }
    raise RuntimeError(f"No se encontró el archivo de Wikimedia Commons: {file_title}")

def draw_scene(scene, photo_path, index, logo_path):
    photo = Image.open(photo_path).convert("RGB")
    scale = max(W / photo.width, H / photo.height)
    photo = photo.resize((int(photo.width * scale), int(photo.height * scale)), Image.Resampling.LANCZOS)
    left, top = (photo.width-W)//2, (photo.height-H)//2
    photo = photo.crop((left, top, left+W, top+H))
    photo = ImageEnhance.Brightness(photo).enhance(0.60).convert("RGBA")
    overlay = Image.new("RGBA", (W,H), (0,0,0,0))
    od = ImageDraw.Draw(overlay)
    od.rectangle((0,0,W,520), fill=(3,14,34,185))
    od.rectangle((0,1320,W,H), fill=(3,14,34,205))
    od.rectangle((0,0,W,18), fill=CYAN+(255,))
    photo = Image.alpha_composite(photo, overlay)
    d = ImageDraw.Draw(photo)
    logo = Image.open(logo_path).convert("RGBA")
    logo.thumbnail((300,110), Image.Resampling.LANCZOS)
    plate = Image.new("RGBA",(330,130),(3,14,34,220))
    plate.alpha_composite(logo,((330-logo.width)//2,(130-logo.height)//2))
    photo.alpha_composite(plate,(54,48))
    d = ImageDraw.Draw(photo)
    d.text((60,225), scene["eyebrow"], font=font(27,True), fill=CYAN+(255,))
    y = 295
    for line in wrap(d, scene["headline"], font(64,True), 950)[:3]:
        d.text((60,y), line, font=font(64,True), fill=WHITE+(255,), stroke_width=1, stroke_fill=(0,0,0,120))
        y += 82
    d.rounded_rectangle((60,1340,1020,1352), radius=6, fill=CYAN+(255,))
    y = 1410
    for line in wrap(d, scene["body"], font(40,True), 920):
        d.text((70,y), line, font=font(40,True), fill=WHITE+(255,))
        y += 57
    d.text((60,1815), "INFORMACIÓN EN ESPAÑOL · MUNDO AL DÍA", font=font(23,True), fill=(225,235,245,255))
    d.text((960,1855), f"{index:02d}/04", font=font(25,True), fill=CYAN+(255,))
    path = OUT / f"scene_{index:02d}.png"
    photo.convert("RGB").save(path, quality=95)
    return path

def main():
    logo_svg = Path("public/logo-mundo-al-dia.svg")
    if not logo_svg.exists():
        raise RuntimeError("No se encuentra el logo oficial public/logo-mundo-al-dia.svg")
    logo_png = OUT / "logo-mundo-al-dia.png"
    cairosvg.svg2png(url=str(logo_svg), write_to=str(logo_png), output_width=900, output_height=330)
    credits, scene_paths = [], []
    for i, scene in enumerate(SCENES, 1):
        credit = find_commons_image(scene["file"], i)
        credits.append({k:v for k,v in credit.items() if k != "path"} | {"search":scene["file"]})
        scene_paths.append(draw_scene(scene, credit["path"], i, logo_png))
    (OUT/"FUENTES_Y_LICENCIAS.json").write_text(json.dumps(credits,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (OUT/"narracion_es.txt").write_text(NARRATION+"\n",encoding="utf-8")
    (OUT/"descripcion_facebook.txt").write_text(
        "🇺🇸 EE. UU. prepara cambios en el registro del Selective Service para hombres elegibles de 18 a 25 años. "
        "Importante: registrarse no significa ser reclutado ni que exista un servicio militar obligatorio activo. "
        "¿Qué opinas de esta medida? #EstadosUnidos #SelectiveService #Noticias #MundoAlDia\n",encoding="utf-8")
    concat = OUT/"scenes.txt"
    with concat.open("w",encoding="utf-8") as f:
        for p, scene in zip(scene_paths, SCENES):
            f.write(f"file '{p.resolve()}'\nduration {scene['duration']}\n")
        f.write(f"file '{scene_paths[-1].resolve()}'\n")
    silent = OUT/"video_sin_audio.mp4"
    run(["ffmpeg","-y","-hide_banner","-loglevel","error","-f","concat","-safe","0","-i",str(concat),
         "-vf","fps=30,format=yuv420p,scale=1080:1920","-t","60","-c:v","libx264","-preset","veryfast","-crf","21",str(silent)])
    narration = OUT/"narracion.mp3"
    run(["edge-tts","--voice","es-MX-JorgeNeural","--rate=-5%","--pitch=-1Hz","--text",NARRATION,"--write-media",str(narration)])
    final = OUT/"MundoAlDia_SelectivoService_Reel_60s.mp4"
    run(["ffmpeg","-y","-hide_banner","-loglevel","error","-i",str(silent),"-i",str(narration),
         "-filter_complex","[1:a]apad=pad_dur=60,atrim=0:60,volume=1.15[a]",
         "-map","0:v:0","-map","[a]","-t","60","-c:v","copy","-c:a","aac","-b:a","160k","-ar","44100","-ac","2",
         "-movflags","+faststart",str(final)])
    probe = json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(final)],text=True))
    vs = next(s for s in probe["streams"] if s["codec_type"]=="video")
    assert (vs["width"],vs["height"],vs["codec_name"]) == (1080,1920,"h264")
    assert abs(float(probe["format"]["duration"])-60) < 1.2
    (OUT/"README.txt").write_text(
        "Borrador Reel vertical 9:16, 1080x1920, duración aproximada 60 segundos.\n"
        "Incluye cuatro escenas visuales, narración en español y logo oficial Mundo al Día.\n"
        "Las fotografías se obtuvieron de Wikimedia Commons; consultar FUENTES_Y_LICENCIAS.json para autoría y licencia individual.\n"
        "No se publicó en Facebook, Instagram ni en el sitio web. Revisión editorial antes de publicar.\n",encoding="utf-8")
    print(f"VIDEO_OK={final}")
    print(f"DURACION={probe['format']['duration']}")
    print(f"TAMANO={final.stat().st_size}")
    print("PUBLICADO=NO")

if __name__=="__main__":
    main()
