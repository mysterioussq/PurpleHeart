import math
import random
import pygame

BACKGROUND_COLOR = (0, 0, 0)
FPS = 60

PALETTE = [
    (186, 104, 255),
    (160, 80, 255),
    (138, 43, 226),
    (200, 150, 255),
    (170, 100, 240),
    (216, 180, 255),
    (148, 70, 230),
    (230, 130, 255),
]
SPARK_COLORS = [(255, 255, 255), (235, 215, 255), (200, 160, 255), (255, 200, 255)]
ENGLISH_WORD = "I love you"
ENGLISH_RATIO = 0.3
ENGLISH_COLORS = [(255, 240, 255), (245, 220, 255), (255, 205, 255), (235, 200, 255)]
TAGALOG_WORD = "Mahal kita"
TAGALOG_BOOST = 0.05
FILL_COUNT = 450
FLYING_WORDS = ["I love you", "Mahal kita", "Te amo"]
FLYING_MAX = 14

LOVE_WORDS = [
    "I love you",
    "Mahal kita",
    "Te amo",
    "Je t'aime",
    "Ti amo",
    "Ich liebe dich",
    "Eu te amo",
    "Ik hou van jou",
    "Jag älskar dig",
    "Kocham cię",
    "Seni seviyorum",
    "Aku cinta kamu",
    "Anh yêu em",
    "Nakupenda",
    "Aloha au iā ʻoe",
    "Σ'αγαπώ",
    "Я тебя люблю",
    "愛してる",
    "사랑해",
    "我爱你",
    "ฉันรักเธอ",
]

CENTER_TEXT = "I LOVE YOU"

FONT_CANDIDATES = [
    "arial", "segoeui", "arialunicodems", "dejavusans", "notosans",
    "notosanscjkjp", "notosanscjksc", "notosanscjkkr", "msgothic",
    "yugothic", "meiryo", "malgungothic", "microsoftyahei", "simsun",
    "applesdgothicneo", "hiraginosans", "pingfangsc", "leelawadeeui",
    "tahoma", "freesans", "liberationsans",
]

_font_paths = None
_font_objs = {}
_font_pick = {}

def font_paths():
    global _font_paths
    if _font_paths is None:
        _font_paths = []
        for name in FONT_CANDIDATES:
            path = pygame.font.match_font(name, bold=True) or pygame.font.match_font(name)
            if path and path not in _font_paths:
                _font_paths.append(path)
    return _font_paths

def get_font_obj(path, size):
    key = (path, size)
    if key not in _font_objs:
        _font_objs[key] = pygame.font.Font(path, size)
    return _font_objs[key]

def font_for(text, size):
    key = (text, size)
    if key in _font_pick:
        return _font_pick[key]
    result = None
    for path in font_paths():
        try:
            f = get_font_obj(path, size)
            if all(m is not None for m in f.metrics(text)):
                result = f
                break
        except Exception:
            continue
    if result is None:
        try:
            f = pygame.font.Font(None, size)
            if all(m is not None for m in f.metrics(text)):
                result = f
        except Exception:
            result = None
    _font_pick[key] = result
    return result

def blur_glow(surf, grow_w=1.7, grow_h=1.9):
    w, h = surf.get_size()
    small = pygame.transform.smoothscale(surf, (max(1, w // 3), max(1, h // 3)))
    return pygame.transform.smoothscale(small, (int(w * grow_w), int(h * grow_h)))

def make_text(text, size, color, angle=0):
    font = font_for(text, size)
    if font is None:
        return None
    base = font.render(text, True, color)
    glow = blur_glow(base)
    if angle:
        base = pygame.transform.rotate(base, angle)
        glow = pygame.transform.rotate(glow, angle)
    return base.convert_alpha(), glow.convert_alpha()

def text_rect(text, size, angle, center, pad):
    font = font_for(text, size)
    if font is None:
        return None
    w, h = font.size(text)
    c = abs(math.cos(math.radians(angle)))
    s = abs(math.sin(math.radians(angle)))
    rect = pygame.Rect(0, 0, int(w * c + h * s), int(w * s + h * c))
    rect.center = (int(center[0]), int(center[1]))
    return rect.inflate(pad, int(pad * 2))

def make_glow_dot(radius, color):
    s = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    for r in range(radius, 0, -1):
        a = int(255 * (1 - r / radius) ** 2.2)
        pygame.draw.circle(s, (*color, a), (radius, radius), r)
    return s.convert_alpha()

class Particle:
    __slots__ = ("x", "y", "kind", "surf", "glow", "alpha", "flicker", "delay", "burst_done", "eng")

    def __init__(self, x, y, kind, surf, glow, delay, eng=False):
        self.x = x
        self.y = y
        self.kind = kind
        self.surf = surf
        self.glow = glow
        self.alpha = 0
        self.flicker = random.uniform(0, math.pi * 2)
        self.delay = delay
        self.burst_done = False
        self.eng = eng

def heart_xy(t):
    x = 16 * (math.sin(t) ** 3)
    y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
    return x, -y

def build_particles(W, H, k, center_rect):
    scale = H / 40.0

    def to_screen(x, y):
        return x * scale + W / 2, y * scale + H / 2 - 2.5 * scale

    usable = [w for w in LOVE_WORDS if font_for(w, int(24 * k)) is not None]
    if not usable:
        usable = ["I love you"]
    short = [w for w in usable if len(w) <= 11] or usable

    others_all = [w for w in usable if w != ENGLISH_WORD]
    others_short = [w for w in short if w != ENGLISH_WORD]
    counts = [0, 0]

    def pick(pool, allow_english=True):
        if allow_english and ENGLISH_WORD in usable:
            if not pool:
                return ENGLISH_WORD, True
            total = counts[0] + counts[1]
            actual = counts[0] / total if total else 0.0
            chance = min(0.9, max(0.05, ENGLISH_RATIO + (ENGLISH_RATIO - actual) * 2))
            if random.random() < chance:
                return ENGLISH_WORD, True
        if TAGALOG_WORD in pool and random.random() < TAGALOG_BOOST:
            return TAGALOG_WORD, False
        return random.choice(pool or usable), False

    rects = [center_rect.inflate(40 * k, 30 * k)]
    pad = -int(2 * k)

    outline = []
    steps = 420
    eps = 0.01
    tip_y = to_screen(*heart_xy(math.pi))[1]
    for j in range(1, steps):
        s = j / steps * math.pi
        for side in (1, -1):
            t = math.pi + side * s
            bx, by = heart_xy(t)
            sx, sy = to_screen(bx, by)
            x1, y1 = to_screen(*heart_xy(t + eps))
            x0, y0 = to_screen(*heart_xy(t - eps))
            angle = -math.degrees(math.atan2(y1 - y0, x1 - x0))
            while angle > 90:
                angle -= 180
            while angle <= -90:
                angle += 180
            word, is_eng = pick(others_short, allow_english=by < 13)
            size = int((28 if is_eng else 25) * k)
            rect = text_rect(word, size, angle, (sx, sy), pad)
            if rect is None or rect.bottom > tip_y or rect.collidelist(rects) != -1:
                continue
            color = random.choice(ENGLISH_COLORS if is_eng else PALETTE)
            made = make_text(word, size, color, angle)
            if made is None:
                continue
            surf, glow = made
            rects.append(rect)
            counts[0 if is_eng else 1] += 1
            outline.append(Particle(sx, sy, "outline", surf, glow, 0, is_eng))

    bottom_y = max((p.y for p in outline), default=0)
    for p in outline:
        p.delay = int((bottom_y - p.y) * 0.16 / k) + int(abs(p.x - W / 2) * 0.02)

    min_delay = min((p.delay for p in outline), default=0)
    for p in outline:
        p.delay -= min_delay
    outline_end = max((p.delay for p in outline), default=0)

    fill = []
    attempts = 0
    max_attempts = 40000
    while len(fill) < FILL_COUNT and attempts < max_attempts:
        attempts += 1
        t = random.uniform(0, 2 * math.pi)
        r = math.sqrt(random.random()) * 0.9
        bx, by = heart_xy(t)
        sx, sy = to_screen(bx * r, by * r)
        word, is_eng = pick(others_all, allow_english=by * r < 11)
        shrink = 1.0 if attempts < max_attempts * 0.4 else 0.82
        size = int(20 * k * shrink * random.uniform(0.92, 1.15) * (1.2 if is_eng else 1.0))
        angle = random.choice([0, 0, 0, random.uniform(-14, 14)])
        rect = text_rect(word, size, angle, (sx, sy), pad)
        if rect is None or rect.collidelist(rects) != -1:
            continue
        color = random.choice(ENGLISH_COLORS if is_eng else PALETTE)
        made = make_text(word, size, color, angle)
        if made is None:
            continue
        surf, glow = made
        rects.append(rect)
        counts[0 if is_eng else 1] += 1
        fill.append(Particle(sx, sy, "fill", surf, glow, outline_end + 25 + random.randint(0, 170), is_eng))

    return outline, fill, to_screen

class Spark:
    __slots__ = ("x", "y", "vx", "vy", "life", "max_life", "color", "size", "kind")

    def __init__(self, x, y, vx, vy, life, color, size, kind):
        self.x, self.y, self.vx, self.vy = x, y, vx, vy
        self.life = self.max_life = life
        self.color = color
        self.size = size
        self.kind = kind

def spawn_burst(sparks, x, y, n, k):
    for _ in range(n):
        ang = random.uniform(0, math.pi * 2)
        spd = random.uniform(0.4, 2.6) * k
        sparks.append(Spark(x, y, math.cos(ang) * spd, math.sin(ang) * spd,
                            random.randint(25, 55), random.choice(SPARK_COLORS),
                            random.uniform(1.2, 2.8) * k, "burst"))

def heart_polygon(cx, cy, size):
    pts = []
    for i in range(24):
        t = i / 24 * 2 * math.pi
        x, y = heart_xy(t)
        pts.append((cx + x / 17 * size, cy + y / 17 * size))
    return pts

def main():
    pygame.init()
    info = pygame.display.Info()
    W = max(800, min(2000, info.current_w - 60))
    H = max(600, min(1200, info.current_h - 120))
    k = H / 1200.0

    screen = pygame.display.set_mode((W, H), pygame.DOUBLEBUF)
    pygame.display.set_caption("I love you <3")
    clock = pygame.time.Clock()

    center_font = font_for(CENTER_TEXT, int(59 * k)) or pygame.font.Font(None, int(65 * k))
    center_probe = center_font.render(CENTER_TEXT, True, (255, 255, 255))
    center_rect = center_probe.get_rect(center=(W // 2, H // 2))

    outline, fill, to_screen = build_particles(W, H, k, center_rect)
    particles = outline + fill

    fill_end = max((p.delay for p in fill), default=0)
    outline_end = max((p.delay for p in outline), default=0)
    center_start = fill_end + 50
    beat_start = center_start + 40

    dot_big = make_glow_dot(int(46 * k) + 6, (190, 120, 255))
    dot_core = make_glow_dot(int(16 * k) + 4, (255, 240, 255))

    sparks = []
    spark_layer = pygame.Surface((W, H), pygame.SRCALPHA)
    cx, cy = W / 2, H / 2
    hearts = []
    rings = []
    heart_curve = [to_screen(*heart_xy(i / 120 * 2 * math.pi)) for i in range(121)]
    prev_sin = 0.0

    heart_tint = pygame.Surface((W, H), pygame.SRCALPHA)
    pygame.draw.polygon(heart_tint, (138, 43, 226, 55), heart_curve)
    pygame.draw.lines(heart_tint, (170, 90, 255, 190), True, heart_curve, max(2, int(10 * k)))
    tint_small = pygame.transform.smoothscale(heart_tint, (max(1, W // 6), max(1, H // 6)))
    heart_tint = pygame.transform.smoothscale(tint_small, (W, H)).convert_alpha()

    flyers = []
    flyer_start = max(outline_end, fill_end - 100)
    flyer_images = []
    for word in FLYING_WORDS:
        for size in (22, 28, 34):
            made = make_text(word, int(size * k), random.choice(PALETTE))
            if made:
                flyer_images.append(made)
    side = W / 2 - 430 * k

    running = True
    frame = 0
    last_trail = 0
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                running = False
            elif event.type == pygame.MOUSEMOTION and frame - last_trail >= 3:
                last_trail = frame
                mx, my = event.pos
                spawn_burst(sparks, mx, my, 4, k)
                hearts.append([mx + random.uniform(-12, 12) * k, my + random.uniform(-12, 12) * k,
                               random.uniform(8, 16) * k, random.uniform(0.8, 1.6) * k,
                               random.uniform(0, 6.28), random.choice(PALETTE), 25])

        frame += 1
        screen.fill(BACKGROUND_COLOR)
        spark_layer.fill((0, 0, 0, 0))

        if flyer_images and frame > flyer_start and len(flyers) < FLYING_MAX and frame % 25 == 0:
            if side > 80 * k:
                fx = random.uniform(40 * k, side)
                if random.random() < 0.5:
                    fx = W - fx
            else:
                fx = random.uniform(0, W)
            flyers.append([fx, H + 30 * k, random.uniform(0.5, 1.0) * k,
                           random.uniform(0, 6.28), random.choice(flyer_images), 0])

        alive_f = []
        for f in flyers:
            f[1] -= f[2]
            f[5] += 1
            if f[1] < -40 * k:
                continue
            surf, glow = f[4]
            fade = min(1.0, f[5] / 90) * min(1.0, max(0.0, f[1]) / (200 * k))
            pos = (int(f[0] + math.sin(f[5] * 0.02 + f[3]) * 25 * k), int(f[1]))
            glow.set_alpha(int(70 * fade))
            screen.blit(glow, glow.get_rect(center=pos))
            surf.set_alpha(int(170 * fade))
            screen.blit(surf, surf.get_rect(center=pos))
            alive_f.append(f)
        flyers = alive_f

        if frame > beat_start:
            ramp = min(1.0, (frame - beat_start) / 60)
            ph = frame * 0.07
            beat = 1 + ramp * 0.035 * (max(0, math.sin(ph)) ** 6 + 0.6 * max(0, math.sin(ph - 0.9)) ** 6)
            cur_sin = math.sin(ph)
            if prev_sin <= 0 < cur_sin:
                rings.append(0)
            prev_sin = cur_sin
        else:
            beat = 1.0

        tint_fade = min(1.0, max(0.0, (frame - 30) / (outline_end + 60)))
        tint_pulse = 0.85 + 0.15 * math.sin(frame * 0.05)
        heart_tint.set_alpha(int(255 * tint_fade * tint_pulse))
        screen.blit(heart_tint, (0, 0))

        for p in particles:
            if frame > p.delay and p.alpha < 255:
                if not p.burst_done:
                    p.burst_done = True
                    spawn_burst(sparks, p.x, p.y, 5 if p.kind == "outline" else 2, k)
                p.alpha = min(255, p.alpha + 9 + random.randint(0, 3))
            if p.alpha <= 0:
                continue

            if p.alpha >= 255:
                amp = 0.08 if p.eng else 0.16
                flick = (1 - amp) + amp * math.sin(frame * 0.045 + p.flicker + (p.x + p.y) * 0.004)
            else:
                flick = 1.0
            a = int(p.alpha * flick)
            if a <= 0:
                continue

            x = int(cx + (p.x - cx) * beat)
            y = int(cy + (p.y - cy) * beat)
            sweep = max(0.0, math.sin((p.x * 0.6 + p.y) * 0.008 - frame * 0.05)) ** 10
            if p.eng:
                ga = min(255, a // 3 + int(a * 0.4 * sweep))
            else:
                ga = min(255, a // 4 + int(a * 0.55 * sweep))
            p.glow.set_alpha(ga)
            screen.blit(p.glow, p.glow.get_rect(center=(x, y)))
            p.surf.set_alpha(a)
            screen.blit(p.surf, p.surf.get_rect(center=(x, y)))

        if frame <= outline_end + 40:
            for p in outline:
                age = frame - p.delay
                if 0 <= age < 22:
                    fade = int(255 * (1 - age / 22))
                    dot_big.set_alpha(fade)
                    screen.blit(dot_big, dot_big.get_rect(center=(int(p.x), int(p.y))))
                    if age < 8:
                        dot_core.set_alpha(fade)
                        screen.blit(dot_core, dot_core.get_rect(center=(int(p.x), int(p.y))))

        if frame > outline_end and random.random() < 0.55:
            t = random.uniform(0, 2 * math.pi)
            r = random.uniform(0.0, 0.95)
            bx, by = heart_xy(t)
            sx, sy = to_screen(bx * r, by * r)
            life = random.randint(60, 120)
            sparks.append(Spark(sx, sy, random.uniform(-0.15, 0.15), random.uniform(-0.4, -0.1),
                                life, random.choice(SPARK_COLORS), random.uniform(1.5, 3.5) * k, "star"))

        alive = []
        for s in sparks:
            s.life -= 1
            if s.life <= 0:
                continue
            s.x += s.vx
            s.y += s.vy
            if s.kind == "burst":
                s.vx *= 0.96
                s.vy = s.vy * 0.96 + 0.03
            ratio = s.life / s.max_life
            if s.kind == "star":
                a = int(255 * math.sin(math.pi * (1 - ratio)))
            else:
                a = int(255 * ratio)
            a = max(0, min(255, a))
            col = (*s.color, a)
            pos = (int(s.x), int(s.y))
            pygame.draw.circle(spark_layer, col, pos, max(1, int(s.size)))
            if s.kind == "star":
                ln = int(s.size * 3.2)
                pygame.draw.line(spark_layer, col, (pos[0] - ln, pos[1]), (pos[0] + ln, pos[1]), 1)
                pygame.draw.line(spark_layer, col, (pos[0], pos[1] - ln), (pos[0], pos[1] + ln), 1)
            alive.append(s)
        sparks = alive

        new_rings = []
        for age in rings:
            prog = age / 70
            if prog >= 1:
                continue
            sc = 1.02 + prog * 0.38
            ra = int(150 * (1 - prog) ** 1.5)
            pts = [(cx + (x - cx) * sc, cy + (y - cy) * sc) for x, y in heart_curve]
            pygame.draw.lines(spark_layer, (190, 120, 255, ra), False, pts, max(1, int(3 * k)))
            new_rings.append(age + 1)
        rings = new_rings

        if frame > outline_end and random.random() < 0.12:
            t = random.uniform(0, 2 * math.pi)
            bx, by = heart_xy(t)
            hx, hy = to_screen(bx * random.uniform(0.2, 0.95), by * random.uniform(0.2, 0.95))
            hearts.append([hx, hy, random.uniform(7, 16) * k, random.uniform(0.5, 1.3) * k,
                           random.uniform(0, 6.28), random.choice(PALETTE), 0])
        alive_h = []
        for h in hearts:
            h[1] -= h[3]
            h[6] += 1
            life = h[6] / 170
            if life >= 1:
                continue
            sway = math.sin(h[6] * 0.05 + h[4]) * 18 * k
            ha = int(220 * math.sin(math.pi * life))
            pygame.draw.polygon(spark_layer, (*h[5], ha), heart_polygon(h[0] + sway, h[1], h[2]))
            alive_h.append(h)
        hearts = alive_h
        screen.blit(spark_layer, (0, 0))

        if frame > center_start:
            progress = min(1.0, (frame - center_start) / 60)
            c_alpha = int(255 * (1 - math.exp(-progress * 8)))
            pulse = 1.0 + 0.03 * math.sin(frame * 0.05)
            mix = 0.5 + 0.5 * math.sin(frame * 0.03)
            col = (int(255 - 35 * mix), int(240 - 60 * mix), 255)

            base = center_font.render(CENTER_TEXT, True, col)
            nw, nh = max(1, int(base.get_width() * pulse)), max(1, int(base.get_height() * pulse))
            base = pygame.transform.smoothscale(base, (nw, nh))
            base.set_alpha(c_alpha)

            glow_src = center_font.render(CENTER_TEXT, True, (170, 80, 255))
            glow_src = pygame.transform.smoothscale(glow_src, (nw, nh))
            glow = blur_glow(glow_src, 1.5, 1.9)
            glow.set_alpha(c_alpha // 2)
            glow2 = blur_glow(glow_src, 2.3, 3.0)
            glow2.set_alpha(c_alpha // 4)

            screen.blit(glow2, glow2.get_rect(center=(W // 2, H // 2)))
            screen.blit(glow, glow.get_rect(center=(W // 2, H // 2)))
            screen.blit(base, base.get_rect(center=(W // 2, H // 2)))

            shine = center_font.render(CENTER_TEXT, True, (255, 255, 255))
            shine = pygame.transform.smoothscale(shine, (nw, nh))
            band = pygame.Surface((nw, nh), pygame.SRCALPHA)
            sx = (frame * 7) % (nw * 3) - nw // 2
            slant = nh // 2
            width = int(25 * k)
            pygame.draw.polygon(band, (255, 255, 255, 230),
                                [(sx, 0), (sx + width, 0), (sx + width - slant, nh), (sx - slant, nh)])
            shine.blit(band, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
            shine.set_alpha(c_alpha)
            screen.blit(shine, shine.get_rect(center=(W // 2, H // 2)))

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("OCURRIO UN ERROR:", e)
        import traceback
        traceback.print_exc()
