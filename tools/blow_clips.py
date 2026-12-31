"""Old against new, moving, for the owner's phone (owner request, 2026-12-26): a page that plays two films of each fight in step,
marked only A and B, at the game's speed, half, a quarter or picture by picture. They pick the better of each, then see which is new.

The reviewers judge still strips that skip pictures; a clip in motion is the owner's to judge. T197's rat was a tie to the
Swordmaster (5.5 and 6) and plainly better to the owner.

  python3 tools/blow_clips.py <old films> <new films> <out dir> bite_gnawer=Rat bite_crawler=Crab [--ask "Which looks hit?"]

The films are tools/tests/fight_film.gd's, with pictures (under xvfb-run), the same fights in both folders. For the old ones film a
`git worktree` of the commit before the change (copy `.godot` into it first, or its import takes minutes). Writes index.html and two
sheets a fight. Make a private artifact of the whole folder; the picks stay on the owner's phone, so ask for the line that "Copy my
picks" gives. Which letter is new is drawn by lot and stands only in the page: don't say it before they have picked.
"""
import argparse, json, secrets, sys
from pathlib import Path
from PIL import Image, ImageStat

START = 4                       # the first frames of a film are the window warming up
BOX = (50, 62, 400, 292)        # of fight_film.gd's CROP: the hero, the foe on his right, both bars
COLS = 8


def pictures(d, film):
    """A film's pictures (every other frame, so 30 a second) and the number of the one its blow lands in."""
    f, at = json.loads((Path(d) / f"{film}.json").read_text()), sorted((Path(d) / film).glob("*.png"))
    fr, lead = f["frames"], f["lead"]
    blow = next((i for i in range(lead + 1, len(fr)) if any(fr[i][k] < fr[lead][k] for k in ("hero_hp", "foe_hp"))), None)
    at = [p for p in at if int(p.stem) >= START]
    if not at:
        sys.exit(f"{d}/{film}: no pictures. Film it under xvfb-run, not --headless")
    tall = Image.open(at[0]).height - 330      # a tall foe's film (fight_film.gd TALLER)
    box = BOX if tall <= 0 else (BOX[0], 12, BOX[2], BOX[3] + tall)
    return [Image.open(p).convert("RGB").crop(box) for p in at], None if blow is None else (blow + 1 - START) // 2


def light(p):
    return ImageStat.Stat(p.convert("L")).mean[0]


def make(old, new, out, fights, ask):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    rows, size = [], None
    for n, (film, name) in enumerate(fights, 1):
        (was, hit0), (now, hit1) = pictures(old, film), pictures(new, film)
        if abs(light(was[0]) - light(now[0])) > 10:
            sys.exit(f"{film}: one of the two is far brighter than the other (T197: a film once held only a white glow). Look at them, film again")
        size = size or was[0].size
        if {was[0].size, now[0].size} != {size}:
            sys.exit(f"{film}: its pictures are not of the others' size; a tall foe's fights go on a page of their own")
        count, letter = min(len(was), len(now)), secrets.choice("ab")
        for l in "ab":
            w, h = was[0].size
            sheet = Image.new("RGB", (COLS * w, -(-count // COLS) * h))
            for i, p in enumerate((now if l == letter else was)[:count]):
                sheet.paste(p, (i % COLS * w, i // COLS * h))
            sheet.save(out / f"{n}-{l}.webp", quality=86, method=6)
        rows.append({"id": str(n), "name": name, "n": count, "new": letter})
        print(f"{name}: {count} pictures, the blow in {hit0} (old) and {hit1} (new)" + ("" if hit0 == hit1 else ": NOT in step"))
    data = json.dumps({"fights": rows, "cols": COLS, "w": size[0], "h": size[1], "store": "blow-clips-" + secrets.token_hex(4)})
    page = PAGE.replace("@DATA@", data.replace("<", "\\u003c")).replace("@ASK@", ask.replace("&", "&amp;").replace("<", "&lt;"))
    (out / "index.html").write_text(page)


PAGE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Old and new blows</title>
<meta name="claude:search" content="A blind test of animations from an isometric action game. Two looping clips of the same fight, A and B, play in step at real, half or quarter speed or picture by picture. The viewer picks the better one of each pair, then reveals which is new. Dark stone and gold look. An A/B animation comparison.">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Marcellus+SC&family=Spectral:wght@400;600&display=swap">
<style>
:root{color-scheme:dark;--bg:#1c1a17;--slab:#2a2723;--line:#4a4338;--ink:#ece5d6;--soft:#b9ae9a;--gold:#d9b25f}
*{box-sizing:border-box;min-width:0}
[hidden]{display:none!important}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.5 Spectral,Georgia,serif;overflow-x:clip}
main{max-width:1240px;margin:auto;padding:14px 16px 40px}
h1{font:400 25px/1.1 "Marcellus SC",Georgia,serif;margin:0 0 4px}
p{margin:0;max-width:65ch}
button{font:600 16px/1.2 Spectral,Georgia,serif;color:var(--ink);background:var(--slab);border:1px solid var(--line);border-radius:4px;min-height:44px;padding:8px 4px;cursor:pointer}
button:focus-visible,input:focus-visible{outline:2px solid var(--gold);outline-offset:2px}
button[aria-pressed=true]{background:var(--gold);border-color:var(--gold);color:#1c1a17}
.row{display:grid;gap:8px;margin-top:10px}
#stage{display:grid;gap:4px;margin:10px -16px 0;background:#000}
figure{margin:0;position:relative}
canvas{display:block;width:100%;background:#0d0c0a}
figcaption{position:absolute;left:12px;top:8px;font:400 26px/1 "Marcellus SC",Georgia,serif;color:var(--gold);text-shadow:0 0 6px #000,0 0 2px #000}
#step{grid-template-columns:44px 1fr 44px 5.2em;align-items:center}
input[type=range]{width:100%;height:44px;accent-color:var(--gold);margin:0}
#speed,#picks{grid-template-columns:repeat(3,minmax(0,1fr))}
h2{font:600 18px/1.3 Spectral,Georgia,serif;margin:20px 0 0}
#sum{list-style:none;margin:8px 0 0;padding:0}
#sum li{display:grid;grid-template-columns:minmax(5.5em,auto) 1fr;gap:12px;padding:7px 0;border-top:1px solid var(--line)}
#sum b{font-weight:600}.soft{color:var(--soft)}
#say{user-select:all;margin-top:10px}
@media(min-width:680px){#stage{grid-template-columns:1fr 1fr;margin-inline:0}#speed,#step,#picks{max-width:640px}}
</style></head><body><main>
<h1>Which blow is better?</h1>
<p>One is the old attack, one the new. @ASK@</p>
<div class="row" id="fights"></div>
<div id="stage"><figure><canvas id="ca" role="img" aria-label="Clip A"></canvas><figcaption id="la">A</figcaption></figure><figure><canvas id="cb" role="img" aria-label="Clip B"></canvas><figcaption id="lb">B</figcaption></figure></div>
<div class="row" id="step"><button id="back" aria-label="One picture back">&#9664;</button><input type="range" id="at" min="0" value="0" aria-label="Place in the clip"><button id="fwd" aria-label="One picture on">&#9654;</button><button id="play">Pause</button></div>
<div class="row" id="speed"></div>
<h2 id="ask"></h2>
<div class="row" id="picks"></div>
<h2>Your picks</h2>
<ul id="sum"></ul>
<div class="row"><button id="show">Show which is new</button></div>
<div id="out" hidden><p id="say"></p><div class="row"><button id="copy">Copy my picks</button></div></div>
</main>
<script>
{
const D=@DATA@, F=D.fights, REST=14, SPEEDS=[["1","Real speed"],["0.5","Half"],["0.25","Quarter"]], PICKS=[["a","A is better"],["same","The same"],["b","B is better"]];
const $=i=>document.getElementById(i), sheets={};
let now=F[0],speed=1,t=0,last=0,shown=false,picks={},playing=!matchMedia("(prefers-reduced-motion: reduce)").matches;
try{const s=JSON.parse(localStorage.getItem(D.store)||"{}");picks=s.picks||{};shown=!!s.shown}catch(e){}
const save=()=>{try{localStorage.setItem(D.store,JSON.stringify({picks,shown}))}catch(e){}};
for(const l of "ab"){const c=$("c"+l);c.width=D.w*2;c.height=D.h*2;c.style.aspectRatio=D.w+"/"+D.h}
$("fights").style.gridTemplateColumns=`repeat(${Math.min(F.length,4)},minmax(0,1fr))`;
function sheet(f,l){const id=f.id+"-"+l;if(!sheets[id]){const im=new Image();im.onload=()=>{im.ok=true;if(f===now)draw()};im.onerror=()=>{im.bad=true;if(f===now)draw()};im.src=id+".webp";sheets[id]=im}return sheets[id]}
function draw(){
  const i=Math.min(now.n-1,Math.floor(t));
  for(const l of "ab"){const c=$("c"+l),g=c.getContext("2d"),im=sheet(now,l);
    if(im.ok){g.imageSmoothingQuality="high";g.drawImage(im,i%D.cols*D.w,Math.floor(i/D.cols)*D.h,D.w,D.h,0,0,c.width,c.height)}
    else{g.fillStyle="#0d0c0a";g.fillRect(0,0,c.width,c.height);g.fillStyle="#b9ae9a";g.font="30px Georgia";g.textAlign="center";g.fillText(im.bad?"This clip did not load. Reload the page.":"Loading\u2026",c.width/2,c.height/2)}}
  $("at").max=now.n-1;$("at").value=i}
function bar(id,list,on,go){$(id).replaceChildren(...list.map(([v,s])=>{const b=document.createElement("button");b.textContent=s;b.setAttribute("aria-pressed",v===on);b.onclick=()=>go(v);return b}))}
function ui(){
  bar("fights",F.map(f=>[f.id,f.name]),now.id,v=>{now=F.find(f=>f.id===v);t=0;ui();draw()});
  bar("speed",SPEEDS,String(speed),v=>{speed=+v;playing=true;ui()});
  $("ask").textContent=now.name+": which is better?";
  bar("picks",PICKS,picks[now.id],v=>{picks[now.id]=v;save();ui()});
  $("play").textContent=playing?"Pause":"Play";
  for(const l of "ab")$("l"+l).textContent=l.toUpperCase()+(shown?(now.new===l?" new":" old"):"");
  $("sum").replaceChildren(...F.map(f=>{const p=picks[f.id],li=document.createElement("li"),b=document.createElement("b"),s=document.createElement("span");
    b.textContent=f.name;s.className=p?"":"soft";s.textContent=(!p?"Not picked yet":p==="same"?"The same":p.toUpperCase()+" is better")+(!shown?"":p&&p!=="same"?(p===f.new?" (the new one)":" (the old one)"):` (${f.new.toUpperCase()} is new)`);
    li.append(b,s);return li}));
  $("show").hidden=shown;$("out").hidden=!shown;
  $("say").textContent=F.map(f=>f.name+": "+(!picks[f.id]?"no pick":picks[f.id]==="same"?"the same":picks[f.id]===f.new?"new is better":"old is better")).join(". ")+"."}
function step(d){playing=false;t=(Math.min(now.n-1,Math.floor(t))+d+now.n)%now.n;ui();draw()}
$("back").onclick=()=>step(-1);$("fwd").onclick=()=>step(1);
$("at").oninput=e=>{playing=false;t=+e.target.value;ui();draw()};
$("play").onclick=()=>{playing=!playing;ui()};
$("show").onclick=()=>{shown=true;save();ui()};
$("copy").onclick=async()=>{let ok=true;try{await navigator.clipboard.writeText($("say").textContent)}catch(e){ok=false}$("copy").textContent=ok?"Copied":"Press and hold the line above to copy it";setTimeout(()=>$("copy").textContent="Copy my picks",2500)};
function tick(ms){const dt=Math.min(0.1,(ms-last)/1000);last=ms;
  if(playing&&sheet(now,"a").ok&&sheet(now,"b").ok){t+=dt*30*speed;if(t>=now.n+REST)t=0;draw()}
  requestAnimationFrame(tick)}
ui();draw();requestAnimationFrame(tick);
const wait=F.flatMap(f=>["a","b"].map(l=>[f,l]));(function next(){const j=wait.shift();if(!j)return;const im=sheet(...j);if(im.ok||im.bad)next();else{im.addEventListener("load",next);im.addEventListener("error",next)}})();
}
</script></body></html>
"""


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("old"), p.add_argument("new"), p.add_argument("out"), p.add_argument("films", nargs="+", metavar="FILM[=NAME]")
    p.add_argument("--ask", default="Can you tell from the body that it is about to strike?", help="what to look for, a sentence under the title")
    a = p.parse_args()
    make(a.old, a.new, a.out, [(f.partition("=")[0], f.partition("=")[2] or f) for f in a.films], a.ask)
