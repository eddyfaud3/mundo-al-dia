#!/usr/bin/env python3
"""Create a Spanish, vertical product-promo draft for Mundo al Día.
The product drawing is an illustration, not a photograph or a claim about the exact model.
No social publishing or external account access is performed.
"""
import json
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
OUT = Path("output-product-promo")
NAVY = (7, 20, 43)
BLUE = (12, 57, 105)
CYAN = (44, 210, 224)
WHITE = (250, 252, 255)
MUTED = (202, 220, 239)

SCENES = [
    ("¿TE QUEDAS SIN BATERÍA?", "Cuando más necesitas tu teléfono, la batería siempre parece acabarse."),
    ("UNA SOLUCIÓN PRÁCTICA", "Una batería externa puede ayudarte a mantener tus dispositivos cargados cuando no tienes un enchufe cerca."),
    ("20,000 mAh ANUNCIADOS", "Este modelo anuncia una capacidad de 20,000 mAh y carga de hasta 20 W, según la ficha del vendedor."),
    ("PARA TU DÍA A DÍA", "Puede ser útil en viajes, jornadas de trabajo, clases o salidas largas."),
    ("REVISA ANTES DE COMPRAR", "Comprueba los puertos, la compatibilidad con tu teléfono, el tamaño y las opiniones. La capacidad y la velocidad reales pueden variar."),
    ("DESCÚBRELO EN TEMU", "Consulta el producto y verifica el precio, la disponibilidad y las condiciones de envío antes de hacer tu pedido."),
    ("MUNDO AL DÍA", "Productos prácticos, información clara. Busca el enlace de compra en la descripción de esta publicación."),
]
VOICE = [
    "¿Te ha pasado que sales de casa y, justo cuando necesitas usar tu teléfono, la batería está casi agotada?",
    "Una batería externa puede ser una solución práctica. Te permite recargar dispositivos compatibles cuando estás lejos de un enchufe.",
    "Este modelo de Temu anuncia una capacidad de veinte mil miliamperios hora y una potencia de carga de hasta veinte vatios. Son características indicadas por el vendedor.",
    "Puede acompañarte en viajes, en el trabajo, durante las clases o en esas salidas largas en las que no siempre encuentras dónde cargar el teléfono.",
    "Antes de comprar, revisa que los puertos sean compatibles con tu dispositivo, mira las dimensiones y lee las opiniones recientes. La capacidad aprovechable y la velocidad de carga pueden variar según el teléfono, el cable y las condiciones de uso.",
    "Si te interesa, entra al enlace de la descripción para consultar el producto. Comprueba el precio actual, la disponibilidad y las condiciones de envío antes de realizar tu compra.",
    "Mundo al Día te ayuda a descubrir productos útiles. Comparte este video con alguien a quien le pueda servir."
]

def font(size, bold=False):
    paths = (
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
         "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"]
        if bold else
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
         "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf"]
    )
    for p in paths:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def wrap(draw, text, fnt, width):
    words = text.split()
    lines, current = [], ""
    for word in words:
        trial = (current + " " + word).strip()
        if draw.textbbox((0, 0), trial, font=fnt)[2] <= width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines

def draw_powerbank(draw, cx=540, cy=920):
    # Generic illustrative battery pack; deliberately not presented as the exact listing photo.
    draw.rounded_rectangle((cx-205, cy-300, cx+205, cy+300), radius=62,
                           fill=(24, 35, 54), outline=CYAN, width=8)
    draw.rounded_rectangle((cx-160, cy-250, cx+160, cy+250), radius=42,
                           fill=(38, 54, 78), outline=(115, 150, 180), width=3)
    draw.rounded_rectangle((cx-88, cy-205, cx+88, cy-135), radius=18,
                           fill=(4, 15, 29), outline=CYAN, width=3)
    draw.text((cx, cy-170), "20K", font=font(42, True), fill=CYAN, anchor="mm")
    draw.rounded_rectangle((cx-88, cy-70, cx+88, cy+70), radius=26,
                           fill=(12, 28, 48), outline=(93, 133, 166), width=3)
    draw.text((cx, cy), "POWER", font=font(26, True), fill=WHITE, anchor="mm")
    draw.text((cx, cy+43), "BANK", font=font(26, True), fill=WHITE, anchor="mm")
    # Port details
    draw.rounded_rectangle((cx-80, cy+205, cx-15, cy+225), radius=8, fill=(8, 13, 21), outline=MUTED, width=2)
    draw.rounded_rectangle((cx+15, cy+205, cx+80, cy+225), radius=8, fill=(8, 13, 21), outline=MUTED, width=2)

def render_scene(index, heading, body, path, is_end=False):
    im = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H
        col = tuple(int(NAVY[k]*(1-t) + BLUE[k]*t) for k in range(3))
        d.line((0, y, W, y), fill=col)
    d.rectangle((0, 0, W, 18), fill=CYAN)
    d.ellipse((760, -180, 1260, 320), outline=(25, 103, 151), width=5)
    d.text((70, 70), "MUNDO AL DÍA", font=font(32, True), fill=WHITE)
    d.text((70, 132), "RECOMENDACIÓN DE PRODUCTO", font=font(21, True), fill=MUTED)
    y = 270
    hf = font(57, True)
    for line in wrap(d, heading, hf, 920)[:3]:
        d.text((70, y), line, font=hf, fill=WHITE)
        y += 75
    d.rounded_rectangle((70, y+12, 240, y+24), radius=6, fill=CYAN)
    if not is_end:
        draw_powerbank(d, cy=930)
        d.rounded_rectangle((70, 1300, 1010, 1705), radius=35,
                            fill=(5, 17, 36), outline=(38, 116, 160), width=3)
        body_y = 1370
    else:
        d.rounded_rectangle((70, 620, 1010, 1160), radius=42,
                            fill=(5, 17, 36), outline=CYAN, width=4)
        d.text((540, 770), "EL MUNDO, AL DÍA.", font=font(50, True), fill=CYAN, anchor="mm")
        d.text((540, 890), "Descubre. Compara. Decide.", font=font(34), fill=WHITE, anchor="mm")
        body_y = 1250
    bf = font(34)
    lines = wrap(d, body, bf, 850)
    while len(lines)*48 > (300 if not is_end else 260) and bf.size > 25:
        bf = font(bf.size-2)
        lines = wrap(d, body, bf, 850)
    for line in lines:
        d.text((115, body_y), line, font=bf, fill=WHITE)
        body_y += bf.size + 15
    if not is_end:
        d.text((70, 1805), "ILUSTRACIÓN REFERENCIAL · NO ES FOTO DEL MODELO", font=font(19, True), fill=MUTED)
        d.text((990, 1830), f"{index:02d}/{len(SCENES):02d}", font=font(24, True), fill=CYAN, anchor="ra")
    im.save(path, quality=95)

def run(cmd):
    subprocess.run(cmd, check=True)

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    voice = "es-MX-JorgeNeural"
    audio_parts, durations, clips = [], [], []
    for i, (scene, narration) in enumerate(zip(SCENES, VOICE), 1):
        audio = OUT / f"voz_{i:02d}.mp3"
        run(["edge-tts", "--voice", voice, "--rate=-7%", "--pitch=-2Hz",
             "--text", narration, "--write-media", str(audio)])
        duration = float(subprocess.check_output([
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(audio)
        ], text=True).strip())
        audio_parts.append(audio)
        durations.append(duration)
        frame = OUT / f"escena_{i:02d}.png"
        render_scene(i, scene[0], scene[1], frame, is_end=(i == len(SCENES)))
        clip = OUT / f"clip_{i:02d}.mp4"
        frames = max(1, round(duration * 30))
        run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
             "-loop", "1", "-i", str(frame),
             "-vf", f"zoompan=z='min(1.0+0.0008*on,1.04)':d=1:s={W}x{H}:fps=30,format=yuv420p",
             "-frames:v", str(frames), "-an", "-c:v", "libx264", "-preset", "veryfast",
             "-crf", "23", str(clip)])
        clips.append(clip)

    audio_list = OUT / "audio.txt"
    with audio_list.open("w", encoding="utf-8") as f:
        for p in audio_parts:
            f.write(f"file '{p.resolve()}'\n")
    narration_audio = OUT / "narracion_es.mp3"
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat",
         "-safe", "0", "-i", str(audio_list), "-c", "copy", str(narration_audio)])

    video_list = OUT / "video.txt"
    with video_list.open("w", encoding="utf-8") as f:
        for p in clips:
            f.write(f"file '{p.resolve()}'\n")
    silent_video = OUT / "video_sin_audio.mp4"
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat",
         "-safe", "0", "-i", str(video_list), "-c", "copy", str(silent_video)])
    final_video = OUT / "mundo-al-dia-power-bank-promo.mp4"
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(silent_video),
         "-i", str(narration_audio), "-c:v", "copy", "-c:a", "aac", "-b:a", "128k",
         "-shortest", "-movflags", "+faststart", str(final_video)])

    narration_text = "\n\n".join(VOICE)
    (OUT / "guion_y_narracion.txt").write_text(narration_text + "\n", encoding="utf-8")
    metadata = {
        "title": "¿Te quedas sin batería? Mira esta batería externa de 20,000 mAh",
        "product": "Power Bank 20,000mAh, 20W (características anunciadas por el vendedor)",
        "retailer": "Temu",
        "product_listing": "https://www.temu.com/ul/kuiper/uk1.html?subj=koc-coupon-un&_bg_fs=1&_p_jump_id=1222&_x_vst_scene=adg&adg_ctx=a-b324506a&goods_id=601100163474458&_p_rfs=1&_x_ads_channel=koc&_x_campaign=affiliate&_x_ads_csite=facebook_share&_x_ns_gid=601100163474458&show_goods_detail=1&_x_ads_sub_channel=koc_opo_facebook&_x_cid=6012995551kol_affiliate",
        "voice": voice,
        "format": "1080x1920 vertical MP4",
        "illustration_note": "La batería mostrada es una ilustración genérica, no una fotografía del producto exacto.",
        "affiliate_note": "Enlace de afiliado proporcionado por el usuario; incluirlo en la descripción de la publicación.",
        "publishing": "No publicado automáticamente. Revisar y añadir enlace afiliado antes de publicar."
    }
    (OUT / "video-metadata.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    (OUT / "README.txt").write_text(
        "Borrador promocional de Mundo al Día.\n"
        "Voz: es-MX-JorgeNeural, la misma voz configurada para los borradores anteriores.\n"
        "El dibujo del producto es ilustrativo; no representa el diseño exacto del artículo.\n"
        "Las características de 20,000mAh y 20W son las anunciadas en la ficha del vendedor y deben comprobarse antes de publicar.\n"
        "Enlace de afiliado del usuario guardado en video-metadata.json. No se publicó en Facebook ni en Instagram.\n",
        encoding="utf-8"
    )
    print(f"VIDEO_GENERADO={final_video}")
    print(f"DURACION_SEGUNDOS={sum(durations):.1f}")
    print(f"VOZ={voice}")
    print("PUBLICADO=NO")

if __name__ == "__main__":
    main()
