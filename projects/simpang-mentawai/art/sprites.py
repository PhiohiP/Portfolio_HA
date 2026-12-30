"""Pixel art for the portfolio game: Biloop, a Mentawai gibbon that hangs under a delivery drone, and Helicuek, a helicopter that never looks. Run from the repo root."""
import numpy as np
from PIL import Image
src = open('projects/jatuh-sampit/art/sprites.py').read(); exec(src[:src.index('fur=R(')])                       # the shared Px brush, hx and R
K = hx('1c1a26'); wht = R('8a93b0 b7c0d8 dfe5f2 ffffff'); met = R('565d78 8790aa b7c0d8 dfe5f2 ffffff'); mln = hx('23263a')
def bilou():
    p = Px(104, 104); fur = R('121019 1d1a26 2b2836 423f52 625f77'); ln = hx('0c0b12'); skin = R('5a4038 8a6656 b98f78 dcb9a0'); org = R('9c3f12 d8622f f59a3c ffc96b'); tea = R('0f4a5c 1f7a8c 3aa7b0 7ad6c3')
    # the drone: one boom, four rotors, two of them behind
    for x in (31, 73): p.ell(x, 13, 13, 2.6, R('8fa6bd b7cddd dcebf2'), hx('5f7590')); p.dot(x - 1, 13, mln, 3, 5)
    p.poly([(8, 17), (96, 17), (98, 20), (96, 23), (8, 23), (6, 20)], met, mln, lambda X, Y: .95 - (Y - 17) / 8)
    p.poly([(40, 14), (64, 14), (68, 19), (64, 27), (40, 27), (36, 19)], org, hx('5c2408'), lambda X, Y: .95 - (Y - 13) / 17); p.dot(47, 17, hx('ffe2a8'), 9, 2)
    for x in (14, 90): p.dot(x - 2, 10, mln, 4, 8); p.ell(x, 9, 14, 2.8, R('a9bfd2 d3e2ec ffffff'), hx('5f7590')); p.dot(x - 1, 7, hx('d2486a'), 2, 2)
    # long arms up to the boom
    for s in (-1, 1): p.limb([(52 + s * 11, 62), (52 + s * 29, 47), (52 + s * 24, 24)], [5.6, 4.6, 3.8], fur, ln); p.ell(52 + s * 24, 21, 5, 4, skin, ln)
    # legs, and the cool box held in both feet
    for s in (-1, 1): p.limb([(52 + s * 8, 76), (52 + s * 17, 82), (52 + s * 12, 90)], [5.6, 4.6, 3.6], fur, ln)
    p.ell(52, 67, 14.5, 16, fur, ln); p.ell(52, 70, 8, 10, R('2b2836 423f52 625f77'))
    p.poly([(36, 86), (68, 86), (67, 102), (37, 102)], wht, mln, lambda X, Y: .95 - (X - 36) / 40); p.poly([(34, 83), (70, 83), (70, 88), (34, 88)], tea, hx('0a3340'), lambda X, Y: .95 - (X - 34) / 44)
    p.poly([(52, 89), (56, 95), (48, 95)], R('8a2030 c0303c ef5a52'), hx('6a1624')); p.ell(52, 96, 4.4, 3.8, R('8a2030 c0303c ef5a52'), hx('6a1624')); p.dot(50, 95, hx('ffb0a4'), 1, 2)          # a drop of blood on the box
    for s in (-1, 1): p.ell(52 + s * 14, 90, 4.4, 3.6, skin, ln)
    # head
    for s in (-1, 1): p.ell(52 + s * 16.5, 43, 3.6, 4.6, skin, ln)
    p.ell(52, 42, 17, 15.5, fur, ln); p.ell(45.5, 41, 8, 8, skin); p.ell(58.5, 41, 8, 8, skin); p.ell(52, 48.5, 9.5, 6.5, skin)
    for x in (45, 59): p.ell(x, 41, 6, 6.6, wht, hx('5a4038')); p.ell(x + 1.4, 41.6, 3.2, 4, [K, K, hx('2b2a3a')]); p.dot(x, 38, hx('ffffff'), 2, 2)
    p.dot(50, 47, hx('5a4038'), 2, 1); p.dot(53, 47, hx('5a4038'), 2, 1); p.dot(47, 50, hx('5a2a30'), 1, 1); p.dot(48, 51, hx('5a2a30'), 9, 1); p.dot(57, 50, hx('5a2a30'), 1, 1)
    p.poly([(36, 34), (68, 34), (68, 38), (36, 38)], R('a07818 d9a92c ffd45e'), hx('5c4208'), lambda X, Y: .95 - (Y - 34) / 6)                      # woven headband
    for i in range(6): p.dot(39 + i * 5, 35, hx('a82c38'), 2, 2)
    return Image.fromarray(p.a)
def heli(f):
    p = Px(120, 112); red = R('5c0f1c 8a1a28 b92f36 e0524a f58a70'); ln = hx('3a0a14'); glass = R('1c2c50 2c4a80 5a8cc0 a9d4ee'); w = [0, 1, 2, 1][f]
    # tail boom to the right, fin, small rotor
    p.poly([(70, 52 + w), (108, 47 + w), (110, 52 + w), (74, 68 + w)], red, ln, lambda X, Y: .9 - (Y - 46) / 26); p.poly([(100, 48 + w), (106, 32 + w), (114, 32 + w), (111, 52 + w)], red, ln)
    a = f * np.pi / 4; p.limb([(110 - 9 * np.cos(a), 40 + w - 9 * np.sin(a)), (110 + 9 * np.cos(a), 40 + w + 9 * np.sin(a))], 1.3, met, mln); p.ell(110, 40 + w, 2.4, 2.4, met, mln)
    # skids
    for x in (34, 62): p.limb([(x, 80 + w), (x - 3, 93 + w)], 1.6, met, mln)
    p.limb([(16, 93 + w), (22, 96 + w), (78, 96 + w)], 1.8, met, mln)
    # mast and main rotor, four phases
    p.dot(46, 23 + w, mln, 5, 12); L = [47, 33, 16, 33][f]; p.ell(48, 22 + w, L, 3, R('8fa6bd b7cddd eef5f8'), hx('5f7590')); p.ell(48, 22 + w, 5, 3.4, met, mln)
    # body, one big window
    p.ell(48, 60 + w, 35, 27, red, ln); p.ell(35, 57 + w, 21, 18, glass, ln)
    # eyes half shut, both looking down at the phone
    for x in (26, 44):
        p.ell(x, 55 + w, 7.8, 8, wht, K); p.ell(x - 1, 59 + w, 3.6, 3.4, [K, K, hx('2b2a3a')]); m = ((p.X - x) / 7.8) ** 2 + ((p.Y - 55 - w) / 8) ** 2 < 1; m &= p.Y < 54 + w; p.paint(m, .9 - (p.Y - 46 - w) / 10, R('8a1a28 b92f36 e0524a'), ln)
    p.limb([(30, 72 + w), (36, 71 + w), (41, 73 + w)], 1, [K, K], K)
    # headphones
    th = np.hypot((p.X - 48) / 30, (p.Y - 57 - w) / 26); m = (abs(th - 1) < .07) & (p.Y < 45 + w) & (p.X > 20); p.paint(m, .9 - (p.Y - 30) / 20, R('23263a 3a3f58 5c6380'), K); p.ell(70, 55 + w, 8, 10.5, R('a07818 d9a92c ffd45e fff0b0'), hx('5c4208')); p.ell(70, 55 + w, 4, 6, R('23263a 3a3f58'), None)
    # an arm and the phone it cannot put down
    p.limb([(40, 82 + w), (28, 88 + w), (18, 79 + w)], [4, 3.4, 3], red, ln); p.poly([(6, 66 + w), (18, 69 + w), (15, 86 + w), (3, 83 + w)], R('23263a 3a3f58 5c6380'), K); p.poly([(8, 69 + w), (16, 71 + w), (14, 82 + w), (6, 80 + w)], R('3aa7b0 7ad6c3 d6f5ea'), None); p.dot(9, 72 + w + f * 2 % 6, hx('d2486a'), 3, 2); p.ell(17, 78 + w, 3.6, 3.2, red, ln)
    # a note from the headphones
    x, y = 82 + f * 3, 34 - f * 4; p.dot(x, y, K, 2, 9); p.dot(x, y, K, 6, 2); p.ell(x - .5, y + 9, 3, 2.4, [K, K], K); p.dot(x + 5, y, K, 2, 5)
    return Image.fromarray(p.a)
def trim(im): return im.crop(im.getbbox())
if __name__ == '__main__':
    D = 'game/art/'; k = trim(bilou()); w, h = k.size; o = Image.new('RGBA', (w + (-w) % 4, h + (-h) % 2)); o.paste(k, ((o.width - w) // 2, o.height - h)); o.save(D + 'd_biloop.png'); print('biloop', o.size)
    W = Image.new('RGBA', (480, 112)); [W.paste(heli(f), (f * 120, 0)) for f in range(4)]; W.save(D + 'helicuek.png')
