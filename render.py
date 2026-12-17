import json, os, subprocess, sys, shutil
from PIL import Image, ImageDraw, ImageFont, features

src, out, pos = sys.argv[1], sys.argv[2], sys.argv[3]
text = os.environ["TEXT"].strip()[:140]
assert features.check("raqm"), "Pillow built without raqm (Persian shaping would break)"

p = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "json", src]))["streams"][0]
w, h = int(p["width"]), int(p["height"])
s = min(1.0, 720 / max(w, h))
W, H = max(2, int(w * s) // 2 * 2), max(2, int(h * s) // 2 * 2)

def font_path():
    for q in ("Vazirmatn:bold", "DejaVu Sans:bold"):
        f = subprocess.run(["fc-match", "-f", "%{file}", q], capture_output=True, text=True).stdout.strip()
        if f and os.path.exists(f): return f
    raise SystemExit("no font")
FP = font_path()

img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
rtl = any("؀" <= c <= "ۿ" for c in text)
kw = {"language": "fa"} if rtl else {}

def wrap(font):
    lines, cur = [], ""
    for word in text.split():
        t = (cur + " " + word).strip()
        if d.textlength(t, font=font, **kw) <= W * 0.92 or not cur: cur = t
        else: lines.append(cur); cur = word
    if cur: lines.append(cur)
    return lines

size = max(18, int(W * 0.10))
while True:
    font = ImageFont.truetype(FP, size, layout_engine=ImageFont.Layout.RAQM)
    lines = wrap(font)
    lh = int(size * 1.35)
    if (len(lines) <= 4 and len(lines) * lh <= H * 0.45 and all(d.textlength(l, font=font, **kw) <= W * 0.96 for l in lines)) or size <= 16: break
    size -= 2
block = len(lines) * lh
margin = int(H * 0.04)
y = margin if pos == "top" else (H - block) // 2 if pos == "mid" else H - block - margin
sw = max(2, size // 9)
for i, l in enumerate(lines):
    d.text((W / 2, y + i * lh), l, font=font, fill=(255, 255, 255, 255), stroke_width=sw, stroke_fill=(0, 0, 0, 255), anchor="ma", **kw)
img.save("overlay.png")

subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", src, "-i", "overlay.png", "-t", "30",
    "-filter_complex", f"[0:v]scale={W}:{H},setsar=1[b];[b][1:v]overlay=0:0:format=auto,format=yuv420p[o]",
    "-map", "[o]", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-movflags", "+faststart", out])
print("ok", W, H, size, len(lines), os.path.getsize(out))
