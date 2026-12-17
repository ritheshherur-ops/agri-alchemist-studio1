import subprocess, json
SEG=[(0.00,6.90,1.0,.45),(7.30,14.55,1.12,.42),(14.55,20.42,1.0,.45),(20.42,26.95,1.12,.42),
     (26.95,29.96,1.0,.45),(29.96,36.20,1.12,.42),(36.20,46.44,1.0,.45),(46.80,53.68,1.12,.42),
     (53.68,61.05,1.0,.45),(61.05,66.30,1.14,.40)]
files=[];t=0;edl=[]
for i,(a,b,z,fy) in enumerate(SEG):
    W=int(720/z)//2*2; H=int(1280/z)//2*2; x=(720-W)//2; y=int((1280-H)*fy)
    vf=(f"crop={W}:{H}:{x}:{y},scale=1080:1920:flags=lanczos,unsharp=5:5:0.5,"
        f"scale=w='trunc(1080*(1+0.045*t/{b-a:.3f})/2)*2':h=-2:eval=frame:flags=bicubic,crop=1080:1920:(iw-1080)/2:(ih-1920)*{fy},"
        "eq=contrast=1.05:saturation=1.07:gamma=0.98,colorbalance=rs=0.02:gs=0.0:bs=-0.03:rm=0.02:bm=-0.02,format=yuv420p")
    af="afade=t=in:d=0.03,afade=t=out:st=%.3f:d=0.03"%(b-a-0.03)
    o=f"edit/base/s{i:02d}.mp4"
    subprocess.run(["ffmpeg","-y","-v","error","-ss",str(a),"-to",str(b),"-i","raw/talk.mp4","-vf",vf,"-af",af,
      "-r","30","-c:v","libx264","-preset","medium","-crf","16","-g","30","-c:a","aac","-b:a","192k","-ar","48000",o],check=True)
    d=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",o],capture_output=True,text=True).stdout)
    edl.append({"src_in":a,"src_out":b,"out_start":round(t,3),"dur":round(d,3),"zoom":z}); t+=d; files.append(o)
open("edit/base/list.txt","w").write("".join(f"file '{f.split('/')[-1]}'\n" for f in files))
subprocess.run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i","edit/base/list.txt","-c:v","copy",
  "-af","highpass=f=80,afftdn=nf=-25,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,loudnorm=I=-16:TP=-1.5:LRA=9",
  "-c:a","aac","-b:a","192k","-ar","48000","edit/base/base.mp4"],check=True)
json.dump(edl,open("edit/base/edl.json","w"),indent=1); print(t); print(json.dumps(edl))
