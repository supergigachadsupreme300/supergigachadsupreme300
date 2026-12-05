import re
p = 'gen_final2.py'
s = open(p, encoding='utf-8').read()


def rep(a, b):
    global s
    if a not in s:
        print('MISS:', a[:60].replace('\n', ' | '))
    s = s.replace(a, b)


# clownfish
rep('tail_fan(c, 25, 24 + ty, 4, 14, "O", "D", "L", 3)',
    'tail_fan(c, 25, 24 + ty, 6, 11, "O", "D", "L", 3)')
rep('''    eye(c, 73, 18, 3.8, 1, "K")
    c.rect(81, 26, 83, 27, "K")
    c.px(80, 25, "D")
    ray(c, body, 66, 15, 66, 30, "D")''',
    '''    eye(c, 70, 18, 3.5, 1, "K")
    mouth(c, body, 79, 26, "K", 2.6, 1.5)
    c.px(77, 24, "K")
    ray(c, body, 65, 15, 65, 30, "D")''')

# bluetang
rep('tail_fan(c, 25, 23 + ty, 3, 15, "Y", "y", "l", 3)',
    'tail_fan(c, 25, 23 + ty, 6, 12, "Y", "y", "l", 3)')
rep('''    eye(c, 78, 18, 3.4, 1, "N")
    c.rect(85, 25, 87, 26, "N")
    c.px(84, 24, "K")
    ray(c, body, 71, 14, 69, 29, "e")''',
    '''    eye(c, 76, 18, 3.2, 1, "N")
    mouth(c, body, 83, 25, "N", 2.4, 1.4)
    c.px(81, 23, "K")
    ray(c, body, 70, 14, 68, 29, "e")''')

# goldfish tail
rep('''    up = [(25, 20), (14, 5), (6, 6), (3, 12), (12, 23), (24, 24)]
    dn = [(25, 26), (14, 41), (6, 40), (3, 34), (12, 24), (24, 22)]''',
    '''    up = [(25, 20), (16, 9), (9, 10), (7, 14), (14, 23), (24, 24)]
    dn = [(25, 26), (16, 37), (9, 36), (7, 32), (14, 24), (24, 22)]''')
rep('    for (x1, y1) in ((14, 5), (8, 7), (4, 12), (14, 41), (8, 39), (4, 34)):',
    '    for (x1, y1) in ((16, 9), (10, 11), (8, 14), (16, 37), (10, 35), (8, 32)):')
rep('''    eye(c, 60, 18, 3.6, 1, "K")
    c.rect(67, 25, 69, 26, "D")
    c.px(66, 24, "K")''',
    '''    eye(c, 58, 18, 3.3, 1, "K")
    mouth(c, body, 65, 25, "D", 2.4, 1.4)
    c.px(63, 23, "K")''')

# koi tail + mouth
rep('tail_fan(c, 30, 23 + ty, 4, 16, "W", "w", "W", 4)',
    'tail_fan(c, 30, 23 + ty, 8, 12, "W", "w", "W", 4)')
rep('''    eye(c, 78, 18, 3.2, 1, "K")
    c.rect(86, 24, 88, 25, "D")
    c.px(85, 23, "K")
    c.line(84, 23, 91, 19, "o")
    c.line(84, 25, 91, 29, "o")''',
    '''    eye(c, 77, 18, 3.2, 1, "K")
    mouth(c, body, 85, 24, "D", 2.4, 1.4)
    c.px(83, 22, "K")
    c.line(83, 23, 91, 19, "o")
    c.line(83, 25, 91, 29, "o")''')

# smallreef
rep('tail_fan(c, 20, 15 + ty, 7, 7, "Y", "y", "l", 2)',
    'tail_fan(c, 20, 15 + ty, 9, 6, "Y", "y", "l", 2)')
rep('''    eye(c, 47, 12, 3.0, 1, "o")
    c.rect(52, 16, 54, 17, "e")
    c.px(51, 15, "e")''',
    '''    eye(c, 45, 12, 2.9, 1, "o")
    mouth(c, body, 49, 16, "e", 2.0, 1.2)
    c.px(47, 14, "e")''')

# tropical
rep('tail_fan(c, 24, 22 + ty, 4, 13, "Y", "y", "l", 3)',
    'tail_fan(c, 24, 22 + ty, 7, 10, "Y", "y", "l", 3)')
rep('''    eye(c, 63, 18, 3.2, 1, "K")
    c.rect(70, 24, 72, 25, "h")
    c.px(69, 23, "K")''',
    '''    eye(c, 62, 18, 3.0, 1, "K")
    mouth(c, body, 68, 24, "h", 2.3, 1.3)
    c.px(66, 22, "K")''')

# butterflyfish
rep('tail_fan(c, 25, 24 + ty, 6, 12, "Y", "y", "l", 3)',
    'tail_fan(c, 25, 24 + ty, 8, 9, "Y", "y", "l", 3)')
rep('''    # snout
    c.poly([(62, 20), (75, 24), (62, 28)], "Y")
    c.fill(c.poly_mask([(62, 20), (75, 24), (62, 28)]) & (c.ys >= 25), "y")''',
    '''    # snout
    snout = c.poly_mask([(62, 20), (75, 24), (62, 28)])
    c.fill(snout, "Y")
    c.fill(snout & (c.ys >= 25), "y")''')
rep('''    eye(c, 57, 19, 3.2, 1, "K")
    c.px(74, 25, "K")''',
    '''    eye(c, 56, 19, 3.2, 1, "K")
    mouth(c, snout, 73, 25, "K", 2.2, 1.2)''')

# moorishidol
rep('tail_fan(c, 26, 24 + ty, 5, 13, "Y", "y", "l", 3)',
    'tail_fan(c, 26, 24 + ty, 8, 10, "Y", "y", "l", 3)')
rep('''    eye(c, 61, 20, 3.2, 1, "K")
    c.px(81, 25, "K")''',
    '''    eye(c, 60, 20, 3.2, 1, "K")
    mouth(c, snout, 79, 25, "K", 2.4, 1.4)''')

# angelfish mouth
rep('''    eye(c, 51, 33, 3.3, 1, "Q")
    c.rect(57, 41, 59, 42, "Q")
    c.px(56, 40, "K")''',
    '''    eye(c, 51, 33, 3.3, 1, "Q")
    mouth(c, body, 54, 42, "Q", 2.3, 1.3)
    c.px(52, 40, "K")''')

open(p, 'w', encoding='utf-8').write(s)
print('patched')
