"""Compare a rendered final against hf/assets/base.mp4 (already verified in sync with the source).
Video: motion energy of the bottom strip (y 1500-1920, below captions) in talking-head windows.
Audio: envelope cross-correlation in speech windows (SFX are sparse)."""
import subprocess, sys, numpy as np
fin, base = sys.argv[1], "hf/assets/base.mp4"
def motion(f):
    raw = subprocess.run(["ffmpeg","-v","error","-i",f,"-vf","fps=30,crop=1080:420:0:1500,scale=108:42,format=gray","-f","rawvideo","-"],capture_output=True).stdout
    v = np.frombuffer(raw,np.uint8).reshape(-1,42,108).astype(np.float32)
    return np.concatenate([[0],np.abs(np.diff(v,axis=0)).mean(axis=(1,2))])
def env(f):
    raw = subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar","8000","-f","f32le","-"],capture_output=True).stdout
    a = np.frombuffer(raw,np.float32); return np.sqrt(np.convolve(a**2,np.ones(80)/80,'same'))[::8]
def lag(x, y, m):
    best, bl = -9, 0
    for l in range(-m, m+1):
        a = x[max(0,l):len(x)+min(0,l)]; b = y[max(0,-l):len(y)+min(0,-l)]; n=min(len(a),len(b)); a=a[:n]-a[:n].mean(); b=b[:n]-b[:n].mean()
        c=(a*b).sum()/(np.sqrt((a*a).sum()*(b*b).sum())+1e-9)
        if c>best: best,bl=c,l
    return bl,best
mb, mf, eb, ef = motion(base), motion(fin), env(base), env(fin)
TH = [(0.3,4.3),(10.6,13.9),(20.4,22.4),(26.9,29.4),(36.0,37.1),(50.3,53.0),(60.8,64.6)]
print("talking-head windows: video lag (frames, final vs base) | audio lag (ms)")
for a,b in TH:
    vl,vc = lag(mb[int(a*30):int(b*30)], mf[int(a*30):int(b*30)], 6)
    al,ac = lag(eb[int(a*1000):int(b*1000)], ef[int(a*1000):int(b*1000)], 200)
    print(f"  {a:5.1f}-{b:5.1f}s  video {vl:+d} fr (r={vc:.2f})   audio {al:+d} ms (r={ac:.2f})")
