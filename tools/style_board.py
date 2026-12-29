"""The style board (owner, 2026-12-03; STYLE.md): the Yes row, the No rows, their colours,
an in-game shot and the five rules, with each piece's numbers, written to
tools/mockups/style_board.png. Run from the repository root: python3 tools/style_board.py
--audit (T102) writes tools/mockups/style_audit.png instead: the Yes row, then every asset
tools/style_check.py --all puts out of range, grouped (decals, block textures, props,
characters) and worst first, then WATCH (in range or excepted, worth a look).

stats(png) is the measure STYLE.md's numbers come from (T101's tools/style_check.py uses it):
over the sprite's opaque pixels (alpha > 0.6),
  sat    mean HSV saturation;
  val    mean HSV value;
  detail mean |Laplacian| of luminance x 100, inside the sprite (2 px from its edge);
  flat   share of inner pixels whose 3x3 luminance std is under 0.008 (a flat fill);
  candy  ("pure colour") share of pixels with saturation > 0.55 and value > 0.45;
  black  share of pixels with luminance under 0.03: shade with no material left in it.
"""
import glob, re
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
                detail=lap[inner].mean()*100, flat=flat, candy=candy, black=(lum[a]<0.03).mean())


T='tiles/saltmere/'
# The calibration sets: every YES piece passes tools/style_check.py, every NO/NO_TOO piece fails.
YES=[('cottage','bld_kit_cottage_a'),('rock face','rock_run_x4_0'),('rampart','rock_rampart_x4_0'),('well','prop_well_0'),('woodpile','prop_woodpile_0'),('tree','prop_tree_0')]
# The No rows' pieces have all been replaced since: these are the copies the board was drawn from (2026-12-03; T187).
NB='tools/mockups/style_no/'
NO=[('wheat (painted)',NB+'decal_wheat_0.png'),('sprouts (painted)',NB+'decal_sprouts_0.png'),('tuft (painted)',NB+'decal_tuft_0.png'),('hedge (painted)',NB+'hedge_side.png'),
    ('haystack (drawn)',NB+'prop_haystack_0.png'),('scarecrow (drawn)',NB+'prop_scarecrow_0.png'),('ship (drawn)',NB+'prop_ship_0.png'),('cave mouth (drawn)',NB+'cave_mouth.png'),
    ('fox (fox.zip)',NB+'fox_Idle_135.png')]
NO_TOO=[  # passed at Gate 12; replace (owner, 2026-12-03)
    ('stall awning',NB+'prop_stall3x1_0.png'),('stall awning',NB+'prop_stall1x3_1.png')]
def path(fn): return fn if '/' in fn else T+fn+'.png'
# Off the Yes row (owner, 2026-12-28): a piece stands on it for what it looks like, never because it was passed. The town's wall
# is up to 42% black and the art lead gave it 5 and 4 of 10 unnamed. T206 made it again: the Joiner 8, the
# art lead 6, so it stays off until both give it 7.
OFF={'rampart'}
YES=[y for y in YES if y[0] not in OFF]


# T102: in range (or excepted) by the numbers, yet worth the owner's look (the card's survey).
WATCH=[('ship (drawn)','tiles/saltmere/prop_ship.png'),('rook','sprites/rook'),('boar','sprites/boar'),
       ('bronze blade (excepted)','sprites/hero_w_m_bronze'),('fang blade (excepted)','sprites/hero_w_m_fang')]
# Where each OUT asset is seen in the game (asset key without its variant number).
WHERE={'decal_wheat':"the farm's fields",'decal_sprouts':"the farm's fields",'decal_tuft':'heather tufts on the heath',
       'decal_flowers':"the grass's flowers",'decal_rug':'floor rugs indoors','decal_bones':"the Warrens' floor",
       'hedge_side':"the fields' hedges",'hedge_top':"the fields' hedges",'rock_top':'crag tops by the caves',
       'wall_top':"the Warrens' walls",'cave_mouth':'both dungeon mouths','prop_haystack':'the farm','prop_scarecrow':'the farm',
       'prop_stall3x1':"awning canvas only",'prop_stall1x3':"awning canvas only",'fox':'the wilds round town',
       'prop_ship':'the harbour','rook':'the north-east wood','boar':'the north-east wood',
       'hero_w_m_bronze':"the hero's bronze blade",'hero_w_m_fang':"the hero's fang blade"}
GROUPS=[('Decals','decal'),('Block textures','block'),('Props','prop'),('Characters','character')]


def first_frame(im):
    """A sprite strip's first frame: from the first opaque column to the first empty one after it."""
    col=(np.asarray(im)[...,3]>8).any(0); xs=np.nonzero(col)[0]
    if not len(xs): return im
    x0=xs[0]; gap=np.nonzero(~col[x0:])[0]
    x1=x0+gap[0] if len(gap) else min(im.width,x0+im.height)
    return im.crop((x0,0,x1,im.height))


def audit_image(key):
    if key.startswith('sprites/'):
        f=key+'/Idle_135.png' if glob.glob(key+'/Idle_135.png') else sorted(glob.glob(key+'/*.png'))[0]
        return first_frame(Image.open(f).convert('RGBA'))
    f=key if glob.glob(key) else key[:-4]+'_0.png'
    im=Image.open(f).convert('RGBA')
    if 'hedge_side' in f: im=im.crop((0,0,128,64))
    return im


def audit():
    import style_check as sc
    F=glob.glob('fonts/*.ttf'); mar=[x for x in F if 'Marcellus' in x][0]; spe=[x for x in F if 'Spectral' in x][0]
    H=ImageFont.truetype(mar,34); H2=ImageFont.truetype(mar,24); fs=ImageFont.truetype(spe,16); fb=ImageFont.truetype(spe,20)
    GOLD=(214,190,130); TXT=(225,216,198); DIM=(165,158,142); RED=(200,120,96)
    W=1880; CW=224; CH=190; PER=8
    rows={k:[] for _,k in GROUPS}
    for key,files in sc.group(glob.glob('**/*.png',recursive=True)).items():
        m=sc.measure(sorted(files));  kind=sc.kind_of(files[0])
        if not m: continue
        v,why=sc.verdict(key,kind,m)
        if v!='OUT': continue
        bad=max((x/l for x,l in zip((m['sat'],m['flat'],m['candy']),sc.RANGES[kind]) if l), default=0)
        rows[kind].append((bad,key,m,why))
    img=Image.new('RGB',(W,4000),(22,20,18)); d=ImageDraw.Draw(img); y=18
    n_out=sum(len(r) for r in rows.values())
    d.text((24,y),f"Style audit (T102): the {n_out} assets out of STYLE.md's range, worst first",font=H,fill=GOLD); y+=50
    d.text((24,y),"tools/style_check.py --all, 2026-12-03. Each cell: the asset (first variant or frame), where it is seen, its numbers, the range it breaks.",font=fb,fill=TXT); y+=40
    def tile(im,cw,ch,maxk=6):
        k=min((cw-14)/im.width,(ch-14)/im.height,maxk); im=im.resize((max(1,int(im.width*k)),max(1,int(im.height*k))),Image.LANCZOS if k<2 else Image.NEAREST)
        bg=Image.new('RGBA',(cw,ch),(58,54,46,255)); bg.alpha_composite(im,((cw-im.width)//2,(ch-im.height)//2)); return bg.convert('RGB')
    def label(x,yy,name,m,why,col):
        d.text((x,yy),name,font=fb,fill=TXT)
        d.text((x,yy+24),f"sat {m['sat']:.2f}  flat {m['flat']*100:.0f}%  pure {m['candy']*100:.0f}%",font=fs,fill=DIM)
        for i,line in enumerate(why.split('; ')[:2]): d.text((x,yy+44+i*19),line,font=fs,fill=col)
    # the Yes row, small
    d.text((24,y),"Yes",font=H2,fill=GOLD); d.text((24+d.textlength("Yes",font=H2)+16,y+5),"the board's target row (style_board.png)",font=fs,fill=DIM); y+=36
    for i,(n,fn) in enumerate(YES):
        x=24+i*(300+8); img.paste(tile(Image.open(path(fn)).convert('RGBA'),300,200),(x,y)); s=stats(path(fn))
        d.text((x,y+206),n,font=fb,fill=TXT); d.text((x,y+230),f"sat {s['sat']:.2f}  flat {s['flat']*100:.0f}%  pure {s['candy']*100:.0f}%",font=fs,fill=DIM)
    y+=268
    def grid(items,col):
        nonlocal y
        for i,(name,key,m,why,*mk) in enumerate(items):
            if i and i%PER==0: y+=CH+92
            x=24+(i%PER)*(CW+8); img.paste(tile(audit_image(key),CW,CH,*mk),(x,y)); label(x,y+CH+4,name,m,why,col)
        y+=CH+100
    def short(key): return re.sub(r'\.png$','',key.split('/')[-1]) if not key.startswith('sprites/') else key.split('/')[-1]
    for title,kind in GROUPS:
        items=sorted(rows[kind],reverse=True)
        if not items: continue
        lo,hi=[r for r in sc.RANGES[kind]][:2],sc.RANGES[kind]
        rng='  '.join(f"{n} <= {v:.2f}" for n,v in zip(('sat','flat','pure'),hi) if v is not None)
        d.text((24,y),title,font=H2,fill=GOLD); d.text((24+d.textlength(title,font=H2)+16,y+5),f"{len(items)} out; range {rng}",font=fs,fill=DIM); y+=36
        grid([(short(k)+('  (Warrens)' if '/warrens/' in k else ''),k,m,WHERE.get(re.sub(r'\.png$','',short(k)),'')+'; '+why) for _,k,m,why in items],RED)
    d.text((24,y),"Worth a look",font=H2,fill=GOLD); d.text((24+d.textlength("Worth a look",font=H2)+16,y+5),"in range or excepted, from the card's survey; the sprites at 1:1 (game size) beside a hero frame",font=fs,fill=DIM); y+=36
    hero=sorted(glob.glob('sprites/hero_sellsword_m_*'))[0]
    w=[('hero (for scale)',hero,sc.measure(sorted(glob.glob(hero+'/*.png'))),'game size',1)]
    for n,key in WATCH:
        files=sorted(glob.glob(key+'/*.png')) if key.startswith('sprites/') else sorted(glob.glob(key[:-4]+'_*.png'))
        w.append((n,key,sc.measure(files),WHERE.get(short(key).replace('.png',''),''))+((1,) if key.startswith('sprites/') else ()))
    grid(w,DIM)
    img=img.crop((0,0,W,y)); img.save('tools/mockups/style_audit.png',optimize=True); print(img.size)


def main():
    F=glob.glob('fonts/*.ttf'); H=ImageFont.truetype([x for x in F if 'Marcellus' in x][0],34); H2=ImageFont.truetype([x for x in F if 'Marcellus' in x][0],24)
    fs=ImageFont.truetype([x for x in F if 'Spectral' in x][0],17); fb=ImageFont.truetype([x for x in F if 'Spectral' in x][0],20)
    GOLD=(214,190,130); TXT=(225,216,198); DIM=(165,158,142)
    W=1880; CW=205
    def cell(fn,cw,ch):
        im=Image.open(path(fn)).convert('RGBA')
        if 'hedge' in fn: im=im.crop((0,0,128,64))
        if 'fox' in fn: im=im.crop((0,0,min(im.width,im.height*1),im.height))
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
    d.text((24,y),"In the game",font=H2,fill=GOLD); d.text((24+d.textlength("In the game",font=H2)+16,y+5),"T98's shot: the people pass; the black wall and the painted crops and hedges do not",font=fs,fill=DIM); y+=40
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
    import sys
    audit() if sys.argv[1:] == ["--audit"] else main()
