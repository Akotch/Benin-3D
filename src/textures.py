"""Draws every surface used in Benin3D. All are original and made from noise and simple shapes. Run: python3 src/textures.py"""
import numpy as np, os
from PIL import Image, ImageDraw, ImageFilter
R=np.random.default_rng(229); OUT=os.path.join(os.path.dirname(__file__),'..','textures'); os.makedirs(OUT,exist_ok=True)
def noise(w,h,octs=(4,8,16,32,64,128),p=.6):
    a=np.zeros((h,w),np.float32);k=1;t=0
    for o in octs:
        g=R.random((min(o,h),min(o,w))).astype(np.float32); g=np.pad(g,((0,1),(0,1)),mode='wrap')
        im=Image.fromarray(g).resize((int(w*(g.shape[1])/(g.shape[1]-1)),int(h*(g.shape[0])/(g.shape[0]-1))),Image.BICUBIC).crop((0,0,w,h)); a+=np.asarray(im)*k;t+=k;k*=p
    return a/t-.5
def surf(rgb,w,h,amt=40,grain=10,**k):
    n=noise(w,h,**k)[...,None]*amt+R.normal(0,grain,(h,w,1)); return Image.fromarray(np.clip(np.array(rgb)+n,0,255).astype(np.uint8))
def save(im,name,q=86): im.save(f'{OUT}/{name}',quality=q) if name.endswith('jpg') else im.save(f'{OUT}/{name}')
def stains(im,s=.16):
    w,h=im.size; a=np.asarray(im).astype(np.float32); n=np.repeat(noise(w,8,octs=(16,64,128))[:1],h,0); fall=np.linspace(1,.15,h)[:,None]; return Image.fromarray(np.clip(a*(1-np.clip(n,0,1)[...,None]*fall[...,None]*s*4),0,255).astype(np.uint8))
# Ground
save(surf((132,131,130),512,512,16,9,octs=(8,64,256)),'asphalt.jpg'); save(surf((196,170,128),512,512,34,11),'sand.jpg'); save(surf((214,196,160),512,512,22,9),'beach.jpg'); save(surf((104,128,62),512,512,54,20,octs=(8,32,128,256),p=.8),'grass.jpg')
def paver():
    im=surf((190,184,174),512,512,16,6); d=ImageDraw.Draw(im); u=32
    for i in range(-20,40):
        for j in range(-20,40):
            x,y=(i*u*2+j*u)%1024-256,(j*u)-256+0*i
    for r in range(0,17):
        for c in range(0,9):
            x=c*128+(r%4)*32-128; y=r*32; s=int(R.integers(-10,10)); col=(186+s,180+s,169+s); d.rectangle((x,y,x+62,y+30),fill=col); d.rectangle((x+64,y-32,x+94,y+30),fill=tuple(v-6 for v in col))
    n=R.normal(0,4,(512,512,1)); return Image.fromarray(np.clip(np.asarray(im)+n,0,255).astype(np.uint8))
save(paver(),'paver.jpg')
# Walls and roofs. Near white, because the builder colors them.
P=(232,228,220)
save(stains(surf(P,512,512,22,5)),'plaster.jpg'); save(stains(surf((186,182,175),512,512,40,8)),'concrete.jpg')
def tin():
    w=h=512; x=np.arange(w); c=np.sin(x/w*2*np.pi*32)*20; a=np.full((h,w,3),(188,184,178),np.float32)+c[None,:,None]; rust=np.clip(noise(w,h,octs=(6,24,96))*3,0,1)[...,None]; a=a*(1-rust*.65)+np.array((148,92,60))*rust*.65
    for y in range(0,h,170): a[y:y+3]*=.75
    return Image.fromarray(np.clip(a+R.normal(0,5,(h,w,1)),0,255).astype(np.uint8))
save(tin(),'tin.jpg')
def tile():
    w=h=512; y,x=np.mgrid[0:h,0:w]; a=np.full((h,w,3),(176,92,62),np.float32); a+=(np.sin(x/w*2*np.pi*20)*20-((y%32)/32)*34+14)[...,None]; return Image.fromarray(np.clip(a+noise(w,h)[...,None]*46+R.normal(0,6,(h,w,1)),0,255).astype(np.uint8))
save(tile(),'tile.jpg')
# One floor of a front, two bays wide: 7 m by 3.3 m. Drawn at twice the size.
W,H=1024,484
def base(c=P): return surf(c,W,H,16,5)
def glass(d,b,tint=(62,92,108),bars=1,frame=(225,225,222),slats=False):
    x0,y0,x1,y1=b; d.rectangle((x0-9,y0-9,x1+9,y1+9),fill=frame); 
    for y in range(y0,y1+1):
        t=(y-y0)/(y1-y0+1); d.line((x0,y,x1,y),fill=tuple(int(v*(1.35-.55*t)) for v in tint))
    d.polygon([(x0,y1),(x0+(x1-x0)*.35,y0),(x0+(x1-x0)*.55,y0),(x0+(x1-x0)*.2,y1)],fill=tuple(min(255,int(v*1.45)) for v in tint))
    for i in range(1,bars+1): x=x0+(x1-x0)*i//(bars+1); d.rectangle((x-4,y0,x+4,y1),fill=frame)
    if slats:
        for y in range(y0,y1,15): d.line((x0,y,x1,y),fill=(210,214,214),width=4)
def ac(d,x,y): d.rectangle((x,y,x+92,y+66),fill=(222,221,215),outline=(150,150,146),width=3); d.ellipse((x+8,y+8,x+58,y+58),fill=(120,122,122)); [d.line((x+64,y+k,x+86,y+k),fill=(150,150,146),width=3) for k in range(12,58,9)]; d.line((x+46,y+66,x+40,H),fill=(190,188,180),width=5)
def slab(d,c=(205,200,190),h=20): d.rectangle((0,H-h,W,H),fill=c); d.line((0,H-h,W,H-h),fill=(150,146,138),width=3)
def f(fn,c=P):
    im=base(c); d=ImageDraw.Draw(im); fn(d); im=stains(im,.1).resize((512,256),Image.LANCZOS); return im
def villa(d): glass(d,(130,110,360,350),slats=True); glass(d,(650,110,880,350),slats=True); [d.rectangle((a-16,356,b+16,372),fill=(208,203,194)) for a,b in((130,360),(650,880))]; ac(d,420,300); slab(d)
def claustra(d):
    glass(d,(620,110,900,350),bars=2)
    d.rectangle((110,60,430,420),fill=(92,86,78))
    for x in range(110,430,54):
        for y in range(60,420,54): d.rectangle((x,y,x+53,y+53),outline=(214,206,192),width=9); d.ellipse((x+15,y+15,x+39,y+39),outline=(214,206,192),width=6)
    slab(d)
def cement(d):
    for y in range(0,H,60):
        d.line((0,y,W,y),fill=(150,147,141),width=4)
        for x in range((y//60%2)*64,W,128): d.line((x,y,x,y+60),fill=(150,147,141),width=4)
    d.rectangle((150,120,340,350),fill=(52,50,48)); d.rectangle((680,120,870,350),fill=(58,55,52)); slab(d,(170,167,160),26)
def balcony(d):
    d.rectangle((60,40,964,420),fill=(150,146,138)); glass(d,(110,70,420,420),bars=1); glass(d,(604,70,914,420),bars=1); d.rectangle((490,40,534,420),fill=(226,222,214))
    d.rectangle((40,300,984,314),fill=(238,236,230))
    for x in range(48,984,26): d.rectangle((x,310,x+7,452),fill=(238,236,230))
    slab(d,(220,216,208),32)
def office(d): glass(d,(20,130,W-20,360),tint=(58,84,98),bars=7,frame=(200,202,202)); d.rectangle((0,372,W,392),fill=(212,208,200)); ac(d,300,396-0) if False else None; slab(d,(214,210,202),24)
def curtain(d):
    d.rectangle((0,0,W,H),fill=(52,74,84))
    for i in range(8):
        k=R.uniform(.8,1.25); x=i*128
        for y in range(H): t=y/H; d.line((x,y,x+128,y),fill=tuple(int(v*k*(1.25-.45*t)) for v in(70,112,124)))
    for i in range(9): d.rectangle((i*128-4,0,i*128+4,H),fill=(168,176,178))
    d.rectangle((0,H-54,W,H),fill=(44,60,68)); d.rectangle((0,H-60,W,H-52),fill=(168,176,178))
def shop(d):
    for a,c in((40,(70,110,150)),(540,(150,72,54))):
        d.rectangle((a,130,a+440,H),fill=c)
        for y in range(136,H,18): d.line((a,y,a+440,y),fill=tuple(int(v*.72) for v in c),width=6)
        d.rectangle((a-8,120,a+448,134),fill=(196,190,180))
    d.rectangle((20,24,W-20,104),fill=(238,234,224),outline=(170,164,154),width=4)
def hotel(d): d.rectangle((26,30,486,430),fill=(176,170,158)); d.rectangle((538,30,998,430),fill=(176,170,158)); glass(d,(44,66,468,424),tint=(46,104,134),bars=2,frame=(150,160,164)); glass(d,(556,66,980,424),tint=(46,104,134),bars=2,frame=(150,160,164)); d.rectangle((26,330,486,344),fill=(214,226,230)); d.rectangle((538,330,998,344),fill=(214,226,230)); slab(d,(236,230,216),30)
def punched(d): [glass(d,(x,130,x+110,310),tint=(44,58,68),bars=0,frame=(208,208,204)) for x in(80,330,590,840)]; slab(d,(224,221,214),14)
def shed(d):
    for x in range(0,W,22): d.rectangle((x,0,x+10,H),fill=(196,198,196)); d.line((x+11,0,x+11,H),fill=(150,152,150),width=3)
for n,fn in dict(villa=villa,claustra=claustra,balcony=balcony,office=office,curtain=curtain,shop=shop,hotel=hotel,punched=punched,shed=shed).items(): save(f(fn),f'f_{n}.jpg',88)
save(f(cement,(176,172,165)),'f_cement.jpg',88)
# The port wall. Original patterns, not the artists' murals: bands, suns, waves, fish, palms and cloth motifs.
def mural():
    w,h=4096,256; C=[(214,58,44),(242,176,40),(28,120,86),(28,86,150),(238,226,200),(232,112,40),(92,44,110),(20,30,44),(240,138,160),(70,178,190)]; im=Image.new('RGB',(w,h)); d=ImageDraw.Draw(im)
    for i in range(16):
        x=i*256; c=[C[k] for k in R.permutation(len(C))[:5]]; d.rectangle((x,0,x+256,h),fill=c[0]); k=i%8
        if k==0:
            for r in range(120,0,-24): d.ellipse((x+128-r,h-20-r,x+128+r,h-20+r),fill=c[1+(r//24)%3])
        elif k==1:
            for j in range(9):
                for q in range(5): d.polygon([(x+q*64-32*(j%2),j*32+32),(x+q*64+32-32*(j%2),j*32),(x+q*64+64-32*(j%2),j*32+32)],fill=c[1+(j+q)%4])
        elif k==2:
            for j in range(7): d.line([(x+t,40+j*32+18*np.sin(t/256*4*np.pi+j)) for t in range(0,257,8)],fill=c[1+j%4],width=16)
        elif k==3:
            for q in range(3): X,Y=x+30+q*76,60+(q%2)*80; d.ellipse((X,Y,X+58,Y+32),fill=c[1+q]); d.polygon([(X+52,Y+16),(X+74,Y),(X+74,Y+32)],fill=c[1+q]); d.ellipse((X+10,Y+10,X+17,Y+17),fill=c[4])
            d.rectangle((x,h-40,x+256,h),fill=c[4])
        elif k==4:
            for q in range(2):
                X=x+70+q*110; d.line((X,h,X+16,90),fill=c[1],width=12)
                for a in range(0,360,45): d.line((X+16,90,X+16+58*np.cos(np.radians(a)),90+36*np.sin(np.radians(a))+10),fill=c[2],width=10)
        elif k==5:
            for q in range(4):
                for j in range(4): X,Y=x+q*64,j*64; d.rectangle((X+4,Y+4,X+60,Y+60),fill=c[1+(q+j)%4]); d.polygon([(X+32,Y+12),(X+52,Y+32),(X+32,Y+52),(X+12,Y+32)],fill=c[0])
        elif k==6:
            for r in range(5): d.arc((x+20+r*20,30+r*20,x+236-r*20,330-r*20),180,360,fill=c[1+r%4],width=16)
        else:
            for q in range(8): d.polygon([(x+128,128),(x+128+260*np.cos(q*np.pi/4),128+260*np.sin(q*np.pi/4)),(x+128+260*np.cos(q*np.pi/4+.39),128+260*np.sin(q*np.pi/4+.39))],fill=c[1+q%4])
            d.ellipse((x+88,88,x+168,168),fill=c[4])
    a=np.asarray(im).astype(np.float32); return Image.fromarray(np.clip(a*.94+R.normal(0,6,(h,w,1))+noise(1024,256)[:, :,None].repeat(4,1)*14,0,255).astype(np.uint8))
save(mural(),'mural.jpg',84)
# Leaves, with see-through gaps
def frond():
    w,h=512,192; im=Image.new('RGBA',(w*2,h*2),(96,122,52,0)); d=ImageDraw.Draw(im); d.line((0,h,w*2,h),fill=(150,152,84,255),width=10)
    for i in range(70):
        x=30+i*13.6; L=h*.96*np.sin(min(1,(i+6)/22)*np.pi/2)*(1-(i/76)**3)
        for s in(-1,1): k=R.uniform(.8,1.2); d.line((x,h,x+70+R.uniform(-8,8),h+s*L*R.uniform(.86,1)),fill=(int(88*k),int(122*k),int(48*k),255),width=9)
    return im.resize((w,h),Image.LANCZOS)
frond().save(f'{OUT}/frond.png')
def leaves():
    w=512; im=Image.new('RGBA',(w,w),(70,96,44,0)); d=ImageDraw.Draw(im)
    for _ in range(620):
        a=R.uniform(0,2*np.pi);r=235*np.sqrt(R.random());x,y=256+r*np.cos(a),256+r*np.sin(a);k=R.uniform(.55,1.35);t=R.uniform(0,np.pi);l,b=R.uniform(16,26),R.uniform(7,11);p=[(x+l*np.cos(t),y+l*np.sin(t)),(x-b*np.sin(t),y+b*np.cos(t)),(x-l*np.cos(t),y-l*np.sin(t)),(x+b*np.sin(t),y-b*np.cos(t))];d.polygon(p,fill=(int(74*k),int(106*k),int(44*k),255))
    return im
leaves().save(f'{OUT}/leaves.png'); save(surf((138,122,102),256,256,50,14,octs=(4,64,128)),'bark.jpg')
# Small waves, as a normal map
n=sum(noise(256,256,octs=(o,)) for o in(8,16,32)); gx=np.roll(n,-1,1)-np.roll(n,1,1); gy=np.roll(n,-1,0)-np.roll(n,1,0); v=np.dstack((-gx*5,-gy*5,np.ones_like(n))); v/=np.linalg.norm(v,axis=2,keepdims=True); save(Image.fromarray(((v*.5+.5)*255).astype(np.uint8)),'waves.jpg',92)

# --- Surfaces of the renovated boulevard
def granite():
    im=surf((201,166,152),512,512,30,9,octs=(8,32,128)); d=ImageDraw.Draw(im)
    for r in range(4):
        for c in range(4):
            s=int(R.integers(-9,9)); x,y=c*128+(r%2)*64,r*128
            for o in (0,-512): d.rectangle((x+o,y,x+o+126,y+126),outline=(164,132,120)); 
    return im
save(granite(),'granite.jpg')
def slabs():
    im=surf((205,196,182),512,512,20,8); d=ImageDraw.Draw(im)
    for r in range(8):
        for c in range(-1,5):
            x,y=c*128+(r%2)*64,r*64; s=int(R.integers(-8,8)); d.rectangle((x,y,x+126,y+62),fill=(207+s,198+s,184+s),outline=(166,157,144))
    return Image.fromarray(np.clip(np.asarray(im)+R.normal(0,5,(512,512,1)),0,255).astype(np.uint8))
save(slabs(),'slabs.jpg')
def hedge():
    w=512; im=Image.new('RGB',(w,w),(46,70,26)); d=ImageDraw.Draw(im)
    for i in range(5200):
        x,y=R.uniform(0,w),R.uniform(0,w); k=R.uniform(.6,1.4)*(0.7+0.4*i/5200); t=R.uniform(0,np.pi); l,b=R.uniform(8,13),R.uniform(4,6)
        for ox in (-w,0,w):
            if abs(x+ox-w/2)<w/2+16: d.polygon([(x+ox+l*np.cos(t),y+l*np.sin(t)),(x+ox-b*np.sin(t),y+b*np.cos(t)),(x+ox-l*np.cos(t),y-l*np.sin(t)),(x+ox+b*np.sin(t),y-b*np.cos(t))],fill=(min(255,int(120*k)),min(255,int(146*k)),int(44*k)))
    return im
save(hedge(),'hedge.jpg')
def panel():
    im=surf((190,174,154),512,512,10,3); d=ImageDraw.Draw(im)
    for y in range(0,512,73): d.line((0,y,512,y),fill=(150,134,116),width=3)
    for x in range(0,512,256): d.line((x,0,x,512),fill=(150,134,116),width=2)
    return im
save(panel(),'panel.jpg')
def strip(d):
    for x in (180,700): glass(d,(x,-20,x+130,H+20),tint=(58,84,104),bars=1,frame=(214,214,210)); [d.rectangle((x,y,x+130,y+10),fill=(214,214,210)) for y in range(0,H,121)]
def louvre(d):
    d.rectangle((0,0,W,H),fill=(70,84,92))
    for x in range(0,W,64): d.rectangle((x,0,x+34,H),fill=(222,220,212)); d.line((x+35,0,x+35,H),fill=(120,118,112),width=4)
    d.rectangle((0,H-26,W,H),fill=(214,210,202))
def ribbonwin(d): glass(d,(0,110,W,330),tint=(74,118,138),bars=11,frame=(222,224,222)); ac(d,300,372); ac(d,760,372); slab(d,(206,190,164),16)
for n,fn in dict(strip=strip,louvre=louvre,ribbon=ribbonwin).items(): save(f(fn),f'f_{n}.jpg',88)
def stone():
    im=surf((196,170,136),512,512,20,7); d=ImageDraw.Draw(im); C=[(204,170,128),(186,150,112),(214,190,154),(170,140,112),(196,160,120),(222,204,174)]
    for r in range(12):
        x=-int(R.integers(0,60)); h=512/12
        while x<512: w=int(R.integers(50,120)); d.rectangle((x,r*h,x+w-3,r*h+h-3),fill=C[int(R.integers(6))],outline=(140,118,94)); x+=w
    return Image.fromarray(np.clip(np.asarray(im)+R.normal(0,6,(512,512,1)),0,255).astype(np.uint8))
save(stone(),'stone.jpg')
def lattice():
    im=Image.new('RGBA',(256,256),(214,202,182,0)); d=ImageDraw.Draw(im); c=(214,202,182,255)
    for k in (0,128,256): d.line((k,0,k,256),fill=c,width=16); d.line((0,k,256,k),fill=c,width=16)
    for x in (0,128):
        for y in (0,128): d.polygon([(x+64,y+8),(x+120,y+64),(x+64,y+120),(x+8,y+64)],outline=c,width=13)
    return im
lattice().save(f'{OUT}/lattice.png')
