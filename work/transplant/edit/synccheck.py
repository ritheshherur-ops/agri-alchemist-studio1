"""Per-segment A/V sync check of an edited file against raw/talk.mp4 using edl.json.
Video lag: motion-energy series cross-correlation (frames). Audio lag: waveform envelope cross-correlation (ms)."""
import json, subprocess, sys, numpy as np
edit = sys.argv[1]; EDL = json.load(open("edit/base/edl.json"))
def frames(f):
    raw = subprocess.run(["ffmpeg","-v","error","-i",f,"-vf","fps=30,scale=64:114,format=gray","-f","rawvideo","-"],capture_output=True).stdout
    v = np.frombuffer(raw,np.uint8).reshape(-1,114,64).astype(np.float32)
    m = np.abs(np.diff(v,axis=0)).mean(axis=(1,2)); return np.concatenate([[0],m])
def audio(f):
    raw = subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar","8000","-f","f32le","-"],capture_output=True).stdout
    a = np.frombuffer(raw,np.float32); env = np.sqrt(np.convolve(a**2,np.ones(80)/80,'same'))[::8]  # 1 ms
    return env
def lag(x, y, maxl):
    best, bl = -1e9, 0
    for l in range(-maxl, maxl+1):
        a = x[max(0,l):len(x)+min(0,l)]; b = y[max(0,-l):len(y)+min(0,-l)]
        n = min(len(a),len(b)); a=a[:n]-a[:n].mean(); b=b[:n]-b[:n].mean()
        c = (a*b).sum()/(np.sqrt((a*a).sum()*(b*b).sum())+1e-9)
        if c > best: best, bl = c, l
    return bl, best
sv, ev = frames("raw/talk.mp4"), frames(edit); sa, ea = audio("raw/talk.mp4"), audio(edit)
print(f"{'seg':>3} {'out_start':>9} {'video lag':>10} {'audio lag':>10}")
for i,e in enumerate(EDL):
    d = e["dur"]; s0, o0 = e["src_in"]+0.3, e["out_start"]+0.3; n = d-0.6
    vs = sv[int(round(s0*30)):int(round((s0+n)*30))]; ve = ev[int(round(o0*30)):int(round((o0+n)*30))]
    vl, vc = lag(vs, ve, 8)
    as_ = sa[int(s0*1000):int((s0+n)*1000)]; ae = ea[int(o0*1000):int((o0+n)*1000)]
    al, ac = lag(as_, ae, 250)
    print(f"{i:>3} {e['out_start']:9.2f} {vl:+5d} fr ({vc:.2f}) {al:+5d} ms ({ac:.2f})")
