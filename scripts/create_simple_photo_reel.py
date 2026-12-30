#!/usr/bin/env python3
"""Simple photo-only Mundo al Día Reel: real article photos + the established Spanish narrator."""
import argparse
import subprocess
import os
import json
from pathlib import Path
from PIL import Image
from create_video_draft import download_article_images

OUT = Path("video-draft-output")
W, H = 1080, 1920

def run(cmd):
    subprocess.run(cmd, check=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--narration", required=True)
    ap.add_argument("--source-url", required=True)
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)

    photos = download_article_images(OUT, args.source_url, max_images=6)
    if not photos:
        raise RuntimeError("No se encontraron fotos reales en la página fuente.")

    voice = os.environ.get("MUNDO_AL_DIA_TTS_VOICE", "es-MX-JorgeNeural")
    rate = os.environ.get("MUNDO_AL_DIA_TTS_RATE", "-8%")
    audio = OUT / "narracion_es.mp3"
    run(["edge-tts", "--voice", voice, f"--rate={rate}", "--pitch=-2Hz",
         "--text", args.narration, "--write-media", str(audio)])

    duration = float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(audio)
    ], text=True).strip())

    frames = []
    for i, item in enumerate(photos, 1):
        source = Image.open(item["path"]).convert("RGB")
        scale = max(W / source.width, H / source.height)
        source = source.resize((round(source.width * scale), round(source.height * scale)), Image.Resampling.LANCZOS)
        left = (source.width - W) // 2
        top = (source.height - H) // 2
        frame = source.crop((left, top, left + W, top + H))
        frame_path = OUT / f"foto_vertical_{i:02d}.jpg"
        frame.save(frame_path, quality=94)
        frames.append(frame_path)

    per_photo = duration / len(frames)
    concat = OUT / "fotos.txt"
    with concat.open("w", encoding="utf-8") as f:
        for frame in frames:
            f.write(f"file '{frame.resolve()}'\n")
            f.write(f"duration {per_photo:.4f}\n")
        f.write(f"file '{frames[-1].resolve()}'\n")

    output = OUT / "mundo-al-dia-video-original.mp4"
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
         "-f", "concat", "-safe", "0", "-i", str(concat), "-i", str(audio),
         "-map", "0:v:0", "-map", "1:a:0", "-c:v", "libx264",
         "-profile:v", "baseline", "-level", "4.0", "-pix_fmt", "yuv420p",
         "-r", "30", "-crf", "22", "-preset", "medium",
         "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2",
         "-shortest", "-movflags", "+faststart", str(output)])

    (OUT / "ESTILO.txt").write_text(
        "Montaje sencillo: únicamente fotografías reales de la noticia, a pantalla completa, "
        "en secuencia, con narración en español. Sin titulares, textos, gráficos, animaciones, "
        "logo ni efectos añadidos. Voz: " + voice + ".\n", encoding="utf-8")
    print(f"Reel sencillo creado: {len(frames)} fotos; {duration:.1f} segundos; voz {voice}.")

if __name__ == "__main__":
    main()
