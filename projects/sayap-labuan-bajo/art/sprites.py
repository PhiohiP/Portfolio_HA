"""Pixel art for the portfolio game: Komodock, a Komodo dragon on two floats, and Anginjak, a gust that steps on things. Run from the repo root."""
import sys, re, numpy as np
from PIL import Image
src = open('projects/jatuh-sampit/art/sprites.py').read(); exec(src[:src.index('fur=R(')])                       # the shared Px brush, hx and R
K=hx('1c1a26'); ln=hx('26301f'); grn=R('33402a 4e6138 6f8449 97a95f c3cc86'); bel=R('9c8455 c9b27a e8d9a6 f8efcd'); met=R('565d78 8790aa b7c0d8 dfe5f2 ffffff'); mln=hx('23263a'); wht=R('8a93b0 b7c0d8 dfe5f2 ffffff'); org=R('9c3f12 d8622f f59a3c ffc96b')
def komo():
    p=Px(100,100)
    p.limb([(34,70),(18,74),(8,64),(7,50),(13,42)],[8,6,4.4,3,1.6],grn,ln)                                          # tail
    # floats, one per foot: pointed bow, step, keel stripe
    for x,y in((28,88),(62,90)):
        p.poly([(x-20,y-5),(x+12,y-6),(x+22,y-3),(x+16,y+4),(x-2,y+7),(x-4,y+5),(x-18,y+4)],met,mln,lambda X,Y,y=y:.95-(Y-y+6)/15)
        m=(p.a[...,3]>0)&(abs(p.Y-y-1.6)<1.0)&(abs(p.X-x)<17); p.a[m,:3]=hx('1a5cac'); p.dot(x-13,y-3,hx('5c6380'),2,2); p.dot(x-3,y-3,hx('5c6380'),2,2); p.dot(x+7,y-3,hx('5c6380'),2,2)
    p.ell(34,78,7,9,grn,ln); p.ell(60,79,7.5,10,grn,ln); p.ell(47,64,19,20,grn,ln); p.ell(51,67,11.5,15,bel)
    for y in(60,66,72): m=(abs(p.Y-y-(p.X-51)**2*.012)<.7)&(abs(p.X-51)<9)&(p.a[...,3]>0); p.a[m,:3]=hx('c9b27a')
    p.limb([(50,52),(54,40)],[12,11],grn,ln)
    # head, long flat snout to the right
    p.ell(50,30,17,14.5,grn,ln); p.ell(68,35,17,9.5,grn,ln); p.ell(57,33,14,11.5,grn); p.ell(66,40.5,14.5,4.6,bel); p.dot(78,31,ln,2,2)
    m=(abs(p.Y-39.5-(p.X-66)**2*.008)<.8)&(p.X>55)&(p.X<82); p.a[m,:3]=ln
    p.limb([(80,40),(87,43),(92,41)],1.1,[hx('d2486a')]*2,hx('8a2038')); p.dot(92,39,hx('d2486a'),3,1); p.dot(92,43,hx('d2486a'),3,1)                   # forked tongue
    p.ell(55,27,8,8.4,wht,ln); p.ell(57.4,28,4.2,5,[K,K,hx('2b2a3a')]); p.dot(55,24,hx('ffffff'),3,3); p.limb([(48,19),(61,20)],1.1,[ln,ln],ln)
    # hard hat
    m=((p.X-47)/18)**2+((p.Y-20)/14)**2<1; m&=p.Y<20; p.paint(m,.9-(p.X-30)/46-(p.Y-6)/60,org,hx('5c2408')); p.poly([(27,19),(68,19),(70,22),(27,22)],org,hx('5c2408')); p.dot(45,6,hx('ffe2a8'),4,12)
    # woven scarf in Flores colours
    p.poly([(38,45),(69,47),(67,54),(38,52)],R('4a1020 7a1c2c a82c38 c8444a'),hx('3a0c18'),lambda X,Y:.9-(Y-45)/12)
    for i in range(6): x=40+i*5; p.dot(x,48,hx('ffd45e'),2,2); p.dot(x+2,47,hx('1c1a26'),1,4)
    p.poly([(39,50),(46,51),(42,66),(35,64)],R('4a1020 7a1c2c a82c38 c8444a'),hx('3a0c18')); p.dot(39,55,hx('ffd45e'),2,2); p.dot(38,59,hx('ffd45e'),2,2)
    # rivet gun, held up in the front hand
    p.poly([(74,57),(92,57),(92,64),(74,64)],R('1a4a8c 2475c4 3ea3e1 9fd8f4'),hx('0f2c52'),lambda X,Y:.95-(Y-57)/9); p.poly([(76,63),(82,63),(80,74),(74,73)],R('23263a 3a3f58 5c6380'),mln); p.poly([(92,59),(97,59),(97,62),(92,62)],met,mln)
    p.limb([(60,58),(68,68),(76,66)],[5,4.4,3.6],grn,ln); p.limb([(36,58),(30,67),(33,74)],[5,4.2,3.2],grn,ln)
    for x,y in((43,57),(39,63),(37,70),(41,73),(45,36),(41,31),(15,62),(20,68),(60,36)): p.dot(x,y,hx('4e6138'),2,2)
    return Image.fromarray(p.a)
def angin(f):
    p=Px(112,112); w=[0,1.5,0,-1.5][f]; ph=f*np.pi/2; up=[0,-5,-9,-3][f]; air=R('4b6fa8 78a0d0 a9cbe8 d6ebf7 ffffff'); al=hx('28406e')
    # a leaning funnel of stacked wind rings, wide at the top
    for i in range(7):
        k=i/6; y=80-k*52; rx=11+k*31; x=54+np.sin(ph+i*.9)*3+k*4; p.ell(x,y,rx,9+k*5,air,al)
        m=(abs(((p.X-x)/rx)**2+((p.Y-y+1)/(6+k*3))**2-.55)<.09)&(p.Y>y); p.a[m,:3]=hx('78a0d0')
    for x,y,r in((26,24,11),(44,16,14),(64,15,14),(83,23,12)): p.ell(x+w,y,r,r*.86,air,al)
    p.ell(55+w,29,33,15,air)
    # angry face
    for u in(-13,13): x=57+u+w; p.ell(x,37,8.6,9,wht,al); p.ell(x-2,39.5,4,5,[K,K,hx('2b2a3a')]); p.dot(int(x-4),36,hx('ffffff'),2,2)
    p.limb([(33+w,24),(50+w,30)],1.9,[K,K],K); p.limb([(81+w,24),(64+w,30)],1.9,[K,K],K)
    p.ell(57+w,54,8,6.5,R('1c2c50 2c4478'),al); p.ell(57+w,56.5,4.6,3,R('b84a62 e88a96'))
    # swirls trailing behind
    for i,(x,y,l) in enumerate(((3,46,18),(1,58,15),(7,70,17))): s=(f+i)%4*2; p.limb([(111-x-l+s,y),(107-x+s*.5,y),(110-x,y+4),(106-x,y+6)],1.2,[hx('ffffff'),hx('d6ebf7')],al)
    # the boot: heavy, laced, coming down
    b=up; lea=R('3a1c10 6a3418 93501f c07a38'); bl=hx('26100a')
    p.poly([(67,78+b),(48,78+b),(47,96+b),(30,99+b),(27,106+b),(67,106+b)],lea,bl,lambda X,Y:.95-(67-X)/52); p.poly([(69,105+b),(26,105+b),(26,110+b),(69,110+b)],R('23263a 3a3f58 5c6380'),K); p.poly([(69,75+b),(46,75+b),(46,80+b),(69,80+b)],R('b7884a e0b878 f8dca8'),bl)
    for y in(84,89,94): p.dot(49,int(y+b),hx('f8dca8'),9,1); p.dot(49,int(y+b)-1,hx('ffffff'),1,1); p.dot(57,int(y+b)-1,hx('ffffff'),1,1)
    if f==0:
        for x in(20,76): p.ell(x,107,5,3,R('b7c0d8 dfe5f2 ffffff'),hx('8790aa'))
    return Image.fromarray(p.a)
def trim(im): return im.crop(im.getbbox())
if __name__=='__main__':
    D='game/art/'; k=trim(komo()); w,h=k.size; o=Image.new('RGBA',(w+(-w)%4,h+(-h)%2)); o.paste(k,((o.width-w)//2,o.height-h)); o.save(D+'d_komodock.png'); print('komodock',o.size)
    W=Image.new('RGBA',(448,112)); [W.paste(angin(f),(f*112,0)) for f in range(4)]; W.save(D+'anginjak.png')
