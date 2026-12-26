"""
generate_pixel_assets.py
Generator aset pixel art prosedural (100% crisp nearest-neighbor PNG)
bergaya Stardew Valley dengan nuansa pedesaan & petani Indonesia (Nusantara).
Menyimpan aset identik ke folder Pygame (assets/) dan Godot (godot_kebun_rempah/assets/).
"""

import os
import pygame

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
pygame.init()

OUT_DIRS = [
    os.path.join(os.path.dirname(__file__), "assets"),
    os.path.join(os.path.dirname(__file__), "godot_kebun_rempah", "assets"),
]


def hex_rgba(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def make_surf(w, h):
    return pygame.Surface((w, h), pygame.SRCALPHA)


def draw_pattern(surf, pattern, palette, ox=0, oy=0):
    """Menggambar pola string ASCII pixel-by-pixel ke Surface."""
    for y, row in enumerate(pattern):
        for x, ch in enumerate(row):
            if ch in palette and palette[ch] is not None:
                surf.set_at((ox + x, oy + y), palette[ch])


def save_asset(name, surf):
    """Menyimpan Surface sebagai PNG ke semua folder target."""
    for d in OUT_DIRS:
        os.makedirs(d, exist_ok=True)
        pygame.image.save(surf, os.path.join(d, f"{name}.png"))


# =====================================================================
# 1. TILESET TANAH, RUMPUT, JALAN SETAPAK, DAN PAGAR BAMBU (16x16)
# =====================================================================
def gen_terrain_tiles():
    # Rumput padang desa tropis organik (tanpa pola kotak kaku!)
    g_base = hex_rgba("#60A343")
    g_mid = hex_rgba("#69AD49")
    g_dark = hex_rgba("#4E8E36")
    g_hi = hex_rgba("#7FC258")
    fl_w = hex_rgba("#FFF7DC")
    fl_y = hex_rgba("#FFD048")
    fl_p = hex_rgba("#FF9B85")

    for idx in range(3):
        s = make_surf(16, 16)
        s.fill(g_base)
        # Bercak rumput lembut (dithering organik, bukan checkerboard)
        patches = [
            (1, 2, 4, 3), (9, 6, 5, 3), (3, 10, 5, 4), (11, 12, 4, 3)
        ]
        for px, py, pw, ph in patches:
            ox = (px + idx * 5) % 13
            oy = (py + idx * 3) % 13
            pygame.draw.rect(s, g_mid, (ox, oy, pw, ph))
        # Helai rumput halus
        blades = [(2, 4), (7, 2), (12, 7), (4, 12), (10, 14), (14, 3)]
        for bx, by in blades:
            x = (bx + idx * 4) % 15
            y = (by + idx * 5) % 14 + 1
            s.set_at((x, y), g_dark)
            s.set_at((x, y - 1), g_hi)
            if x + 1 < 16:
                s.set_at((x + 1, y), g_dark)
        if idx == 2:
            for fx, fy, col in [(4, 5, fl_w), (12, 11, fl_y), (11, 3, fl_p)]:
                s.set_at((fx, fy), fl_y if col == fl_w else fl_w)
                for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    s.set_at((fx + dx, fy + dy), col)
        save_asset(f"grass_{idx}", s)

    # Lahan kebun organik ala Stardew Valley (tanah padang rumput keemasan-hijau TANPA garis grid kotak!)
    for idx in range(2):
        fg = make_surf(16, 16)
        fg.fill(hex_rgba("#92B854"))
        # Bercak tanah hangat & rumput halus menyatu (tanpa border kotak!)
        for px, py, col in [
            (2, 3, "#A2C462"), (3, 3, "#A2C462"), (10, 5, "#84AA48"),
            (6, 11, "#A2C462"), (12, 12, "#84AA48"), (4, 8, "#B4B864"),
            (13, 2, "#A2C462"), (8, 14, "#84AA48"),
        ]:
            x = (px + idx * 6) % 15
            y = (py + idx * 5) % 15
            fg.set_at((x, y), hex_rgba(col))
            if x + 1 < 16:
                fg.set_at((x + 1, y), hex_rgba(col))
        # Titik rumput mungil halus
        for bx, by in [(3, 5), (11, 10), (7, 3)]:
            x = (bx + idx * 4) % 15
            y = (by + idx * 3) % 14 + 1
            fg.set_at((x, y), hex_rgba("#72963C"))
            fg.set_at((x, y - 1), hex_rgba("#B6D470"))
        save_asset("tile_grass" if idx == 0 else "tile_grass_1", fg)

    # Tanah tercangkul kering (bedengan tanah gembur 3D pixel)
    sd = make_surf(16, 16)
    sd.fill(hex_rgba("#A86E3E"))
    # Border luar lembut
    pygame.draw.rect(sd, hex_rgba("#7C4C26"), (0, 0, 16, 16), 1)
    pygame.draw.rect(sd, hex_rgba("#C28652"), (1, 1, 14, 1))
    # 3 alur cangkul horizontal dengan highlight + shadow
    for row_y in (4, 8, 12):
        pygame.draw.line(sd, hex_rgba("#7D4D28"), (2, row_y), (13, row_y))
        pygame.draw.line(sd, hex_rgba("#C48A56"), (2, row_y - 1), (13, row_y - 1))
    # Bintik kerikil tanah
    for px, py, c in [(3, 2, "#8C5830"), (11, 5, "#D19A66"), (6, 9, "#8C5830"), (12, 13, "#6E4120")]:
        sd.set_at((px, py), hex_rgba(c))
    save_asset("soil_dry", sd)

    # Tanah tercangkul basah (coklat tua lembab + kilau air biru)
    sw = make_surf(16, 16)
    sw.fill(hex_rgba("#5C381E"))
    pygame.draw.rect(sw, hex_rgba("#3D2210"), (0, 0, 16, 16), 1)
    pygame.draw.rect(sw, hex_rgba("#704728"), (1, 1, 14, 1))
    for row_y in (4, 8, 12):
        pygame.draw.line(sw, hex_rgba("#3A200F"), (2, row_y), (13, row_y))
        pygame.draw.line(sw, hex_rgba("#734A2A"), (2, row_y - 1), (13, row_y - 1))
    # Kilau titik lembab/air
    for px, py in [(4, 3), (10, 7), (6, 11), (12, 3)]:
        sw.set_at((px, py), hex_rgba("#78BFE0"))
        sw.set_at((px + 1, py), hex_rgba("#4C8CAE"))
    save_asset("soil_wet", sw)

    # Tanah tercangkul seamless (untuk auto-tiling antar petak bersebelahan)
    sdf = make_surf(16, 16)
    sdf.fill(hex_rgba("#A86E3E"))
    for row_y in (4, 9, 14):
        pygame.draw.line(sdf, hex_rgba("#8A562E"), (0, row_y), (15, row_y))
        pygame.draw.line(sdf, hex_rgba("#BE834E"), (0, row_y - 1), (15, row_y - 1))
    for px, py, c in [(3, 2, "#8C5830"), (11, 6, "#D19A66"), (6, 11, "#8C5830"), (13, 12, "#7C4C26")]:
        sdf.set_at((px, py), hex_rgba(c))
    save_asset("soil_dry_fill", sdf)

    swf = make_surf(16, 16)
    swf.fill(hex_rgba("#5C381E"))
    for row_y in (4, 9, 14):
        pygame.draw.line(swf, hex_rgba("#422512"), (0, row_y), (15, row_y))
        pygame.draw.line(swf, hex_rgba("#6E4526"), (0, row_y - 1), (15, row_y - 1))
    for px, py in [(4, 3), (11, 7), (6, 12), (13, 3)]:
        swf.set_at((px, py), hex_rgba("#78BFE0"))
        swf.set_at((px + 1, py), hex_rgba("#4C8CAE"))
    save_asset("soil_wet_fill", swf)

    # Air kolam/sungai desa beranimasi (2 frame)
    for fi in (0, 1):
        wt = make_surf(16, 16)
        wt.fill(hex_rgba("#2F86B8"))
        # Gelombang lembut
        shift = fi * 4
        for rx, ry in [(2, 3), (9, 7), (4, 12), (12, 14)]:
            x0 = (rx + shift) % 14
            pygame.draw.line(wt, hex_rgba("#6BC4EA"), (x0, ry), (min(15, x0 + 3), ry))
            pygame.draw.line(wt, hex_rgba("#236B96"), (x0, ry + 1 if ry < 15 else 15), (min(15, x0 + 2), ry + 1 if ry < 15 else 15))
        save_asset(f"water_{fi}", wt)

    # Jembatan kayu bambu di atas sungai/kolam (16x16)
    br = make_surf(16, 16)
    br.fill(hex_rgba("#4E2E14"))
    for px in range(0, 16, 4):
        pygame.draw.rect(br, hex_rgba("#B57C44"), (px, 2, 3, 12))
        pygame.draw.line(br, hex_rgba("#D69D62"), (px, 2), (px + 2, 2))
        pygame.draw.line(br, hex_rgba("#7E4F26"), (px, 13), (px + 2, 13))
    pygame.draw.line(br, hex_rgba("#5E3818"), (0, 1), (15, 1), 2)
    pygame.draw.line(br, hex_rgba("#5E3818"), (0, 14), (15, 14), 2)
    save_asset("bridge_h", br)

    # Batu kali berlumut (16x16)
    rk = make_surf(16, 16)
    pygame.draw.ellipse(rk, hex_rgba("#000000", 55), (2, 10, 12, 5))
    pygame.draw.ellipse(rk, hex_rgba("#3E444C"), (2, 5, 12, 8))
    pygame.draw.ellipse(rk, hex_rgba("#7E8690"), (3, 6, 10, 6))
    pygame.draw.ellipse(rk, hex_rgba("#A8B0BA"), (4, 6, 6, 3))
    # Lumut hijau
    for mx, my in [(4, 7), (5, 7), (6, 8), (10, 8), (11, 8)]:
        rk.set_at((mx, my), hex_rgba("#529E38"))
    save_asset("rock_moss", rk)

    # Jalan setapak tanah desa organik (berpasir hangat + batu kerikil natural, bukan bata kaku!)
    pt = make_surf(16, 16)
    pt.fill(hex_rgba("#D6B27A"))
    for rx, ry, rw, rh, col in [
        (1, 2, 5, 4, "#C79F66"), (8, 1, 6, 4, "#E2C38E"),
        (3, 8, 6, 5, "#DFBE88"), (10, 9, 5, 4, "#C49C62"),
        (0, 13, 4, 3, "#C79F66"), (7, 6, 3, 2, "#B38A52"),
    ]:
        pygame.draw.rect(pt, hex_rgba(col), (rx, ry, rw, rh))
    for px, py, col in [(2, 4, "#A67C48"), (12, 3, "#F0D6A8"), (6, 12, "#A67C48"), (13, 13, "#9C7442"), (9, 7, "#F0D6A8")]:
        pt.set_at((px, py), hex_rgba(col))
    save_asset("path_tile", pt)

    # Pagar bambu Nusantara (horizontal & vertikal)
    fh = make_surf(16, 8)
    pygame.draw.rect(fh, hex_rgba("#5A3D1C"), (0, 1, 16, 6))
    pygame.draw.rect(fh, hex_rgba("#C29B4E"), (0, 2, 16, 4))
    pygame.draw.line(fh, hex_rgba("#DEC074"), (0, 2), (15, 2))
    pygame.draw.line(fh, hex_rgba("#8F6B2D"), (0, 5), (15, 5))
    # Ruas bambu + ikatan ijuk
    for rx in (4, 12):
        pygame.draw.line(fh, hex_rgba("#523618"), (rx, 1), (rx, 6))
        pygame.draw.line(fh, hex_rgba("#2E241C"), (rx + 1, 1), (rx + 1, 6))
    save_asset("fence_h", fh)

    fv = make_surf(8, 16)
    pygame.draw.rect(fv, hex_rgba("#5A3D1C"), (1, 0, 6, 16))
    pygame.draw.rect(fv, hex_rgba("#C29B4E"), (2, 0, 4, 16))
    pygame.draw.line(fv, hex_rgba("#DEC074"), (2, 0), (2, 15))
    pygame.draw.line(fv, hex_rgba("#8F6B2D"), (5, 0), (5, 15))
    for ry in (4, 12):
        pygame.draw.line(fv, hex_rgba("#523618"), (1, ry), (6, ry))
        pygame.draw.line(fv, hex_rgba("#2E241C"), (1, ry + 1), (6, ry + 1))
    save_asset("fence_v", fv)

    fc = make_surf(8, 8)
    pygame.draw.rect(fc, hex_rgba("#4A2F14"), (0, 0, 8, 8))
    pygame.draw.rect(fc, hex_rgba("#B38B40"), (1, 1, 6, 6))
    pygame.draw.rect(fc, hex_rgba("#E0C278"), (2, 1, 3, 2))
    pygame.draw.line(fc, hex_rgba("#2E241C"), (1, 4), (6, 4))
    save_asset("fence_post", fc)


# =====================================================================
# 2. KARAKTER PETANI INDONESIA ALA STARDEW VALLEY (16x24 PIXEL)
# =====================================================================
def gen_farmer_sprites():
    pal = {
        ".": None,
        "O": hex_rgba("#2B1B12"),  # Outline hangat
        "H": hex_rgba("#F2D27A"),  # Caping terang
        "h": hex_rgba("#D4A548"),  # Caping sedang
        "d": hex_rgba("#9E7128"),  # Caping gelap (anyaman)
        "K": hex_rgba("#241B17"),  # Rambut hitam
        "S": hex_rgba("#DDA06A"),  # Kulit sawo matang
        "s": hex_rgba("#B87A48"),  # Bayangan kulit
        "E": hex_rgba("#1B1410"),  # Mata
        "W": hex_rgba("#FFFFFF"),  # Kilau mata / kerah
        "B": hex_rgba("#4C7E5A"),  # Baju lurik desa hijau sage
        "b": hex_rgba("#386144"),  # Baju lurik gelap
        "L": hex_rgba("#669A72"),  # Baju lurik terang
        "R": hex_rgba("#C23A30"),  # Kain selendang / sabuk batik merah
        "r": hex_rgba("#8E251E"),  # Sabuk gelap
        "G": hex_rgba("#E8BE4C"),  # Motif emas sabuk
        "P": hex_rgba("#303642"),  # Celana komprang petani
        "p": hex_rgba("#1F242E"),  # Bayangan celana
        "F": hex_rgba("#7A4B2A"),  # Sandal / kaki
        "f": hex_rgba("#52311A"),  # Bayangan sandal
        "Z": hex_rgba("#000000", 70),  # Bayangan tanah
    }

    # --- HADAP DEPAN (DOWN) ---
    down_upper = [
        ".......OO.......",
        ".....OOHHOO.....",
        "....OHHhhHHO....",
        "..OOHhdHHdhHOO..",
        ".OHhHdhHHhdHhHO.",
        "OOddddddddddddOO",
        "...OKSSSSSSKO...",
        "...OSWEssEWSO...",
        "...OSSEssESSO...",
        "....OSSSSSSO....",
        ".....OssssO.....",
        "....OBBWBBBO....",
        "...OSBLLBLBSO...",
        "...OSBLbBLBSO...",
        "...OsbBbbBbsO...",
        "....ORRGGRRO....",
        "....OrRRRRrO....",
    ]
    down_legs = {
        0: [
            "....OPPppPPO....",
            "....OPPppPPO....",
            "....OpP..PpO....",
            "....OFF..FFO....",
            ".....Of..fO.....",
            "...ZZZZZZZZZZ...",
            ".....ZZZZZZ.....",
        ],
        1: [
            "....OPPppPPO....",
            "....OpPPPpPO....",
            "...OFF.OO.PpO...",
            "...OOf....FFO...",
            "..........OfO...",
            "...ZZZZZZZZZZ...",
            ".....ZZZZZZ.....",
        ],
        2: [
            "....OPPppPPO....",
            "....OPpPPPpO....",
            "....OpP.OO.FFO..",
            "....OFF....fOO..",
            "....OfO.........",
            "...ZZZZZZZZZZ...",
            ".....ZZZZZZ.....",
        ],
    }

    # --- HADAP BELAKANG (UP) ---
    up_upper = [
        ".......OO.......",
        ".....OOHHOO.....",
        "....OHHhhHHO....",
        "..OOHhdHHdhHOO..",
        ".OHhHdhHHhdHhHO.",
        "OOHhddddddddhHOO",
        "..OdKKKKKKKKdO..",
        "...OKKKKKKKKO...",
        "...OKKKKKKKKO...",
        "....OKKKKKKO....",
        ".....OBBBBO.....",
        "....OBBLLBBO....",
        "...OSBLbbLBSO...",
        "...OSBLbbLBSO...",
        "...OsbBBBBbsO...",
        "....ORRRRRRO....",
        "....OrRGGRrO....",
    ]

    # --- HADAP KANAN (RIGHT) ---
    right_upper = [
        ".......OO.......",
        ".....OOHHOO.....",
        "....OHHhhHHO....",
        "..OOHhdHHdhHOO..",
        ".OHhHdhHHhdHhHO.",
        "OOddddddddddddOO",
        "....OKKKSSSSO...",
        "....OKKSSWEsO...",
        "....OKKSSSEsO...",
        ".....OKSSSSO....",
        "......OsssO.....",
        ".....OBBLBBO....",
        ".....OBbLSBO....",
        ".....OBbLSbO....",
        ".....ObbSSbO....",
        ".....ORRGGRRO...",
        ".....OrRRRRrO...",
    ]
    right_legs = {
        0: [
            ".....OPPpPPO....",
            ".....OPPpPPO....",
            "......OPPppO....",
            "......OFFffO....",
            ".......OfO......",
            "....ZZZZZZZZ....",
            ".....ZZZZZZ.....",
        ],
        1: [
            ".....OPPpPPO....",
            "....OpP..PPpO...",
            "...OFF....PPpO..",
            "...OOf.....FFO..",
            "...........OfO..",
            "....ZZZZZZZZ....",
            ".....ZZZZZZ.....",
        ],
        2: [
            ".....OPPpPPO....",
            ".....OPp.PpO....",
            ".....OpP.PpO....",
            ".....OFF.FFO....",
            "......Of.ffO....",
            "....ZZZZZZZZ....",
            ".....ZZZZZZ.....",
        ],
    }

    for frame in (0, 1, 2):
        # Down
        s_down = make_surf(16, 24)
        draw_pattern(s_down, down_upper + down_legs[frame], pal)
        save_asset(f"farmer_down_{frame}", s_down)

        # Up
        s_up = make_surf(16, 24)
        draw_pattern(s_up, up_upper + down_legs[frame], pal)
        save_asset(f"farmer_up_{frame}", s_up)

        # Right & Left (flip horizontal)
        s_right = make_surf(16, 24)
        draw_pattern(s_right, right_upper + right_legs[frame], pal)
        save_asset(f"farmer_right_{frame}", s_right)

        s_left = pygame.transform.flip(s_right, True, False)
        save_asset(f"farmer_left_{frame}", s_left)


# =====================================================================
# 3. TANAMAN REMPAH NUSANTARA PIXEL ART (16x20 PIXEL)
# =====================================================================
def gen_crop_sprites():
    # Tahap 0: Benih / Kecambah baru ditanam
    s0 = make_surf(16, 20)
    pal0 = {
        ".": None,
        "O": hex_rgba("#3D2412"),
        "D": hex_rgba("#7C4E2A"),
        "S": hex_rgba("#E6CE8A"),
        "s": hex_rgba("#B89854"),
        "G": hex_rgba("#76C84D"),
        "g": hex_rgba("#4A9232"),
    }
    pat0 = [
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        ".......gG.......",
        "....Ss..g.......",
        "...ODDO....Ss...",
        "....OO....ODDO..",
        "......Ss...OO...",
        ".....ODDO.......",
        "......OO........",
        "................",
        "................",
        "................",
        "................",
    ]
    draw_pattern(s0, pat0, pal0)
    save_asset("crop_seed_0", s0)

    # --- JAHE (max_stage = 2): batang lancip + rimpang krem ---
    pal_jahe = {
        ".": None,
        "O": hex_rgba("#1E3818"),
        "L": hex_rgba("#8AE058"),
        "G": hex_rgba("#58B23A"),
        "g": hex_rgba("#3A7E28"),
        "J": hex_rgba("#F2DC96"),  # Rimpang jahe terang
        "j": hex_rgba("#CFA958"),  # Rimpang jahe sedang
        "d": hex_rgba("#8C682C"),  # Garis ruas rimpang
        "o": hex_rgba("#4A3214"),  # Outline rimpang
    }
    jahe_1 = [
        "................",
        "................",
        "................",
        "................",
        ".......O........",
        "......OLO.......",
        ".....OGLO.O.....",
        "....OgGLO.LO....",
        ".....OOgOGLO....",
        "......OgGgO.....",
        ".......OgO......",
        "......OgGgO.....",
        "......OgGgO.....",
        ".......OOO......",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    jahe_2 = [
        "......O...O.....",
        ".....OLO.OLO....",
        "...O.OGLOGLO.O..",
        "..OLOgGLgGLgOLO.",
        "..OGGgGggGgGGGO.",
        "...OOgGggGgGOO..",
        "....OgGggGgGO...",
        ".....OgGggGO....",
        "....OggGggGgO...",
        "....ooOOgOOoo...",
        "...oJJjooojJJo..",
        "..oJJJdJJJdJJjo.",
        "..oJjjJJJJJjjjo.",
        "..ojjdjJJjjdjjo.",
        "...oojjjjjjjoo..",
        "....ooooooooo...",
        "................",
        "................",
        "................",
        "................",
    ]
    for st, pat in [(1, jahe_1), (2, jahe_2)]:
        s = make_surf(16, 20)
        draw_pattern(s, pat, pal_jahe)
        save_asset(f"jahe_{st}", s)

    # --- KUNYIT (max_stage = 3): daun lebar melengkung + rimpang oranye emas ---
    pal_kunyit = {
        ".": None,
        "O": hex_rgba("#1B3618"),
        "L": hex_rgba("#7EE052"),
        "G": hex_rgba("#48A834"),
        "g": hex_rgba("#2E7322"),
        "K": hex_rgba("#FFB82E"),  # Kunyit terang
        "k": hex_rgba("#E68214"),  # Kunyit oranye
        "d": hex_rgba("#A84E0C"),  # Shading kunyit
        "o": hex_rgba("#4D2308"),
        "W": hex_rgba("#FFF2A8"),  # Pucuk bunga kunyit
    }
    kunyit_1 = [
        "................",
        "................",
        "................",
        "................",
        "................",
        ".....OO..OO.....",
        "....OLLO.LLO....",
        "....OGGLOGGO....",
        ".....OOgGOO.....",
        ".......OgO......",
        "......OgGgO.....",
        ".......OOO......",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    kunyit_2 = [
        "................",
        "....OO....OO....",
        "...OLLO..OLLO...",
        "..OLLGGOOGGLLO..",
        "..OGGggOOggGGO..",
        "...OOggOOggOO...",
        ".....OggggO.....",
        ".....OgGGgO.....",
        "......OgGgO.....",
        ".....OgGGgO.....",
        ".....OggggO.....",
        "......OOOO......",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    kunyit_3 = [
        "...OO..OO..OO...",
        "..OLLOOWWOOLLO..",
        ".OLLGGOLLOOGGLL.",
        ".OGGGGgGGgGGGGO.",
        ".OggGGgGGgGGggO.",
        "..OOggGggGggOO..",
        "....OgGggGgO....",
        ".....OgGGgO.....",
        "....OggGGggO....",
        "...oooOggOooo...",
        "..oKKkooooKKko..",
        ".oKKKdKKKKdKKko.",
        ".oKkKKKKKKKkkko.",
        "..okddkKKkddko..",
        "...oookkkkooo...",
        ".....oooooo.....",
        "................",
        "................",
        "................",
        "................",
    ]
    for st, pat in [(1, kunyit_1), (2, kunyit_2), (3, kunyit_3)]:
        s = make_surf(16, 20)
        draw_pattern(s, pat, pal_kunyit)
        save_asset(f"kunyit_{st}", s)

    # --- KOPI (max_stage = 4): perdu hijau tua + buah ceri kopi merah ---
    pal_kopi = {
        ".": None,
        "O": hex_rgba("#162E18"),
        "L": hex_rgba("#52B448"),
        "G": hex_rgba("#328232"),
        "g": hex_rgba("#1E5422"),
        "T": hex_rgba("#7A4D2B"),  # Batang kayu kopi
        "t": hex_rgba("#4E2E16"),
        "W": hex_rgba("#FFF9E6"),  # Bunga kopi putih
        "R": hex_rgba("#E03232"),  # Ceri kopi merah cerah
        "r": hex_rgba("#9E1C1C"),  # Ceri kopi marun
        "P": hex_rgba("#FF948A"),  # Highlight ceri kopi
    }
    kopi_1 = [
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "......OOOO......",
        ".....OLGGLO.....",
        ".....OgGGgO.....",
        "......OggO......",
        ".......Tt.......",
        ".......Tt.......",
        "......tTTt......",
        ".......tt.......",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    kopi_2 = [
        "................",
        "................",
        "................",
        ".....OOOOOO.....",
        "...OOLGGGGLLOO..",
        "..OLGGgGGgGGLO..",
        "..OGgGGGGGGgGO..",
        "...OggGGGGggO...",
        "....OOggggOO....",
        "......OTtO......",
        ".......Tt.......",
        ".......Tt.......",
        "......tTTt......",
        "......tttt......",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    kopi_3 = [
        "................",
        "....OOOOOOOO....",
        "..OOLGGWWGGLOO..",
        ".OLGGgGGGGgGGLO.",
        ".OGgWWGGGGgGGGO.",
        ".OGGGGGgGGWWgGO.",
        ".OggGGgGGGggGGO.",
        "..OgggGGGGgggO..",
        "...OOggggggOO...",
        "......OTtO......",
        "......OTtO......",
        "......OTtO......",
        ".....OtTTtO.....",
        "......tttt......",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    kopi_4 = [
        "....OOOOOOOO....",
        "..OOLGGGGGGLOO..",
        ".OLGGPRgGGLGGLO.",
        ".OGGgRrgGGPRgGO.",
        ".OGPRGGGGgRrgGO.",
        ".OgRrgGPRGGGGGO.",
        ".OggGGgRrGPRggO.",
        ".OgggGggGgRrgGO.",
        "..OOggggggggOO..",
        ".....OOggOO.....",
        "......OTtO......",
        "......OTtO......",
        "......OTtO......",
        ".....OtTTtO.....",
        ".....OttttO.....",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    for st, pat in [(1, kopi_1), (2, kopi_2), (3, kopi_3), (4, kopi_4)]:
        s = make_surf(16, 20)
        draw_pattern(s, pat, pal_kopi)
        save_asset(f"kopi_{st}", s)


# =====================================================================
# 4. BANGUNAN PEDESAAN INDONESIA (72x36 -> 2x = 144x72) & POHON PISANG
# =====================================================================
def gen_buildings_and_nature():
    # --- 1. RUMAH JOGLO / RUMAH KAMPUNG NUSANTARA (72x36) ---
    h = make_surf(72, 36)
    # Bayangan bawah
    pygame.draw.rect(h, hex_rgba("#000000", 65), (4, 32, 64, 4))
    # Dinding kayu/gedek krem hangat
    pygame.draw.rect(h, hex_rgba("#4A2E1A"), (6, 16, 60, 18))
    pygame.draw.rect(h, hex_rgba("#E4CCA0"), (7, 17, 58, 16))
    # Tekstur anyaman gedek/papan halus
    for y in range(18, 32, 2):
        pygame.draw.line(h, hex_rgba("#D4B888"), (7, y), (64, y))
    # Pondasi batu kali
    pygame.draw.rect(h, hex_rgba("#7C746A"), (6, 31, 60, 3))
    pygame.draw.line(h, hex_rgba("#9E968A"), (7, 31), (64, 31))
    # Pintu kayu jati + gagang
    pygame.draw.rect(h, hex_rgba("#3D2212"), (14, 19, 13, 14))
    pygame.draw.rect(h, hex_rgba("#8A5028"), (15, 20, 11, 13))
    pygame.draw.rect(h, hex_rgba("#6E3E1C"), (17, 22, 7, 4))
    pygame.draw.rect(h, hex_rgba("#6E3E1C"), (17, 27, 7, 4))
    h.set_at((24, 26), hex_rgba("#F2CA52"))
    # Jendela kayu berkisi (2 buah)
    for wx in (34, 49):
        pygame.draw.rect(h, hex_rgba("#3D2212"), (wx, 20, 11, 9))
        pygame.draw.rect(h, hex_rgba("#FFE596"), (wx + 1, 21, 9, 7))
        pygame.draw.line(h, hex_rgba("#6E3E1C"), (wx + 5, 21), (wx + 5, 27))
        pygame.draw.line(h, hex_rgba("#6E3E1C"), (wx + 1, 24), (wx + 9, 24))
    # Atap Limasan / Joglo genteng terakota berjenjang
    roof_pts = [(1, 17), (12, 8), (24, 2), (48, 2), (60, 8), (71, 17)]
    pygame.draw.polygon(h, hex_rgba("#4A1A10"), roof_pts)
    inner_pts = [(3, 16), (13, 9), (25, 3), (47, 3), (59, 9), (69, 16)]
    pygame.draw.polygon(h, hex_rgba("#C45136"), inner_pts)
    # Baris genteng terakota pixel tepat di dalam garis atap
    for ry, x1, x2 in [(6, 20, 51), (9, 14, 57), (12, 9, 62), (15, 5, 66)]:
        pygame.draw.line(h, hex_rgba("#943420"), (x1, ry), (x2, ry))
        for gx in range(x1 + 1, x2, 4):
            h.set_at((gx, ry - 1), hex_rgba("#DE6E50"))
    # Bubungan atap Joglo
    pygame.draw.rect(h, hex_rgba("#E8A44C"), (24, 1, 24, 2))
    # Lentera teras hangat
    pygame.draw.rect(h, hex_rgba("#3D2212"), (28, 20, 3, 4))
    h.set_at((29, 22), hex_rgba("#FFE875"))
    save_asset("house_joglo", h)

    # --- 2. WARUNG / TOKO BIBIT DESA (72x36) ---
    s = make_surf(72, 36)
    pygame.draw.rect(s, hex_rgba("#000000", 65), (4, 32, 64, 4))
    # Rangka tiang bambu & dinding belakang gelap
    pygame.draw.rect(s, hex_rgba("#3E2614"), (6, 13, 60, 20))
    pygame.draw.rect(s, hex_rgba("#6E4828"), (8, 14, 56, 18))
    # Meja etalase kayu depan
    pygame.draw.rect(s, hex_rgba("#4A2B14"), (6, 23, 60, 10))
    pygame.draw.rect(s, hex_rgba("#B37640"), (7, 24, 58, 8))
    pygame.draw.line(s, hex_rgba("#D6995C"), (7, 24), (64, 24))
    pygame.draw.line(s, hex_rgba("#87542A"), (7, 28), (64, 28))
    # 3 Karung Goni Bibit (Jahe, Kunyit, Kopi) di atas etalase!
    sacks = [(13, "#F2DC96"), (31, "#FFB82E"), (49, "#E03232")]
    for sx, col in sacks:
        pygame.draw.rect(s, hex_rgba("#4A341C"), (sx, 16, 11, 8))
        pygame.draw.rect(s, hex_rgba("#C8A874"), (sx + 1, 17, 9, 6))
        pygame.draw.rect(s, hex_rgba(col), (sx + 2, 16, 7, 3))
    # Kanopi belang hijau-krem pasar tradisional
    pygame.draw.rect(s, hex_rgba("#243E28"), (2, 3, 68, 12))
    stripe_w = 8
    for i in range(8):
        col = hex_rgba("#2E8652") if i % 2 == 0 else hex_rgba("#F4EAD0")
        shd = hex_rgba("#1F623A") if i % 2 == 0 else hex_rgba("#D8CCB0")
        rx = 4 + i * stripe_w
        pygame.draw.rect(s, col, (rx, 4, stripe_w, 8))
        pygame.draw.rect(s, shd, (rx, 11, stripe_w, 3))
    # Atap kayu atas kanopi
    pygame.draw.rect(s, hex_rgba("#8C562C"), (4, 2, 64, 2))
    save_asset("shop_warung", s)

    # --- 3. SHIPPING BIN / PETI KAYU JATI & KERANJANG (72x36) ---
    b = make_surf(72, 36)
    pygame.draw.rect(b, hex_rgba("#000000", 65), (6, 32, 60, 4))
    # Peti kayu utama
    pygame.draw.rect(b, hex_rgba("#38200E"), (10, 10, 42, 23))
    pygame.draw.rect(b, hex_rgba("#9E6230"), (11, 11, 40, 21))
    # Tutup peti lebih cerah
    pygame.draw.rect(b, hex_rgba("#BC7B44"), (10, 9, 42, 7))
    pygame.draw.rect(b, hex_rgba("#38200E"), (10, 9, 42, 7), 1)
    pygame.draw.line(b, hex_rgba("#D89960"), (11, 10), (50, 10))
    # Garis papan kayu
    for by in (20, 25, 29):
        pygame.draw.line(b, hex_rgba("#72421C"), (11, by), (50, by))
    # Strap besi hitam + kunci emas
    for bx in (17, 41):
        pygame.draw.rect(b, hex_rgba("#3C424E"), (bx, 9, 4, 23))
        pygame.draw.line(b, hex_rgba("#646E80"), (bx + 1, 10), (bx + 1, 30))
    pygame.draw.rect(b, hex_rgba("#F2C84B"), (29, 14, 4, 4))
    # Keranjang anyaman bambu kecil berisi rempah di sebelah kanan
    pygame.draw.rect(b, hex_rgba("#4A3014"), (53, 18, 12, 14))
    pygame.draw.rect(b, hex_rgba("#CFA65C"), (54, 19, 10, 12))
    for ky in (22, 25, 28):
        pygame.draw.line(b, hex_rgba("#9A7434"), (54, ky), (63, ky))
    # Rempah menyembul dari keranjang
    pygame.draw.circle(b, hex_rgba("#FFB82E"), (57, 18), 2)
    pygame.draw.circle(b, hex_rgba("#E03232"), (61, 18), 2)
    pygame.draw.circle(b, hex_rgba("#F2DC96"), (59, 17), 2)
    save_asset("shipping_bin", b)

    # --- 4. POHON PISANG NUSANTARA (24x32 -> 2x = 48x64) ---
    bt = make_surf(24, 32)
    pal_bt = {
        ".": None,
        "O": hex_rgba("#183416"),
        "L": hex_rgba("#76C84C"),
        "G": hex_rgba("#4A9C32"),
        "g": hex_rgba("#2D6B20"),
        "T": hex_rgba("#8CB058"),  # Pelepah batang pisang
        "t": hex_rgba("#64823A"),
        "B": hex_rgba("#F2CC46"),  # Tandan pisang kuning!
        "b": hex_rgba("#B88C20"),
        "Z": hex_rgba("#000000", 60),
    }
    pat_bt = [
        "........OOOO............",
        "......OOLGGGOO..........",
        "....OOLGGLGGGLOO........",
        "..OOLGGgGGGLGGLOO.......",
        ".OLGGgOOGGGgGGLGLO......",
        ".OGgOO..OGGgOGGLLGO.....",
        "..OO....OgGO..OGGGGO....",
        ".....OOOOgGO...OggGO....",
        "...OOLGGGGGO.OO..OO.....",
        "..OLGGLGGgGOOLGOO.......",
        ".OLGGgGGggOOLGGLGO......",
        ".OGgO.OggGgGGggGGO......",
        "..OO...OOgGTtOOggO......",
        "........OgGTtO.OO.......",
        ".......OOBBTtO..........",
        ".......OBbBTtO..........",
        "........ObBTtO..........",
        ".........OOTtO..........",
        "..........OTtO..........",
        "..........OTtO..........",
        "..........OTtO..........",
        "..........OTtO..........",
        "..........OTtO..........",
        "..........OTtO..........",
        "..........OTtO..........",
        ".........OtTTtO.........",
        "........OOtTTtOO........",
        "......ZZZZZZZZZZZZ......",
        ".....ZZZZZZZZZZZZZZ.....",
        ".......ZZZZZZZZZZ.......",
        "........................",
        "........................",
    ]
    draw_pattern(bt, pat_bt, pal_bt)
    save_asset("banana_tree", bt)

    # --- 5. SEMAK TROPIS & BATU KALI (16x16) ---
    bush = make_surf(16, 16)
    pal_bu = {
        ".": None,
        "O": hex_rgba("#193818"),
        "L": hex_rgba("#74C64A"),
        "G": hex_rgba("#469430"),
        "g": hex_rgba("#2A6020"),
        "F": hex_rgba("#FFD952"),
        "R": hex_rgba("#F26C5C"),
        "Z": hex_rgba("#000000", 55),
    }
    pat_bu = [
        "................",
        "................",
        ".....OOOOOO.....",
        "...OOLGGGGLOO...",
        "..OLGGLGGFGGLO..",
        ".OLGGGGgGGGGGLO.",
        ".OGGRGGgGGGGgGO.",
        ".OGGGGGgGGRggGO.",
        ".OggGGgggggggGO.",
        "..OggggggggggO..",
        "...OOggggggOO...",
        "..ZZZZZZZZZZZZ..",
        "....ZZZZZZZZ....",
        "................",
        "................",
        "................",
    ]
    draw_pattern(bush, pat_bu, pal_bu)
    save_asset("tropical_bush", bush)

    # --- 6. POHON KELAPA NUSANTARA (32x44 -> 2x = 64x88 / 3x = 96x132) ---
    ct = make_surf(32, 44)
    # Bayangan tanah
    pygame.draw.ellipse(ct, hex_rgba("#000000", 60), (9, 38, 16, 5))
    # Batang kelapa melengkung beruas
    trunk_pts = [(16, 40), (15, 36), (15, 32), (16, 28), (17, 24), (17, 20), (16, 16)]
    for i in range(len(trunk_pts) - 1):
        x1, y1 = trunk_pts[i]
        x2, y2 = trunk_pts[i + 1]
        pygame.draw.line(ct, hex_rgba("#4A2E18"), (x1, y1), (x2, y2), 6)
        pygame.draw.line(ct, hex_rgba("#9E7044"), (x1, y1), (x2, y2), 4)
        pygame.draw.line(ct, hex_rgba("#BE8E5E"), (x1 - 1, y1), (x2 - 1, y2), 1)
        pygame.draw.line(ct, hex_rgba("#6E4826"), (x1 - 2, y1 - 2), (x1 + 2, y1 - 2), 1)
    # Buah kelapa hijau-coklat di puncak batang
    for cx, cy in [(14, 15), (18, 15), (16, 17)]:
        pygame.draw.circle(ct, hex_rgba("#344E1E"), (cx, cy), 3)
        pygame.draw.circle(ct, hex_rgba("#6A9636"), (cx, cy), 2)
    # Pelepah daun kelapa melengkung ke segala arah
    fronds = [
        [(16, 13), (9, 8), (3, 11), (1, 16)],
        [(16, 13), (10, 5), (5, 3), (2, 6)],
        [(16, 13), (22, 5), (27, 3), (30, 6)],
        [(16, 13), (23, 8), (29, 11), (31, 16)],
        [(16, 13), (12, 14), (7, 18), (5, 22)],
        [(16, 13), (20, 14), (25, 18), (27, 22)],
        [(16, 12), (16, 6), (16, 2)],
    ]
    for pts in fronds:
        for i in range(len(pts) - 1):
            pygame.draw.line(ct, hex_rgba("#183A18"), pts[i], pts[i + 1], 4)
    for pts in fronds:
        for i in range(len(pts) - 1):
            pygame.draw.line(ct, hex_rgba("#3E8E30"), pts[i], pts[i + 1], 2)
            pygame.draw.line(ct, hex_rgba("#76C84C"), (pts[i][0], pts[i][1] - 1), (pts[i + 1][0], pts[i + 1][1] - 1), 1)
    save_asset("coconut_tree", ct)


# =====================================================================
# 5. IKON PIXEL ART UNTUK HUD (16x16)
# =====================================================================
def gen_icons():
    # Cangkul (Hoe)
    hoe = make_surf(16, 16)
    pygame.draw.line(hoe, hex_rgba("#4A2C14"), (3, 13), (12, 4), 3)
    pygame.draw.line(hoe, hex_rgba("#B87E46"), (3, 12), (11, 4), 1)
    pygame.draw.rect(hoe, hex_rgba("#3C4452"), (8, 2, 6, 4))
    pygame.draw.rect(hoe, hex_rgba("#9AA8BC"), (9, 3, 4, 2))
    pygame.draw.rect(hoe, hex_rgba("#D6E0EC"), (12, 3, 2, 3))
    save_asset("icon_hoe", hoe)

    # Kantong Bibit (Seed)
    seed = make_surf(16, 16)
    pygame.draw.rect(seed, hex_rgba("#4A3014"), (3, 4, 10, 10))
    pygame.draw.rect(seed, hex_rgba("#D4AE72"), (4, 5, 8, 8))
    pygame.draw.rect(seed, hex_rgba("#9E743C"), (5, 2, 6, 3))
    pygame.draw.line(seed, hex_rgba("#C23A30"), (4, 5), (11, 5))
    pygame.draw.circle(seed, hex_rgba("#5CB83C"), (8, 9), 2)
    save_asset("icon_seed", seed)

    # Gembor Penyiram (Watering Can)
    wat = make_surf(16, 16)
    pygame.draw.rect(wat, hex_rgba("#1E466E"), (4, 6, 9, 7))
    pygame.draw.rect(wat, hex_rgba("#4298D8"), (5, 7, 7, 5))
    pygame.draw.rect(wat, hex_rgba("#82CCF2"), (6, 7, 5, 2))
    pygame.draw.line(wat, hex_rgba("#1E466E"), (4, 8), (1, 5), 2)
    pygame.draw.rect(wat, hex_rgba("#82CCF2"), (1, 4, 2, 2))
    pygame.draw.arc(wat, hex_rgba("#1E466E"), (6, 3, 7, 6), 0, 3.14, 2)
    save_asset("icon_water", wat)

    # Keranjang Panen (Hand/Harvest)
    pan = make_surf(16, 16)
    pygame.draw.rect(pan, hex_rgba("#4E3214"), (2, 7, 12, 7))
    pygame.draw.rect(pan, hex_rgba("#D6A652"), (3, 8, 10, 5))
    pygame.draw.line(pan, hex_rgba("#9A6E28"), (3, 10), (12, 10))
    pygame.draw.arc(pan, hex_rgba("#6E461C"), (4, 2, 8, 8), 0, 3.14, 2)
    pygame.draw.circle(pan, hex_rgba("#E03232"), (6, 7), 2)
    pygame.draw.circle(pan, hex_rgba("#FFB82E"), (10, 7), 2)
    save_asset("icon_hand", pan)

    # Koin Emas
    coin = make_surf(16, 16)
    pygame.draw.circle(coin, hex_rgba("#8C5A10"), (8, 8), 6)
    pygame.draw.circle(coin, hex_rgba("#F5C428"), (8, 8), 5)
    pygame.draw.circle(coin, hex_rgba("#FFE882"), (7, 7), 3)
    pygame.draw.line(coin, hex_rgba("#C28A18"), (8, 5), (8, 11))
    save_asset("icon_coin", coin)

    # Ikon Jahe, Kunyit, Kopi (16x16)
    ij = make_surf(16, 16)
    pygame.draw.ellipse(ij, hex_rgba("#5E4218"), (2, 5, 12, 8))
    pygame.draw.ellipse(ij, hex_rgba("#F0D88C"), (3, 6, 10, 6))
    pygame.draw.circle(ij, hex_rgba("#CFA858"), (5, 7), 2)
    pygame.draw.line(ij, hex_rgba("#58B23A"), (8, 5), (10, 2), 2)
    save_asset("icon_jahe", ij)

    ik = make_surf(16, 16)
    pygame.draw.ellipse(ik, hex_rgba("#6E3008"), (2, 5, 12, 8))
    pygame.draw.ellipse(ik, hex_rgba("#FFA820"), (3, 6, 10, 6))
    pygame.draw.ellipse(ik, hex_rgba("#FFE066"), (5, 7, 5, 3))
    pygame.draw.line(ik, hex_rgba("#48A834"), (8, 5), (6, 2), 2)
    save_asset("icon_kunyit", ik)

    ic = make_surf(16, 16)
    pygame.draw.line(ic, hex_rgba("#2E7322"), (8, 3), (8, 7), 2)
    pygame.draw.ellipse(ic, hex_rgba("#52B448"), (8, 2, 5, 3))
    for cx, cy in [(6, 9), (10, 9), (8, 12)]:
        pygame.draw.circle(ic, hex_rgba("#5E1212"), (cx, cy), 3)
        pygame.draw.circle(ic, hex_rgba("#DE2C2C"), (cx, cy), 2)
        ic.set_at((cx - 1, cy - 1), hex_rgba("#FF948A"))
    save_asset("icon_kopi", ic)

    # Ikon Matahari (Hari) & Daun Energi (Stamina)
    sun = make_surf(16, 16)
    for rx, ry in [(8, 1), (8, 14), (1, 8), (14, 8), (3, 3), (12, 3), (3, 12), (12, 12)]:
        pygame.draw.rect(sun, hex_rgba("#FFB82E"), (rx, ry, 2, 2))
    pygame.draw.circle(sun, hex_rgba("#B86614"), (8, 8), 5)
    pygame.draw.circle(sun, hex_rgba("#FFE052"), (8, 8), 4)
    pygame.draw.circle(sun, hex_rgba("#FFF6B8"), (7, 7), 2)
    save_asset("icon_sun", sun)

    en = make_surf(16, 16)
    pts_en = [(9, 1), (3, 9), (8, 9), (6, 15), (13, 7), (8, 7)]
    pygame.draw.polygon(en, hex_rgba("#1C4A1E"), pts_en)
    pts_in = [(9, 3), (5, 8), (8, 8), (7, 13), (11, 8), (8, 8)]
    pygame.draw.polygon(en, hex_rgba("#62E068"), pts_in)
    save_asset("icon_energy", en)

    # Ikon Kapak (Axe), Pancing (Fishing Rod), & Dapur/Masak (Cooking)
    axe = make_surf(16, 16)
    pygame.draw.line(axe, hex_rgba("#4A2C14"), (3, 13), (11, 5), 3)
    pygame.draw.line(axe, hex_rgba("#B87E46"), (3, 12), (10, 5), 1)
    pygame.draw.polygon(axe, hex_rgba("#384250"), [(8, 2), (14, 3), (14, 9), (9, 7)])
    pygame.draw.polygon(axe, hex_rgba("#A2B0C4"), [(9, 3), (13, 4), (13, 8), (10, 6)])
    pygame.draw.line(axe, hex_rgba("#E4EEF8"), (13, 4), (13, 8), 1)
    save_asset("icon_axe", axe)

    rod = make_surf(16, 16)
    pygame.draw.line(rod, hex_rgba("#4E2E14"), (2, 14), (12, 3), 2)
    pygame.draw.line(rod, hex_rgba("#C28A48"), (3, 13), (12, 3), 1)
    pygame.draw.line(rod, hex_rgba("#DCEAF6"), (12, 3), (13, 10), 1)
    pygame.draw.circle(rod, hex_rgba("#E03838"), (13, 11), 2)
    rod.set_at((13, 10), hex_rgba("#FFFFFF"))
    save_asset("icon_rod", rod)

    # Ikon Produk Baru: Kayu, Telur, Susu, Mangga, Pisang, Ikan, Masakan
    wood = make_surf(16, 16)
    pygame.draw.rect(wood, hex_rgba("#3D2210"), (2, 5, 12, 7))
    pygame.draw.rect(wood, hex_rgba("#9A5E30"), (3, 6, 10, 5))
    pygame.draw.line(wood, hex_rgba("#BE804A"), (3, 7), (12, 7))
    pygame.draw.circle(wood, hex_rgba("#D8B078"), (12, 8), 2)
    save_asset("icon_wood", wood)

    egg = make_surf(16, 16)
    pygame.draw.ellipse(egg, hex_rgba("#6E5438"), (4, 3, 8, 10))
    pygame.draw.ellipse(egg, hex_rgba("#F8EAD2"), (5, 4, 6, 8))
    egg.set_at((7, 6), hex_rgba("#FFFFFF"))
    save_asset("icon_egg", egg)

    milk = make_surf(16, 16)
    pygame.draw.rect(milk, hex_rgba("#3B526B"), (5, 2, 6, 3))
    pygame.draw.rect(milk, hex_rgba("#3B526B"), (4, 5, 8, 9))
    pygame.draw.rect(milk, hex_rgba("#F4F8FC"), (5, 6, 6, 7))
    pygame.draw.rect(milk, hex_rgba("#6EB4E6"), (5, 8, 6, 2))
    save_asset("icon_milk", milk)

    mango = make_surf(16, 16)
    pygame.draw.ellipse(mango, hex_rgba("#6E3C08"), (3, 4, 10, 9))
    pygame.draw.ellipse(mango, hex_rgba("#F5B828"), (4, 5, 8, 7))
    pygame.draw.ellipse(mango, hex_rgba("#E8542A"), (4, 5, 4, 5))
    pygame.draw.line(mango, hex_rgba("#3A8828"), (8, 4), (10, 2), 2)
    save_asset("icon_mango", mango)

    banana = make_surf(16, 16)
    pygame.draw.arc(banana, hex_rgba("#6E4E0A"), (2, 3, 12, 11), 3.4, 6.0, 4)
    pygame.draw.arc(banana, hex_rgba("#FFE048"), (3, 4, 10, 9), 3.4, 6.0, 2)
    save_asset("icon_banana", banana)

    # Ikon Ikan Nusantara (16x16 pixel art tajam: ekor bercabang, sirip punggung, sisik biru-toska, mata)
    fish = make_surf(16, 16)
    fpal = {
        ".": None,
        "O": hex_rgba("#12304C"),
        "B": hex_rgba("#2B8FD6"),
        "L": hex_rgba("#76D4FF"),
        "W": hex_rgba("#D8F5FF"),
        "F": hex_rgba("#1E68A4"),
        "E": hex_rgba("#101418"),
    }
    fpat = [
        "................",
        "................",
        ".......OOO......",
        "......OFFFO.....",
        ".OO..OLLLLLOO...",
        ".OFOOLLLLWWBLO..",
        ".OFFOBBBBLLWEO..",
        "..OOBBBBBBBBBOO.",
        "..OOBBBBLLBBBBO.",
        ".OFFOBBBBBBBBBO.",
        ".OFO.OBBBFFBOO..",
        ".OO...OOBFFO....",
        "........OOO.....",
        "................",
        "................",
        "................",
    ]
    draw_pattern(fish, fpat, fpal)
    save_asset("icon_fish", fish)

    # Ikan berenang di sungai (2 frame animasi sirip + riak air)
    for f in (0, 1):
        rf = make_surf(16, 12)
        pygame.draw.ellipse(rf, hex_rgba("#123A58", 165), (4, 3, 9, 6))
        pygame.draw.ellipse(rf, hex_rgba("#3CA2DC", 210), (5, 4, 7, 4))
        tail_y = 2 if f == 0 else 4
        pygame.draw.polygon(rf, hex_rgba("#1E5C88", 190), [(1, tail_y + 3), (5, 3), (5, 8)])
        rf.set_at((10, 5), hex_rgba("#E8F8FF", 230))
        if f == 0:
            pygame.draw.arc(rf, hex_rgba("#C8EEFF", 180), (2, 1, 12, 10), 0.2, 1.3, 1)
        else:
            pygame.draw.arc(rf, hex_rgba("#C8EEFF", 180), (1, 1, 14, 10), 3.4, 4.6, 1)
        save_asset(f"river_fish_{f}", rf)

    dish = make_surf(16, 16)
    pygame.draw.ellipse(dish, hex_rgba("#4A2C14"), (2, 8, 12, 5))
    pygame.draw.ellipse(dish, hex_rgba("#E8D6B4"), (3, 9, 10, 3))
    pygame.draw.ellipse(dish, hex_rgba("#D86828"), (4, 6, 8, 5))
    pygame.draw.circle(dish, hex_rgba("#5CB83C"), (8, 7), 2)
    # Uap hangat
    for sx in (6, 9):
        dish.set_at((sx, 3), hex_rgba("#FFFFFF", 200))
        dish.set_at((sx + 1, 2), hex_rgba("#FFFFFF", 160))
    save_asset("icon_dish", dish)


# =====================================================================
# 6. ASET EKSPANSI: SUMUR, TUNGKU, KANDANG, TERNAK, HUTAN, POHON BUAH
# =====================================================================
def gen_expansion_assets():
    # --- 1. SUMUR DESA (32x32 -> 64x64) ---
    w = make_surf(32, 32)
    pygame.draw.ellipse(w, hex_rgba("#000000", 60), (4, 25, 24, 6))
    # Dinding batu sumur melingkar
    pygame.draw.rect(w, hex_rgba("#3E424A"), (6, 16, 20, 12))
    pygame.draw.rect(w, hex_rgba("#8A909A"), (7, 17, 18, 10))
    for by in (20, 24):
        pygame.draw.line(w, hex_rgba("#545A64"), (7, by), (24, by))
    for bx in (12, 18):
        pygame.draw.line(w, hex_rgba("#545A64"), (bx, 17), (bx, 20))
    # Air biru jernih di dalam sumur
    pygame.draw.ellipse(w, hex_rgba("#2B78A8"), (8, 14, 16, 6))
    pygame.draw.ellipse(w, hex_rgba("#6CC4EE"), (10, 15, 10, 3))
    # Tiang kayu & atap kecil sumur
    pygame.draw.rect(w, hex_rgba("#4A2B14"), (7, 7, 3, 11))
    pygame.draw.rect(w, hex_rgba("#8E562A"), (8, 8, 1, 9))
    pygame.draw.rect(w, hex_rgba("#4A2B14"), (22, 7, 3, 11))
    pygame.draw.rect(w, hex_rgba("#8E562A"), (23, 8, 1, 9))
    pygame.draw.line(w, hex_rgba("#5E381A"), (9, 11), (23, 11), 2)
    pygame.draw.line(w, hex_rgba("#D8B874"), (16, 11), (16, 16), 1)
    # Atap genteng kecil
    pygame.draw.polygon(w, hex_rgba("#4A1A10"), [(3, 9), (16, 2), (29, 9)])
    pygame.draw.polygon(w, hex_rgba("#C24E34"), [(5, 8), (16, 3), (27, 8)])
    save_asset("village_well", w)

    # --- 2. TUNGKU DAPUR NUSANTARA (32x28 -> 64x56) ---
    st = make_surf(32, 28)
    pygame.draw.ellipse(st, hex_rgba("#000000", 60), (3, 22, 26, 5))
    # Tungku tanah liat / bata
    pygame.draw.rect(st, hex_rgba("#4A2A1A"), (5, 11, 22, 14))
    pygame.draw.rect(st, hex_rgba("#A86646"), (6, 12, 20, 12))
    pygame.draw.line(st, hex_rgba("#C88460"), (6, 12), (25, 12))
    # Lubang api menyala hangat
    pygame.draw.rect(st, hex_rgba("#2B160C"), (11, 17, 10, 7))
    pygame.draw.rect(st, hex_rgba("#E84A24"), (13, 19, 6, 4))
    pygame.draw.rect(st, hex_rgba("#FFD248"), (14, 20, 4, 3))
    # Kuali / panci masak di atas tungku
    pygame.draw.rect(st, hex_rgba("#262A32"), (9, 6, 14, 7))
    pygame.draw.rect(st, hex_rgba("#4A5260"), (10, 7, 12, 5))
    pygame.draw.rect(st, hex_rgba("#C87A38"), (11, 5, 10, 2))
    # Uap masakan
    for ux, uy in [(13, 2), (17, 1), (15, 3)]:
        st.set_at((ux, uy), hex_rgba("#FFF5DC", 210))
        st.set_at((ux, uy + 1), hex_rgba("#FFF5DC", 160))
    save_asset("kitchen_stove", st)

    # --- 3. KANDANG TERNAK DESA (64x36 -> 160x90) ---
    bn = make_surf(64, 36)
    pygame.draw.rect(bn, hex_rgba("#000000", 60), (4, 31, 56, 4))
    pygame.draw.rect(bn, hex_rgba("#3E2412"), (6, 14, 52, 19))
    pygame.draw.rect(bn, hex_rgba("#9E6438"), (7, 15, 50, 17))
    for by in range(17, 32, 3):
        pygame.draw.line(bn, hex_rgba("#7C4A26"), (7, by), (56, by))
    # Pintu kandang terbuka (gelap di dalam + jerami)
    pygame.draw.rect(bn, hex_rgba("#2E1A0E"), (22, 18, 20, 15))
    pygame.draw.rect(bn, hex_rgba("#D8B458"), (24, 29, 16, 3))
    # Atap jerami / rumbia emas hangat
    pygame.draw.polygon(bn, hex_rgba("#4E3612"), [(1, 16), (14, 4), (50, 4), (63, 16)])
    pygame.draw.polygon(bn, hex_rgba("#CFA244"), [(3, 15), (15, 5), (49, 5), (61, 15)])
    for ry, x1, x2 in [(8, 13, 51), (11, 9, 55), (14, 5, 59)]:
        pygame.draw.line(bn, hex_rgba("#9C7426"), (x1, ry), (x2, ry))
        for gx in range(x1 + 1, x2, 3):
            bn.set_at((gx, ry - 1), hex_rgba("#EAD078"))
    save_asset("animal_barn", bn)

    # --- 4. AYAM KAMPUNG (16x16, 2 frame) ---
    for f in (0, 1):
        ch = make_surf(16, 16)
        pygame.draw.ellipse(ch, hex_rgba("#000000", 55), (3, 12, 10, 3))
        # Badan ayam kampung krem-coklat
        pygame.draw.ellipse(ch, hex_rgba("#4A2E14"), (3, 6 - f, 10, 7))
        pygame.draw.ellipse(ch, hex_rgba("#F2E4C8"), (4, 7 - f, 8, 5))
        pygame.draw.rect(ch, hex_rgba("#D8BC8E"), (5, 9 - f, 5, 2))  # sayap
        # Kepala & jengger merah
        pygame.draw.circle(ch, hex_rgba("#4A2E14"), (11, 6 - f), 3)
        pygame.draw.circle(ch, hex_rgba("#F2E4C8"), (11, 6 - f), 2)
        ch.set_at((11, 3 - f), hex_rgba("#D83228"))
        ch.set_at((12, 3 - f), hex_rgba("#D83228"))
        ch.set_at((14, 6 - f), hex_rgba("#F5A623"))  # paruh
        ch.set_at((12, 5 - f), hex_rgba("#1A1410"))  # mata
        # Kaki
        pygame.draw.line(ch, hex_rgba("#E09422"), (6, 12), (6 + f, 14))
        pygame.draw.line(ch, hex_rgba("#E09422"), (9, 12), (9 - f, 14))
        save_asset(f"chicken_{f}", ch)

    # --- 5. SAPI DESA (24x20, 2 frame) ---
    for f in (0, 1):
        cw = make_surf(24, 20)
        pygame.draw.ellipse(cw, hex_rgba("#000000", 55), (3, 16, 18, 4))
        # Badan sapi putih-coklat belang khas Nusantara
        pygame.draw.rect(cw, hex_rgba("#382414"), (3, 6 - f, 15, 10))
        pygame.draw.rect(cw, hex_rgba("#F4ECE0"), (4, 7 - f, 13, 8))
        pygame.draw.rect(cw, hex_rgba("#6E4426"), (6, 8 - f, 5, 4))
        pygame.draw.rect(cw, hex_rgba("#6E4426"), (12, 10 - f, 4, 4))
        # Kepala & tanduk kecil
        pygame.draw.rect(cw, hex_rgba("#382414"), (16, 5 - f, 7, 8))
        pygame.draw.rect(cw, hex_rgba("#F4ECE0"), (17, 6 - f, 5, 6))
        pygame.draw.rect(cw, hex_rgba("#E8A89A"), (19, 9 - f, 4, 3))  # moncong
        cw.set_at((19, 7 - f), hex_rgba("#181410"))  # mata
        cw.set_at((17, 4 - f), hex_rgba("#D8C294"))  # tanduk
        cw.set_at((21, 4 - f), hex_rgba("#D8C294"))
        # 4 Kaki
        for lx in (5, 8, 13, 16):
            shift = f if lx in (5, 13) else -f
            pygame.draw.rect(cw, hex_rgba("#382414"), (lx + shift, 15, 2, 4))
        save_asset(f"cow_{f}", cw)

    # --- 6. POHON KAYU HUTAN (32x44) & TUNGGUL KAYU (16x16) ---
    ft = make_surf(32, 44)
    pygame.draw.ellipse(ft, hex_rgba("#000000", 65), (6, 37, 20, 6))
    # Batang jati kokoh
    pygame.draw.rect(ft, hex_rgba("#3A2210"), (12, 22, 8, 18))
    pygame.draw.rect(ft, hex_rgba("#825028"), (13, 23, 6, 16))
    pygame.draw.line(ft, hex_rgba("#A66C3C"), (14, 23), (14, 38))
    # Tajuk rimbun bertingkat 3 lapis
    for cx, cy, rad in [(16, 15, 12), (10, 20, 8), (22, 20, 8), (16, 10, 9)]:
        pygame.draw.circle(ft, hex_rgba("#163218"), (cx, cy), rad)
    for cx, cy, rad in [(16, 15, 10), (10, 19, 7), (22, 19, 7), (16, 10, 8)]:
        pygame.draw.circle(ft, hex_rgba("#2D6E2E"), (cx, cy), rad)
    for cx, cy, rad in [(14, 12, 6), (19, 13, 5), (12, 18, 4)]:
        pygame.draw.circle(ft, hex_rgba("#52A642"), (cx, cy), rad)
    save_asset("forest_tree", ft)

    stump = make_surf(16, 16)
    pygame.draw.ellipse(stump, hex_rgba("#000000", 55), (2, 11, 12, 4))
    pygame.draw.rect(stump, hex_rgba("#3E2410"), (4, 6, 8, 7))
    pygame.draw.rect(stump, hex_rgba("#825028"), (5, 7, 6, 5))
    pygame.draw.ellipse(stump, hex_rgba("#D8B27A"), (4, 5, 8, 4))
    pygame.draw.ellipse(stump, hex_rgba("#9E6E3C"), (6, 6, 4, 2))
    save_asset("tree_stump", stump)

    # --- 7. PETAK TANAM POHON BUAH & PERTUMBUHAN POHON 4 FASE (32x40) ---
    slot = make_surf(24, 24)
    pygame.draw.ellipse(slot, hex_rgba("#7C522E"), (2, 4, 20, 16))
    pygame.draw.ellipse(slot, hex_rgba("#A67244"), (4, 6, 16, 12))
    pygame.draw.ellipse(slot, hex_rgba("#C28A56"), (7, 9, 10, 6))
    save_asset("orchard_spot", slot)

    slot_w = make_surf(24, 24)
    pygame.draw.ellipse(slot_w, hex_rgba("#3E2412"), (2, 4, 20, 16))
    pygame.draw.ellipse(slot_w, hex_rgba("#5C381C"), (4, 6, 16, 12))
    pygame.draw.ellipse(slot_w, hex_rgba("#784E2C"), (7, 9, 10, 6))
    slot_w.set_at((8, 10), hex_rgba("#72C8F2"))
    slot_w.set_at((15, 13), hex_rgba("#72C8F2"))
    save_asset("orchard_spot_wet", slot_w)

    # Fase 0: Bibit / Kecambah baru ditanam
    st0 = make_surf(32, 40)
    pygame.draw.ellipse(st0, hex_rgba("#000000", 40), (12, 34, 8, 3))
    pygame.draw.ellipse(st0, hex_rgba("#6E4422"), (11, 32, 10, 4))
    pygame.draw.rect(st0, hex_rgba("#2E6E24"), (15, 29, 2, 5))
    pygame.draw.ellipse(st0, hex_rgba("#7CE052"), (11, 27, 5, 3))
    pygame.draw.ellipse(st0, hex_rgba("#9AF06A"), (16, 26, 5, 3))
    save_asset("fruit_stage_0", st0)

    # Fase 1: Tunas Muda (batang mungil + daun muda)
    st1 = make_surf(32, 40)
    pygame.draw.ellipse(st1, hex_rgba("#000000", 48), (10, 34, 12, 4))
    pygame.draw.rect(st1, hex_rgba("#4A2C14"), (14, 25, 4, 11))
    pygame.draw.rect(st1, hex_rgba("#8A562C"), (15, 26, 2, 9))
    pygame.draw.circle(st1, hex_rgba("#1E4A1E"), (16, 22), 6)
    pygame.draw.circle(st1, hex_rgba("#52B240"), (16, 21), 4)
    pygame.draw.circle(st1, hex_rgba("#8AE058"), (15, 20), 2)
    save_asset("fruit_stage_1", st1)
    save_asset("fruit_tree_sapling", st1)

    # Fase 2: Pohon Remaja (batang lebih kokoh + tajuk sedang)
    st2 = make_surf(32, 40)
    pygame.draw.ellipse(st2, hex_rgba("#000000", 55), (8, 34, 16, 5))
    pygame.draw.rect(st2, hex_rgba("#3E2410"), (13, 22, 6, 14))
    pygame.draw.rect(st2, hex_rgba("#8A542A"), (14, 23, 4, 12))
    for cx, cy, rad in [(16, 17, 9), (11, 20, 6), (21, 20, 6)]:
        pygame.draw.circle(st2, hex_rgba("#1A3E18"), (cx, cy), rad)
    for cx, cy, rad in [(16, 17, 7), (11, 19, 5), (21, 19, 5)]:
        pygame.draw.circle(st2, hex_rgba("#3E9236"), (cx, cy), rad)
    pygame.draw.circle(st2, hex_rgba("#70C850"), (14, 15), 4)
    save_asset("fruit_stage_2", st2)

    # Pohon Mangga (dewasa & berbuah)
    for has_fruit in (False, True):
        mt = make_surf(32, 40)
        pygame.draw.ellipse(mt, hex_rgba("#000000", 60), (7, 34, 18, 5))
        pygame.draw.rect(mt, hex_rgba("#3E2410"), (13, 21, 6, 15))
        pygame.draw.rect(mt, hex_rgba("#8A542A"), (14, 22, 4, 13))
        for cx, cy, rad in [(16, 14, 11), (10, 18, 7), (22, 18, 7)]:
            pygame.draw.circle(mt, hex_rgba("#1A3C18"), (cx, cy), rad)
        for cx, cy, rad in [(16, 14, 9), (10, 17, 6), (22, 17, 6)]:
            pygame.draw.circle(mt, hex_rgba("#388832"), (cx, cy), rad)
        for cx, cy, rad in [(14, 11, 5), (19, 12, 4)]:
            pygame.draw.circle(mt, hex_rgba("#62BA48"), (cx, cy), rad)
        if has_fruit:
            for fx, fy in [(10, 16), (16, 12), (21, 17), (14, 19)]:
                pygame.draw.circle(mt, hex_rgba("#7A3808"), (fx, fy), 3)
                pygame.draw.circle(mt, hex_rgba("#FFB828"), (fx, fy), 2)
                mt.set_at((fx - 1, fy - 1), hex_rgba("#F05A28"))
        save_asset("mango_tree_ripe" if has_fruit else "mango_tree_grown", mt)

    # Pohon Pisang Buah (dewasa & berbuah tandan kuning besar)
    for has_fruit in (False, True):
        pt = make_surf(32, 40)
        pygame.draw.ellipse(pt, hex_rgba("#000000", 60), (8, 34, 16, 5))
        pygame.draw.rect(pt, hex_rgba("#466228"), (14, 18, 5, 18))
        pygame.draw.rect(pt, hex_rgba("#7EA648"), (15, 19, 3, 16))
        for pts in [
            [(16, 17), (9, 12), (3, 16)],
            [(16, 17), (23, 12), (29, 16)],
            [(16, 16), (11, 8), (6, 9)],
            [(16, 16), (21, 8), (26, 9)],
            [(16, 15), (16, 7)],
        ]:
            for i in range(len(pts) - 1):
                pygame.draw.line(pt, hex_rgba("#1A4218"), pts[i], pts[i + 1], 5)
            for i in range(len(pts) - 1):
                pygame.draw.line(pt, hex_rgba("#52A83A"), pts[i], pts[i + 1], 3)
                pygame.draw.line(pt, hex_rgba("#82D458"), (pts[i][0], pts[i][1] - 1), (pts[i + 1][0], pts[i + 1][1] - 1), 1)
        if has_fruit:
            pygame.draw.rect(pt, hex_rgba("#6E4A08"), (10, 19, 5, 8))
            pygame.draw.rect(pt, hex_rgba("#FFE048"), (11, 20, 3, 6))
            pygame.draw.rect(pt, hex_rgba("#6E4A08"), (18, 20, 5, 7))
            pygame.draw.rect(pt, hex_rgba("#FFE048"), (19, 21, 3, 5))
        save_asset("banana_tree_ripe" if has_fruit else "banana_tree_grown", pt)

    # --- 8. TELUR AYAM DI SARANG JERAMI (16x16) ---
    ge = make_surf(16, 16)
    pygame.draw.ellipse(ge, hex_rgba("#000000", 55), (2, 10, 12, 4))
    pygame.draw.ellipse(ge, hex_rgba("#7C561E"), (2, 8, 12, 6))
    pygame.draw.ellipse(ge, hex_rgba("#CFA244"), (3, 9, 10, 4))
    pygame.draw.ellipse(ge, hex_rgba("#EAD078"), (4, 9, 8, 3))
    # Telur ayam kampung di tengah sarang
    pygame.draw.ellipse(ge, hex_rgba("#6E5438"), (5, 3, 6, 8))
    pygame.draw.ellipse(ge, hex_rgba("#FAF0DC"), (6, 4, 4, 6))
    ge.set_at((7, 5), hex_rgba("#FFFFFF"))
    save_asset("ground_egg", ge)

    # --- 9. PALUNG PAKAN TERNAK (32x16, kosong & penuh jerami) ---
    for full in (False, True):
        tr = make_surf(32, 16)
        pygame.draw.rect(tr, hex_rgba("#000000", 55), (2, 12, 28, 3))
        pygame.draw.rect(tr, hex_rgba("#3D2210"), (3, 4, 26, 10))
        pygame.draw.rect(tr, hex_rgba("#9C6234"), (4, 5, 24, 8))
        pygame.draw.rect(tr, hex_rgba("#4E2E16"), (5, 5, 22, 4))
        if full:
            pygame.draw.rect(tr, hex_rgba("#CFA03E"), (5, 3, 22, 6))
            for hx in range(6, 26, 3):
                tr.set_at((hx, 3), hex_rgba("#F2D874"))
                tr.set_at((hx + 1, 5), hex_rgba("#9E7222"))
        pygame.draw.line(tr, hex_rgba("#BE8048"), (4, 9), (27, 9))
        save_asset("feed_trough_full" if full else "feed_trough_empty", tr)

    # --- 10. IKON HATI HARVEST MOON (12x12) ---
    ht = make_surf(12, 12)
    hpal = {".": None, "O": hex_rgba("#5A141E"), "R": hex_rgba("#F24452"), "W": hex_rgba("#FFA8B0")}
    hpat = [
        "............",
        "..OO....OO..",
        ".ORRO..ORRO.",
        "ORWRROORRRRO",
        "ORRRRRRRRRRO",
        "ORRRRRRRRRRO",
        ".ORRRRRRRRO.",
        "..ORRRRRRO..",
        "...ORRRRO...",
        "....ORRO....",
        ".....OO.....",
        "............",
    ]
    draw_pattern(ht, hpat, hpal)
    save_asset("icon_heart", ht)

    # --- 11. NPC MBOK JAMU NUSANTARA (16x24, 2 frame jalan) ---
    mpal = {
        ".": None,
        "O": hex_rgba("#2B1B12"),
        "K": hex_rgba("#1E1815"),  # Sanggul / rambut hitam
        "S": hex_rgba("#D89A64"),  # Kulit sawo matang
        "s": hex_rgba("#B47644"),
        "E": hex_rgba("#1A1410"),
        "W": hex_rgba("#FFFFFF"),
        "B": hex_rgba("#B83A52"),  # Kebaya merah marun-magenta Nusantara
        "b": hex_rgba("#8A263A"),
        "L": hex_rgba("#E0667C"),
        "J": hex_rgba("#6E4624"),  # Kain jarik batik coklat
        "j": hex_rgba("#4A2E14"),
        "G": hex_rgba("#E8BE4C"),  # Motif emas jarik / selendang gendong
        "C": hex_rgba("#C89B4E"),  # Bakul jamu bambu di punggung
        "c": hex_rgba("#8E682A"),
        "Z": hex_rgba("#000000", 65),
    }
    mbok_upper = [
        "......OOOO......",
        ".....OKKKKO.....",
        "....OKKKKKKO....",
        "...OKSSSSSSKO...",
        "...OSWEssEWSO...",
        "...OSSEssESSO...",
        "....OSSSSSSO....",
        ".....OssssO.....",
        "...OOBBBBBBOO...",
        "..OSBLBGGBLBSO..",
        "..OSBBGbbGBBSO..",
        "..OsbGGbbGGbsO..",
        "...OOBBGGbBOO...",
        "....OGGGGGGO....",
        "...OJJGjjGJJO...",
        "...OJjjJJjjJO...",
        "...OJJGjjGJJO...",
    ]
    mbok_legs = {
        0: [
            "...OJjJJJJjJO...",
            "...OJJjJJjJJO...",
            "....Ojj..jjO....",
            "....OSS..SSO....",
            ".....OO..OO.....",
            "...ZZZZZZZZZZ...",
            ".....ZZZZZZ.....",
        ],
        1: [
            "...OJjJJJJjJO...",
            "...OJJjJJjJJO...",
            "...OjjO..OjjO...",
            "...OSSO...SSO...",
            "....OO.....OO...",
            "...ZZZZZZZZZZ...",
            ".....ZZZZZZ.....",
        ],
    }
    for f in (0, 1):
        ms = make_surf(16, 24)
        draw_pattern(ms, mbok_upper + mbok_legs[f], mpal)
        # Bakul jamu kecil di sisi bahu
        pygame.draw.rect(ms, hex_rgba("#4A2E14"), (12, 8, 4, 6))
        pygame.draw.rect(ms, hex_rgba("#D8B060"), (13, 9, 2, 4))
        save_asset(f"mbok_jamu_{f}", ms)

    # --- 12. PAPAN MISI DESA / QUEST BOARD (24x24 -> 48x48) ---
    qb = make_surf(24, 24)
    pygame.draw.ellipse(qb, hex_rgba("#000000", 55), (3, 20, 18, 3))
    pygame.draw.rect(qb, hex_rgba("#3D2210"), (5, 14, 3, 8))
    pygame.draw.rect(qb, hex_rgba("#3D2210"), (16, 14, 3, 8))
    pygame.draw.rect(qb, hex_rgba("#8A5428"), (6, 14, 1, 7))
    pygame.draw.rect(qb, hex_rgba("#8A5428"), (17, 14, 1, 7))
    pygame.draw.rect(qb, hex_rgba("#3D2210"), (2, 2, 20, 14))
    pygame.draw.rect(qb, hex_rgba("#A86C3A"), (3, 3, 18, 12))
    # Kertas misi tertempel + pin merah
    pygame.draw.rect(qb, hex_rgba("#FFF5DC"), (5, 5, 6, 8))
    pygame.draw.rect(qb, hex_rgba("#FFE8B0"), (13, 6, 6, 7))
    qb.set_at((8, 5), hex_rgba("#E03232"))
    qb.set_at((16, 6), hex_rgba("#E03232"))
    for ly in (7, 9, 11):
        pygame.draw.line(qb, hex_rgba("#8C6A48"), (6, ly), (9, ly))
        pygame.draw.line(qb, hex_rgba("#8C6A48"), (14, ly), (17, ly))
    save_asset("quest_board", qb)

    # --- 13. IKON IKAN ARWANA EMAS (16x16 tajam), AWAN HUJAN, BULAN, & ANVIL UPGRADE ---
    ar = make_surf(16, 16)
    apal = {
        ".": None,
        "O": hex_rgba("#6E3406"),
        "G": hex_rgba("#F2AE18"),
        "L": hex_rgba("#FFE258"),
        "W": hex_rgba("#FFF7BE"),
        "R": hex_rgba("#D83822"),
        "E": hex_rgba("#1A1008"),
    }
    apat = [
        "................",
        "................",
        "......OOOO......",
        ".....ORRRRO.....",
        ".OO..OLLWWLOO...",
        ".OROOGGLLWWGLO..",
        ".ORROGGGGLLWEO..",
        "..OOGGGGGGGGGGO.",
        "..OOGGGLLGGGGGO.",
        ".ORROGGGGGGGGGO.",
        ".ORO.OGGGRRGOO..",
        ".OO...OOGRRO....",
        "........OOO.....",
        "................",
        "................",
        "................",
    ]
    draw_pattern(ar, apat, apal)
    save_asset("icon_arwana", ar)

    rn = make_surf(16, 16)
    pygame.draw.circle(rn, hex_rgba("#4A6482"), (6, 6), 4)
    pygame.draw.circle(rn, hex_rgba("#4A6482"), (10, 6), 4)
    pygame.draw.circle(rn, hex_rgba("#90B0D0"), (6, 6), 3)
    pygame.draw.circle(rn, hex_rgba("#90B0D0"), (10, 6), 3)
    for rx in (4, 8, 12):
        pygame.draw.line(rn, hex_rgba("#6BC8F5"), (rx, 11), (rx - 1, 14))
    save_asset("icon_rain", rn)

    mn = make_surf(16, 16)
    pygame.draw.circle(mn, hex_rgba("#FFE882"), (8, 8), 5)
    pygame.draw.circle(mn, hex_rgba("#442A18"), (10, 6), 4)
    mn.set_at((3, 3), hex_rgba("#FFF5C0"))
    mn.set_at((13, 12), hex_rgba("#FFF5C0"))
    save_asset("icon_moon", mn)

    up = make_surf(16, 16)
    pygame.draw.rect(up, hex_rgba("#2B3038"), (2, 4, 12, 5))
    pygame.draw.rect(up, hex_rgba("#7C889C"), (3, 5, 10, 3))
    pygame.draw.rect(up, hex_rgba("#2B3038"), (5, 9, 6, 4))
    pygame.draw.rect(up, hex_rgba("#5C6678"), (6, 9, 4, 3))
    pygame.draw.rect(up, hex_rgba("#FFD238"), (7, 2, 2, 2))
    save_asset("icon_upgrade", up)

    # --- 14. KUCING OREN NUSANTARA (16x16, 2 frame jalan) ---
    for f in (0, 1):
        cat = make_surf(16, 16)
        pygame.draw.ellipse(cat, hex_rgba("#000000", 55), (3, 12, 10, 3))
        # Ekor melengkung ke atas
        pygame.draw.line(cat, hex_rgba("#5E2E10"), (3, 9), (1, 5 - f), 2)
        pygame.draw.line(cat, hex_rgba("#F29232"), (3, 9), (2, 5 - f), 1)
        # Badan oren belang
        pygame.draw.ellipse(cat, hex_rgba("#5E2E10"), (3, 7 - f, 9, 6))
        pygame.draw.ellipse(cat, hex_rgba("#F29232"), (4, 8 - f, 7, 4))
        pygame.draw.line(cat, hex_rgba("#C46218"), (6, 8 - f), (6, 11 - f))
        pygame.draw.line(cat, hex_rgba("#C46218"), (8, 8 - f), (8, 11 - f))
        # Kepala, telinga lancip, mata & hidung pink
        pygame.draw.rect(cat, hex_rgba("#5E2E10"), (9, 4 - f, 6, 6))
        pygame.draw.rect(cat, hex_rgba("#F29232"), (10, 5 - f, 4, 4))
        cat.set_at((10, 3 - f), hex_rgba("#5E2E10"))
        cat.set_at((13, 3 - f), hex_rgba("#5E2E10"))
        cat.set_at((10, 4 - f), hex_rgba("#F8C078"))
        cat.set_at((13, 4 - f), hex_rgba("#F8C078"))
        cat.set_at((11, 6 - f), hex_rgba("#1A1410"))
        cat.set_at((13, 6 - f), hex_rgba("#1A1410"))
        cat.set_at((12, 7 - f), hex_rgba("#FF9EAA"))
        # Kaki melangkah
        pygame.draw.line(cat, hex_rgba("#FFFFFF"), (5 + f, 12), (5 + f, 13))
        pygame.draw.line(cat, hex_rgba("#FFFFFF"), (10 - f, 12), (10 - f, 13))
        save_asset(f"cat_{f}", cat)

    # --- 15. BELIUNG (PICKAXE) & ITEM TAMBANG & ARTISAN (16x16) ---
    pk = make_surf(16, 16)
    pygame.draw.line(pk, hex_rgba("#4A2C14"), (3, 13), (11, 5), 3)
    pygame.draw.line(pk, hex_rgba("#B87E46"), (3, 12), (10, 5), 1)
    pygame.draw.arc(pk, hex_rgba("#384252"), (5, 1, 10, 10), -0.3, 1.9, 3)
    pygame.draw.arc(pk, hex_rgba("#A8B8CC"), (6, 2, 8, 8), -0.2, 1.8, 1)
    save_asset("icon_pickaxe", pk)

    # Batu, Bijih Besi, Emas, Batu Akik
    for nm, base, hi, shd in [
        ("icon_stone", "#868E98", "#B8C0CA", "#4A5058"),
        ("icon_iron", "#6C788C", "#B4C6DC", "#323A48"),
        ("icon_gold", "#F2BC28", "#FFF090", "#8E5C10"),
        ("icon_akik", "#2CC878", "#94FFD0", "#105E38"),
    ]:
        ic = make_surf(16, 16)
        pygame.draw.polygon(ic, hex_rgba(shd), [(3, 11), (5, 4), (11, 3), (13, 9), (9, 13)])
        pygame.draw.polygon(ic, hex_rgba(base), [(4, 10), (6, 5), (10, 4), (12, 9), (9, 12)])
        pygame.draw.polygon(ic, hex_rgba(hi), [(6, 6), (9, 5), (10, 7), (7, 8)])
        save_asset(nm, ic)

    # Produk Artisan: Kopi Bubuk, Jamu Botol, Keju Desa
    kb = make_surf(16, 16)
    pygame.draw.rect(kb, hex_rgba("#3A1E10"), (3, 3, 10, 11))
    pygame.draw.rect(kb, hex_rgba("#7C4424"), (4, 4, 8, 9))
    pygame.draw.rect(kb, hex_rgba("#F2D27A"), (5, 6, 6, 4))
    pygame.draw.circle(kb, hex_rgba("#3A1E10"), (8, 8), 1)
    save_asset("icon_kopi_bubuk", kb)

    jm = make_surf(16, 16)
    pygame.draw.rect(jm, hex_rgba("#4E2C12"), (6, 2, 4, 3))
    pygame.draw.rect(jm, hex_rgba("#4E2C12"), (4, 5, 8, 9))
    pygame.draw.rect(jm, hex_rgba("#F5AE28"), (5, 6, 6, 7))
    pygame.draw.rect(jm, hex_rgba("#FFE278"), (6, 6, 2, 5))
    save_asset("icon_jamu", jm)

    kj = make_surf(16, 16)
    pygame.draw.polygon(kj, hex_rgba("#8A5410"), [(2, 11), (8, 4), (14, 9), (14, 12), (2, 12)])
    pygame.draw.polygon(kj, hex_rgba("#FFD644"), [(3, 10), (8, 5), (13, 9), (13, 11), (3, 11)])
    kj.set_at((7, 8), hex_rgba("#D6941E"))
    kj.set_at((10, 10), hex_rgba("#D6941E"))
    save_asset("icon_keju", kj)

    # --- 16. GUA TAMBANG & BONGKAHAN BATU/BIJIH (48x36 & 20x18) ---
    cv = make_surf(48, 36)
    pygame.draw.polygon(cv, hex_rgba("#3A3E46"), [(2, 34), (6, 10), (16, 3), (32, 3), (42, 10), (46, 34)])
    pygame.draw.polygon(cv, hex_rgba("#6A707A"), [(4, 33), (8, 12), (17, 5), (31, 5), (40, 12), (44, 33)])
    pygame.draw.polygon(cv, hex_rgba("#88909A"), [(8, 13), (17, 6), (30, 6), (36, 11), (14, 14)])
    # Lubang gua gelap + penyangga kayu
    pygame.draw.rect(cv, hex_rgba("#16141C"), (15, 15, 18, 19))
    pygame.draw.rect(cv, hex_rgba("#6E4220"), (13, 14, 3, 20))
    pygame.draw.rect(cv, hex_rgba("#6E4220"), (32, 14, 3, 20))
    pygame.draw.rect(cv, hex_rgba("#8C562C"), (12, 13, 24, 3))
    save_asset("cave_arch", cv)

    for nm, col_main, col_vein in [
        ("ore_stone", "#7E8690", "#AEB6C0"),
        ("ore_iron", "#6E7682", "#B8D0E8"),
        ("ore_gold", "#6E747E", "#FFD438"),
    ]:
        or_s = make_surf(20, 18)
        pygame.draw.ellipse(or_s, hex_rgba("#000000", 60), (2, 13, 16, 4))
        pygame.draw.polygon(or_s, hex_rgba("#32363E"), [(2, 13), (4, 5), (10, 2), (16, 5), (18, 13), (13, 15), (6, 15)])
        pygame.draw.polygon(or_s, hex_rgba(col_main), [(3, 12), (5, 6), (10, 3), (15, 6), (17, 12), (13, 14), (6, 14)])
        for vx, vy in [(7, 6), (11, 5), (13, 9), (8, 10)]:
            pygame.draw.rect(or_s, hex_rgba(col_vein), (vx, vy, 3, 2))
        save_asset(nm, or_s)

    # --- 17. MESIN ARTISAN (20x24) & SPRINKLER BAMBU (16x16) ---
    for nm, body_c, top_c, acc_c in [
        ("machine_coffee", "#7A4424", "#C89852", "#3E2212"),
        ("machine_jamu", "#9C6234", "#E8B038", "#5E3618"),
        ("machine_cheese", "#B87E42", "#FFE066", "#7A4C22"),
    ]:
        mc = make_surf(20, 24)
        pygame.draw.ellipse(mc, hex_rgba("#000000", 55), (2, 19, 16, 4))
        pygame.draw.rect(mc, hex_rgba("#382010"), (3, 6, 14, 15))
        pygame.draw.rect(mc, hex_rgba(body_c), (4, 7, 12, 13))
        pygame.draw.rect(mc, hex_rgba(acc_c), (4, 11, 12, 2))
        pygame.draw.rect(mc, hex_rgba(acc_c), (4, 16, 12, 2))
        pygame.draw.rect(mc, hex_rgba("#382010"), (5, 2, 10, 5))
        pygame.draw.rect(mc, hex_rgba(top_c), (6, 3, 8, 3))
        save_asset(nm, mc)

    sp = make_surf(16, 16)
    pygame.draw.ellipse(sp, hex_rgba("#000000", 55), (3, 11, 10, 4))
    pygame.draw.rect(sp, hex_rgba("#4E3214"), (6, 5, 4, 8))
    pygame.draw.rect(sp, hex_rgba("#C29B4E"), (7, 6, 2, 6))
    pygame.draw.line(sp, hex_rgba("#4298D8"), (2, 5), (13, 5), 2)
    pygame.draw.circle(sp, hex_rgba("#8CE0FF"), (8, 5), 2)
    save_asset("sprinkler", sp)

    # --- 18. PERABOT INTERIOR RUMAH JOGLO (KASUR, TV CUACA, KARPET BATIK) ---
    bed = make_surf(36, 28)
    pygame.draw.rect(bed, hex_rgba("#3D2210"), (2, 2, 32, 24))
    pygame.draw.rect(bed, hex_rgba("#8E5428"), (3, 3, 30, 22))
    pygame.draw.rect(bed, hex_rgba("#FFF5E0"), (5, 5, 26, 17))
    pygame.draw.rect(bed, hex_rgba("#C43E38"), (5, 11, 26, 11))  # Selimut batik merah
    for bx in range(7, 29, 4):
        bed.set_at((bx, 15), hex_rgba("#F2C84B"))
        bed.set_at((bx + 2, 18), hex_rgba("#F2C84B"))
    pygame.draw.rect(bed, hex_rgba("#FFFFFF"), (7, 6, 9, 4))  # Bantal
    save_asset("house_bed", bed)

    tv = make_surf(28, 28)
    pygame.draw.line(tv, hex_rgba("#444C58"), (10, 5), (7, 1), 1)
    pygame.draw.line(tv, hex_rgba("#444C58"), (18, 5), (21, 1), 1)
    pygame.draw.rect(tv, hex_rgba("#382010"), (2, 5, 24, 18))
    pygame.draw.rect(tv, hex_rgba("#8C562C"), (3, 6, 22, 16))
    pygame.draw.rect(tv, hex_rgba("#2B6A94"), (5, 8, 14, 12))
    pygame.draw.rect(tv, hex_rgba("#76C8F2"), (6, 9, 12, 8))
    pygame.draw.circle(tv, hex_rgba("#FFE052"), (12, 12), 2)
    pygame.draw.rect(tv, hex_rgba("#D8B068"), (21, 9, 2, 2))
    pygame.draw.rect(tv, hex_rgba("#D8B068"), (21, 13, 2, 2))
    pygame.draw.rect(tv, hex_rgba("#382010"), (6, 23, 3, 4))
    pygame.draw.rect(tv, hex_rgba("#382010"), (19, 23, 3, 4))
    save_asset("house_tv", tv)

    rug = make_surf(48, 32)
    pygame.draw.rect(rug, hex_rgba("#5A2218"), (0, 0, 48, 32))
    pygame.draw.rect(rug, hex_rgba("#A83828"), (2, 2, 44, 28))
    pygame.draw.rect(rug, hex_rgba("#E8BE4C"), (4, 4, 40, 24), 1)
    for rx in range(8, 42, 8):
        for ry in range(8, 26, 8):
            pygame.draw.polygon(rug, hex_rgba("#F2D27A"), [(rx, ry - 2), (rx + 2, ry), (rx, ry + 2), (rx - 2, ry)])
    save_asset("batik_rug", rug)

    # --- 19. NPC PAK LURAH (FESTIVAL PANEN RAYA) ---
    lpal = {
        ".": None, "O": hex_rgba("#2B1B12"), "K": hex_rgba("#1A1818"),
        "P": hex_rgba("#1C1C22"),  # Peci hitam khas Nusantara!
        "S": hex_rgba("#D89A64"), "s": hex_rgba("#B47644"), "E": hex_rgba("#1A1410"), "W": hex_rgba("#FFFFFF"),
        "B": hex_rgba("#9E5424"), "G": hex_rgba("#E8BE4C"), "b": hex_rgba("#6E3614"),
        "J": hex_rgba("#2B303A"), "Z": hex_rgba("#000000", 65),
    }
    lurah = [
        ".....OOOOOO.....",
        "....OPPPPPPO....",
        "....OPPPPPPO....",
        "...OKSSSSSSKO...",
        "...OSWEssEWSO...",
        "...OSSEssESSO...",
        "....OSSSSSSO....",
        ".....OssssO.....",
        "...OOBBBBBBOO...",
        "..OSBGBbBGBBSO..",
        "..OSBBGBBGBBSO..",
        "..OsbBGBBGBbsO..",
        "...OOBBBBBBOO...",
        "....OGGGGGGO....",
        "...OJJJJJJJJO...",
        "...OJJJJJJJJO...",
        "...OJJJJJJJJO...",
        "...OJJ....JJO...",
        "...OJJ....JJO...",
        "....OO....OO....",
        "................",
        "...ZZZZZZZZZZ...",
        ".....ZZZZZZ.....",
        "................",
    ]
    ls = make_surf(16, 24)
    draw_pattern(ls, lurah, lpal)
    save_asset("pak_lurah", ls)


def make_preview_sheet():
    """Membuat preview sheet agar kita bisa memverifikasi seluruh sprite secara visual."""
    prev = make_surf(440, 260)
    prev.fill(hex_rgba("#4D823A"))
    src_dir = OUT_DIRS[0]

    def blit_scaled(name, x, y, scale=3):
        img = pygame.image.load(os.path.join(src_dir, f"{name}.png"))
        s = pygame.transform.scale(img, (img.get_width() * scale, img.get_height() * scale))
        prev.blit(s, (x, y))

    # Farmer 4 directions + walk
    for i, nm in enumerate(["farmer_down_0", "farmer_down_1", "farmer_up_0", "farmer_right_0", "farmer_right_1", "farmer_left_0"]):
        blit_scaled(nm, 10 + i * 56, 10, 3)

    # Buildings
    blit_scaled("house_joglo", 10, 92, 2)
    blit_scaled("shop_warung", 160, 92, 2)
    blit_scaled("shipping_bin", 310, 92, 2)

    # Tiles + Crops + Banana tree
    for i, nm in enumerate(["tile_grass", "soil_dry", "soil_wet", "crop_seed_0", "jahe_2", "kunyit_3", "kopi_4"]):
        blit_scaled(nm, 10 + i * 52, 180, 3)
    blit_scaled("banana_tree", 380, 175, 2)

    out_path = r"C:\Users\Cevin Nur Andika\.gemini\antigravity\brain\0f7a5c7a-ba97-4c5a-935e-7113c65d61a5\scratch\pixel_preview.png"
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    pygame.image.save(prev, out_path)
    return out_path


if __name__ == "__main__":
    gen_terrain_tiles()
    gen_farmer_sprites()
    gen_crop_sprites()
    gen_buildings_and_nature()
    gen_icons()
    gen_expansion_assets()
    preview = make_preview_sheet()
    print("Pixel art assets generated successfully! Preview:", preview)
    pygame.quit()
