import os,json,math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
RAW='/private/var/folders/g8/ljmpg71538qc912yf7295l_80000gn/T/opencode/revb/final_raw'
OUT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'screenshots')
os.makedirs(OUT,exist_ok=True)
variants=['v1_swept_baseline','v2_straight_track','v3_wide_stance','v4_high_load_gurney']
views=['iso_front','iso_rear','top_planform','side_xz']

def crop_alpha(path,thresh=6):
    im=Image.open(path).convert('RGBA')
    a=np.array(im)[:,:,3]
    ys,xs=np.where(a>thresh)
    box=(int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1)
    return im.crop(box)

def make_bg(W,H,style='studio'):
    # vertical soft gradient + subtle center glow, neutral cool grey
    yy=np.linspace(0,1,H)[:,None]; xx=np.linspace(-1,1,W)[None,:]
    top=np.array([247,249,252],float); bot=np.array([229,234,241],float)
    g=top[None,None,:]*(1-yy[:,:,None]) + bot[None,None,:]*yy[:,:,None]
    g=np.broadcast_to(g,(H,W,3)).copy()
    # subtle center-top softbox radial lift
    cy,cx=H*0.32,W*0.5
    Y,X=np.mgrid[0:H,0:W]
    r=np.sqrt(((X-cx)/(W*0.72))**2+((Y-cy)/(H*0.85))**2)
    glow=np.clip(1-r,0,1)**2*7.0
    g+=glow[:,:,None]
    g=np.clip(g,0,255).astype(np.uint8)
    return Image.fromarray(g,'RGB').convert('RGBA')

def compose(raw_name,out_name,canvas_size, target_fill=0.76, margin_range=(0.10,0.15)):
    src=crop_alpha(os.path.join(RAW,raw_name))
    W,H=canvas_size
    w,h=src.size; a=w/h; A=W/H
    # choose scale so both fx,fy in [0.70,0.80], ideally .76
    # fx/fy=a/A; feasible fx range intersection
    if a>=A:
        fx_lo=max(0.70,0.70*A/a); fx_hi=min(0.80,0.80*A/a)
        target=max(0.70,min(0.76,fx_hi)) if fx_lo<=fx_hi else 0.76
        fx=np.clip(0.76,fx_lo,fx_hi) if fx_lo<=fx_hi else fx_hi
        fy=fx*A/a
    else:
        fy_lo=max(0.70,0.70*a/A); fy_hi=min(0.80,0.80*a/A)
        fy=np.clip(0.76,fy_lo,fy_hi) if fy_lo<=fy_hi else fy_hi
        fx=fy*a/A
    nw=int(round(fx*W)); nh=int(round(fy*H))
    # ensure aspect roughly preserved: fit inside
    scale=min(nw/w,nh/h); nw=int(round(w*scale)); nh=int(round(h*scale))
    src2=src.resize((nw,nh),Image.LANCZOS)
    bg=make_bg(W,H)
    ox=(W-nw)//2; oy=(H-nh)//2
    # subtle soft shadow
    alpha=src2.split()[3]
    sh=Image.new('RGBA',(W,H),(0,0,0,0))
    sh.paste(Image.new('RGBA',(nw,nh),(20,28,40,42)),(ox+int(W*0.004),oy+int(H*0.010)),alpha)
    sh=sh.filter(ImageFilter.GaussianBlur(radius=max(6,int(W*0.006))))
    bg.alpha_composite(sh)
    bg.alpha_composite(src2,(ox,oy))
    out=bg.convert('RGB')
    out.save(os.path.join(OUT,out_name),optimize=True)
    mh=ox/W; mh2=(W-ox-nw)/W; mv=oy/H; mv2=(H-oy-nh)/H
    # actual margins as fraction of dimension
    ml=(ox)/W; mr=(W-ox-nw)/W; mt=(oy)/H; mb=(H-oy-nh)/H
    # print margin in percent of each side
    print(f'{out_name}: canvas {W}x{H} src_ar {a:.3f} scale {scale:.3f} margins L{ml*100:.1f}% R{mr*100:.1f}% T{mt*100:.1f}% B{mb*100:.1f}%')
    return a,(ml,mr,mt,mb)

# choose family canvas sizes
family_canvas={
 'iso_front':(1800,804),
 'iso_rear':(1800,629),
 'top_planform':(2000,727),
 'side_xz':(1800,1176),
}
for v in variants:
    for view in views:
        raw=f'{v}_{view}_raw.png'
        out=f'{v}_{view}.png'
        compose(raw,out,family_canvas[view])

# details: composite raw frames (1800x1200) on studio bg at 1800x1200 (or 1600x1067)
def compose_detail(raw_name,out_name,W=1600,H=1067):
    im=Image.open(os.path.join(RAW,raw_name)).convert('RGBA')
    im=im.resize((W,H),Image.LANCZOS)
    bg=make_bg(W,H)
    # keep alpha content as is; raw already framed
    bg.alpha_composite(im)
    bg.convert('RGB').save(os.path.join(OUT,out_name),optimize=True)
    a=np.array(im)[:,:,3]
    ys,xs=np.where(a>6)
    print(f'{out_name}: margins L{xs.min()/W*100:.1f}% R{(W-1-xs.max())/W*100:.1f}% T{ys.min()/H*100:.1f}% B{(H-1-ys.max())/H*100:.1f}%')

compose_detail('detail_clevis_swan_neck_raw.png','detail_clevis_swan_neck.png')
# upright footplate: main + inset top-down footplate
W,H=1800,1200
main=Image.open(os.path.join(RAW,'detail_upright_footplate_raw.png')).convert('RGBA').resize((W,H),Image.LANCZOS)
inset=Image.open(os.path.join(RAW,'detail_foot_inset_raw.png')).convert('RGBA')
# crop inset to alpha bbox with small padding
ia=np.array(inset)[:,:,3]; ys,xs=np.where(ia>6)
pad=18
box=(max(0,xs.min()-pad),max(0,ys.min()-pad),min(inset.width,xs.max()+pad),min(inset.height,ys.max()+pad))
inset=inset.crop(box)
# place inset bottom right with white rounded frame
iw=int(W*0.26); ih=int(inset.height*iw/inset.width)
inset_s=inset.resize((iw,ih),Image.LANCZOS)
bg=make_bg(W,H); bg.alpha_composite(main)
# inset background panel
bx=W-iw-70; by=H-ih-70
panel=make_bg(iw+24,ih+24)
panel.alpha_composite(inset_s,(12,12))
d=ImageDraw.Draw(panel)
d.rectangle([0,0,panel.width-1,panel.height-1],outline=(90,98,110,255),width=3)
bg.alpha_composite(panel,(bx,by))
bg.convert('RGB').save(os.path.join(OUT,'detail_upright_footplate.png'),optimize=True)
print('detail_upright_footplate composite saved')
compose_detail('detail_v4_gurney_flap_raw.png','detail_v4_gurney_flap.png')
