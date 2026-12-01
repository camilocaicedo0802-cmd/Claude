"""Prepara el material del recap (iPhone HDR HLG) para Remotion:
SDR bt709 con tonemap mobius (npl=120), 1080x1920, 30 fps, H.264 CRF 15; audio original
(pista AAC estéreo) copiado sin procesar a .wav PCM. La rotación del iPhone se aplica sola."""
import os, subprocess, sys
ROOT = "/home/user/Claude/video-editor"
SRC = f"{ROOT}/assets_in/recap/bruto"
OUT = f"{ROOT}/public/recap/clips"
TM = ("zscale=t=linear:npl=120,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=mobius:desat=0,"
      "zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
CLIPS = ["IMG_7945", "IMG_7932", "IMG_7940", "IMG_7943", "IMG_7944", "IMG_7951"]
only = set(sys.argv[1:])
for c in CLIPS:
    if only and c not in only:
        continue
    src = f"{SRC}/{c}.MOV"
    aidx = [l.split(",")[0] for l in subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries",
            "stream=index,codec_name", "-of", "csv=p=0", src], capture_output=True, text=True).stdout.split() if "aac" in l][0]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-map", "0:v:0", "-map", f"0:{aidx}",
                    "-vf", f"{TM},scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,fps=30",
                    "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p", "-g", "15",
                    "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                    "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", f"{OUT}/{c}.mp4"], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-map", f"0:{aidx}", "-c:a", "pcm_s16le", "-ar", "48000",
                    f"{OUT}/{c}.wav"], check=True)
    d = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{OUT}/{c}.mp4"],
                       capture_output=True, text=True).stdout.strip()
    print("ok", c, d, flush=True)
