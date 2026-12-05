p = 'gen_final2.py'
s = open(p, encoding='utf-8').read()


def rep(a, b):
    global s
    if a not in s:
        print('MISS:', a[:70].replace('\n', ' | '))
    s = s.replace(a, b)


# ---- tropical: horizontal stripes + yellow dorsal, not a cage
rep('''    c.poly([(28, 12), (38, 5), (55, 6), (64, 13)], "V")
    c.poly([(28, 32), (38, 39), (55, 38), (64, 31)], "V")
    body = c.mask_ellipse(44, 22, 25, 13)
    shade(c, body, "G", "g", "h", 0.28, 0.68)
    for bx in (28, 38, 48, 58):
        band(c, body, bx, 2, "V", 0.10, 22)
        band(c, body, bx + 2, 1, "U", 0.10, 22)
    # yellow dorsal streak
    for x in range(30, 58):
        for y in (8, 9):
            if body[y, x]:
                c.px(x, y, "Y")
    m = pectoral(c, 56, 26, 7, "Y", "y", True)
    eye(c, 62, 18, 3.0, 1, "K")
    mouth(c, body, 68, 24, "h", 2.3, 1.3)
    c.px(66, 22, "K")''',
    '''    c.poly([(30, 12), (38, 6), (54, 7), (62, 13)], "Y")
    c.poly([(32, 12), (40, 8), (52, 9), (58, 13)], "l")
    c.poly([(30, 32), (38, 38), (54, 37), (62, 31)], "h")
    body = c.mask_ellipse(44, 22, 25, 13)
    shade(c, body, "G", "g", "h", 0.28, 0.68)
    # three horizontal magenta stripes
    for yy, col in ((15, "U"), (16, "V"), (21, "U"), (22, "V"), (28, "U"), (29, "V")):
        for x in range(18, 70):
            if body[yy, x]:
                c.px(x, yy, col)
    # yellow lateral streak under the top stripe
    for x in range(24, 64):
        if body[13, x]:
            c.px(x, 13, "Y")
    m = pectoral(c, 56, 26, 7, "Y", "y", True)
    eye(c, 62, 18, 3.0, 1, "K")
    mouth(c, body, 68, 24, "h", 2.3, 1.3)
    c.px(66, 22, "K")''')

# ---- angelfish: silver body, pink fins, black bars
rep('''    body = c.mask_ellipse(39, 41, 16, 24, p=2.3) | c.poly_mask([(20, 37), (27, 34), (27, 48), (20, 45)])
    shade(c, body, "q", "W", "p", 0.28, 0.66)
    c.fill(body & (c.ys >= 54), "p")''',
    '''    body = c.mask_ellipse(39, 41, 16, 24, p=2.3) | c.poly_mask([(20, 37), (27, 34), (27, 48), (20, 45)])
    shade(c, body, "W", "W", "w", 0.22, 0.62)
    # pink face
    c.fill(body & (c.xs >= 47) & (c.ys >= 26), "q")
    c.fill(body & (c.xs >= 50) & (c.ys >= 36), "p")''')
rep('''    # dark vertical bars
    for bx, bw, sl in ((27, 3, 0.12), (38, 3, 0.06), (48, 2, 0.02)):
        band(c, body | dors | anal, bx, bw, "Q", sl, 41)
    band(c, body, 26, 1, "u", 0.12, 41)''',
    '''    # black vertical bars
    for bx, bw, sl in ((26, 3, 0.10), (37, 3, 0.06), (46, 2, 0.02)):
        band(c, body | dors | anal, bx, bw, "K", sl, 41)''')

# ---- butterflyfish: remove the white slit through the eye band
rep('''    band(c, body, 53, 3, "K", 0.16, 24)
    band(c, body, 56, 1, "W", 0.16, 24)''',
    '''    band(c, body, 53, 4, "K", 0.16, 24)''')

# ---- pufferfish: better fins and eyes
rep('''    # side fins
    c.ellipse(48, 35 + fy, 8, 3.5, "Y")
    c.ellipse(20, 35 - fy, 7, 3.2, "y")
    # eyes
    eye(c, 25, 23, 4.0, 1, "M")
    eye(c, 43, 23, 4.0, 1, "M")''',
    '''    # side fins, small and fan-like
    lf = c.poly_mask([(15, 33), (7, 29 + fy), (10, 36 + fy), (16, 37)])
    c.fill(lf, "l")
    c.fill(lf & (c.ys >= 35), "y")
    ray(c, lf, 15, 34, 8, 30 + fy, "y")
    rf = c.poly_mask([(53, 36), (62, 32 - fy), (59, 40 - fy), (52, 39)])
    c.fill(rf, "l")
    c.fill(rf & (c.ys >= 38), "y")
    ray(c, rf, 53, 37, 60, 33 - fy, "y")
    # eyes
    eye(c, 24, 23, 4.2, 1, "o")
    eye(c, 43, 23, 4.2, 1, "o")''')

# ---- exotic: contrast fins, lighter belly
rep('''    # tall flowing dorsal sail
    dors = c.poly_mask([(33, 14), (38, 3), (50, 1), (63, 6), (67, 15)])
    c.fill(dors, "V")
    c.fill(dors & (c.ys <= 7), "U")
    c.poly([(37, 12), (42, 4), (50, 2), (60, 7)], "U")
    # anal veil
    anal = c.poly_mask([(33, 32), (38, 43), (50, 45), (63, 40), (67, 31)])
    c.fill(anal, "V")
    c.fill(anal & (c.ys >= 39), "u")
    # body
    body = c.mask_ellipse(47, 23, 25, 12.5)
    shade(c, body, "U", "u", "V", 0.26, 0.66)''',
    '''    # tall flowing dorsal sail
    dors = c.poly_mask([(33, 14), (38, 3), (50, 1), (63, 6), (67, 15)])
    c.fill(dors, "u")
    c.fill(dors & (c.ys <= 7), "T")
    c.fill(dors & (c.ys >= 11), "V")
    # anal veil
    anal = c.poly_mask([(33, 32), (38, 43), (50, 45), (63, 40), (67, 31)])
    c.fill(anal, "u")
    c.fill(anal & (c.ys >= 39), "T")
    c.fill(anal & (c.ys <= 35), "V")
    # body
    body = c.mask_ellipse(47, 23, 25, 12.5)
    shade(c, body, "U", "u", "V", 0.30, 0.66)
    c.fill(body & (c.ys >= 30), "V")''')

open(p, 'w', encoding='utf-8').write(s)
print('patched 2')
