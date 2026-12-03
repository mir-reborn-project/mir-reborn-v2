"""The style board (owner, 2026-12-03; STYLE.md): the Yes row, the No rows, their colours,
an in-game shot and the five rules, with each piece's numbers, written to
tools/mockups/style_board.png. Run from the repository root: python3 tools/style_board.py

stats(png) is the measure STYLE.md's numbers come from (T101's tools/style_check.py uses it):
over the sprite's opaque pixels (alpha > 0.6),
  sat    mean HSV saturation;
  val    mean HSV value;
  detail mean |Laplacian| of luminance x 100, inside the sprite (2 px from its edge);
  flat   share of inner pixels whose 3x3 luminance std is under 0.008 (a flat fill);
  candy  ("pure colour") share of pixels with saturation > 0.55 and value > 0.45.
"""
import glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont

def stats(p):
    im = np.asarray(Image.open(p).convert("RGBA")).astype(np.float32)/255
    a = im[...,3] > 0.6
    if a.sum() < 50: return None
    rgb = im[...,:3]
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = np.where(mx>0.02, (mx-mn)/np.maximum(mx,1e-6), 0)
    lum = rgb @ np.array([0.2126,0.7152,0.0722])
    pd=np.pad(lum,1,mode='edge'); lap=np.abs(4*lum-pd[:-2,1:-1]-pd[2:,1:-1]-pd[1:-1,:-2]-pd[1:-1,2:])
    def box(x):
        q=np.pad(x,1,mode='edge'); return sum(q[i:i+x.shape[0],j:j+x.shape[1]] for i in range(3) for j in range(3))/9
    loc = np.sqrt(np.maximum(box(lum*lum)-box(lum)**2,0))
    inner = (box(a.astype(np.float32))>0.999)
    flat = (loc[inner] < 0.008).mean()
    # chroma "purity": share of pixels with sat>0.55 and value>0.45 (candy colours)
    candy = ((sat>0.55)&(mx>0.45))[a].mean()
    return dict(sat=sat[a].mean(), val=mx[a].mean(), lum_p95=np.percentile(lum[a],95),
                detail=lap[inner].mean()*100, flat=flat, candy=candy)


T='tiles/saltmere/'
# The calibration sets: every YES piece passes tools/style_check.py, every NO/NO_TOO piece fails.
YES=[('cottage','bld_kit_cottage_a'),('rock face','rock_run_x4_0'),('rampart','rock_rampart_x4_0'),('well','prop_well_0'),('woodpile','prop_woodpile_0'),('tree','prop_tree_0')]
NO=[('wheat (painted)','decal_wheat_0'),('sprouts (painted)','decal_sprouts_0'),('tuft (painted)','decal_tuft_0'),('hedge (painted)','hedge_side'),
    ('haystack (drawn)','prop_haystack_0'),('scarecrow (drawn)','prop_scarecrow_0'),('ship (drawn)','prop_ship_0'),('cave mouth (drawn)','cave_mouth'),
    ('fox (fox.zip)','sprites/fox/Idle_135.png')]
NO_TOO=[  # passed at Gate 12; replace (owner, 2026-12-03)
    ('stall awning','prop_stall3x1_0'),('stall awning','prop_stall1x3_1')]
def path(fn): return fn if '/' in fn else T+fn+'.png'


def main():
    F=glob.glob('fonts/*.ttf'); H=ImageFont.truetype([x for x in F if 'Marcellus' in x][0],34); H2=ImageFont.truetype([x for x in F if 'Marcellus' in x][0],24)
    fs=ImageFont.truetype([x for x in F if 'Spectral' in x][0],17); fb=ImageFont.truetype([x for x in F if 'Spectral' in x][0],20)
    GOLD=(214,190,130); TXT=(225,216,198); DIM=(165,158,142)
    W=1880; CW=205
    def cell(fn,cw,ch):
        im=Image.open(path(fn)).convert('RGBA')
        if 'hedge' in fn: im=im.crop((0,0,128,64))
        if fn.startswith('sprites'): im=im.crop((0,0,min(im.width,im.height*1),im.height))
        k=min((cw-16)/im.width,(ch-16)/im.height); im=im.resize((max(1,int(im.width*k)),max(1,int(im.height*k))),Image.LANCZOS)
        bg=Image.new('RGBA',(cw,ch),(58,54,46,255)); bg.alpha_composite(im,((cw-im.width)//2,(ch-im.height)//2)); return bg.convert('RGB')
    def swatches(fns,n=16):
        px=[]
        for fn in fns:
            a=np.asarray(Image.open(path(fn)).convert('RGBA')); m=a[...,3]>150; px.append(a[...,:3][m][::7])
        p=np.concatenate(px)[None]; q=Image.fromarray(p.astype(np.uint8)).quantize(n,method=Image.Quantize.MEDIANCUT)
        pal=np.array(q.getpalette()[:n*3]).reshape(-1,3); cnt=np.bincount(np.asarray(q).ravel(),minlength=n)
        pal=pal[np.argsort(-cnt)]; return [tuple(int(v) for v in c) for c in pal]
    rows=[]
    img=Image.new('RGB',(W,2600),(22,20,18)); d=ImageDraw.Draw(img); y=18
    d.text((24,y),"Style board (owner, 2026-12-03): the look every piece is held to",font=H,fill=GOLD); y+=50
    d.text((24,y),"Pre-rendered like a 2000s Korean MMO: real 3D renders of photographed materials, worn and muted, one sun, real size.",font=fb,fill=TXT); y+=44
    def strip(title,sub,items,cw,ch,numbers=True):
        nonlocal y
        d.text((24,y),title,font=H2,fill=GOLD); d.text((24+d.textlength(title,font=H2)+16,y+5),sub,font=fs,fill=DIM); y+=38
        for i,(n,fn) in enumerate(items):
            x=24+i*(cw+8); img.paste(cell(fn,cw,ch),(x,y))
            d.text((x,y+ch+6),n,font=fs,fill=TXT)
            if numbers:
                s=stats(path(fn))
                if cw>=250: d.text((x,y+ch+27),f"sat {s['sat']:.2f}  flat {s['flat']*100:.0f}%  pure {s['candy']*100:.0f}%",font=fs,fill=DIM)
                else:
                    d.text((x,y+ch+27),f"sat {s['sat']:.2f}  flat {s['flat']*100:.0f}%",font=fs,fill=DIM); d.text((x,y+ch+48),f"pure colour {s['candy']*100:.0f}%",font=fs,fill=DIM)
        y+=ch+(62 if cw>=250 else 84)
    strip("Yes","Blender renders of photo-scanned stone, timber, thatch and bark; grime at the foot; nothing new",YES,300,250)
    strip("No","painted or drawn in code (flat fills, clean shapes, candy colours), or bought in another style",NO,CW-8+8-8,200)
    strip("No, too","passed with the plaza at Gate 12, yet the flattest colour in the market: re-render the canvas from a photo (owner, 2026-12-03)",NO_TOO,300,220)
    # colours
    d.text((24,y),"Colours",font=H2,fill=GOLD); d.text((24+d.textlength("Colours",font=H2)+16,y+5),"the 16 commonest in each group, commonest first",font=fs,fill=DIM); y+=40
    for lab,fns in [("Yes",[f for _,f in YES]),("No",[f for _,f in NO])]:
        d.text((24,y+12),lab,font=fb,fill=TXT)
        for i,c in enumerate(swatches(fns)): d.rectangle((100+i*62,y,100+i*62+56,y+48),fill=c)
        y+=60
    y+=14
    # in-game strip
    d.text((24,y),"In the game",font=H2,fill=GOLD); d.text((24+d.textlength("In the game",font=H2)+16,y+5),"T98's shot: the rampart, houses and people pass; the painted crops and hedges beside them do not",font=fs,fill=DIM); y+=40
    g=Image.open('tools/mockups/rampart.png').convert('RGB').crop((0,0,1920,1080)); g=g.resize((W-48,int(1080*(W-48)/1920)),Image.LANCZOS).crop((0,0,W-48,820))
    img.paste(g,(24,y)); y+=g.height+22
    rules=["1  Everything in the world is rendered in Blender with the shared camera, sun and passes; nothing is painted in code or drawn by hand.",
           "2  Materials are photographs or scans at real size; a texture made in code starts from a photo (tinted, masked, cut), never a flat fill.",
           "3  Wear everywhere: damp and dirt at the foot, moss, streaks, chips. Nothing new, clean or evenly coloured.",
           "4  Muted earth, timber, stone and straw; cloth and paint faded (brick red, dull indigo, grey whitewash). Bright colour only in light: fire, lamps, spells.",
           "5  Every draft is shown beside the Yes row before you see it, and passes the art check and the art lead first."]
    for r in rules: d.text((24,y),r,font=fs,fill=TXT); y+=26
    img=img.crop((0,0,W,y+16)); img.save('tools/mockups/style_board.png',optimize=True); print(img.size)


if __name__ == "__main__":
    main()
