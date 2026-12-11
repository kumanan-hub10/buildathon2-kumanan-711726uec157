import array
import math
import random
import pygame

pygame.mixer.pre_init(22050, -16, 1, 512)
pygame.init()

WIDTH, HEIGHT = 1024, 640
HALF_W, HALF_H = WIDTH // 2, HEIGHT // 2
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.DOUBLEBUF)
pygame.display.set_caption("Aether Arena 3D: Realistic Edition (100 Levels - 60 FPS)")
clock = pygame.time.Clock()

font_xs = pygame.font.SysFont("consolas", 13, bold=True)
font_sm = pygame.font.SysFont("consolas", 16, bold=True)
font_md = pygame.font.SysFont("consolas", 24, bold=True)
font_lg = pygame.font.SysFont("consolas", 44, bold=True)

# --- 1. PROCEDURAL 16-BIT COMBAT AUDIO ---
def make_sound(f1, f2, dur, vol=0.24, wave="sine"):
    sr = 22050
    n = int(sr * dur)
    buf = array.array("h")
    for i in range(n):
        t = i / sr
        p = i / n
        freq = f1 + (f2 - f1) * p
        env = (1.0 - p) ** 1.4
        if wave == "sine":
            val = math.sin(2 * math.pi * freq * t)
        elif wave == "square":
            val = 1.0 if math.sin(2 * math.pi * freq * t) >= 0 else -1.0
        else:
            val = random.uniform(-1.0, 1.0)
        buf.append(int(val * env * vol * 32767))
    return pygame.mixer.Sound(buffer=buf)

SND_JAB = make_sound(320, 95, 0.11, 0.22, "noise")
SND_HEAVY = make_sound(210, 52, 0.22, 0.32, "square")
SND_PARRY = make_sound(780, 1480, 0.18, 0.26, "sine")
SND_BLOCK = make_sound(180, 110, 0.10, 0.20, "square")
SND_KO = make_sound(160, 36, 0.38, 0.35, "square")

# --- 2. 5 REALISTIC ARCHITECTURAL ARENA BIOMES ---
ARENAS = [
    {
        "name": "Grand Sun Temple Courtyard",
        "sky1": (28, 64, 122),
        "sky2": (185, 218, 242),
        "sun_col": (255, 244, 210),
        "sun_pos": (760, 95),
        "mtn1": (74, 102, 138),
        "mtn2": (115, 144, 176),
        "stone1": (168, 160, 148),
        "stone2": (136, 128, 118),
        "pillar": (195, 186, 172),
        "rim": (235, 198, 115),
        "fire": (255, 165, 55),
    },
    {
        "name": "Misty Jade Mountain Dojo",
        "sky1": (22, 54, 48),
        "sky2": (138, 184, 162),
        "sun_col": (230, 250, 235),
        "sun_pos": (260, 105),
        "mtn1": (36, 76, 66),
        "mtn2": (68, 114, 98),
        "stone1": (132, 110, 82),
        "stone2": (104, 84, 62),
        "pillar": (122, 86, 58),
        "rim": (95, 210, 145),
        "fire": (95, 245, 175),
    },
    {
        "name": "Crimson Dusk Citadel",
        "sky1": (54, 20, 46),
        "sky2": (242, 132, 76),
        "sun_col": (255, 205, 120),
        "sun_pos": (512, 145),
        "mtn1": (68, 32, 48),
        "mtn2": (118, 56, 64),
        "stone1": (128, 96, 90),
        "stone2": (96, 70, 66),
        "pillar": (146, 106, 98),
        "rim": (255, 145, 75),
        "fire": (255, 110, 45),
    },
    {
        "name": "Himalayan Glacier Sanctuary",
        "sky1": (18, 44, 88),
        "sky2": (175, 224, 248),
        "sun_col": (240, 250, 255),
        "sun_pos": (790, 88),
        "mtn1": (88, 128, 168),
        "mtn2": (142, 182, 214),
        "stone1": (196, 218, 234),
        "stone2": (162, 188, 208),
        "pillar": (212, 230, 242),
        "rim": (85, 225, 255),
        "fire": (80, 215, 255),
    },
    {
        "name": "Obsidian Caldera Colosseum",
        "sky1": (34, 12, 16),
        "sky2": (168, 48, 24),
        "sun_col": (255, 145, 65),
        "sun_pos": (512, 125),
        "mtn1": (44, 22, 24),
        "mtn2": (78, 34, 30),
        "stone1": (72, 66, 70),
        "stone2": (50, 46, 50),
        "pillar": (84, 76, 82),
        "rim": (255, 90, 40),
        "fire": (255, 85, 30),
    },
]

def clamp_c(r, g, b):
    return (max(0, min(255, int(r))), max(0, min(255, int(g))), max(0, min(255, int(b))))

def build_realistic_backdrop(arena, seed_idx):
    surf = pygame.Surface((WIDTH, HEIGHT)).convert()
    s1, s2 = arena["sky1"], arena["sky2"]
    horizon = HALF_H - 48

    # 1. Rayleigh Sky Gradient
    for y in range(horizon):
        t = (y / horizon) ** 0.85
        col = clamp_c(s1[0] + (s2[0] - s1[0]) * t, s1[1] + (s2[1] - s1[1]) * t, s1[2] + (s2[2] - s1[2]) * t)
        pygame.draw.line(surf, col, (0, y), (WIDTH, y))

    # 2. Volumetric Sun / Moon Corona
    sx, sy = arena["sun_pos"]
    glow = pygame.Surface((320, 320), pygame.SRCALPHA)
    for r in range(150, 10, -8):
        alpha = int(14 * (1.0 - r / 150.0) ** 1.6)
        pygame.draw.circle(glow, (*arena["sun_col"], alpha), (160, 160), r)
    pygame.draw.circle(glow, (*arena["sun_col"], 220), (160, 160), 22)
    surf.blit(glow, (sx - 160, sy - 160))

    # 3. Layered Distant Mountains with Aerial Perspective Haze
    rng = random.Random(101 + seed_idx * 17)
    far_pts = [(0, horizon)]
    for x in range(0, WIDTH + 64, 64):
        far_pts.append((x, horizon - rng.randint(48, 122)))
    far_pts.append((WIDTH, horizon))
    pygame.draw.polygon(surf, arena["mtn2"], far_pts)

    near_pts = [(0, horizon)]
    for x in range(0, WIDTH + 48, 48):
        near_pts.append((x, horizon - rng.randint(24, 78)))
    near_pts.append((WIDTH, horizon))
    pygame.draw.polygon(surf, arena["mtn1"], near_pts)

    # 4. Classical Stone Balustrade Wall along Horizon
    p_col = arena["pillar"]
    p_dark = clamp_c(p_col[0] * 0.62, p_col[1] * 0.62, p_col[2] * 0.62)
    p_light = clamp_c(p_col[0] * 1.15, p_col[1] * 1.15, p_col[2] * 1.15)
    pygame.draw.rect(surf, p_dark, (0, horizon - 22, WIDTH, 22))
    pygame.draw.line(surf, p_light, (0, horizon - 22), (WIDTH, horizon - 22), 2)
    for bx in range(18, WIDTH, 36):
        pygame.draw.rect(surf, p_col, (bx, horizon - 20, 12, 18), border_radius=2)

    # 5. 3D Perspective Stone Masonry Floor with Surface Texture & Lighting
    f1, f2 = arena["stone1"], arena["stone2"]
    for y in range(horizon, HEIGHT):
        t = (y - horizon) / (HEIGHT - horizon)
        # Subtle sky reflection sheen near the horizon
        sheen = (1.0 - t) ** 2.4 * 22
        base_r = f2[0] + (f1[0] - f2[0]) * t + sheen
        base_g = f2[1] + (f1[1] - f2[1]) * t + sheen
        base_b = f2[2] + (f1[2] - f2[2]) * t + sheen
        pygame.draw.line(surf, clamp_c(base_r, base_g, base_b), (0, y), (WIDTH, y))

    # Perspective Stone Slab Lines (Converging toward vanishing point)
    mortar_col = clamp_c(f2[0] * 0.62, f2[1] * 0.62, f2[2] * 0.62)
    highlight_col = clamp_c(f1[0] * 1.12, f1[1] * 1.12, f1[2] * 1.12)
    for gx in range(-960, 961, 160):
        top_x = HALF_W + int(gx * 0.26)
        bot_x = HALF_W + int(gx * 1.18)
        pygame.draw.line(surf, mortar_col, (top_x, horizon), (bot_x, HEIGHT), 2)
        pygame.draw.line(surf, highlight_col, (top_x + 2, horizon), (bot_x + 2, HEIGHT), 1)

    for row_t in [0.08, 0.19, 0.33, 0.51, 0.72, 0.95]:
        ry = horizon + int((HEIGHT - horizon) * row_t)
        pygame.draw.line(surf, mortar_col, (0, ry), (WIDTH, ry), 2)
        pygame.draw.line(surf, highlight_col, (0, ry + 2), (WIDTH, ry + 2), 1)

    # 6. Towering Perspective Stone Temple Columns & Brazier Bowls (Left & Right)
    for side in (-1, 1):
        for col_z, cx_off, cw, ch in [(0.55, 395, 34, 195), (0.85, 468, 52, 285)]:
            cx = HALF_W + side * cx_off
            cy_bot = horizon + int((HEIGHT - horizon) * (col_z * 0.55))
            cy_top = cy_bot - ch
            # Column Shadow & Lit Fluted Shaft
            pygame.draw.rect(surf, p_dark, (cx - cw // 2, cy_top, cw, ch))
            pygame.draw.rect(surf, p_col, (cx - cw // 2 + 3, cy_top, int(cw * 0.68), ch))
            pygame.draw.rect(surf, p_light, (cx - cw // 2 + 5, cy_top, max(3, cw // 6), ch))
            # Capital & Base Plinth
            pygame.draw.rect(surf, p_light, (cx - cw // 2 - 6, cy_top - 10, cw + 12, 12), border_radius=2)
            pygame.draw.rect(surf, p_dark, (cx - cw // 2 - 8, cy_bot - 10, cw + 16, 14), border_radius=2)

    # 7. Sacred Arena Combat Circle
    pygame.draw.ellipse(surf, mortar_col, (56, horizon + 20, WIDTH - 112, HEIGHT - horizon - 26), 6)
    pygame.draw.ellipse(surf, arena["rim"], (60, horizon + 18, WIDTH - 120, HEIGHT - horizon - 28), 3)
    return surf

BACKDROPS = [build_realistic_backdrop(a, i) for i, a in enumerate(ARENAS)]

# --- 3. 3D PROJECTION & REALISTIC ARTICULATED HUMAN FIGHTER ---
FOV = 560.0
CAM_Y = 148.0
CAM_Z = -345.0

def project_3d(x, y, z):
    dz = z - CAM_Z
    if dz <= 20:
        return None
    scale = FOV / dz
    sx = int(HALF_W + x * scale)
    sy = int((HALF_H - 48) + (CAM_Y - y) * scale)
    return sx, sy, scale

def draw_limb_segment(surf, p1, p2, r1, r2, col_main, col_dark):
    """Draws a realistic tapered 3D muscle/cloth limb cylinder with shadow shading."""
    x1, y1 = p1
    x2, y2 = p2
    dx, dy = x2 - x1, y2 - y1
    dist = max(1.0, math.hypot(dx, dy))
    nx, ny = -dy / dist, dx / dist

    # Shadowed full polygon
    pts_dark = [
        (x1 - nx * r1, y1 - ny * r1),
        (x1 + nx * r1, y1 + ny * r1),
        (x2 + nx * r2, y2 + ny * r2),
        (x2 - nx * r2, y2 - ny * r2),
    ]
    pygame.draw.polygon(surf, col_dark, pts_dark)

    # Lit highlight half-cylinder
    pts_lit = [
        (x1 - nx * r1, y1 - ny * r1),
        (x1 + nx * (r1 * 0.25), y1 + ny * (r1 * 0.25)),
        (x2 + nx * (r2 * 0.25), y2 + ny * (r2 * 0.25)),
        (x2 - nx * r2, y2 - ny * r2),
    ]
    pygame.draw.polygon(surf, col_main, pts_lit)
    pygame.draw.circle(surf, col_main, (int(x1), int(y1)), int(r1))
    pygame.draw.circle(surf, col_main, (int(x2), int(y2)), int(r2))

def draw_realistic_human_fighter(surf, f, t_now):
    proj_ground = project_3d(f["x"], 0.0, f["z"])
    proj_body = project_3d(f["x"], f["y"], f["z"])
    if not proj_ground or not proj_body:
        return

    gx, gy, g_sc = proj_ground
    bx, by, sc = proj_body

    # 1. Soft Ambient Occlusion Ground Shadow
    sh_factor = max(0.32, 1.0 - f["y"] / 260.0)
    sh_w = max(18, int(104 * g_sc * sh_factor))
    sh_h = max(7, int(30 * g_sc * sh_factor))
    sh_surf = pygame.Surface((sh_w, sh_h), pygame.SRCALPHA)
    pygame.draw.ellipse(sh_surf, (10, 12, 16, 150), (0, 0, sh_w, sh_h))
    pygame.draw.ellipse(sh_surf, (10, 12, 16, 95), (sh_w // 6, sh_h // 6, (sh_w * 2) // 3, (sh_h * 2) // 3))
    surf.blit(sh_surf, (gx - sh_w // 2, gy - sh_h // 2))

    # Proportional Human Anatomy Scale (7.5 heads tall)
    m = f["scale"]
    h = max(36, int(162 * sc * m))
    w = max(16, int(56 * sc * m))
    facing = 1 if f["facing"] >= 0 else -1

    # Biomechanical Animation Angles
    breath = math.sin(t_now * 4.5 + f["x"] * 0.02) * 2.5 * sc
    stride = math.sin(f["walk_phase"]) if f["moving"] else 0.0
    in_air = f["y"] > 4.0

    # 3-Point Realistic Material Colors
    hurt = f["hurt_timer"] > 0
    gi_main = (255, 240, 240) if hurt else f["color"]
    gi_dark = clamp_c(gi_main[0] * 0.54, gi_main[1] * 0.54, gi_main[2] * 0.54)
    gi_rim = clamp_c(gi_main[0] * 1.28 + 30, gi_main[1] * 1.28 + 30, gi_main[2] * 1.28 + 30)

    skin_lit = (242, 198, 164) if not hurt else (255, 215, 215)
    skin_mid = (212, 164, 130) if not hurt else (245, 185, 185)
    skin_dark = (158, 114, 86)

    # Joint Coordinates
    hip_x = bx - facing * int(w * 0.04)
    hip_y = by - int(h * 0.44)
    sh_x = bx + facing * int(w * 0.06)
    sh_y = by - int(h * 0.77 - breath)
    neck_y = by - int(h * 0.82 - breath)
    head_x = sh_x + facing * int(w * 0.06)
    head_y = by - int(h * 0.91 - breath)

    # --- A. BACK LEG (Thigh -> Knee -> Shin -> Boot) ---
    thigh_r = max(4, int(w * 0.17))
    calf_r = max(3, int(w * 0.13))
    b_hip = (hip_x - facing * int(w * 0.10), hip_y)
    if in_air:
        b_knee = (b_hip[0] - facing * int(w * 0.15), hip_y + int(h * 0.14))
        b_ankle = (b_knee[0] - facing * int(w * 0.12), hip_y + int(h * 0.30))
    else:
        b_knee = (b_hip[0] - int(stride * w * 0.24), hip_y + int(h * 0.21))
        b_ankle = (b_hip[0] - int(stride * w * 0.36) - facing * int(w * 0.08), by - max(3, int(4 * sc)))
    draw_limb_segment(surf, b_hip, b_knee, thigh_r, calf_r, gi_dark, clamp_c(*[c * 0.75 for c in gi_dark]))
    draw_limb_segment(surf, b_knee, b_ankle, calf_r, max(2, int(calf_r * 0.8)), gi_dark, clamp_c(*[c * 0.75 for c in gi_dark]))
    pygame.draw.ellipse(surf, (28, 30, 36), (b_ankle[0] - int(w * 0.12), b_ankle[1] - int(3 * sc), int(w * 0.28), max(4, int(8 * sc))))

    # --- B. BACK ARM (Shaded Rear Guard) ---
    bicep_r = max(3, int(w * 0.13))
    wrist_r = max(2, int(w * 0.10))
    b_sh = (sh_x - facing * int(w * 0.18), sh_y + int(2 * sc))
    b_elbow = (b_sh[0] - facing * int(w * 0.10), sh_y + int(h * 0.15))
    b_hand = (b_sh[0] + facing * int(w * 0.24), sh_y + int(h * 0.06))
    draw_limb_segment(surf, b_sh, b_elbow, bicep_r, wrist_r, skin_mid, skin_dark)
    draw_limb_segment(surf, b_elbow, b_hand, wrist_r, max(2, int(wrist_r * 0.85)), skin_mid, skin_dark)
    pygame.draw.circle(surf, (215, 215, 222), b_hand, max(3, int(w * 0.12)))

    # --- C. FRONT LEG (Lit Lead Stance Leg) ---
    f_hip = (hip_x + facing * int(w * 0.10), hip_y)
    if in_air:
        f_knee = (f_hip[0] + facing * int(w * 0.26), hip_y + int(h * 0.10))
        f_ankle = (f_knee[0] + facing * int(w * 0.04), hip_y + int(h * 0.28))
    else:
        f_knee = (f_hip[0] + facing * int(w * 0.16) + int(stride * w * 0.24), hip_y + int(h * 0.20))
        f_ankle = (f_hip[0] + facing * int(w * 0.20) + int(stride * w * 0.36), by - max(3, int(4 * sc)))
    draw_limb_segment(surf, f_hip, f_knee, thigh_r, calf_r, gi_main, gi_dark)
    draw_limb_segment(surf, f_knee, f_ankle, calf_r, max(2, int(calf_r * 0.8)), gi_main, gi_dark)
    pygame.draw.ellipse(surf, (38, 42, 50), (f_ankle[0] - int(w * 0.10), f_ankle[1] - int(3 * sc), int(w * 0.30), max(4, int(8 * sc))))

    # --- D. SCULPTED 3D TORSO & MARTIAL ARTS GI / ARMOR ---
    torso_top_w = int(w * 0.72)
    torso_bot_w = int(w * 0.54)
    torso_pts = [
        (sh_x - torso_top_w // 2, sh_y),
        (sh_x + torso_top_w // 2, sh_y),
        (hip_x + torso_bot_w // 2, hip_y + int(4 * sc)),
        (hip_x - torso_bot_w // 2, hip_y + int(4 * sc)),
    ]
    pygame.draw.polygon(surf, gi_dark, torso_pts)

    # Lit front chest half + rim light edge
    lit_torso_pts = [
        (sh_x - torso_top_w // 2, sh_y),
        (sh_x + int(torso_top_w * 0.18), sh_y),
        (hip_x + int(torso_bot_w * 0.18), hip_y + int(4 * sc)),
        (hip_x - torso_bot_w // 2, hip_y + int(4 * sc)),
    ]
    pygame.draw.polygon(surf, gi_main, lit_torso_pts)
    pygame.draw.line(surf, gi_rim, torso_pts[0], torso_pts[3], max(1, int(2 * sc)))

    # V-Neck Collar & Muscular Chest/Pec Line
    collar_x = sh_x + facing * int(w * 0.10)
    pygame.draw.polygon(surf, skin_lit, [(sh_x - int(w * 0.12), sh_y), (sh_x + int(w * 0.18), sh_y), (collar_x, sh_y + int(h * 0.13))])
    pygame.draw.line(surf, gi_rim, (sh_x - int(w * 0.12), sh_y), (collar_x, sh_y + int(h * 0.13)), max(1, int(2 * sc)))
    pygame.draw.line(surf, gi_rim, (sh_x + int(w * 0.18), sh_y), (collar_x, sh_y + int(h * 0.13)), max(1, int(2 * sc)))

    # Black Belt + Dynamic Flowing Sash Tails
    belt_y = hip_y - int(2 * sc)
    pygame.draw.rect(surf, (24, 26, 32), (hip_x - torso_bot_w // 2 - 1, belt_y, torso_bot_w + 2, max(4, int(8 * sc))), border_radius=2)
    tail_sway = math.sin(t_now * 7 + f["walk_phase"]) * 8 * sc
    tail_x = hip_x - facing * int(w * 0.12)
    pygame.draw.line(surf, (24, 26, 32), (tail_x, belt_y + 4), (tail_x - facing * int(w * 0.14) + tail_sway, belt_y + int(h * 0.16)), max(2, int(4 * sc)))

    # --- E. REALISTIC HUMAN HEAD, HAIR, JAW & EYES ---
    pygame.draw.rect(surf, skin_mid, (head_x - int(w * 0.09), neck_y, int(w * 0.18), int(h * 0.08)))
    head_rx = max(5, int(w * 0.21))
    head_ry = max(6, int(w * 0.25))
    # Shadowed cranium + lit face oval
    pygame.draw.ellipse(surf, skin_dark, (head_x - head_rx, head_y - head_ry, head_rx * 2, head_ry * 2))
    pygame.draw.ellipse(surf, skin_lit, (head_x - head_rx + (0 if facing > 0 else 2), head_y - head_ry + 1, int(head_rx * 1.85), int(head_ry * 1.88)))

    # Sculpted Hair & Flowing Martial Arts Headband
    pygame.draw.arc(surf, (26, 24, 28), (head_x - head_rx - 1, head_y - head_ry - 2, head_rx * 2 + 2, head_ry * 2), 0.15, 2.95, max(3, int(6 * sc)))
    hb_y = head_y - int(head_ry * 0.35)
    pygame.draw.line(surf, f["accent"], (head_x - head_rx, hb_y), (head_x + head_rx, hb_y), max(2, int(4 * sc)))
    # Trailing headband ribbons behind head
    rib_x = head_x - facing * head_rx
    pygame.draw.line(surf, f["accent"], (rib_x, hb_y), (rib_x - facing * int(w * 0.34), hb_y + int(6 * sc) + tail_sway), max(2, int(3 * sc)))

    # Determined Brow & Eye
    eye_x = head_x + facing * int(head_rx * 0.42)
    eye_y = head_y - int(head_ry * 0.08)
    pygame.draw.circle(surf, (250, 250, 255), (eye_x, eye_y), max(1, int(2.5 * sc)))
    pygame.draw.circle(surf, (20, 24, 32), (eye_x + facing, eye_y), max(1, int(1.5 * sc)))

    # --- F. LEAD STRIKING ARM (Shoulder -> Elbow -> Hand Wrap -> Energy Shockwave) ---
    punch_ext = 0.0
    if f["attack_timer"] > 0:
        prog = math.sin((1.0 - f["attack_timer"] / f["attack_dur"]) * math.pi)
        reach = 1.48 if f["attack_kind"] == "heavy" else 1.08
        punch_ext = w * reach * prog

    f_sh = (sh_x + facing * int(w * 0.16), sh_y + int(3 * sc))
    if punch_ext > 4:
        f_hand = (f_sh[0] + facing * int(w * 0.35 + punch_ext), sh_y + int(h * 0.02))
        f_elbow = ((f_sh[0] + f_hand[0]) // 2, (f_sh[1] + f_hand[1]) // 2 + int(4 * sc))
    elif f["blocking"]:
        f_elbow = (f_sh[0] + facing * int(w * 0.14), sh_y + int(h * 0.14))
        f_hand = (f_sh[0] + facing * int(w * 0.24), sh_y - int(h * 0.04))
    else:
        f_elbow = (f_sh[0] - facing * int(w * 0.06), sh_y + int(h * 0.17))
        f_hand = (f_sh[0] + facing * int(w * 0.26), sh_y + int(h * 0.11))

    draw_limb_segment(surf, f_sh, f_elbow, bicep_r, wrist_r, skin_lit, skin_mid)
    draw_limb_segment(surf, f_elbow, f_hand, wrist_r, max(2, int(wrist_r * 0.85)), skin_lit, skin_mid)

    # Wrapped Martial Arts Fist
    glove_r = max(3, int(w * 0.14))
    pygame.draw.circle(surf, (235, 238, 245), f_hand, glove_r)
    pygame.draw.circle(surf, f["accent"], f_hand, glove_r, max(1, int(2 * sc)))

    if punch_ext > w * 0.42:
        trail_col = (255, 200, 75) if f["attack_kind"] == "heavy" else (95, 245, 255)
        pygame.draw.circle(surf, trail_col, (f_hand[0] + facing * glove_r, f_hand[1]), int(glove_r * 1.5), 2)

    # --- G. TRANSLUCENT AETHER GUARD SHIELD ---
    if f["blocking"]:
        sh_rad = max(16, int(h * 0.56))
        shield_surf = pygame.Surface((sh_rad * 2, sh_rad * 2), pygame.SRCALPHA)
        pygame.draw.circle(shield_surf, (80, 225, 255, 52), (sh_rad, sh_rad), sh_rad)
        pygame.draw.circle(shield_surf, (190, 250, 255, 185), (sh_rad, sh_rad), sh_rad, 3)
        surf.blit(shield_surf, (bx - sh_rad, by - h // 2 - sh_rad))

    # --- H. PARRY STUN HALO ---
    if f["stun_timer"] > 0:
        for i in range(3):
            ang = t_now * 6 + i * 2.09
            sx = head_x + int(math.cos(ang) * head_rx * 1.5)
            sy = head_y - head_ry - 8 + int(math.sin(ang) * 4)
            pygame.draw.circle(surf, (255, 235, 85), (sx, sy), 3)

# --- 4. 100-LEVEL TOURNAMENT PROGRESSION ---
TITLES = ["Contender", "Brawler", "Striker", "Vanguard", "Gladiator", "Shadow Monk", "Iron Warden", "Storm Blade", "Astral Lord", "Sovereign"]

def create_level(lvl):
    lvl = max(1, min(100, lvl))
    arena_idx = ((lvl - 1) // 10) % len(ARENAS)
    is_titan = (lvl % 10 == 0)
    is_miniboss = (lvl % 5 == 0) and not is_titan

    tier = (lvl - 1) // 10
    rank_name = TITLES[tier]
    if is_titan:
        opp_name = f"TITAN {rank_name.upper()} (LVL {lvl})"
        opp_col = (182, 46, 68)
        opp_acc = (255, 215, 75)
        opp_scale = 1.22
    elif is_miniboss:
        opp_name = f"ELITE {rank_name.upper()} (LVL {lvl})"
        opp_col = (122, 58, 178)
        opp_acc = (255, 110, 220)
        opp_scale = 1.11
    else:
        opp_name = f"{rank_name} #{lvl}"
        rng = random.Random(lvl * 31)
        opp_col = (rng.randint(65, 195), rng.randint(55, 165), rng.randint(75, 205))
        opp_acc = (255, 85, 85)
        opp_scale = 1.0

    opp_max_hp = 90 + lvl * 6 + (80 if is_titan else 35 if is_miniboss else 0)
    opp_dmg_mult = 0.85 + lvl * 0.014

    player = {
        "x": -180.0,
        "y": 0.0,
        "z": 40.0,
        "vy": 0.0,
        "facing": 1,
        "hp": 150.0,
        "max_hp": 150.0,
        "stamina": 100.0,
        "color": (48, 118, 205),
        "accent": (85, 235, 255),
        "scale": 1.0,
        "moving": False,
        "walk_phase": 0.0,
        "blocking": False,
        "block_start": 0.0,
        "attack_timer": 0.0,
        "attack_dur": 0.22,
        "attack_kind": "jab",
        "hit_done": False,
        "hurt_timer": 0.0,
        "stun_timer": 0.0,
        "combo": 0,
    }

    enemy = {
        "name": opp_name,
        "x": 180.0,
        "y": 0.0,
        "z": 40.0,
        "vy": 0.0,
        "facing": -1,
        "hp": float(opp_max_hp),
        "max_hp": float(opp_max_hp),
        "dmg_mult": opp_dmg_mult,
        "speed": 175.0 + min(145.0, lvl * 1.4),
        "ai_cd": 0.6,
        "color": opp_col,
        "accent": opp_acc,
        "scale": opp_scale,
        "moving": False,
        "walk_phase": 0.0,
        "blocking": False,
        "attack_timer": 0.0,
        "attack_dur": 0.26,
        "attack_kind": "jab",
        "hit_done": False,
        "hurt_timer": 0.0,
        "stun_timer": 0.0,
    }

    return arena_idx, player, enemy

current_level = 1
status = "menu"  # menu, fighting, round_win, champion, defeated
arena_idx, player, enemy = create_level(current_level)
particles = []
shake = 0.0
hit_stop = 0.0
banner_timer = 2.0

def spawn_sparks(x, y, z, col, count=16):
    proj = project_3d(x, y + 75, z)
    if not proj:
        return
    sx, sy, _ = proj
    for _ in range(count):
        ang = random.uniform(0, math.tau)
        spd = random.uniform(90, 290)
        particles.append({"x": float(sx), "y": float(sy), "vx": math.cos(ang) * spd, "vy": math.sin(ang) * spd - 70, "life": random.uniform(0.25, 0.55), "col": col})

def start_attack(fighter, kind):
    if fighter["attack_timer"] > 0 or fighter["stun_timer"] > 0 or fighter["blocking"]:
        return
    if kind == "heavy":
        if fighter == player and player["stamina"] < 25:
            return
        if fighter == player:
            player["stamina"] -= 25
        fighter["attack_dur"] = 0.34
        fighter["attack_timer"] = 0.34
        fighter["attack_kind"] = "heavy"
        SND_HEAVY.play()
    else:
        fighter["attack_dur"] = 0.20
        fighter["attack_timer"] = 0.20
        fighter["attack_kind"] = "jab"
        SND_JAB.play()
    fighter["hit_done"] = False

# --- 5. MAIN 60 FPS GAME LOOP ---
running = True
while running:
    dt = min(0.05, clock.tick(60) / 1000.0)
    t_now = pygame.time.get_ticks() / 1000.0

    for event in pygame.event.get():
        if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
            running = False
        elif event.type == pygame.KEYDOWN:
            if status == "menu" and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                status = "fighting"
                banner_timer = 2.0
            elif status == "round_win" and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                current_level += 1
                arena_idx, player, enemy = create_level(current_level)
                status = "fighting"
                banner_timer = 2.0
            elif status in ("defeated", "champion") and event.key == pygame.K_r:
                if status == "champion":
                    current_level = 1
                arena_idx, player, enemy = create_level(current_level)
                status = "fighting"
                banner_timer = 2.0
            elif status == "fighting":
                if event.key == pygame.K_j:
                    start_attack(player, "jab")
                elif event.key == pygame.K_k:
                    start_attack(player, "heavy")
                elif event.key == pygame.K_SPACE and player["y"] == 0 and player["stun_timer"] <= 0:
                    player["vy"] = 480.0
                elif event.key == pygame.K_n and current_level < 100:
                    current_level = min(100, current_level + 10)
                    arena_idx, player, enemy = create_level(current_level)
                    banner_timer = 2.0
        elif event.type == pygame.MOUSEBUTTONDOWN and status == "fighting":
            if event.button == 1:
                start_attack(player, "jab")
            elif event.button == 3:
                start_attack(player, "heavy")

    # --- UPDATE ---
    shake = max(0.0, shake - dt)
    banner_timer = max(0.0, banner_timer - dt)

    if hit_stop > 0:
        hit_stop -= dt
    elif status == "fighting":
        keys = pygame.key.get_pressed()

        player["hurt_timer"] = max(0.0, player["hurt_timer"] - dt)
        player["stun_timer"] = max(0.0, player["stun_timer"] - dt)
        player["attack_timer"] = max(0.0, player["attack_timer"] - dt)
        player["stamina"] = min(100.0, player["stamina"] + 18.0 * dt)

        want_block = (keys[pygame.K_l] or keys[pygame.K_LSHIFT]) and player["attack_timer"] <= 0 and player["stun_timer"] <= 0
        if want_block and not player["blocking"]:
            player["block_start"] = t_now
        player["blocking"] = want_block

        player["moving"] = False
        if player["stun_timer"] <= 0 and not player["blocking"]:
            mx = (keys[pygame.K_d] or keys[pygame.K_RIGHT]) - (keys[pygame.K_a] or keys[pygame.K_LEFT])
            mz = (keys[pygame.K_w] or keys[pygame.K_UP]) - (keys[pygame.K_s] or keys[pygame.K_DOWN])
            if mx != 0 or mz != 0:
                norm = math.hypot(mx, mz)
                player["x"] += (mx / norm) * 265.0 * dt
                player["z"] += (mz / norm) * 210.0 * dt
                player["moving"] = True
                player["walk_phase"] += 12.0 * dt

        player["y"] += player["vy"] * dt
        if player["y"] > 0:
            player["vy"] -= 1250.0 * dt
        else:
            if player["vy"] < -200:
                spawn_sparks(player["x"], 0, player["z"], (210, 205, 195), 8)
            player["y"] = 0.0
            player["vy"] = 0.0

        player["x"] = max(-360.0, min(360.0, player["x"]))
        player["z"] = max(-110.0, min(260.0, player["z"]))
        player["facing"] = 1 if enemy["x"] >= player["x"] else -1

        # --- ENEMY AI ---
        enemy["hurt_timer"] = max(0.0, enemy["hurt_timer"] - dt)
        enemy["stun_timer"] = max(0.0, enemy["stun_timer"] - dt)
        enemy["attack_timer"] = max(0.0, enemy["attack_timer"] - dt)
        enemy["ai_cd"] = max(0.0, enemy["ai_cd"] - dt)
        enemy["facing"] = 1 if player["x"] >= enemy["x"] else -1
        enemy["moving"] = False

        enemy["y"] += enemy["vy"] * dt
        if enemy["y"] > 0:
            enemy["vy"] -= 1250.0 * dt
        else:
            enemy["y"] = 0.0
            enemy["vy"] = 0.0

        if enemy["stun_timer"] <= 0:
            dx = player["x"] - enemy["x"]
            dz = player["z"] - enemy["z"]
            dist_3d = math.hypot(dx, dz)

            if player["attack_timer"] > 0.12 and dist_3d < 120 and enemy["attack_timer"] <= 0:
                if random.random() < min(0.55, 0.12 + current_level * 0.004):
                    enemy["blocking"] = True
            else:
                enemy["blocking"] = False

            if not enemy["blocking"] and enemy["attack_timer"] <= 0:
                if dist_3d > 92:
                    enemy["x"] += (dx / dist_3d) * enemy["speed"] * dt
                    enemy["z"] += (dz / dist_3d) * (enemy["speed"] * 0.8) * dt
                    enemy["moving"] = True
                    enemy["walk_phase"] += 11.0 * dt
                elif enemy["ai_cd"] <= 0:
                    kind = "heavy" if (player["blocking"] or random.random() < 0.32) else "jab"
                    start_attack(enemy, kind)
                    enemy["ai_cd"] = max(0.32, 1.05 - current_level * 0.006)

        enemy["x"] = max(-360.0, min(360.0, enemy["x"]))
        enemy["z"] = max(-110.0, min(260.0, enemy["z"]))

        # --- 3D HIT DETECTION ---
        for attacker, defender in [(player, enemy), (enemy, player)]:
            if attacker["attack_timer"] > 0 and not attacker["hit_done"]:
                elapsed = attacker["attack_dur"] - attacker["attack_timer"]
                if elapsed >= attacker["attack_dur"] * 0.45:
                    attacker["hit_done"] = True
                    reach_x = 128.0 if attacker["attack_kind"] == "heavy" else 104.0
                    in_front = (defender["x"] - attacker["x"]) * attacker["facing"] > -15
                    if in_front and abs(defender["x"] - attacker["x"]) < reach_x and abs(defender["z"] - attacker["z"]) < 58 and abs(defender["y"] - attacker["y"]) < 75:
                        base_dmg = 24.0 if attacker["attack_kind"] == "heavy" else 12.0
                        if attacker == enemy:
                            base_dmg *= enemy["dmg_mult"]
                        else:
                            player["combo"] += 1
                            base_dmg += min(10.0, player["combo"] * 1.5)

                        if defender["blocking"] and attacker["attack_kind"] == "jab":
                            if defender == player and (t_now - player["block_start"]) < 0.22:
                                attacker["stun_timer"] = 1.35
                                SND_PARRY.play()
                                spawn_sparks(defender["x"], defender["y"], defender["z"], (90, 245, 255), 22)
                            else:
                                defender["hp"] -= base_dmg * 0.15
                                defender["x"] += attacker["facing"] * 28.0
                                SND_BLOCK.play()
                                spawn_sparks(defender["x"], defender["y"], defender["z"], (160, 230, 255), 10)
                        else:
                            defender["blocking"] = False
                            defender["hp"] -= base_dmg
                            defender["hurt_timer"] = 0.18
                            defender["x"] += attacker["facing"] * (65.0 if attacker["attack_kind"] == "heavy" else 34.0)
                            if attacker["attack_kind"] == "heavy":
                                defender["vy"] = 240.0
                            if attacker == enemy:
                                player["combo"] = 0
                            shake = 0.15
                            hit_stop = 0.045
                            SND_HEAVY.play()
                            spawn_sparks(defender["x"], defender["y"], defender["z"], (255, 200, 75), 20)

        if enemy["hp"] <= 0:
            enemy["hp"] = 0
            SND_KO.play()
            spawn_sparks(enemy["x"], enemy["y"], enemy["z"], (255, 225, 90), 35)
            status = "champion" if current_level >= 100 else "round_win"
        elif player["hp"] <= 0:
            player["hp"] = 0
            SND_KO.play()
            status = "defeated"

    for p in particles[:]:
        p["x"] += p["vx"] * dt
        p["y"] += p["vy"] * dt
        p["vy"] += 380.0 * dt
        p["life"] -= dt
        if p["life"] <= 0:
            particles.remove(p)

    # --- 6. RENDER REALISTIC 3D ARENA, BRAZIER FLAMES & HUMAN FIGHTERS ---
    sx_off = random.randint(-6, 6) if shake > 0 else 0
    sy_off = random.randint(-6, 6) if shake > 0 else 0

    screen.blit(BACKDROPS[arena_idx], (sx_off, sy_off))

    # Animated Brazier Fire Glows on Temple Columns
    fire_col = ARENAS[arena_idx]["fire"]
    for side in (-1, 1):
        fx = HALF_W + side * 395 + sx_off
        fy = HALF_H - 48 - 102 + sy_off
        flicker = math.sin(t_now * 16 + side) * 3
        pygame.draw.circle(screen, fire_col, (fx, int(fy + flicker)), 9)
        pygame.draw.circle(screen, (255, 245, 190), (fx, int(fy + flicker)), 4)

    # Painter's Algorithm: draw fighter further back in Z first
    for f in sorted([player, enemy], key=lambda item: item["z"], reverse=True):
        draw_realistic_human_fighter(screen, f, t_now)

    for p in particles:
        pygame.draw.circle(screen, p["col"], (int(p["x"] + sx_off), int(p["y"] + sy_off)), 4)

    # --- 7. HUD ---
    pygame.draw.rect(screen, (18, 20, 28), (22, 18, 344, 26), border_radius=5)
    pygame.draw.rect(screen, (55, 195, 245), (24, 20, int(340 * (player["hp"] / player["max_hp"])), 22), border_radius=4)
    screen.blit(font_sm.render(f"CHALLENGER  {int(player['hp'])}/{int(player['max_hp'])}", True, (255, 255, 255)), (32, 22))

    pygame.draw.rect(screen, (18, 20, 28), (22, 48, 224, 14), border_radius=4)
    pygame.draw.rect(screen, (95, 235, 135), (24, 50, int(2.2 * player["stamina"]), 10), border_radius=3)

    pygame.draw.rect(screen, (18, 20, 28), (WIDTH - 366, 18, 344, 26), border_radius=5)
    e_w = int(340 * (enemy["hp"] / enemy["max_hp"]))
    pygame.draw.rect(screen, (235, 65, 85), (WIDTH - 24 - e_w, 20, e_w, 22), border_radius=4)
    e_lbl = font_sm.render(f"{enemy['name']}  {int(enemy['hp'])}", True, (255, 255, 255))
    screen.blit(e_lbl, (WIDTH - 32 - e_lbl.get_width(), 22))

    lvl_txt = font_md.render(f"LEVEL {current_level} / 100", True, (255, 225, 95))
    screen.blit(lvl_txt, (HALF_W - lvl_txt.get_width() // 2, 16))
    arena_txt = font_xs.render(ARENAS[arena_idx]["name"], True, (230, 235, 245))
    screen.blit(arena_txt, (HALF_W - arena_txt.get_width() // 2, 44))

    if player["combo"] >= 2:
        c_txt = font_md.render(f"{player['combo']} HIT COMBO!", True, (90, 245, 255))
        screen.blit(c_txt, (24, 72))

    ctrl = font_xs.render("WASD/Arrows: 3D Move | Space: Jump | J/Left-Click: Jab | K/Right-Click: Heavy | L/Shift: Block | N: +10 Levels", True, (235, 240, 245))
    screen.blit(ctrl, (HALF_W - ctrl.get_width() // 2, HEIGHT - 24))

    if banner_timer > 0 and status == "fighting":
        b = font_lg.render(f"LEVEL {current_level}: FIGHT!", True, (255, 225, 95))
        screen.blit(b, (HALF_W - b.get_width() // 2, HALF_H - 95))

    # --- 8. OVERLAYS ---
    if status != "fighting":
        dim = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        dim.fill((8, 10, 18, 190))
        screen.blit(dim, (0, 0))

        if status == "menu":
            t1 = font_lg.render("AETHER ARENA 3D: 100 TRIALS", True, (90, 245, 255))
            t2 = font_md.render("Battle 100 Escalating Challengers, Mini-Bosses & Titans in 3D!", True, (245, 245, 245))
            t3 = font_md.render("J / Click: Fast Jab  |  K / Right-Click: Heavy Guard-Break  |  L / Shift: Parry", True, (255, 220, 95))
            t4 = font_md.render("Press ENTER to Step Into the Arena", True, (110, 255, 170))
            screen.blit(t1, (HALF_W - t1.get_width() // 2, HALF_H - 115))
            screen.blit(t2, (HALF_W - t2.get_width() // 2, HALF_H - 40))
            screen.blit(t3, (HALF_W - t3.get_width() // 2, HALF_H + 5))
            screen.blit(t4, (HALF_W - t4.get_width() // 2, HALF_H + 65))
        elif status == "round_win":
            t1 = font_lg.render(f"LEVEL {current_level} CLEARED — K.O.!", True, (100, 255, 165))
            t2 = font_md.render(f"Next Challenger: Level {current_level + 1} / 100", True, (245, 245, 245))
            t3 = font_md.render("Press ENTER or SPACE for Next Level", True, (255, 220, 95))
            screen.blit(t1, (HALF_W - t1.get_width() // 2, HALF_H - 75))
            screen.blit(t2, (HALF_W - t2.get_width() // 2, HALF_H - 5))
            screen.blit(t3, (HALF_W - t3.get_width() // 2, HALF_H + 50))
        elif status == "champion":
            t1 = font_lg.render("ALL 100 LEVELS CONQUERED!", True, (255, 225, 95))
            t2 = font_md.render("You are the Undisputed Grandmaster of Aether Arena 3D!", True, (245, 245, 245))
            t3 = font_md.render("Press R to Start a New 100-Level Run  |  ESC to Quit", True, (110, 255, 170))
            screen.blit(t1, (HALF_W - t1.get_width() // 2, HALF_H - 75))
            screen.blit(t2, (HALF_W - t2.get_width() // 2, HALF_H - 5))
            screen.blit(t3, (HALF_W - t3.get_width() // 2, HALF_H + 50))
        else:
            t1 = font_lg.render(f"DEFEATED ON LEVEL {current_level}", True, (255, 75, 90))
            t2 = font_md.render("Tip: Tap Block [L/Shift] right before impact to trigger a Golden Parry!", True, (245, 245, 245))
            t3 = font_md.render(f"Press R to Retry Level {current_level}  |  ESC to Quit", True, (255, 220, 95))
            screen.blit(t1, (HALF_W - t1.get_width() // 2, HALF_H - 75))
            screen.blit(t2, (HALF_W - t2.get_width() // 2, HALF_H - 5))
            screen.blit(t3, (HALF_W - t3.get_width() // 2, HALF_H + 50))

    pygame.display.flip()

pygame.quit()