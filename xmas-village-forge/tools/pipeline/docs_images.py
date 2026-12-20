from render import *
which = sys.argv[1]
DOCS.mkdir(parents=True, exist_ok=True)
def save(img, name, width=2000):
    img = img.copy(); img.thumbnail((width, width)); img.save(DOCS / name, optimize=True); print('saved', name, img.size)
if which == 'overview':
    day, night, *_ = render(9); save(night, 'overview_night.png')
if which == 'launcher':                      # illustration: where the rockets would go, drawn over the real launcher
    x0, z0 = SITES[0][1]
    day, night, pr, (mx, my), T = render(18, (x0 - 6, z0 - 7, x0 + 20, z0 + 10))
    D = ImageDraw.Draw(night); rnd = random.Random(4)
    for k in LAUNCHERS[:2]:
        for (x, y, z) in k['disp'][::2]:
            sx, sy = pr((x, y + 1, z)); sx -= mx; sy -= my; top = sy - rnd.randint(300, 520)
            D.line([sx, sy, sx + rnd.randint(-30, 30), top], fill=(255, 230, 160), width=3)
            col = rnd.choice([(255, 60, 60), (80, 220, 120), (90, 150, 255), (255, 210, 60), (230, 120, 255)]); r = rnd.randint(55, 95)
            for i in range(26):
                a = i * math.tau / 26; D.ellipse([sx + math.cos(a) * r - 5, top + math.sin(a) * r - 5, sx + math.cos(a) * r + 5, top + math.sin(a) * r + 5], fill=col)
    save(night, 'fireworks_launcher_illustration.png', 1400)
if which == 'before':
    day, *_ = render(5); save(day, 'natural_terrain_before.png', 1800)
if which == 'after':
    day, *_ = render(5); save(day, 'village_in_natural_terrain.png', 1800)
if which == 'edge':
    day, *_ = render(13, (-60, 120, 120, 290)); save(day, 'terrain_blend_edge.png', 1800)
