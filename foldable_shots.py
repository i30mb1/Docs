"""Foldable store screenshots for any app, made from its live phone screenshots in Google Play.

Google Play wants, from April 2027, 3 foldable screenshots per app: unfolded inner screen 1:1, unfolded inner 4:3 and
folded outer 10:16 (portrait). They can't be uploaded through the API (no such image type) — only by hand: Play Console →
Store listings → Default store listing → «Foldable Screenshots».

Each frame: the app's own title and what it does as a list, beside the phone screenshots already in the store (they carry
the app's look). Texts and which screenshots to use live in APPS below.

    python foldable_shots.py <folder with <package>/<language>/shot_N.png> <package> <out folder>

The screenshots folder is what fetch_listings.py (read-only, the Play API) downloads; any folder of shot_N.png works.
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONTS = 'C:/Windows/Fonts/'
def font(size, weight='SemiBold'):
    return ImageFont.truetype(FONTS + f'Inter_28pt-{weight}.ttf', size)

RED, GOLD, BLUE, GREEN, PURPLE = (215, 25, 33), (232, 170, 60), (60, 130, 255), (90, 220, 120), (176, 61, 255)

APPS = {
    'n7.glyphsafe': dict(lang='en-US', accent=RED, shots=[1, 2, 3],
        title='Crack the safe\non your Glyph Matrix', sub='The whole phone is the dial',
        items=[('Turn the phone like a dial', 'the ticks flash as they pass'), ('Spot the odd click', 'no sound needed'),
               ('Open the door', 'diamonds, crowns, a sock…'), ('Try it in the app', 'before the matrix')]),
    'n7.glyphpet': dict(lang='en-US', accent=RED, shots=[2, 4, 6],
        title='A little pet\nfor any phone', sub='And on the Glyph Matrix of Nothing Phone (3)',
        items=[('72 pets', '500+ animations, each its own way'), ('A new egg every day', 'one you don’t have yet'),
               ('Real games and toys', 'type, tilt, play'), ('Lives on the matrix too', 'on Nothing Phone (3)')]),
    'n7.mev': dict(lang='ru-RU', accent=RED, shots=[1, 2, 3],
        title='Голоса отряда\nНормандии', sub='10 000+ реплик героев трилогии Mass Effect',
        items=[('25 героев', 'Garrus, Tali, Liara, Wrex, Mordin…'), ('Реплика на звонок', 'в одно касание'),
               ('Качай только нужных', 'каждый герой — отдельный модуль'), ('Сохраняй и делись', 'в .ogg')]),
    'n7.glyphparty': dict(lang='en-US', accent=RED, shots=[1, 3, 2],
        title='Party games\nfor one phone', sub='Pass it around, the Glyph Matrix plays',
        items=[('Glyph Dragon', 'pass it slowly, don’t wake it'), ('Glyph Commander', 'shake, turn, hold, freeze'),
               ('Too slow — you’re out', 'the matrix laughs at you'), ('One phone, many friends', None)]),
    'n7.glyphicons': dict(lang='en-US', accent=RED, shots=[1, 3, 4],
        title='Tilt. Fly.\nDodge.', sub='An arcade game on the back of your phone',
        items=[('Tilt to fly', 'no buttons, the gyroscope steers'), ('Boost up to 5x', 'hold to speed up'),
               ('Gaps get tighter', 'every 20 points'), ('Hardcore mode', 'unlocks after 100')]),
    'n7.glyphfishing': dict(lang='en-US', accent=RED, shots=[1, 2, 3],
        title='Go fishing\non your Glyph Matrix', sub='Tip to cast, flick on a bite, hold to reel',
        items=[('Cast with a tip', 'the float flies onto the water'), ('Hook it on the bite', 'too early and it swims off'),
               ('Reel it in', 'watch the line tension'), ('30 catches', 'from a minnow to a whale')]),
    'n7.glyphguess': dict(lang='en-US', accent=RED, shots=[1, 3, 4],
        title='Guess the picture\nwith friends', sub='Phone on your forehead, matrix to your friends',
        items=[('64 original pictures', 'in 4 packs'), ('Tilt down to score', 'tilt up to pass'),
               ('60 seconds a round', None), ('Show mode', 'for streams and videos')]),
    'n7.ad2': dict(lang='en-US', accent=GOLD, shots=[1, 3, 4],
        title='All of Dota\nin your pocket', sub='Heroes, items, builds and mini-games',
        items=[('Every hero in numbers', 'abilities, talents, counters'), ('Builds from fresh matches', 'pro picks and win rates'),
               ('Guess the hero by voice', 'and three more mini-games'), ('Play with friends', 'over Wi-Fi, up to 6')]),
    'n7.glyphchallenge': dict(lang='en-US', accent=RED, shots=[1, 2, 4],
        title='Challenge\nyour friends', sub='The Glyph Matrix is the referee',
        items=[('Jump', 'height in centimetres'), ('Reflex', 'reaction time in milliseconds'),
               ('Shake', 'power in 5 seconds'), ('Duel 1 vs 1', 'the matrix names the winner')]),
    'n7.glyphflame': dict(lang='en-US', accent=RED, shots=[1, 2, 3],
        title='A birthday candle\non your phone', sub='Hold to wish, let go to blow it out',
        items=[('Make a wish', 'sparks, smoke, a glowing wick'), ('Strike a match', 'to light it again'),
               ('It burns upward', 'whichever way you turn it'), ('Ages 1 to 99', 'on the cake')]),
    'n7.bondcast': dict(lang='en-US', accent=BLUE, shots=[1, 2, 4], landscape=True,
        title='Your stream,\nharder to kill', sub='Wi-Fi and mobile data at the same time',
        items=[('Two links at once', 'Wi-Fi drops, the stream keeps going'), ('USB camera', 'plugs right in'),
               ('Overlays built in', 'no OBS needed'), ('Your own server on PC', 'or Twitch direct')]),
    'i30mb1.ctd': dict(lang='en-US', accent=GREEN, shots=[1, 2, 3],
        title='An ancient\narchive terminal', sub='Milton asks questions, and remembers answers',
        items=[('Real dialogs', 'every conversation is a tree'), ('Two campaigns', 'and three endings'),
               ('27 achievements', None), ('Offline, no ads', None)]),
    'n7.snake': dict(lang='en-US', accent=RED, shots=[1, 3, 4],
        title='Tilt. Eat.\nGrow.', sub='Classic snake on your Glyph Matrix',
        items=[('Tilt to steer', 'no buttons at all'), ('Eat to grow', 'every dot makes you longer'),
               ('Faster every bite', 'how long can you last?'), ('One press to play', None)]),
}

FG, DIM = (244, 244, 246), (160, 162, 170)

def base_color(shot):
    """The dark of the app's own screenshots, so the frame and the pictures belong together."""
    a = np.asarray(shot.convert('RGB'), np.float32)
    edge = np.concatenate([a[:40].reshape(-1, 3), a[-40:].reshape(-1, 3)])
    return tuple(int(v) for v in np.median(edge, 0))

def background(w, h, base, accent, glows):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    t = y / h
    img = np.zeros((h, w, 3), np.float32) + np.array(base, np.float32) * (0.9 + 0.2 * t)[..., None]
    for gx, gy, r, a in glows:
        k = np.clip(1 - np.hypot(x - gx * w, y - gy * h) / (r * max(w, h)), 0, 1) ** 2 * a
        img = img * (1 - k[..., None]) + np.array(accent, np.float32) * k[..., None]
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), 'RGB')

def card(path, height=None, width=None, radius=0.05):
    """A store screenshot as a rounded screen with a thin rim and a soft shadow (returns RGBA)."""
    src = Image.open(path).convert('RGB')
    if height: src = src.resize((round(src.width * height / src.height), height), Image.LANCZOS)
    else: src = src.resize((width, round(src.height * width / src.width)), Image.LANCZOS)
    r = round(min(src.size) * radius); rim = 5; pad = 60
    out = Image.new('RGBA', (src.width + 2 * pad, src.height + 2 * pad), (0, 0, 0, 0))
    sh = Image.new('L', out.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle([pad, pad + 24, pad + src.width, pad + src.height + 24], r, fill=170)
    out.putalpha(sh.filter(ImageFilter.GaussianBlur(28)))
    ImageDraw.Draw(out).rounded_rectangle([pad - rim, pad - rim, pad + src.width + rim - 1, pad + src.height + rim - 1],
                                          r + rim, fill=(70, 72, 80, 255))
    m = Image.new('L', src.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, src.width - 1, src.height - 1], r, fill=255)
    out.paste(src, (pad, pad), m)
    out.pad = pad
    return out

def put(im, c, x, y):
    im.paste(c, (x - c.pad, y - c.pad), c)

def heading(d, x, y, title, sub, size, accent):
    d.text((x, y), title, font=font(size, 'Bold'), fill=FG, spacing=size // 10)
    y += (title.count('\n') + 1) * round(size * 1.21) + size // 4
    d.rectangle([x, y, x + size, y + max(6, size // 14)], fill=accent)
    y += size // 2
    d.text((x, y), sub, font=font(round(size * .4), 'Regular'), fill=DIM)
    return y + round(size * .4 * 1.35)

def wrap(text, f, width):
    """Split a line so it fits in width (titles and items stay short, so one break is enough)."""
    if f.getlength(text) <= width: return text
    words = text.split(); line = ''
    for i, w in enumerate(words):
        if f.getlength((line + ' ' + w).strip()) > width:
            return line + '\n' + ' '.join(words[i:])
        line = (line + ' ' + w).strip()
    return text

def bullets(d, x, y, items, size, accent, width, gap=1.0):
    f = font(size, 'SemiBold'); fs = font(round(size * .74), 'Regular')
    for head, tail in items:
        r = size * .2
        d.ellipse([x, y + size * .45 - r, x + 2 * r, y + size * .45 + r], fill=accent)
        d.text((x + size * .9, y - size * .08), head, font=f, fill=FG)
        if tail:
            t = wrap(tail, fs, width - size)
            d.text((x + size * .9, y + size * 1.15), t, font=fs, fill=DIM, spacing=size // 6)
            y += size * 1.15 + (t.count('\n')) * size * .95
        y += size * 1.6 * gap
    return y

def fit_heading(d, title, sub, size, width):
    """Shrink the title until its longest line fits."""
    while max(font(size, 'Bold').getlength(l) for l in title.split('\n')) > width: size -= 4
    return size

def heading_w(d, x, y, title, sub, size, accent, width):
    """Heading whose subtitle wraps to the given width."""
    f = font(round(size * .4), 'Regular')
    return heading(d, x, y, title, wrap(sub, f, width), size, accent) + (round(size * .4 * 1.35) if f.getlength(sub) > width else 0)

def grid(d, x, y, items, size, accent, colw):
    """The list in two columns: two rows of two."""
    ys = []
    for i in range(0, len(items), 2):
        y2 = [bullets(d, x + k * colw, y, [it], size, accent, colw - 40, 1.0) for k, it in enumerate(items[i:i + 2])]
        y = max(y2); ys.append(y)
    return y

def row(im, shots, x0, x1, y, h, stagger=0):
    """Screenshots side by side, the same height, spread evenly between x0 and x1, every other one a little lower."""
    ratio = sum(Image.open(p).width / Image.open(p).height for p in shots)
    h = min(h, int((x1 - x0 - 50 * (len(shots) - 1)) / ratio))   # never overlapping, at least 50 px apart
    cards = [card(p, height=h) for p in shots]
    w = sum(c.width - 2 * c.pad for c in cards)
    gap = (x1 - x0 - w) / max(1, len(cards) - 1) if len(cards) > 1 else 0
    x = x0 if len(cards) > 1 else (x0 + x1 - w) / 2
    for i, c in enumerate(cards):
        put(im, c, round(x), y + (stagger if i % 2 else 0)); x += c.width - 2 * c.pad + gap

def frames(folder, pkg):
    cfg = APPS[pkg]
    shots = [os.path.join(folder, pkg, cfg['lang'], f'shot_{n}.png') for n in cfg['shots']]
    base = base_color(Image.open(shots[0])); acc = cfg['accent']
    land = cfg.get('landscape', False)
    out = []

    # 1:1 unfolded: heading and the list in two columns on top, the screenshots in a row below
    S = 2160
    im = background(S, S, base, acc, [(.85, .2, .55, .22), (.1, .95, .5, .16)]); d = ImageDraw.Draw(im)
    size = fit_heading(d, cfg['title'], cfg['sub'], 130, 1900)
    y = heading_w(d, 120, 130, cfg['title'], cfg['sub'], size, acc, 1900)
    y = grid(d, 130, y + 80, cfg['items'], 60, acc, 960)
    top = round(y) + 60
    if not land:
        row(im, shots[:3], 120, S - 120, top, S - top - 110 - 50, 50)
    else:
        w = S - 240; h = min(round(w * 9 / 16), S - top - 110)
        row(im, shots[:1], 120, S - 120, top, h)
    out.append(im)

    # 4:3 unfolded: text on the left, two screenshots side by side on the right
    W, H = 2160, 1620
    im = background(W, H, base, acc, [(.9, .2, .5, .2), (.05, .9, .5, .15)]); d = ImageDraw.Draw(im)
    tw = 840; size = fit_heading(d, cfg['title'], cfg['sub'], 108, tw)
    y = heading_w(d, 110, 120, cfg['title'], cfg['sub'], size, acc, tw)
    bullets(d, 120, y + 80, cfg['items'], 52, acc, tw, 1.1)
    if not land:
        row(im, shots[:2], 1030, W - 100, 170, H - 170 - 250, 140)
    else:
        h = round((W - 1040 - 100) * 9 / 16)
        row(im, shots[:1], 1040, W - 100, 160, h); row(im, shots[1:2], 1040, W - 100, 160 + h + 90, h)
    out.append(im)

    # 10:16 folded outer screen: text on top, two screenshots below
    W, H = 1080, 1728
    im = background(W, H, base, acc, [(.9, .15, .6, .22), (.1, .95, .6, .16)]); d = ImageDraw.Draw(im)
    size = fit_heading(d, cfg['title'], cfg['sub'], 92, 940)
    y = heading_w(d, 72, 90, cfg['title'], cfg['sub'], size, acc, 940)
    y = bullets(d, 80, y + 50, [(h, None) for h, _ in cfg['items'][:3]], 42, acc, 900, .95)
    top = round(y) + 40
    if not land:
        row(im, shots[:2], 72, W - 72, top, H - top - 70 - 60, 60)
    else:
        h = (H - top - 70 - 60) // 2; h = min(h, round((W - 144) * 9 / 16))
        row(im, shots[:1], 72, W - 72, top, h); row(im, shots[1:2], 72, W - 72, top + h + 60, h)
    out.append(im)
    return out

def main(folder, pkg, dest):
    os.makedirs(dest, exist_ok=True)
    for n, im in enumerate(frames(folder, pkg), 1):
        p = os.path.join(dest, f'foldable_{n}.png'); im.save(p, optimize=True)
        print(pkg, os.path.basename(p), im.size, os.path.getsize(p) // 1024, 'KB')

if __name__ == '__main__':
    main(*sys.argv[1:4])
