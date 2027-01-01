#!/usr/bin/env python3
import argparse, os, subprocess
from pathlib import Path

OUT = Path("video-draft-output")
VOICE = os.environ.get("MUNDO_AL_DIA_TTS_VOICE", "es-MX-JorgeNeural")

def run(cmd):
    subprocess.run(cmd, check=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--narration", required=True)
    args = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    paths=[Path(f"assets/peru/IMG_338{i}.jpeg") for i in (3,4,5,6,7,8)]
    missing=[str(p) for p in paths if not p.is_file() or p.stat().st_size < 5000]
    if missing:
        raise SystemExit("Faltan fotos en el repositorio: " + ", ".join(missing))
    audio=OUT/"narracion_es.mp3"
    run(["edge-tts","--voice",VOICE,"--rate=-8%","--pitch=-2Hz","--text",args.narration,"--write-media",str(audio)])
    duration=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(audio)],text=True).strip())
    per=duration/6
    clips=[]
    for i,p in enumerate(paths,1):
        c=OUT/f"clip_{i:02d}.mp4"
        run(["ffmpeg","-hide_banner","-loglevel","error","-y","-loop","1","-i",str(p),"-t",f"{per:.3f}","-vf","scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuv420p","-r","30","-an","-c:v","libx264","-preset","veryfast","-crf","23",str(c)])
        clips.append(c)
    concat=OUT/"concat.txt"
    concat.write_text("".join(f"file '{p.resolve()}'\n" for p in clips),encoding="utf-8")
    video=OUT/"mundo-al-dia-peru-2027.mp4"
    run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat","-safe","0","-i",str(concat),"-i",str(audio),"-map","0:v:0","-map","1:a:0","-shortest","-c:v","libx264","-profile:v","baseline","-level","4.0","-pix_fmt","yuv420p","-c:a","aac","-b:a","128k","-ar","44100","-ac","2","-movflags","+faststart",str(video)])
    (OUT/"README.txt").write_text(f"Montaje simple de seis fotos; solo narración {VOICE}; sin música, efectos, títulos ni texto en pantalla.\n",encoding="utf-8")
    print(f"VIDEO_GENERADO={video}")
    print(f"VOZ={VOICE}")
    print("AUDIO_ORIGINAL=NO APLICA; SOLO NARRACION")
    print("PUBLICADO=NO")

if __name__=="__main__": main()
