# VRU-Guard 1.1

**Theme 2 · Protecting Two-Wheeler Riders and Pedestrians**  
IIT Madras Road Safety Hackathon 2027

[Start on Windows](START_HERE.txt) · [Hyderabad results](examples/hyderabad.json) · [Bengaluru results](examples/bengaluru.json) · [Source licence](LICENSE)

**Fresh installation.** Double-click `run_windows.bat` with 64-bit Python 3.12 or 3.11. Internet is needed for the first installation. Open `examples/sample_audit.html` locally in Chrome or Edge to review saved runs without Python. Select **Open JSON** for an older export. Run the Python app for new analysis.

## 1. Theme & Problem

In 2024, two-wheeler occupants accounted for **46.2%** and pedestrians for **20.6%** of road deaths in India, according to the [IIT Madras CoERS challenge brief](https://coers.iitm.ac.in/road-safety-hackathon-2027/). A rider may brake just in time when someone steps out from behind a parked van. Repeated close calls may go undocumented even when a crossing needs inspection.

The project uses recorded video to locate possible conflicts involving vulnerable road users (VRUs). A timestamp lets a reviewer check the source before asking a civil engineer to inspect the site. [FHWA describes the value and uncertainty of traffic conflicts as surrogate safety measures](https://highways.fhwa.dot.gov/safety/learn-safety/road-safety-fundamentals-html-version/unit-3-measuring-safety).

## 2. Solution Overview

VRU-Guard runs locally on a laptop with no new roadside equipment. Upload a recorded CCTV or dashcam clip, or use one of the two included road samples. For each event, compare the video with and without tracking boxes. Check the surrounding seconds for braking, a swerve, a step back, or a misleading perspective. Choose **Confirm**, **Reject** or **Uncertain** and write a short reason. Clicking the chosen decision again resets it to pending.

- **Replay** starts one second before the flagged interval when possible. Click the timeline or use the frame controls for a closer look. Orange marks highlight possible conflicts. The bars count VRU boxes per frame.
- **Review** lets you filter candidates, choose a decision, skip to the next pending flag, save the displayed frame as a PNG and record a manual observation at the playhead. Manual observations stay separate from the automatic count. Space starts or stops playback. Left and right arrows step a frame when focus is in the player.
- **Insights** shows boxes by class, reviewed decisions, flags by peak time and measured run settings. Select a time bin and choose **View interval** to inspect it. One road user can generate many boxes or multiple track IDs.
- **Report** records an editable site label, reviewer, follow-up action and time-stamped observations. Inspection prompts use simple rules based on reviewed flags. They require engineering judgement. A descriptive rate is available only for fixed CCTV with independently counted passages and no pending or uncertain flags. Verify duplicate and missed conflicts separately. No automatic unique passage counter is provided.
- **Export** offers an image-based A4 PDF, a CSV event register, JSON and, when tracked video is available, an interactive HTML replay including notes. CSV uses `row_type` to separate automatic candidates, zero-event summary rows and observations. Exports cover the full clip regardless of filters. The report site override is stored in `field.location`. The original site stays in `settings.site`.
- **Open JSON** accepts VRU-Guard 1.0 and 1.1 audit JSON files up to 12 MB. Use files from a trusted source. JSON includes settings, runtime, hashes, counts and review decisions. Tracking boxes and video are omitted. If the current clip and event data match, the existing overlays can be reused. Otherwise use **Attach original clip** to replay the exact source file in a browser-compatible format. A different file is rejected. Original phone video timing may differ by a frame from the processed replay. Use a standalone HTML export to retain tracked evidence.
- Edits may survive a redraw in the same tab using browser session storage. **Export JSON before switching audits, refreshing, or closing.** Imports are temporary. If automatic downloads are blocked, click **Save again** or **View PDF**.

- Timestamps start at zero in the uploaded clip. Record the site and camera time separately. Group human-confirmed events by site and observation window before proposing a site visit. VRU-Guard does not declare official accident black spots, issue penalties, send live driver warnings or estimate crash probabilities.

### Privacy and scope

Only process local videos you have permission to use. The supplied configuration binds to localhost. No cloud inference or API key is needed. Source clips may contain faces and plates. This release does not automatically anonymise footage. Restrict access, remove identifiers before public sharing and follow the footage owner's retention policy. A replay contains real video. Review decisions and notes may remain in browser session storage until the tab is closed. Streamlit keeps the uploaded file in session memory while selected. The Python pipeline uses a temporary working directory, and the command line intentionally keeps results in the output directory. Keep private videos, reviewer notes and proprietary camera data out of public Git repositories.

**Proposed pilot and cost**

A Smart City special purpose vehicle (SPV) could supply approved samples from three existing cameras on one corridor. The Municipal Corporation would inspect sightlines, with State Traffic Police reviewing traffic operations. A separate trial with the National Highways Authority of India (NHAI) would require its approval for highway sites. These are prospective roles.

The post-pilot budget assumes **20 minutes per camera daily for 30 days**, or 10 video hours. It allows 10 GPU-hours as a planning assumption. Measure actual processing time before procurement.

| Monthly item per camera | Assumption | Estimate |
|---|---|---:|
| Batch processing | 10 GPU-hours × ₹30 per hour | ₹300 |
| Human review | 2 staff-hours × ₹300 per hour | ₹600 |
| Storage and support | Shared monthly allowance | ₹100 |
| **Total** | **One camera, sampled footage** | **₹1,000** |

Three cameras would cost approximately ₹3,000 per month under these assumptions. The compute reference is [E2E Networks’ on-demand NVIDIA T4 rate](https://www.e2enetworks.com/gpu-cloud), checked 20 December 2026. Staff time and storage are budget assumptions. Add ₹300 for each extra review hour. This estimate excludes taxes, paid licences, camera installation, new connectivity, initial integration, road works and continuous monitoring. Use approved infrastructure and replace the assumptions with metered usage and local rates.


## 3. How it works and architecture

```mermaid
flowchart TD
 A["Streamlit upload or CLI input"] --> B["OpenCV checks format and dimensions"]
 B --> C["FFmpeg resamples video and creates a silent review copy"]
 C --> D["OpenCV decodes frames for Ultralytics YOLO11n"]
 D --> E["ByteTrack gives each object a track ID"]
 E --> F["Estimate relative motion in the image"]
 F --> G["Check three consecutive predictions and merge repeats"]
 G --> H["Interactive audit with linked timestamps and video"]
 H --> I["Human review and CSV or JSON download"]
 I -.-> J["Municipal inspection and follow-up audit"]
```

| Source | Responsibility |
|---|---|
| `app.py`, `audit.py` | Streamlit dashboard and command-line batch interface |
| `vru_guard/engine.py` | Input checks, normalisation, inference, track collection, timing and provenance |
| `vru_guard/risk.py` | VRU pair selection, motion estimates, TTC proxy and event grouping |
| `vru_guard/bytetrack.yaml` | Pinned tracker configuration |
| `vru_guard/dashboard/index.html`, `vru_guard/report.py` | Playback, interactive labels, exports, source attribution and standalone replay |
| `models/yolo11n.pt` | Bundled official detection model. SHA-256 checked before loading |

### Time-to-collision proxy

For each tracked box, use its bottom centre, in pixels, as an approximate ground-contact point. Estimate velocity using least squares over at most 0.50 seconds, with at least four observations spanning 0.22 seconds. Reset history after a class change or more than one missed frame. Evaluate pairs containing a person or motorcycle and a vehicle. A person aligned with a motorcycle or bicycle can be suppressed as a possible occupant to avoid scoring the rider against their own vehicle. This may also suppress a nearby pedestrian.

Let `r` be the relative position, `v` the relative velocity and `R` the sum of box radii. Each radius is `max(5, min(0.32 × width, 0.45 × height))` pixels. The proxy estimates when the projected separation first reaches R under constant image velocity.

```text
t_closest = −dot(r, v) / dot(v, v)
gap       = norm(r + v × t_closest)
TTC_proxy = t_closest − sqrt((R² − gap²) / dot(v, v))
```

Skip receding, already overlapping and nearly stationary pairs, including relative speeds below `max(8, 0.32 × R)` px/s. Require a projected gap below R and a positive proxy within the screening window (default 2 s). Require three consecutive qualifying samples. Merge signals from the same IDs and classes when separated by at most 1.25 s. Report the minimum proxy and its timestamp. **High** marks a minimum of 0.8 s or less. These are prototype heuristics, with no validated safety cutoff.

The camera does not provide road-plane calibration or reliable depth. Moving cameras add ego-motion. A large truck can appear close to a scooter in another lane. A rapid box-size change can trigger a flag even in ordinary traffic. Each candidate needs review.

## 4. Setup & Run Steps

### Windows

Extract the folder to a writable location. Install [64-bit Python for Windows](https://www.python.org/downloads/windows/) if needed. Use Python 3.12 or 3.11. Start `run_windows.bat`. It creates a local virtual environment, installs CPU packages on the first run, checks the model and launches Streamlit. If your browser does not open automatically, visit **http://127.0.0.1:8502**. Stop the server with Ctrl+C. You can also use the following commands from PowerShell in the project root.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install --index-url https://download.pytorch.org/whl/cpu --no-deps torch==2.8.0 torchvision==0.23.0
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8502
```

### Linux on x86-64

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install --index-url https://download.pytorch.org/whl/cpu --no-deps torch==2.8.0 torchvision==0.23.0
python -m pip install -r requirements.txt
python -m pip check
python -m streamlit run app.py --server.port 8502
```

For an NVIDIA laptop, CPU mode is sufficient to start. CUDA requires compatible [PyTorch and torchvision wheels](https://pytorch.org/get-started/previous-versions/). The supplied launcher installs the CPU build. Never load arbitrary model checkpoints submitted by third parties.

### Reproducible demonstration

1. Run the app with no upload. The initial screen shows a labelled saved example. Press **Run audit** to measure performance on this machine. Wait for **Processed locally** before reporting metrics.
2. In the supplied Hyderabad replay, select **E001** near **00:05.833**. Compare both views and replay the approach. The two motorcycles could be moving in parallel at different depths. Examine their paths before confirming or rejecting anything.
3. Export a CSV and a JSON file. Verify that the event timestamp, decision and notes agree. Run Bengaluru next to see the no-candidate path. The CSV contains a summary row with empty event columns when there are zero candidates.
4. Use **Browse files** to upload a short authorised clip. The upload takes priority over the sample selector. Use the location label and camera fields for your own footage. Recheck a genuine failure on a night or rain clip before filming a demonstration.

**Input limits.** The app accepts MP4, MOV, AVI, MKV, WebM and M4V up to 200 MB. It processes the first 20 seconds by default, adjustable up to 90 seconds. Use a readable 6–240 FPS video up to 4K. The pipeline analyses at up to 12 FPS, resizes to fit 960 × 720 and removes audio from the review copy. “Original” means a view of that copy without drawn boxes. Event times use this sampled video clock, with frame zero at the start. Single-frame events may be missed. For longer recordings, cut overlapping excerpts and record their source time offsets.

### CLI and tests

Use the same virtual environment. On Windows you can substitute `.venv\Scripts\python.exe` for `python`. Use a new output directory for each run.

```bash
python audit.py --out audit-output-hyderabad
python audit.py examples/bengaluru.mp4 --out audit-output-bengaluru
python audit.py private/junction.mp4 --site "Market crossing" --camera "Fixed CCTV" --condition Day --seconds 20 --out audit-output-local
python -m unittest discover -s tests -v
```

The CLI CSV preserves the original machine-only columns. The dashboard CSV adds review fields. The CLI creates `audit.html`, `audit.csv`, `audit.json` and a silent `review.mp4`. The HTML overlays tracks while playing and is self-contained. For all switches run `python audit.py --help`.

### Troubleshooting

- If Windows cannot find Python, install 64-bit Python 3.12 or 3.11 with its launcher and PATH option. Run the batch file from an extracted local folder.
- If a first-time install stops during a download, reconnect and run the launcher again. If a Windows DLL error persists, check Microsoft's [Visual C++ runtime guidance](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist).
- If video playback fails, open the replay locally in an up-to-date Edge or Chrome browser. Convert unsupported footage to H.264 MP4. For slow machines, try 416 px and ten seconds. Label any change of settings when comparing tests.
- If a run produces no events, inspect the underlying video, not just the report. Record unflagged interactions using **Log observation**. Lowering thresholds solely to obtain a dramatic example would bias the evaluation.
- If the port is occupied, run `python -m streamlit run app.py --server.port 8503` inside the virtual environment.

## 5. Datasets/Tools & Licenses

The application source is supplied under [GNU AGPL-3.0](LICENSE) for the open-source distribution route. Preserve upstream notices, disclose corresponding source where required and review the appropriate licensing route before deploying the software. Third-party assets retain their respective terms.

| Component | Credit and usage |
|---|---|
| [Ultralytics YOLO11n](https://docs.ultralytics.com/models/yolo11/) | [Official checkpoint](https://github.com/ultralytics/assets/releases/download/v8.3.0/yolo11n.pt), COCO-pretrained, [AGPL-3.0 or Enterprise](https://www.ultralytics.com/license). SHA-256 `0ebbc80d4a7680d14987a577cd21342b65ecfd94632bd9a8da63ae6417644ee1` |
| [ByteTrack](https://github.com/FoundationVision/ByteTrack) | Zhang et al. Original implementation MIT. This app uses the [Ultralytics integration](https://docs.ultralytics.com/modes/track/) and its AGPL configuration. |
| [OpenCV](https://opencv.org/license/) and [Streamlit](https://github.com/streamlit/streamlit/blob/develop/LICENSE) | OpenCV 4.12 and Streamlit 1.51, Apache-2.0 |
| [PyTorch](https://github.com/pytorch/pytorch/blob/main/LICENSE) and [torchvision](https://github.com/pytorch/vision/blob/main/LICENSE) | Model inference, upstream BSD-family licences and third-party notices |
| [imageio-ffmpeg](https://github.com/imageio/imageio-ffmpeg) | BSD-2-Clause wrapper. FFmpeg and its codecs have their own [licence terms](https://ffmpeg.org/legal.html). |
| [COCO](https://cocodataset.org/#termsofuse) | Lin et al. Training source for standard detection weights. CC BY 4.0 for annotations, separate image rights. |
| [India Driving Dataset](https://idd.insaan.iiit.ac.in/dataset/details/) | Varma et al. Proposed for Round 2 only. Check [access terms](https://idd.insaan.iiit.ac.in/dataset/download/) before use. No IDD data or fine-tuned weights are included. |

**Sample media and attribution**

- [Traffic in Hyderabad](https://commons.wikimedia.org/wiki/File:Traffic_in_Hyderabad.webm) by Oleg Yunakov, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The 12-second excerpt begins at 00:03. The adapted footage in the MP4 and offline review is also CC BY-SA 4.0. Changes include trimming, resampling to 12 FPS, resizing to 960 × 540, removing audio, compression and optional tracking overlays. Provide this credit, source, licence and change notice with any public reuse.
- [Bangalore 20220814 154815](https://commons.wikimedia.org/wiki/File:Bangalore_20220814_154815.webm) by L. Shyamal, [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). C. V. Raman Road. The 11-second excerpt begins at 00:14 and uses the same conversion settings.
- Both are public daytime road videos, separate from any official CCTV partnership. No ground-truth conflicts or permissions to use private municipal feeds are implied.

## 6. Benchmark Results & Honest Failures

**Reproducible development runs.** These two runs used Linux x86-64, Python 3.12.16, CPU PyTorch 2.8.0 with four inference threads, YOLO11n at 640 px, tracker settings in the repository, confidence 0.25, NMS IoU 0.60 and a 2.0 s window. Processing time covers frame decoding, model inference, tracking, scoring and review encoding. It excludes the initial model load, metadata checks, final report writing and browser rendering. Throughput varies with hardware and load.

| Sample and run log | Duration | Analysed frames | Processing FPS | Person / motorcycle boxes | Candidate events |
|---|---:|---:|---:|---:|---:|
| [Hyderabad](examples/hyderabad.json) | 12 s | 144 | 9.56 | 872 / 392 | 5 |
| [Bengaluru](examples/bengaluru.json) | 11 s | 132 | 11.83 | 47 / 42 | 0 |

No human reference labels were supplied. These counts measure software behaviour. They cannot establish event precision, recall, the number of unique people or any reduction in crashes. In Hyderabad, several flags share track 27 around 8–9 s. A reviewer should check whether multiple IDs describe the same traffic movement. The Bengaluru sample illustrates why a zero-flag result still needs inspection.

### Additional team runs

Counts come from team-exported audits. One VRU box represents one person or motorcycle detection in one frame. A confirmed flag is a reviewer decision. Multiple flags may concern the same encounter.

| Run | Setting | Camera | Seconds | Frames | FPS | VRU boxes | Flags | Confirmed | Rejected | Uncertain | Pending |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | Day | Fixed CCTV | 23.333 | 280 | 22.71 | 170 | 0 | 0 | 0 | 0 | 0 |

### Additional footage and observations

- https://www.pexels.com/video/nighttime-motorcycle-ride-on-busy-city-streets-36042465/

No performance or accuracy claim is made for conditions that lack a documented evaluation.

### How to measure performance

- **Speed.** Divide frames actually processed by elapsed processing seconds, including decoding, detection, tracking and scoring. Record model loading separately. Log input FPS and skipped frames so processing FPS is interpretable.
- **Counts.** VRU detections count boxes across frames. Track IDs, road-user passages and unique conflict events are different quantities. Count each continuous encounter once. Report fixed CCTV and moving dashcam results separately. Rural, night and rain tags can overlap, so never sum overlapping rows.
- **Reference labels.** Have two reviewers independently mark full held-out clips, including unflagged intervals. Define a conflict as converging paths with a visible evasive response. Resolve disagreements and retain an uncertain category. Match each alert to at most one reference event involving the same pair within a predeclared time tolerance. Record that tolerance and the number of uncertain cases.
- **Event precision** = matched alerts / all adjudicated alerts. **Event recall** = matched reference events / all adjudicated reference events. Report both numerator and denominator. Use “N/A” for a zero denominator. Reviewing only alerts cannot establish recall.

Event precision, recall, false alerts per hour and review time per hour remain unmeasured.

### Honest limitations & failure modes

The following are potential failure modes. The development runs above do not measure their frequency.

| Condition | How the audit can fail | Round 2 test or mitigation |
|---|---|---|
| Night headlight glare | Saturated pixels can break tracks or hide a pedestrian. | Label local glare clips, flag low visibility and retest on unseen nights. |
| Heavy rain blur | Streaks and reflections can cause missed boxes or false tracks. | Add authorised wet-weather clips and test augmentation on a separate rainy set. |
| Occluded pillion riders | A passenger can disappear behind the driver. | Add rider and passenger annotations. Send uncertain cases to review and avoid inferring occupancy from vehicle counts. |
| Indian auto-rickshaws | A COCO-trained detector can misclassify a three-wheeler because the standard [COCO classes](https://docs.ultralytics.com/datasets/detect/coco/) lack a dedicated auto-rickshaw label. | Fine-tune on permitted IDD annotations with an explicit auto-rickshaw class and measure class confusion. |
| Rural roads and moving cameras | Small distant users, shake and perspective can distort apparent closing speed. | Hold out rural routes, assess camera motion separately and test calibration on fixed cameras. |

Round 2 will compare the original detector with an IDD fine-tuned version on the same untouched Indian clips. Split by site or trip before training to avoid near-duplicate frames across sets. Report precision, recall and throughput for each condition, including regressions. IDD fine-tuning alone cannot recover invisible people or correct camera geometry.

### Pilot safety outcome

The **proposed target** is a **15% relative reduction** in reviewer-confirmed conflicts per 1,000 pedestrian and two-wheeler passages at a treated crossing. Use fixed CCTV, a stable counting line and independently checked counts. Count each pedestrian and each two-wheeler once per passage. A rider and pillion on the same vehicle count as one two-wheeler passage.

```text
Rate = 1,000 × confirmed unique conflicts / observed passages
Relative reduction (%) = 100 × (baseline rate − follow-up rate) / baseline rate
```

Match weekdays, time windows and weather over four weeks before and four weeks after a sightline improvement. Keep one crossing unchanged and report its trend alongside the treated site. Use the same review rules and check unflagged video in both periods. Report raw counts and uncertainty. If exposure is zero, the rate is undefined. If baseline conflicts are zero, report absolute rates only. Extend observation when events are sparse. Track injury crashes separately over a longer period before drawing conclusions about harm.


## 7. Demo and pitch links

- [Interactive Hyderabad replay](examples/sample_audit.html) — open locally in Chrome or Edge.
- [Hyderabad log](examples/hyderabad.csv) and [Bengaluru log](examples/bengaluru.csv).

- [Demo video](<https://drive.google.com/file/d/1ORiubA7qGtI3XbPD6pULsLtZdPLguMGK/view?usp=sharing>)
- [Pitch deck](<https://docs.google.com/presentation/d/1i17Uut8uPVJ5ptnnlI4iqgfmmnOyfBQG/edit?usp=sharing&ouid=111431944857240574514&rtpof=true&sd=true>)

## 8. Team and contributions

**LarpGODS**

- Lokesh - Prototype testing
- Rahul J - Road video review
- Sivanaresh S - Demonstration

This prototype was developed with AI coding assistance. Human review is required for all candidate events.
