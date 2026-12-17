"""Generate the HyperFrames project (index.html + scene files) for the transplant-shock explainer.
All beat times are written in SOURCE seconds (raw/talk.mp4) and mapped through edit/base/edl.json."""
import json, os, random, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
import svg as S

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HF = os.path.join(ROOT, "hf")
EDL = json.load(open(os.path.join(ROOT, "edit/base/edl.json")))
DUR = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                            os.path.join(HF, "assets/base.mp4")], capture_output=True, text=True).stdout)
DUR = round(DUR - 0.02, 3)


def o(t):
    """source time -> output time"""
    for e in EDL:
        if t < e["src_in"]:
            return e["out_start"]
        if t <= e["src_out"]:
            return round(e["out_start"] + (t - e["src_in"]), 3)
    return min(DUR, round(EDL[-1]["out_start"] + (t - EDL[-1]["src_in"]), 3))


def jag(n=36, amp=22, seed=1, side=44):
    r = random.Random(seed)
    pts = []
    for i in range(n + 1):
        pts.append(f"{i*100/n:.2f}% {r.random()*amp:.1f}px")
    for i in range(1, side):
        pts.append(f"calc(100% - {r.random()*amp:.1f}px) {i*100/side:.2f}%")
    for i in range(n, -1, -1):
        pts.append(f"{i*100/n:.2f}% calc(100% - {r.random()*amp:.1f}px)")
    for i in range(side - 1, 0, -1):
        pts.append(f"{r.random()*amp:.1f}px {i*100/side:.2f}%")
    return "polygon(" + ",".join(pts) + ")"


def tagclip(seed):
    r = random.Random(seed)
    L = [f"{r.random()*10:.0f}px {y}%" for y in (0, 25, 50, 75, 100)]
    R = [f"calc(100% - {r.random()*10:.0f}px) {y}%" for y in (100, 75, 50, 25, 0)]
    return "polygon(" + ",".join(L + R) + ")"


FONTS = """@font-face{font-family:"Anton";src:url("assets/fonts/Anton-Regular.ttf")}
@font-face{font-family:"Instrument Serif";font-style:italic;src:url("assets/fonts/InstrumentSerif-Italic.ttf")}"""

CSS = FONTS + """
#root{position:absolute;inset:0;overflow:hidden}
.wrap{position:absolute;inset:0}
.stage{position:absolute;inset:0}
.page{position:absolute;left:-30px;top:-20px;width:1140px;height:1960px}
.pagebg{position:absolute;inset:0;background-size:cover}
.pagegrain{position:absolute;left:30px;top:20px;width:1080px;height:1920px;background:url("assets/grain.jpg");background-size:1080px 1920px;opacity:.35;mix-blend-mode:overlay;pointer-events:none}
.pc{position:absolute;filter:drop-shadow(0 0 1.2px rgba(255,252,244,.95)) drop-shadow(4px 8px 0 rgba(45,28,10,.22)) drop-shadow(0 14px 16px rgba(30,20,10,.18))}
.flat{position:absolute}
.b{position:relative;width:100%;height:100%}
.tag{font-family:"Space Mono",monospace;font-weight:700;color:#1F1B16;background:#EFE6CF;padding:12px 26px;letter-spacing:.06em;font-size:32px;white-space:nowrap;line-height:1.1}
.tag.dark{background:#1F1B16;color:#F7F1E3}
.tag.red{background:#C8302A;color:#F7F1E3}
.tag.green{background:#2F6B3A;color:#F7F1E3}
.tag.orange{background:#E8601C;color:#F7F1E3}
.big{font-family:"Anton";color:#1F1B16;line-height:.95;white-space:nowrap}
.serif{font-family:"Instrument Serif";font-style:italic;color:#1F1B16;white-space:nowrap}
.stamp{font-family:"Anton";color:#C8302A;border:9px solid #C8302A;border-radius:14px;padding:6px 26px 2px;letter-spacing:.04em;white-space:nowrap;line-height:1.05}
.card{position:absolute;inset:0;background:url("assets/chip_white.jpg");background-size:cover;border-radius:6px}
.letter{display:inline-block;font-family:"Anton";color:#F7F1E3;padding:6px 10px 0;margin:0 3px;line-height:1}
.tape{position:absolute;width:120px;height:38px;background:rgba(239,230,207,.85)}
"""

JS = """
var q=function(n){return "#"+SID+"-"+n};
function se(name,d){var e=gsap.parseEase(name);var n=Math.max(1,Math.round(d*12));return function(p){return p>=1?1:e(Math.floor(p*n)/n)}}
function pop(n,at,o){o=o||{};var d=o.d||0.42;tl.fromTo(q(n),{opacity:0,scale:o.s0==null?0.3:o.s0,rotation:o.r0==null?-10:o.r0,x:o.x0||0,y:o.y0||0},{opacity:1,scale:1,rotation:o.r||0,x:0,y:0,duration:d,ease:se(o.e||"back.out(2.2)",d)},at)}
function slide(n,at,dx,dy,o){o=o||{};var d=o.d||0.42;tl.fromTo(q(n),{opacity:0,x:dx,y:dy,rotation:o.r0||0},{opacity:1,x:0,y:0,rotation:o.r||0,duration:d,ease:se(o.e||"power3.out",d)},at)}
function hide(n,at,d){d=d||0.25;tl.to(q(n),{opacity:0,scale:0.85,duration:d,ease:se("power2.in",d)},at)}
function shake(at){var w=q("stage");[[10,-6],[-8,5],[5,-3],[-2,2],[0,0]].forEach(function(v,i){tl.set(w,{x:v[0],y:v[1]},at+i/15)})}
function stamp(n,at,r){r=r==null?-8:r;tl.fromTo(q(n),{opacity:0,scale:2.4,rotation:r},{opacity:1,scale:1,rotation:r,duration:0.15,ease:"power4.in"},at);shake(at+0.15)}
var IN={up:{y:1990,x:0,rotation:2.2},drop:{y:-1990,x:0,rotation:-2.2},left:{x:-1200,y:0,rotation:-3.5},right:{x:1200,y:0,rotation:3.5}};
var OUT={up:{y:-2060,rotation:-1.8},down:{y:2060,rotation:1.8},left:{x:-1240,rotation:-3},right:{x:1240,rotation:3}};
function sheetIn(at,dir){var f=IN[dir||"up"];tl.fromTo(q("page"),f,{x:0,y:0,rotation:0,duration:0.5,ease:"power3.out"},at)}
function sheetOut(at,dir){var t=Object.assign({duration:0.42,ease:"power3.in"},OUT[dir||"up"]);tl.to(q("page"),t,at)}
function drift(d){tl.fromTo(q("cam"),{scale:1,y:0,transformOrigin:"50% 42%"},{scale:1.035,y:-14,duration:d,ease:"none"},0)}
function boil(t0,t1){var els=document.querySelectorAll("#"+SID+"-wrap .b");var s=SEED;function r(){s=(Math.imul(1664525,s)+1013904223)>>>0;return s/4294967296-0.5}
 els.forEach(function(el){for(var t=t0;t<t1;t+=0.125){tl.set(el,{x:r()*2.6,y:r()*2.6,rotation:r()*0.9},t)}})}
function wilt(sel,at,d){d=d||0.9;tl.to(sel+"-top .lf",{rotation:42,duration:d,ease:se("power2.inOut",d)},at);
 tl.to(sel+"-top .lf path:first-child",{fill:"#B49A4C",duration:d,ease:se("none",d)},at);
 tl.to(sel+"-top",{rotation:16,svgOrigin:"120 184",duration:d,ease:se("power2.inOut",d)},at)}
function draw(sel,at,d){var els=document.querySelectorAll(sel);els.forEach(function(p,i){var L=p.getTotalLength();p.style.strokeDasharray=L;
 tl.fromTo(p,{strokeDashoffset:L},{strokeDashoffset:0,duration:d,ease:se("power1.inOut",d)},at+i*0.08)})}
function spin(sel,t0,t1,deg){tl.fromTo(sel,{rotation:0},{rotation:deg,svgOrigin:"100 100",duration:t1-t0,ease:se("none",t1-t0)},t0)}
"""

SFX = []   # (file, out_time, volume)
SCENES = []


class Scene:
    def __init__(self, sid, src0, src1, kind="overlay", bg=None, start=None, end=None, enter=True, exit=True, seed=1, ein="up", eout="up"):
        self.sid, self.kind, self.bg, self.ein, self.eout = sid, kind, bg, ein, eout
        self.start = o(src0) if start is None else start
        self.end = (o(src1) if end is None else end)
        self.enter, self.exit = enter, exit
        self.html, self.js, self.seed = [], [], seed
        SCENES.append(self)

    def t(self, src):
        return round(max(0.0, o(src) - self.start), 3)

    def el(self, name, x, y, w=None, h=None, inner="", cls="pc", style="", bcls="b", z=None):
        st = f"left:{x}px;top:{y}px;" + (f"width:{w}px;" if w else "") + (f"height:{h}px;" if h else "") + (f"z-index:{z};" if z else "") + style
        occ = ' data-layout-allow-occlusion' if name.startswith("card") else ''
        self.html.append(f'<div id="{self.sid}-{name}" class="{cls}"{occ} style="{st}"><div class="{bcls}">{inner}</div></div>')

    def tag(self, name, x, y, text, kind="", size=32, seed=None):
        self.el(name, x, y, inner=f'<div class="tag {kind}" style="font-size:{size}px;clip-path:{tagclip(seed or hash(name)%999)}">{text}</div>')

    def sfx(self, f, src_t=None, vol=0.35, out_t=None, rel=None):
        if rel is not None:
            out_t = self.start + rel
        SFX.append((f, round(out_t if out_t is not None else o(src_t), 3), vol))

    def a(self, code):
        self.js.append(code)

    def build(self):
        dur = round(self.end - self.start, 3)
        inner = "\n".join(self.html)
        if self.kind == "takeover":
            body = (f'<div id="{self.sid}-page" class="page" style="clip-path:{jag(seed=self.seed)}">'
                    f'<div class="pagebg" style="background-image:url(assets/{self.bg})"></div>'
                    f'<div id="{self.sid}-cam" style="position:absolute;left:30px;top:20px;width:1080px;height:1920px">{inner}</div>'
                    f'<div class="pagegrain"></div></div>')
            body = f'<div style="position:absolute;inset:0;filter:drop-shadow(0 0 22px rgba(0,0,0,.38))">{body}</div>'
            pre = ([f'sheetIn(0,"{self.ein}");'] if self.enter else []) + ([f'sheetOut({dur-0.42:.3f},"{self.eout}");'] if self.exit else []) + [f"drift({dur});"]
        else:
            body, pre = inner, []
        tex = (f'<svg width="0" height="0" style="position:absolute"><defs><filter id="{self.sid}-tex" x="-4%" y="-4%" width="108%" height="108%" color-interpolation-filters="sRGB">'
               f'<feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="2" seed="{self.seed}" result="w"/>'
               f'<feDisplacementMap in="SourceGraphic" in2="w" scale="3.5" xChannelSelector="R" yChannelSelector="G" result="d"/>'
               f'<feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="3" seed="{self.seed+3}" result="n"/>'
               f'<feColorMatrix in="n" type="saturate" values="0" result="g"/>'
               f'<feComponentTransfer in="g" result="g2"><feFuncR type="linear" slope="0.42" intercept="0.70"/><feFuncG type="linear" slope="0.42" intercept="0.70"/>'
               f'<feFuncB type="linear" slope="0.42" intercept="0.68"/><feFuncA type="linear" slope="0" intercept="1"/></feComponentTransfer>'
               f'<feBlend in="d" in2="g2" mode="multiply" result="m"/><feComposite in="m" in2="d" operator="in"/></filter></defs></svg>')
        html = f"""<template>
<style>{CSS}
#{self.sid}-wrap .pc > .b{{filter:url(#{self.sid}-tex)}}</style>
<div id="root" data-composition-id="{self.sid}" data-width="1080" data-height="1920" data-layout-allow-overlap data-layout-allow-overflow>
  <div id="{self.sid}-wrap" class="wrap clip" data-start="0" data-duration="{dur}" data-track-index="0">
    {tex}<div id="{self.sid}-stage" class="stage">{body}</div>
  </div>
  <script>
  (function(){{var SID="{self.sid}",SEED={1000+self.seed*7919};var tl=gsap.timeline({{paused:true}});{JS}
  {''.join(pre)}
  {chr(10).join(self.js)}
  boil(0,{dur});
  tl.set({{}},{{}},{dur});
  window.__timelines["{self.sid}"]=tl;}})();
  </script>
</div>
</template>"""
        open(os.path.join(HF, "compositions", f"{self.sid}.html"), "w").write(html)
        return dur


# ---------------------------------------------------------------- scenes
# 1. HOOK overlay (sky band), src 0-4.5
s = Scene("hook", 0.0, 4.50, seed=1)
s.tag("tagA", 80, 300, "THE NURSERY", "green", 30)
s.el("plantA", 90, 360, 200, 250, S.plant("hook-pa"))
s.tag("tagB", 760, 300, "YOUR HOME", "orange", 30)
s.el("plantB", 790, 360, 200, 250, S.plant("hook-pb"))
s.el("arrow", 400, 440, 220, 80, S.arrow("#1F1B16"))
s.el("why", 330, 350, None, None, '<div class="stamp" style="font-size:150px;background:rgba(247,241,227,.88)">WHY?</div>')
s.a(f"""
pop("tagB",{s.t(1.75)});pop("plantB",{s.t(1.8)},{{y0:40}});slide("arrow",{s.t(1.6)},-80,0);
wilt("#hook-pb",{s.t(3.05)},0.8);hide("arrow",{s.t(3.75)},0.2);stamp("why",{s.t(3.92)},-6);""")
s.sfx("sfx/flap.wav", 1.8, 0.4); s.sfx("sfx/stamp.wav", 3.92 + 0.12, 0.7)

# 2. REASON takeover src 4.5 -> covered by nursery sheet
s2_end = o(7.30) + 0.55
s = Scene("reason", 4.50, None, "takeover", "paper_cream.jpg", end=s2_end, exit=False, seed=2)
s.tag("tag", 330, 470, "THE MAIN REASON", "dark", 34)
s.el("no", 400, 590, None, None, '<div class="big" style="font-size:230px;color:#C8302A">NO</div>')
letters = "ACCLIMATION"
cols = ["#2F6B3A", "#C8302A", "#E8601C", "#1F1B16"]
for i, ch in enumerate(letters):
    s.el(f"l{i}", 52 + i * 88, 880, 84, 150, f'<div class="letter" style="background:{cols[i%4]};font-size:120px;width:84px;text-align:center;padding:10px 0 0">{ch}</div>')
s.el("ul", 70, 1060, 940, 22, '<div style="width:100%;height:100%;background:#F2B33D;border-radius:11px"></div>', cls="flat")
s.el("sub", 210, 1130, None, None, '<div class="serif" style="font-size:66px">(skipping acclimatization)</div>', cls="flat")
s.a(f"""pop("tag",0.12,{{d:.3}});pop("no",{s.t(5.0)},{{s0:1.8,r0:6,d:.25,e:"power4.in"}});""" +
    "".join(f'pop("l{i}",{s.t(5.78)+i*0.055:.3f},{{r0:{(-1)**i*25},y0:-60,d:.3}});' for i in range(len(letters))) +
    f"""tl.fromTo(q("ul"),{{scaleX:0,transformOrigin:"0% 50%"}},{{scaleX:1,duration:.4,ease:se("power2.out",.4)}},{s.t(6.35)});
pop("sub",{s.t(6.3)},{{s0:.8,r0:0,d:.3}});""")
s.sfx("sfx/slide.wav", rel=0, vol=0.45); s.sfx("sfx/stamp.wav", 5.15, 0.55)
for i in range(0, len(letters), 3):
    s.sfx("sfx/pop.wav", rel=s.t(5.78) + i * 0.055, vol=0.35)

# 3. NURSERY takeover src 7.3-10.66
s = Scene("nursery", 7.30, 10.66, "takeover", "paper_kraft.jpg", seed=3, ein="right", eout="left")
s.tag("tag", 180, 330, "HOW NURSERIES GROW PLANTS", "dark", 34)
s.el("gh", 90, 450, 900, 560, S.greenhouse("nursery-gh"))
s.el("gauge", 640, 1010, 340, 210, S.gauge("nursery-g"), z=3)
s.tag("gl", 650, 1235, "GROWTH SPEED", "", 30)
s.el("lab", 80, 1080, None, None, '<div class="serif" style="font-size:78px">pushed to grow</div><div class="big" style="font-size:118px;color:#C8302A">FAST</div>', cls="flat")
s.a(f"""pop("tag",0.12,{{d:.3}});pop("gh",0.12,{{s0:.85,r0:-3,y0:40,d:.35}});
tl.fromTo("#nursery-wrap .gp",{{scaleY:.15,transformOrigin:"50% 100%"}},{{scaleY:1,duration:.5,stagger:.03,ease:se("back.out(2)",.5)}},{s.t(8.6)});
pop("gauge",{s.t(8.9)},{{d:.3}});pop("gl",{s.t(9.0)},{{d:.25}});
tl.fromTo("#nursery-g-needle",{{rotation:-75,svgOrigin:"170 180"}},{{rotation:70,svgOrigin:"170 180",duration:.6,ease:se("back.out(3)",.6)}},{s.t(9.2)});
pop("lab",{s.t(9.3)},{{s0:.7,r0:-4,d:.3}});""")
s.sfx("sfx/slide.wav", rel=0, vol=0.45); s.sfx("sfx/pop.wav", 8.6, 0.4); s.sfx("sfx/flap.wav", 9.65, 0.4)

# 4. PLAIN WATER overlay src 10.66-14.55
s = Scene("water", 10.40, 14.55, seed=4)
s.el("can", 70, 320, 300, 250, S.can("water-c"))
s.tag("t1", 430, 330, "PLAIN WATER?", "", 40)
s.el("x", 120, 330, 220, 220, S.cross())
s.tag("t2", 430, 430, "NOT IN NURSERIES", "red", 40)
s.a(f"""pop("can",{s.t(10.9)},{{x0:-80,r0:-20}});pop("t1",{s.t(11.4)},{{d:.3}});
tl.fromTo("#water-c-body",{{rotation:0,svgOrigin:"95 140"}},{{rotation:18,svgOrigin:"95 140",duration:.4,ease:se("power2.out",.4)}},{s.t(11.6)});
""" + "".join(f'tl.fromTo("#water-c-d{i}",{{opacity:0,y:0}},{{opacity:1,y:70,duration:.5,repeat:3,ease:se("none",.5)}},{s.t(11.8)+i*0.12:.3f});' for i in range(4)) +
    f"""stamp("x",{s.t(13.2)},0);pop("t2",{s.t(13.35)},{{d:.3}});""")
s.sfx("sfx/flap.wav", 10.9, 0.4); s.sfx("sfx/stamp.wav", 13.32, 0.6)

# 5. FERTIGATION takeover src 14.55-20.45
s = Scene("fert", 14.55, 20.45, "takeover", "paper_cream.jpg", seed=5, ein="left", eout="up")
s.tag("tag", 170, 320, "WHAT NURSERIES DO INSTEAD", "dark", 34)
s.el("w1", 70, 430, None, None, '<div class="letter" style="background:#E8601C;font-size:78px;padding:10px 22px 2px">FERTILIZER</div>')
s.el("plus", 505, 432, None, None, '<div class="big" style="font-size:90px">+</div>', cls="flat")
s.el("w2", 590, 430, None, None, '<div class="letter" style="background:#3E7FA6;font-size:78px;padding:10px 22px 2px">IRRIGATION</div>')
s.el("eq", 115, 560, None, None, '<div class="big" style="font-size:150px"><span style="color:#E8601C">FERTI</span><span style="color:#3E7FA6">GATION</span></div>', cls="flat")
s.el("bag", 60, 790, 190, 240, S.bag("fert-b"))
s.el("tank", 270, 820, 220, 290, S.tank("fert-t"))
s.el("pots", 560, 960, 460, 230, S.pots_row("fert-r", 3, 380))
s.tag("lab", 140, 1230, "WATER-SOLUBLE CHEMICAL FERTILIZER", "", 30)
s.a(f"""pop("tag",0.12,{{d:.3}});
slide("w1",{s.t(15.45)},-300,0);slide("w2",{s.t(15.55)},300,0);pop("plus",{s.t(15.6)},{{d:.25}});
pop("eq",{s.t(16.1)},{{s0:1.6,r0:3,d:.28,e:"power4.in"}});
pop("bag",0.15,{{y0:-60,r0:-12,d:.35}});pop("tank",0.2,{{y0:50,r0:6,d:.35}});
tl.to(q("bag"),{{rotation:-38,x:40,duration:.4,ease:se("power2.inOut",.4)}},{s.t(18.0)});
tl.fromTo("#fert-wrap .gr",{{opacity:0,y:-120}},{{opacity:1,y:0,duration:.45,stagger:.025,ease:se("power1.in",.45)}},{s.t(18.1)});
pop("pots",0.25,{{x0:80,r0:5,d:.35}});pop("lab",{s.t(17.6)},{{d:.3}});
""" + "".join(f'tl.fromTo("#fert-r-drop{i}",{{opacity:0,y:-10}},{{opacity:1,y:60,duration:.42,repeat:1,ease:se("power1.in",.42)}},{s.t(19.05)+i*0.14:.3f});' for i in range(3)))
s.sfx("sfx/slide.wav", rel=0, vol=0.45); s.sfx("sfx/flap.wav", 15.45, 0.35); s.sfx("sfx/stamp.wav", 16.2, 0.5)
s.sfx("sfx/pop.wav", 18.1, 0.3)

# 6. HAND FEEDING overlay src 20.45-22.9
s = Scene("hand", 20.20, 23.10, seed=6)
s.el("pot", 120, 360, 190, 230, S.plant("hand-p"))
s.el("scoop", 210, 290, 230, 230, S.hand_scoop())
s.tag("t1", 470, 340, "FERTILIZER BY HAND", "orange", 36)
s.tag("t2", 470, 430, "IN EACH POT?", "", 36)
s.a(f"""pop("pot",{s.t(20.7)},{{y0:40}});pop("scoop",{s.t(21.2)},{{x0:80,r0:20}});
tl.fromTo("#hand-wrap .gr",{{y:0,opacity:1}},{{y:150,opacity:0,duration:.5,stagger:.04,ease:se("power1.in",.5)}},{s.t(21.9)});
pop("t1",{s.t(21.3)},{{d:.3}});pop("t2",{s.t(21.6)},{{d:.3}});""")
s.sfx("sfx/flap.wav", 20.7, 0.4)

# 7. ROOTS takeover src 22.9-26.95
s = Scene("roots", 22.90, 26.95, "takeover", "paper_dark.jpg", seed=7, ein="up", eout="down")
s.tag("tag", 250, 320, "INSIDE A NURSERY POT", "", 34)
s.el("pot", 200, 400, 600, 660, S.rootpot("roots-r"))
s.el("st", 330, 820, None, None, '<div class="stamp" style="font-size:66px;background:rgba(247,241,227,.94)">ROOTS DISTURBED</div>')
s.el("rule", 860, 590, 60, 470, '<div style="width:100%;height:100%;border:7px solid #F2B33D;border-left:none"></div>', cls="flat")
s.tag("tiny", 640, 1110, "TINY POT", "orange", 40)
s.a(f"""pop("tag",0.12,{{d:.3}});pop("pot",0.12,{{s0:.85,r0:-4,y0:40,d:.35}});draw("#roots-wrap .rt",{s.t(23.2)},.7);
tl.to("#roots-wrap .rt",{{stroke:"#E8601C",duration:.25,ease:se("none",.25)}},{s.t(23.9)});
stamp("st",{s.t(24.05)},-7);
tl.fromTo(q("rule"),{{scaleY:0,transformOrigin:"50% 0%"}},{{scaleY:1,duration:.35,ease:se("power2.out",.35)}},{s.t(25.2)});
pop("tiny",{s.t(25.4)},{{d:.3}});
tl.to(q("pot"),{{scaleX:.9,duration:.3,ease:se("back.out(3)",.3)}},{s.t(25.5)});""")
s.sfx("sfx/slide.wav", rel=0, vol=0.45); s.sfx("sfx/stamp.wav", 24.17, 0.6); s.sfx("sfx/pop.wav", 25.4, 0.4)

# 8. SHADE NET overlay src 26.95-29.96
s = Scene("shade", 26.95, 29.96, seed=8)
s.el("sun", 770, 170, 240, 240, S.sun("shade-s"))
s.el("net", 50, 300, 980, 270, S.net("shade-n", 980, 210, poles=True))
s.el("rays", 120, 470, 840, 90, '<div style="width:100%;height:100%;background:repeating-linear-gradient(90deg,rgba(255,236,170,.0) 0 26px,rgba(255,236,170,.55) 26px 34px);-webkit-mask:linear-gradient(#000,transparent)"></div>', cls="flat")
s.tag("t1", 250, 600, "GROWN UNDER SHADE NET", "green", 38)
s.a(f"""pop("sun",{s.t(27.2)},{{s0:.2,r0:-40}});spin("#shade-s-rays",{s.t(27.2)},{s.t(29.96)},50);
tl.fromTo(q("net"),{{y:-520,opacity:1}},{{y:0,opacity:1,duration:.5,ease:se("bounce.out",.5)}},{s.t(28.25)});
tl.fromTo(q("rays"),{{opacity:0}},{{opacity:1,duration:.3,ease:se("none",.3)}},{s.t(28.7)});
tl.to(q("sun"),{{opacity:.75,duration:.3,ease:se("none",.3)}},{s.t(28.6)});
pop("t1",{s.t(28.6)},{{d:.3}});""")
s.sfx("sfx/pop.wav", 27.2, 0.35); s.sfx("sfx/slide.wav", 28.25, 0.4)

# 9. COMPARE takeover src 29.96-36.05
s = Scene("compare", 29.96, 36.06, "takeover", "paper_kraft.jpg", seed=9, ein="drop", eout="right")
for side, x in (("L", 45), ("R", 555)):
    s.el(f"card{side}", x, 330, 480, 860, '<div class="card"></div>')
s.tag("hL", 120, 360, "NURSERY", "green", 40)
s.tag("hR", 610, 360, "YOUR GARDEN", "orange", 40)
s.el("netL", 70, 450, 430, 120, S.net("compare-n", 430, 120))
s.el("plantL", 130, 690, 260, 325, S.plant("compare-pl"))
s.el("thL", 400, 760, 70, 260, S.thermo("compare-tl"))
s.el("sunR", 700, 440, 200, 200, S.sun("compare-s"))
s.el("plantR", 640, 690, 260, 325, S.plant("compare-pr"))
s.el("thR", 910, 760, 70, 260, S.thermo("compare-tr"))
s.el("q", 760, 1040, None, None, '<div class="big" style="font-size:120px;color:#C8302A">?</div>', cls="flat")
s.el("st", 585, 1060, None, None, '<div class="stamp" style="font-size:62px;background:rgba(247,241,227,.94)">HEAT STRESS</div>', z=6)
s.tag("lL", 95, 1080, "SOFT, FILTERED LIGHT", "", 28)
s.a(f"""pop("cardL",0.3,{{s0:.8,r0:-4,d:.3}});pop("hL",0.45,{{d:.25}});pop("netL",0.5,{{y0:-60,d:.3}});pop("plantL",0.55,{{y0:50}});pop("thL",0.65,{{d:.3}});
tl.fromTo("#compare-tl-merc",{{scaleY:.35,transformOrigin:"50% 100%"}},{{scaleY:.35,duration:.01}},0);
pop("lL",0.9,{{d:.25}});
pop("cardR",{s.t(30.9)},{{s0:.8,r0:4,d:.3}});pop("hR",{s.t(31.0)},{{d:.25}});pop("plantR",{s.t(31.1)},{{y0:50}});pop("thR",{s.t(31.2)},{{d:.3}});
tl.fromTo("#compare-tr-merc",{{scaleY:.35,transformOrigin:"50% 100%"}},{{scaleY:.35,duration:.01}},0);
pop("q",{s.t(32.1)},{{d:.3}});hide("q",{s.t(32.85)},.2);
pop("sunR",{s.t(32.9)},{{s0:.2,r0:-60,d:.4}});spin("#compare-s-rays",{s.t(32.9)},{s.t(36.06)},120);
tl.to("#compare-tr-merc",{{scaleY:1,duration:.9,ease:se("power2.inOut",.9)}},{s.t(33.1)});
stamp("st",{s.t(33.75)},-9);wilt("#compare-pr",{s.t(34.6)},.9);""")
s.sfx("sfx/slide.wav", rel=0, vol=0.45); s.sfx("sfx/flap.wav", 30.9, 0.4); s.sfx("sfx/pop.wav", 32.9, 0.4); s.sfx("sfx/stamp.wav", 33.87, 0.65)

# 10. THE FIX overlay src 36.05-37.48
s = Scene("fix0", 35.95, 37.48, seed=10)
s.el("fix", 300, 320, None, None, '<div class="letter" style="background:#2F6B3A;font-size:150px;padding:14px 40px 4px">THE FIX</div>')
s.el("ck", 800, 300, 140, 140, S.check("#F2B33D"))
s.a(f"""pop("fix",{s.t(36.3)},{{s0:1.6,r0:4,d:.25,e:"power4.in"}});pop("ck",{s.t(36.7)},{{r0:-40}});""")
s.sfx("sfx/stamp.wav", 36.4, 0.5); s.sfx("sfx/pop.wav", 36.7, 0.4)

# 11. FIX takeover src 37.48 -> covered by define
s11_end = o(46.80) + 0.55
s = Scene("fix", 37.48, None, "takeover", "paper_cream.jpg", end=s11_end, exit=False, seed=11, ein="right")
s.tag("tag", 230, 320, "STEP 1 · BRING IT HOME", "dark", 32)
s.tag("tag2", 230, 320, "STEP 2 · A FEW DAYS IN SHADE", "dark", 32)
s.tag("tag3", 230, 320, "STEP 3 · THEN TRANSPLANT", "green", 32)
for i, d in enumerate([4, 3, 2, 1]):   # top page is 1
    s.el(f"cal{d}", 80, 440, 300, 330, S.calendar_page(d))
s.el("umb", 520, 400, 460, 345, S.umbrella())
s.el("plant", 650, 560, 200, 250, S.plant("fix-p"))
s.el("sun", 900, 380, 150, 150, S.sun("fix-s"))
s.el("sx", 905, 385, 140, 140, S.cross())
s.tag("sh", 600, 820, "SHADE ONLY", "green", 32)
s.el("fewd", 70, 800, None, None, '<div class="serif" style="font-size:70px">a few days</div>', cls="flat")
s.el("bed", 180, 1050, 720, 200, S.bed("fix-bd"))
s.el("trowel", 860, 930, 90, 200, S.trowel())
s.el("arr", 470, 880, 170, 70, S.arrow("#1F1B16"))
s.a(f"""pop("tag",0.12,{{d:.3}});hide("tag",{s.t(39.4)},.15);pop("tag2",{s.t(39.55)},{{d:.3}});hide("tag2",{s.t(43.5)},.15);pop("tag3",{s.t(43.65)},{{d:.3}});
pop("cal1",{s.t(38.4)},{{y0:-40,r0:-6}});pop("cal2",{s.t(38.4)},{{y0:-40,r0:-6}});pop("cal3",{s.t(38.4)},{{y0:-40,r0:-6}});pop("cal4",{s.t(38.4)},{{y0:-40,r0:-6}});
pop("plant",0.15,{{y0:40,d:.35}});pop("umb",{s.t(38.0)},{{y0:-60}});
pop("sun",{s.t(40.3)},{{r0:-40}});stamp("sx",{s.t(40.9)},0);pop("fewd",{s.t(39.7)},{{d:.3}});
""" + "".join(f'tl.to(q("cal{d}"),{{y:700,x:{(-1)**d*120},rotation:{(-1)**d*40},opacity:0,duration:.5,ease:se("power2.in",.5)}},{s.t(40.2)+k*0.75:.3f});' for k, d in enumerate([1, 2, 3])) +
    f"""pop("sh",{s.t(42.0)},{{d:.3}});
pop("bed",{s.t(43.6)},{{y0:80,r0:3}});pop("trowel",{s.t(43.9)},{{r0:30}});slide("arr",{s.t(44.0)},-60,0);
tl.to(q("plant"),{{x:-210,y:300,scale:.85,duration:.7,ease:se("power2.inOut",.7)}},{s.t(44.5)});
tl.to(q("plant"),{{y:345,duration:.2,ease:se("power2.out",.2)}},{s.t(45.25)});
tl.to(q("umb"),{{opacity:.25,duration:.3,ease:se("none",.3)}},{s.t(44.5)});""")
s.sfx("sfx/slide.wav", rel=0, vol=0.45); s.sfx("sfx/flap.wav", 38.4, 0.35)
for k in range(3):
    s.sfx("sfx/tear.wav", rel=s.t(40.2) + k * 0.75, vol=0.3)
s.sfx("sfx/stamp.wav", 41.02, 0.5); s.sfx("sfx/flap.wav", 43.6, 0.35); s.sfx("sfx/pop.wav", 45.25, 0.4)

# 12. DEFINITION takeover src 46.8-48.5
s = Scene("define", 46.80, 50.62, "takeover", "paper_dark.jpg", seed=12, ein="left", eout="up")
s.tag("tag", 330, 420, "THIS IS CALLED", "", 32)
s.el("word", 120, 520, None, None, '<div class="serif" style="font-size:150px;color:#F7F1E3">ac·cli·ma·tion</div>', cls="flat")
s.el("pron", 130, 720, None, None, '<div style="font-family:Space Mono;font-weight:700;font-size:34px;color:#F2B33D">/ˌak-lə-ˈmā-shən/ · noun</div>', cls="flat")
s.el("def", 130, 820, 840, None, '<div style="font-family:Inter;font-weight:700;font-size:54px;line-height:1.25;color:#F7F1E3">giving a plant time to <span style="background:#2F6B3A;padding:0 10px">slowly adjust</span> to its new conditions.</div>', cls="flat")
s.a(f"""pop("tag",0.12,{{d:.25}});pop("word",{s.t(47.25)},{{s0:.85,r0:0,d:.3}});pop("pron",{s.t(47.4)},{{s0:.9,r0:0,d:.25}});pop("def",{s.t(47.5)},{{s0:.92,r0:0,d:.3}});""")
s.sfx("sfx/slide.wav", rel=0, vol=0.45); s.sfx("sfx/flap.wav", 47.55, 0.35)

# 13. METABOLISM overlay src 48.5-53.7
s = Scene("meta", 50.30, 53.75, seed=13)
s.tag("t1", 70, 330, "IN THE SHADE…", "green", 38)
s.tag("t2", 70, 425, "METABOLISM SLOWS", "", 38)
s.el("gauge", 640, 300, 340, 210, S.gauge("meta-g", ("LOW", "HIGH")))
s.el("snail", 60, 500, 220, 140, S.snail())
s.a(f"""pop("t1",{s.t(50.7)},{{d:.3}});
pop("gauge",{s.t(51.5)},{{d:.3}});
tl.fromTo("#meta-g-needle",{{rotation:65,svgOrigin:"170 180"}},{{rotation:-68,svgOrigin:"170 180",duration:.9,ease:se("power2.inOut",.9)}},{s.t(51.8)});
pop("t2",{s.t(51.5)},{{d:.3}});
tl.fromTo(q("snail"),{{opacity:0,x:-220}},{{opacity:1,x:0,duration:1.4,ease:se("none",1.4)}},{s.t(52.2)});""")
s.sfx("sfx/flap.wav", 50.7, 0.35); s.sfx("sfx/pop.wav", 51.5, 0.4)

# 14. STRESS CHART takeover src 53.8-61.05
s = Scene("stress", 53.80, 61.05, "takeover", "paper_cream.jpg", seed=14, ein="drop", eout="left")
s.el("title", 175, 330, None, None, '<div class="big" style="font-size:110px">TRANSPLANT STRESS</div>', cls="flat")
s.el("axis", 100, 1190, 880, 10, '<div style="width:100%;height:100%;background:#1F1B16"></div>', cls="flat")
s.el("barA", 170, 1000, 270, 190, '<div style="width:100%;height:100%;background:#2F6B3A"></div>')
s.el("barB", 640, 660, 270, 530, '<div style="width:100%;height:100%;background:#C8302A"></div>')
s.el("pA", 225, 800, 160, 200, S.plant("stress-pa"))
s.el("pB", 695, 462, 160, 200, S.plant("stress-pb"))
s.tag("lA", 140, 1215, "SHADE FIRST", "green", 30)
s.tag("lB", 560, 1215, "STRAIGHT IN", "red", 30)
s.el("lowA", 255, 1060, None, None, '<div class="big" style="font-size:60px;color:#F7F1E3">LOW</div>', cls="flat", z=5)
s.el("hiB", 700, 700, None, None, '<div class="big" style="font-size:60px;color:#F7F1E3">HIGH</div>', cls="flat", z=5)
s.a(f"""pop("title",0.35,{{s0:1.3,r0:2,d:.25,e:"power4.in"}});
tl.fromTo(q("axis"),{{scaleX:0,transformOrigin:"0% 50%"}},{{scaleX:1,duration:.4,ease:se("power2.out",.4)}},0.6);
tl.fromTo(q("barA"),{{scaleY:0,transformOrigin:"50% 100%"}},{{scaleY:1,duration:.5,ease:se("back.out(2)",.5)}},{s.t(56.4)});
pop("pA",{s.t(56.9)},{{y0:-40}});pop("lA",{s.t(56.5)},{{d:.25}});pop("lowA",{s.t(57.0)},{{d:.25}});
tl.fromTo(q("barB"),{{scaleY:0,transformOrigin:"50% 100%"}},{{scaleY:1,duration:.8,ease:se("back.out(1.6)",.8)}},{s.t(59.35)});
pop("pB",{s.t(60.1)},{{y0:-40}});pop("lB",{s.t(59.4)},{{d:.25}});pop("hiB",{s.t(60.0)},{{d:.25}});wilt("#stress-pb",{s.t(60.35)},.5);""")
s.sfx("sfx/slide.wav", rel=0, vol=0.45); s.sfx("sfx/pop.wav", 56.4, 0.4); s.sfx("sfx/flap.wav", 59.35, 0.45)

# 15. RECAP + END overlay src 61.05-66.3
s = Scene("recap", 61.05, 65.95, seed=15)
s.el("i1", 50, 330, 230, 150, S.greenhouse("recap-g"))
s.tag("l1", 70, 490, "NURSERY", "", 28)
s.el("a1", 290, 370, 110, 50, S.arrow())
s.el("i2", 410, 320, 250, 190, S.umbrella())
s.tag("l2", 405, 520, "SHADE · FEW DAYS", "green", 28)
s.el("a2", 675, 370, 110, 50, S.arrow())
s.el("i3", 790, 360, 240, 70, S.bed("recap-b"))
s.el("i3p", 860, 280, 100, 125, S.plant("recap-p"))
s.tag("l3", 830, 490, "GARDEN", "orange", 28)
s.a(f"""pop("i1",{s.t(61.5)},{{y0:40}});pop("l1",{s.t(61.6)},{{d:.25}});slide("a1",{s.t(62.3)},-40,0);
pop("i2",{s.t(62.5)},{{y0:40}});pop("l2",{s.t(62.6)},{{d:.25}});slide("a2",{s.t(63.7)},-40,0);
pop("i3",{s.t(63.9)},{{y0:40}});pop("i3p",{s.t(64.1)},{{y0:-40}});pop("l3",{s.t(64.0)},{{d:.25}});""")
for t in (61.5, 62.5, 63.9):
    s.sfx("sfx/pop.wav", t, 0.4)

# 16. END CARD takeover src 65.4 -> end (held tail)
s = Scene("endc", 65.40, None, "takeover", "paper_kraft.jpg", end=DUR, exit=False, seed=16)
s.el("plant", 400, 380, 280, 350, S.plant("endc-p"))
s.el("end", 120, 790, None, None, '<div class="letter" style="background:#1F1B16;font-size:118px;padding:14px 36px 4px">IT\'S THAT SIMPLE.</div>')
s.el("rule", 120, 1010, None, None, '<div class="serif" style="font-size:64px">nursery → shade → garden</div>', cls="flat")
s.tag("cta", 150, 1120, "SAVE THIS FOR YOUR NEXT NURSERY TRIP", "orange", 30)
s.tag("brand", 345, 1230, "AGRI ALCHEMIST", "green", 38)
s.a(f"""pop("plant",0.35,{{y0:60}});pop("end",{s.t(65.6)},{{s0:1.5,r0:3,d:.22,e:"power4.in"}});pop("rule",{s.t(65.9)},{{s0:.8,r0:0,d:.3}});pop("cta",{s.t(65.8)},{{d:.3}});pop("brand",{s.t(65.95)},{{d:.3}});""")
s.sfx("sfx/slide.wav", rel=0, vol=0.45); s.sfx("sfx/stamp.wav", 65.72, 0.55); s.sfx("sfx/pop.wav", 66.5, 0.4)

# ---------------------------------------------------------------- captions (source times)
CAPS = [
    (0.00, 1.00, "At the nursery,"), (1.00, 1.75, "plants look so *healthy*..."),
    (1.75, 3.00, "but once we bring them home,"), (3.00, 3.88, "they often *die*."), (3.88, 4.48, "*Why?*"),
    (4.55, 5.70, "The main reason:"), (5.70, 6.88, "no *acclimation*."),
    (7.30, 9.50, "Nurseries always grow plants"), (9.50, 10.68, "very *intensively*."),
    (10.68, 12.60, "The plain water we pour?"), (12.60, 14.52, "Nurseries don't use that."),
    (14.55, 15.45, "They always feed"), (15.45, 17.00, "through *fertigation*:"),
    (17.26, 18.70, "*water-soluble* chemical fertilizers"), (18.70, 20.45, "mixed into the water."),
    (20.48, 22.86, "Adding fertilizer to each pot"), (22.96, 24.70, "can disturb the *roots*,"),
    (24.70, 26.90, "because the pots are *tiny*."),
    (27.00, 28.55, "And one more thing:"), (28.55, 29.92, "they grow under *shade net*."),
    (29.96, 30.90, "When we bring a plant"), (30.90, 32.00, "to our garden,"), (32.00, 32.88, "what happens?"),
    (32.88, 34.64, "Direct *heat stress*"), (34.64, 36.04, "can kill it, or shock it."),
    (36.06, 37.48, "So what should you do?"),
    (37.48, 39.50, "After bringing it home,"), (39.50, 40.50, "for a *few days*,"),
    (40.50, 41.85, "keep it out of the sun."), (41.92, 43.54, "Keep it in the *shade*."),
    (43.54, 44.90, "Then transplant it"), (44.90, 46.42, "into your garden."),
    (46.80, 47.56, "This is called"), (47.56, 48.50, "*acclimation*."),
    (48.53, 50.62, "When a plant sits in *shade*,"), (50.62, 51.46, "here's what happens:"),
    (51.46, 52.60, "its *metabolism*"), (52.60, 53.62, "slows right down."),
    (53.82, 56.30, "So when you do transplant it,"), (56.40, 58.00, "the plant won't get"),
    (58.00, 59.30, "as *stressed*"), (59.30, 60.15, "as it would"), (60.15, 61.02, "straight from the nursery."),
    (61.05, 62.40, "So after bringing plants"), (62.40, 63.75, "home from the nursery,"),
    (63.85, 65.40, "never skip *acclimation*."), (65.45, 66.30, "It's that simple."),
]


def cap_html(text):
    out, hot = [], False
    for i, part in enumerate(text.split("*")):
        if part:
            out.append(f'<span style="color:#F2B33D">{part}</span>' if i % 2 else part)
    return "".join(out)


def build_captions():
    groups, js = [], []
    for i, (a, b, txt) in enumerate(CAPS):
        s0, s1 = o(a), min(o(b), DUR - 0.05)
        if s1 - s0 < 0.25:
            s1 = s0 + 0.25
        groups.append(f'<div id="cap-g{i}" class="cg"><span class="cb">{cap_html(txt)}</span></div>')
        if s0 < 0.05:
            js.append(f'tl.set("#cap-g{i}",{{opacity:1,y:0,visibility:"visible"}},0);')
        else:
            js.append(f'tl.fromTo("#cap-g{i}",{{opacity:0,y:10,visibility:"visible"}},{{opacity:1,y:0,duration:.12,ease:"power2.out"}},{s0:.3f});')
        js.append(f'tl.to("#cap-g{i}",{{opacity:0,duration:.08,ease:"power2.in"}},{s1-0.08:.3f});tl.set("#cap-g{i}",{{visibility:"hidden"}},{s1:.3f});')
    html = f"""<template>
<style>
#root{{position:absolute;inset:0;overflow:hidden}}
.cg{{position:absolute;left:0;width:1080px;top:1386px;text-align:center;visibility:hidden;opacity:0}}
.cb{{display:inline-block;font-family:Inter;font-weight:800;font-size:50px;line-height:1.15;color:#FFFFFF;background:rgba(24,21,17,.86);padding:12px 26px 14px;border-radius:8px;letter-spacing:-.01em;box-shadow:0 6px 0 rgba(0,0,0,.18)}}
</style>
<div id="root" data-composition-id="caps" data-width="1080" data-height="1920" data-layout-allow-caption-zone>
  <div id="caps-wrap" class="clip" data-start="0" data-duration="{DUR}" data-track-index="0" style="position:absolute;inset:0">
  {''.join(groups)}
  </div>
  <script>
  (function(){{var tl=gsap.timeline({{paused:true}});
  document.querySelectorAll("#caps-wrap .cb").forEach(function(el){{var f=window.__hyperframes&&window.__hyperframes.fitTextFontSize?window.__hyperframes.fitTextFontSize(el.textContent,{{fontFamily:"Inter",fontWeight:800,maxWidth:930,baseFontSize:50,minFontSize:36}}):null;if(f&&f.fontSize)el.style.fontSize=f.fontSize+"px";}});
  {''.join(js)}
  tl.set({{}},{{}},{DUR});
  window.__timelines["caps"]=tl;}})();
  </script>
</div>
</template>"""
    open(os.path.join(HF, "compositions", "caps.html"), "w").write(html)


SFXDUR = {f: round(float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",os.path.join(HF,"assets",f)],capture_output=True,text=True).stdout),3) for f in ["sfx/flap.wav","sfx/pop.wav","sfx/slide.wav","sfx/stamp.wav","sfx/tear.wav","sfx/whoosh.m4a"]}


def build_index():
    os.makedirs(os.path.join(HF, "compositions"), exist_ok=True)
    hosts = []
    for i, sc in enumerate(SCENES):
        d = sc.build()
        z = 10 + i
        hosts.append(f'<div id="{sc.sid}" data-composition-id="{sc.sid}" data-composition-src="compositions/{sc.sid}.html" '
                     f'data-start="{sc.start}" data-duration="{d}" data-track-index="{1 + (i % 2)}" data-track-kind="graphics" '
                     f'data-width="1080" data-height="1920" style="position:absolute;inset:0;z-index:{z}"></div>')
    build_captions()
    hosts.append(f'<div id="caps" data-composition-id="caps" data-composition-src="compositions/caps.html" data-start="0" data-duration="{DUR}" '
                 f'data-track-index="3" data-track-kind="captions" data-width="1080" data-height="1920" style="position:absolute;inset:0;z-index:60"></div>')
    sfx_tags = []
    lanes = []
    for i, (f, t, v) in enumerate(sorted(SFX, key=lambda x: x[1])):
        lane = 0
        while lane < len(lanes) and lanes[lane] > t:
            lane += 1
        if lane == len(lanes):
            lanes.append(0)
        lanes[lane] = t + SFXDUR[f] + 0.02
        sfx_tags.append(f'<audio id="sfx{i}" class="clip" src="assets/{f}" data-start="{t}" data-duration="{SFXDUR[f]}" data-track-index="{6+lane}" data-volume="{v}"></audio>')
    html = f"""<!doctype html>
<html lang="en">
<head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{margin:0;width:1080px;height:1920px;overflow:hidden;background:#111}}
#root{{position:relative;width:1080px;height:1920px;overflow:hidden}}
#base{{position:absolute;left:0;top:0;width:1080px;height:1920px;object-fit:cover;z-index:1}}
</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">
  <video id="base" class="clip" src="assets/base.mp4" data-start="0" data-duration="{DUR}" data-track-index="0" data-has-audio="true" data-volume="1" playsinline></video>
  {chr(10).join(hosts)}
  {chr(10).join(sfx_tags)}
</div>
<script>window.__timelines=window.__timelines||{{}};window.__timelines["main"]=gsap.timeline({{paused:true}});</script>
</body></html>"""
    open(os.path.join(HF, "index.html"), "w").write(html)
    print("DUR", DUR, "scenes", len(SCENES), "sfx", len(SFX))
    for sc in SCENES:
        print(f"  {sc.sid:9s} {sc.start:6.2f} -> {sc.end:6.2f}")


build_index()
