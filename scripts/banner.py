"""Banner animado do README: esfera iridescente em loop com o texto.

Video: "Vibrant iridescent fluid art sphere", de Rafael Minguet Delgado,
https://www.pexels.com/video/36345264/ (licenca Pexels, uso livre).

O trecho escolhido ganha um crossfade entre o fim e o comeco, entao o loop
nao tem corte. Os quadros vao direto para o ffmpeg, sem arquivo temporario.

    pip install numpy pillow imageio-ffmpeg
    python scripts/banner.py           # assets/banner.avif
    python scripts/banner.py narrow    # assets/banner-narrow.avif, para o celular
"""

import subprocess
import sys
import urllib.request
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONT = ROOT / "assets" / "src" / "fonts" / "PlusJakartaSans.ttf"

SOURCE = "https://videos.pexels.com/video-files/36345264/15415744_1280_720_25fps.mp4"
CACHE = Path.home() / ".cache" / "filipespan-banner" / "sphere.mp4"

FPS = 25
START, LOOP, FADE = 1.0, 10.0, 2.0  # segundos
FADE_W = 0.35                     # parte do box que some no preto, da esquerda

# size: tamanho do desenho, antes de scale. box: x, y e largura do video.
# text: x, y, corpo, peso, cor e espaco entre letras de cada linha.
NAME = "Filipe Spanghero"
ROLE = "Front-end and full stack developer"
LINE = "Fast sites and web apps with Next.js, React and TypeScript."
WIDE = {
    "out": "banner.avif", "size": (1200, 300), "scale": 1.5, "crf": 50, "radius": 32,
    "box": (528, 0, 672),
    "text": [(NAME, 69, 142, 66, 700, "fg", -2.3), (ROLE, 72, 186, 24, 500, "muted", 0), (LINE, 72, 230, 17, 400, "faint", 0)],
}
NARROW = {
    "out": "banner-narrow.avif", "size": (358, 168), "scale": 2, "crf": 54, "radius": 16,
    "box": (68, 56, 290),
    "text": [(NAME, 19, 54, 34, 700, "fg", -1.2), (ROLE, 20, 80, 14.5, 500, "muted", 0)],
}
COLORS = {"fg": (237, 237, 237), "muted": (161, 161, 170), "faint": (134, 134, 143)}

FF = imageio_ffmpeg.get_ffmpeg_exe()


def source():
    if not CACHE.exists():
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(SOURCE, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req) as r, open(CACHE, "wb") as f:
            f.write(r.read())
    return CACHE


def even(n):
    return round(n / 2) * 2


def clip(width, height):
    """Trecho do video ja escalado para cobrir o box e cortado no topo da esfera."""
    scaled_h = even(720 * width / 1280)
    height = min(height, scaled_h)
    cmd = [
        FF, "-loglevel", "error", "-ss", str(START), "-t", str(LOOP + FADE), "-i", str(source()),
        "-vf", f"fps={FPS},scale={width}:{scaled_h}:flags=lanczos,crop={width}:{height}:0:0",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
    ]
    raw = subprocess.run(cmd, check=True, capture_output=True).stdout
    frames = np.frombuffer(raw, np.uint8).reshape(-1, height, width, 3)
    need = int((LOOP + FADE) * FPS)
    if len(frames) < need:
        raise SystemExit(f"trecho curto: {len(frames)} de {need} quadros")
    return frames[:need]


def looped(frames):
    """Os primeiros FADE segundos misturam o fim do trecho com o comeco."""
    n, f = int(LOOP * FPS), int(FADE * FPS)
    for i in range(n):
        if i >= f:
            yield frames[i].astype(np.float32)
        else:
            w = (i / f) ** 2 * (3 - 2 * i / f)  # smoothstep
            yield frames[n + i].astype(np.float32) * (1 - w) + frames[i].astype(np.float32) * w


def font(size, weight):
    f = ImageFont.truetype(str(FONT), size)
    f.set_variation_by_axes([weight])
    return f


def overlay(layout, w, h):
    """Texto e cantos arredondados, iguais em todos os quadros."""
    s = layout["scale"]
    text = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(text)
    for line, x, y, size, weight, color, tracking in layout["text"]:
        f = font(round(size * s), weight)
        if not tracking:
            d.text((x * s, y * s), line, font=f, fill=COLORS[color], anchor="ls")
            continue
        for i, ch in enumerate(line):  # letter-spacing mantendo o kerning
            d.text((x * s + f.getlength(line[:i]) + tracking * s * i, y * s), ch, font=f, fill=COLORS[color], anchor="ls")

    corners = Image.new("L", (w * 2, h * 2), 0)
    ImageDraw.Draw(corners).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), radius=int(layout["radius"] * s), fill=255)
    corners = corners.resize((w, h), Image.LANCZOS)

    t = np.asarray(text, np.float32) / 255
    return t[..., :3] * 255, t[..., 3:], np.asarray(corners, np.uint8)


def main():
    layout = NARROW if "narrow" in sys.argv[1:] else WIDE
    s, out = layout["scale"], ROOT / "assets" / layout["out"]
    w, h = (even(n * s) for n in layout["size"])
    box_x, box_y, box_w = (even(n * s) for n in layout["box"])
    frames = clip(box_w, h - box_y)
    box_h = frames.shape[1]
    text_rgb, text_a, alpha = overlay(layout, w, h)
    ramp = np.clip(np.arange(box_w) / (box_w * FADE_W), 0, 1)
    ramp = (ramp * ramp * (3 - 2 * ramp))[None, :, None].astype(np.float32)

    cmd = [
        FF, "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-",
        "-filter_complex", "[0:v]split[c][a];[c]format=yuv420p[c];[a]alphaextract,format=gray[a]",
        "-map", "[c]", "-map", "[a]",
        "-c:v", "libaom-av1", "-crf", str(layout["crf"]), "-cpu-used", "4", "-row-mt", "1",
        "-g", str(int(LOOP * FPS)),
        # alpha em faixa cheia; em faixa limitada 255 vira ~235 e o banner fica translucido
        "-color_range:v:1", "pc",
        "-f", "avif", "-loop", "0", str(out),
    ]
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    canvas = np.zeros((h, w, 3), np.float32)
    for i, frame in enumerate(looped(frames)):
        canvas[:] = 0
        canvas[box_y:box_y + box_h, box_x:box_x + box_w] = frame * ramp
        rgb = canvas * (1 - text_a) + text_rgb * text_a
        rgba = np.dstack([np.clip(rgb, 0, 255).astype(np.uint8), alpha])
        enc.stdin.write(rgba.tobytes())
        print(f"\r{i + 1}/{int(LOOP * FPS)}", end="", flush=True)
    enc.stdin.close()
    if enc.wait():
        raise SystemExit("ffmpeg falhou")
    print(f"\n{out.name}: {out.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
