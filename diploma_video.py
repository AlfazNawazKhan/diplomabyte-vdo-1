"""25-second silent 2D promo video about diploma engineering students."""
import math
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# --- Settings ---------------------------------------------------------------
W, H, FPS = 1920, 1080, 30          # Full HD, 30 frames per second
SCENE_SEC, SCENES = 5, 5            # 5 scenes x 5 s = 25 s
OUT = Path(__file__).with_name("diploma_engineers.mp4")

WHITE, DARK = (245, 248, 255), (13, 20, 40)
YELLOW, CYAN, PINK, GREEN = (255, 196, 61), (56, 214, 235), (255, 107, 139), (94, 224, 148)
BACKGROUNDS = [(13, 20, 40), (22, 27, 66), (10, 42, 54), (36, 22, 62), (13, 20, 40)]


def font(size, bold=True):
    """Load Poppins if available, else DejaVu, else Pillow's default."""
    name = "Poppins-Bold.ttf" if bold else "Poppins-Regular.ttf"
    for path in (f"/usr/share/fonts/truetype/google-fonts/{name}", name,
                 "arialbd.ttf" if bold else "arial.ttf",
                 "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    return ImageFont.load_default(size)


# --- Animation helpers ------------------------------------------------------
def ease(t, start=0.0, dur=0.6):
    """Smooth 0 -> 1 progress that begins at `start` seconds (ease-out cubic)."""
    p = min(max((t - start) / dur, 0.0), 1.0)
    return 1 - (1 - p) ** 3


def paste(frame, sprite, cx, cy, alpha=1.0, scale=1.0):
    """Draw a transparent sprite centred at (cx, cy) with fade and zoom."""
    if alpha <= 0 or scale <= 0.02:
        return
    if scale != 1.0:
        sprite = sprite.resize((max(1, int(sprite.width * scale)), max(1, int(sprite.height * scale))))
    mask = sprite.getchannel("A").point(lambda a: int(a * min(alpha, 1.0)))
    frame.paste(sprite, (int(cx - sprite.width / 2), int(cy - sprite.height / 2)), mask)


def text(frame, msg, cx, cy, size, t, start, color=WHITE, bold=True):
    """Text that fades in while sliding upward."""
    p = ease(t, start)
    if p <= 0:
        return
    f = font(size, bold)
    left, top, right, bottom = f.getbbox(msg)
    layer = Image.new("RGBA", (right - left + 20, bottom - top + 20), (0, 0, 0, 0))
    ImageDraw.Draw(layer).text((10 - left, 10 - top), msg, font=f, fill=color)
    paste(frame, layer, cx, cy + (1 - p) * 45, p)


# --- Icons (drawn 4x larger, then shrunk, for smooth edges) -----------------
def icon(draw_fn):
    img = Image.new("RGBA", (1600, 1600), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(img))
    return img.resize((400, 400), Image.LANCZOS)


def gear(color):
    def fn(d):
        pts = []
        for i in range(12 * 4):                       # 12 teeth, 4 points each
            a = 2 * math.pi * i / 48
            r = 760 if i % 4 in (1, 2) else 600
            pts.append((800 + r * math.cos(a), 800 + r * math.sin(a)))
        d.polygon(pts, fill=color)
        d.ellipse((520, 520, 1080, 1080), fill=(0, 0, 0, 0))
    return icon(fn)


def laptop(d):
    d.rounded_rectangle((250, 320, 1350, 1100), 80, fill=CYAN)
    d.rounded_rectangle((330, 400, 1270, 1020), 40, fill=DARK)
    d.polygon([(100, 1160), (1500, 1160), (1400, 1300), (200, 1300)], fill=WHITE)
    d.line([(640, 560), (480, 710), (640, 860)], fill=YELLOW, width=70, joint="curve")
    d.line([(960, 560), (1120, 710), (960, 860)], fill=YELLOW, width=70, joint="curve")
    d.line([(860, 540), (740, 880)], fill=PINK, width=70)


def building(d):
    d.rectangle((400, 350, 1000, 1350), fill=YELLOW)
    d.rectangle((1000, 700, 1350, 1350), fill=PINK)
    for x in (500, 760):
        for y in (460, 700, 940):
            d.rectangle((x, y, x + 140, y + 140), fill=DARK)
    d.rectangle((1100, 820, 1250, 970), fill=DARK)
    d.rectangle((200, 1350, 1400, 1430), fill=WHITE)


def bolt(d):
    d.ellipse((150, 150, 1450, 1450), outline=GREEN, width=80)
    d.polygon([(900, 280), (480, 900), (760, 900), (660, 1330), (1130, 680), (840, 680)], fill=YELLOW)


def student(d):
    d.ellipse((520, 420, 1080, 980), fill=(233, 180, 140))            # face
    d.pieslice((470, 260, 1130, 920), 180, 360, fill=YELLOW)          # hard hat
    d.rounded_rectangle((400, 560, 1200, 640), 40, fill=YELLOW)       # hat brim
    d.ellipse((650, 700, 710, 760), fill=DARK)
    d.ellipse((890, 700, 950, 760), fill=DARK)
    d.arc((690, 730, 910, 890), 20, 160, fill=DARK, width=35)         # smile
    d.pieslice((300, 1020, 1300, 2020), 180, 360, fill=CYAN)          # shoulders


ICONS = {
    "gear": gear(YELLOW), "small_gear": gear(CYAN), "laptop": icon(laptop),
    "building": icon(building), "bolt": icon(bolt), "student": icon(student),
}


# --- Scenes (t = seconds since the scene began) -----------------------------
def scene_hook(img, t):
    paste(img, ICONS["student"], W / 2, 330, 1.0, 0.8 + 0.2 * ease(t))  # visible from frame 1
    text(img, "WHO BUILDS TOMORROW?", W / 2, 660, 100, t, 0.5)
    text(img, "Meet the Diploma Engineering Students", W / 2, 810, 60, t, 1.6, YELLOW)


def scene_skills(img, t):
    text(img, "They don't just study.", W / 2, 180, 80, t, 0.2)
    text(img, "THEY BUILD.", W / 2, 320, 130, t, 0.9, YELLOW)
    spin = ICONS["gear"].rotate(-t * 50, resample=Image.BICUBIC)
    small = ICONS["small_gear"].rotate(t * 75 + 8, resample=Image.BICUBIC)
    paste(img, spin, 830, 680, ease(t, 1.4))
    paste(img, small, 1145, 735, ease(t, 1.4), 0.65)
    text(img, "Labs  •  Workshops  •  Real Projects", W / 2, 960, 52, t, 2.2, CYAN, False)


def scene_departments(img, t):
    text(img, "Choose Your Power", W / 2, 180, 90, t, 0.1)
    cards = [("laptop", "Computer", "Code & AI"), ("building", "Civil", "Roads & Towers"),
             ("bolt", "Electrical", "Power & Energy"), ("gear", "Mechanical", "Machines & Motion")]
    for i, (key, name, line) in enumerate(cards):
        start = 0.6 + i * 0.45                        # cards appear one by one
        cx = 300 + i * 440
        bob = math.sin(t * 3 + i) * 10                # gentle floating motion
        p = ease(t, start)
        paste(img, ICONS[key], cx, 500 + bob, p, 0.5 + 0.3 * p)
        text(img, name, cx, 750, 58, t, start + 0.2, YELLOW)
        text(img, line, cx, 835, 34, t, start + 0.35, WHITE, False)


def scene_journey(img, t):
    text(img, "The Journey", W / 2, 180, 90, t, 0.1)
    d = ImageDraw.Draw(img)
    xs, y = [270, 730, 1190, 1650], 540
    d.line([(xs[0], y), (xs[-1], y)], fill=(70, 80, 120), width=14)
    d.line([(xs[0], y), (xs[0] + (xs[-1] - xs[0]) * ease(t, 0.5, 3.0), y)], fill=CYAN, width=14)
    steps = [("SSC", "Start here"), ("4 Years", "8 semesters"),
             ("Internship", "Industry training"), ("Career", "Job • BSc • Startup")]
    for i, (top, bottom) in enumerate(steps):
        start = 0.5 + i * 0.7
        r = 52 * ease(t, start, 0.4)
        d.ellipse((xs[i] - r, y - r, xs[i] + r, y + r), fill=(YELLOW, CYAN, PINK, GREEN)[i])
        text(img, top, xs[i], 410, 60, t, start)
        text(img, bottom, xs[i], 670, 36, t, start + 0.2, WHITE, False)
    text(img, "Skills first. Opportunities next.", W / 2, 900, 56, t, 3.2, YELLOW)


def scene_cta(img, t):
    for i, key in enumerate(("laptop", "building", "bolt", "gear")):
        paste(img, ICONS[key], 660 + i * 200, 230, ease(t, 0.1 + i * 0.15), 0.4)
    text(img, "DIPLOMA ENGINEERS", W / 2, 470, 120, t, 0.6, YELLOW)
    text(img, "Skilled Hands. Smart Minds.", W / 2, 640, 72, t, 1.2)
    pulse = 1 + 0.03 * math.sin(t * 5)
    button = Image.new("RGBA", (960, 140), (0, 0, 0, 0))
    b = ImageDraw.Draw(button)
    b.rounded_rectangle((0, 0, 959, 139), 70, fill=PINK)
    b.text((480, 70), "START YOUR JOURNEY TODAY", font=font(48), fill=WHITE, anchor="mm")
    paste(img, button, W / 2, 850, ease(t, 1.9), pulse)


RENDERERS = [scene_hook, scene_skills, scene_departments, scene_journey, scene_cta]


def render(n):
    """Build frame number n."""
    idx = min(n // (FPS * SCENE_SEC), SCENES - 1)
    t = n / FPS - idx * SCENE_SEC
    img = Image.new("RGB", (W, H), BACKGROUNDS[idx])
    d = ImageDraw.Draw(img)
    for i in range(40):                               # drifting background dots
        x = (i * 397) % W
        y = (i * 211 - n * (0.6 + i % 3 * 0.4)) % H
        d.ellipse((x, y, x + 4 + i % 5, y + 4 + i % 5), fill=(80, 100, 150))
    RENDERERS[idx](img, t)
    d.rectangle((0, H - 10, W * (n + 1) / (FPS * SCENE_SEC * SCENES), H), fill=YELLOW)  # progress bar
    fade = min(1.0, t / 0.25, (SCENE_SEC - t) / 0.25)  # quick fade between scenes
    if idx == 0:
        fade = min(1.0, (SCENE_SEC - t) / 0.25)        # no fade-in, so the thumbnail is not black
    if idx == SCENES - 1:
        fade = min(1.0, t / 0.25)                     # keep the last message on screen
    return img if fade >= 1 else Image.blend(Image.new("RGB", (W, H), DARK), img, max(fade, 0))


def main():
    cmd = ["ffmpeg", "-y", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-an",                                     # no audio track (soundless)
           "-c:v", "libx264", "-preset", "medium", "-crf", "20",
           "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(OUT)]
    pipe = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n in range(FPS * SCENE_SEC * SCENES):
        pipe.stdin.write(render(n).tobytes())         # send raw frame to ffmpeg
    pipe.stdin.close()
    if pipe.wait() != 0:
        raise SystemExit("ffmpeg failed")
    print(f"Saved {OUT}")


if __name__ == "__main__":
    main()
