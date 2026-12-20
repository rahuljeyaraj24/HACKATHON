"""Command line batch runner for VRU-Guard."""
import argparse
from pathlib import Path
from vru_guard.engine import Settings, run, ROOT
from vru_guard.report import write_bundle

def main():
    p=argparse.ArgumentParser(description="Screen a short road clip and write CSV, JSON and an offline HTML replay.")
    p.add_argument("video",nargs="?",type=Path,default=ROOT/"examples/hyderabad.mp4")
    p.add_argument("--out",type=Path,default=Path("audit-output"))
    p.add_argument("--site",default="")
    p.add_argument("--camera",choices=["Fixed CCTV","Moving camera","Dashcam"],default="Fixed CCTV")
    p.add_argument("--condition",choices=["Day","Night","Rain","Rural","Other"],default="Day")
    p.add_argument("--seconds",type=int,default=20,help="Number of seconds from the beginning (1–90)")
    p.add_argument("--size",type=int,choices=[416,640,960],default=640)
    p.add_argument("--confidence",type=float,default=.25)
    p.add_argument("--horizon",type=float,default=2.)
    p.add_argument("--device",choices=["cpu","cuda:0"],default="cpu")
    a=p.parse_args()
    if a.out.exists() and (not a.out.is_dir() or any(a.out.iterdir())):
        p.error("Select an empty or new output directory using --out.")
    default_sample=a.video.resolve() in {(ROOT/"examples"/f"{c}.mp4").resolve() for c in ("hyderabad","bengaluru")}
    if default_sample:
        a.camera,a.condition="Moving camera","Day"
    label=a.site or (a.video.stem.title() if default_sample else "Unspecified location")
    try:
        info,frames=run(a.video,a.out,Settings(label,a.camera,a.condition,a.seconds,a.confidence,
                                    a.horizon,a.size,a.device),lambda k,s: print(f"{100*k:.0f}% {s}",flush=True))
        write_bundle(info,frames,a.out)
    except Exception as exc:
        p.exit(1,"Audit failed. "+str(exc)+"\n")
    s=info["stats"]
    print(f"{s['candidate_count']} candidates, {s['vru_boxes']} VRU boxes, {s['processing_fps']} processing FPS.")
    print("Open",a.out.resolve()/"audit.html")
if __name__=="__main__":
    main()
