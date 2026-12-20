"""Local dashboard. Run with python -m streamlit run app.py."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["MKL_NUM_THREADS"]="2"
os.environ["OMP_NUM_THREADS"]="2"
import tempfile
from pathlib import Path
import uuid
import streamlit as st
import streamlit.components.v1 as components
from vru_guard.engine import ROOT, Settings, run
from vru_guard.report import audit_package, saved_sample

st.set_page_config(page_title="VRU-Guard | Road safety audit",layout="wide",initial_sidebar_state="expanded")
dashboard = components.declare_component("vru_dashboard", path=str(ROOT/"vru_guard/dashboard"))
st.markdown("""
<style>
.block-container{max-width:1600px;padding:1.1rem clamp(1rem,2.1vw,2.8rem) 2rem}
[data-testid="stHeader"]{height:1rem;background:transparent}
[data-testid="stToolbar"]{display:none}
[data-testid="stSidebar"]{background:#101c2a;border-right:1px solid #263547;max-width:330px}
[data-testid="stSidebarContent"]{padding-top:0}
[data-testid="stSidebarUserContent"]{padding:0 .5rem 1.3rem}
[data-testid="stSidebarHeader"]{height:22px;padding:0 1rem;min-height:22px}
[data-testid="stSidebar"] [data-testid="stVerticalBlock"]{gap:.66rem}
[data-testid="stSidebar"] [data-testid="stForm"]{padding:0;border:none}
[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"]{border:1px dashed #455d74;padding:12px;display:block;text-align:center}
[data-testid="stFileUploaderDropzoneInstructions"]{padding:0;margin:0;text-align:left}
[data-testid="stFileUploaderDropzone"] button{margin-top:8px;width:100%}
[data-testid="stSidebar"] [data-baseweb="select"]>div,[data-testid="stSidebar"] [data-baseweb="input"]{border:1px solid #2d4055}
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p{color:#deebf6;font-weight:500;font-size:14px}
[data-testid="stSidebar"] button[kind^="primary"]{background:#60e4c3;color:#062c27;min-height:44px;border-radius:10px}
[data-testid="stSidebar"] button[kind^="primary"] p{font-weight:700;font-size:15px}
[data-testid="stSidebar"] [data-testid="stExpander"] details{border-color:#2a4055}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p{color:#adc0d3;font-size:12.5px;line-height:1.5}
[data-testid="stMainBlockContainer"] [data-testid="stVerticalBlock"]{gap:0}
[data-testid="stSidebar"] [data-testid="stFileUploaderDropzoneInstructions"] small{font-size:0}
[data-testid="stSidebar"] [data-testid="stFileUploaderDropzoneInstructions"] small:after{content:"Up to 200 MB";font-size:12px}
[data-testid="stSidebar"] [data-testid="stFileUploaderDropzoneInstructions"] span{font-size:13px}
.logo{font:700 24px/1.1 'Segoe UI',Arial,sans-serif;display:flex;align-items:center;letter-spacing:-.9px;gap:11px;padding:2px 0 19px;border-bottom:1px solid #2a3a4b}
.logo b{color:#68e7c8}.logo small{color:#a2b9cc;font:600 9.5px/1.4 Arial;letter-spacing:1.2px;white-space:nowrap;display:block;margin-top:5px}
.sec{padding:15px 0 8px;color:#f1f6fa;font-size:18px;font-weight:650}
[data-testid="stMainBlockContainer"] iframe{display:block;border:none}
@media(max-width:800px){.block-container{padding:2.65rem .7rem 1rem}}
</style>""",unsafe_allow_html=True)
examples={s:ROOT/"examples"/(s.lower()+".mp4") for s in ("Hyderabad","Bengaluru")}
with st.sidebar:
    st.markdown("""<div class="logo"><svg width="39" height="44" viewBox="0 0 40 44" aria-hidden="true"><path d="M20 2 37 8v12q0 13-17 21Q3 33 3 20V8Z" stroke="#65e6c5" stroke-width="2.7" fill="#143c3c"/><path d="m11 29 6-18m12 18-6-18" stroke="#65e6c5" stroke-width="2.8"/><path d="M20 13v4m0 4v6m0 3v3" stroke="#fff" stroke-width="2"/></svg><div>VRU-<b>Guard</b><small>ROAD SAFETY AUDIT</small></div></div>""",unsafe_allow_html=True)
    st.markdown('<div class="sec">New audit</div>',unsafe_allow_html=True)
    upload=st.file_uploader("Road footage",type=["mp4","mov","avi","mkv","webm","m4v"],
                          help="Use footage you have permission to process. The video stays on the computer running this app.")
    with st.form("new",clear_on_submit=False,enter_to_submit=False):
        if upload is None:
            sample=st.selectbox("Or use a sample",list(examples),help="The two included clips were filmed during the day with a moving camera.")
            st.caption("Upload your own clip to enter the site, camera and road conditions.")
        else:
            site=st.text_input("Site or junction",placeholder="e.g. Anna Nagar, Chennai",max_chars=120)
            camera=st.selectbox("Camera",["Fixed CCTV","Dashcam","Moving camera"])
            condition=st.selectbox("Setting",["Day","Night","Rain","Rural","Other"])
            st.caption("Camera and setting are report labels. They do not change the detector.")
        with st.expander("Analysis settings"):
            seconds=st.selectbox("Analyse first",[10,20,45,60,90],1,format_func=lambda n:f"{n} seconds",
                                 help="Shorter clips stop at the last available frame.")
            size=st.selectbox("Model input",[416,640,960],1,format_func=lambda n:f"{n} px",help="Larger inputs cost more processing time.")
            conf=st.slider("Detection confidence",.10,.80,.25,.05,help="Lower values admit more weak detections. This is not an accuracy score.")
            horizon=st.slider("TTC screening window (s)",1.,4.,2.,.25,help="How far ahead to project motion in the image. Longer windows may add false alarms.")
            device=st.selectbox("Compute",["cpu","cuda:0"],format_func=lambda s:"CPU" if s=="cpu" else "NVIDIA GPU (CUDA)",
                                help="Select GPU only if this installation supports CUDA.")
        submitted=st.form_submit_button("Run audit",type="primary",width="stretch",icon=":material/play_arrow:")
    st.caption("On device  ·  YOLO11n + ByteTrack")
    if "active" in st.session_state and st.button("Return to sample",width="stretch"):
        st.session_state.pop("active",None)
        st.session_state.pop("error",None)
    with st.expander("Quick guide"):
        st.caption("1. Run a clip or open your exported JSON in the dashboard.\n\n2. Choose a flag and watch the replay. Check for braking, a swerve or a misleading camera angle.\n\n3. Mark each decision, then open Report. Export JSON before closing the tab.")
        st.caption("Use authorised footage. Offline replays and snapshots contain video evidence. Keep faces, plates and notes private.")
    st.caption("Theme 2  ·  Two-wheeler and pedestrian safety")

if submitted:
    st.session_state.pop("error",None)
    progress=st.progress(0,text="Opening footage…")
    try:
        with tempfile.TemporaryDirectory(prefix="vrug-") as temp:
            path=Path(temp)
            if upload is not None:
                source=path/("input"+Path(upload.name).suffix.lower())
                source.write_bytes(upload.getbuffer())
                label=site.strip() or "Uploaded road clip"
            else:
                source=examples[sample]
                camera,condition,label="Moving camera","Day",sample
            cfg=Settings(label,camera,condition,seconds,conf,horizon,size,device)
            info,frames=run(source,path,cfg,lambda v,s:progress.progress(float(v),text=s))
            result=audit_package(info,frames,path/"review.mp4",origin="local")
            st.session_state.active=(uuid.uuid4().hex,result)
    except Exception as exc:
        st.session_state.error=str(exc) or type(exc).__name__
    finally:
        progress.empty()
if "error" in st.session_state:
    st.error("Audit stopped. "+st.session_state.error)
    st.info("The previous result is still shown below. Check your video format and try CPU mode.")
if "active" in st.session_state:
    key,pkg=st.session_state.active
else:
    key="sample"
    pkg=saved_sample()
dashboard(payload=pkg,key="audit_"+key,default=None)
