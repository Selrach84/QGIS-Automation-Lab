#!/usr/bin/env python3
"""Build the hermes-vox job + narrated soundtrack for the 5-capability reel.

Idempotent: caches each beat's narration mp3 by text hash under
~/.hermes/cache/reel-tts/, so a re-run only synthesises changed lines.

Output:
  ~/Projects/hermes-vox/assets/qgis-5cap.wav   full soundtrack
  ~/Projects/hermes-vox/jobs/qgis-5cap.json    job with beats + timings

Run: env -u PYTHONPATH /usr/bin/python3 build_reel_job.py
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

VOX = Path.home() / "Projects/hermes-vox"
CACHE = Path.home() / ".hermes/cache/reel-tts"
VOICE_PY = Path.home() / (".hermes/installs/1f5d71ce07b9e7ab/environments/"
                          "63d8f0c613ea43b6b07d785c0c1d6ee8/venv/bin/python3")
FFMPEG = "/opt/homebrew/bin/ffmpeg"
FFPROBE = "/opt/homebrew/bin/ffprobe"
KEY = "qgis-5cap"
LEAD = 0.15      # silence before the first line
GAP = 0.34       # gap between lines
TAIL = 0.60      # silence after the last line

BEATS = [
    ["Five GIS jobs.", "One command.",
     "Five GIS jobs that eat a week of map desk time. We run them from one command.",
     "qgis-01-cover.jpg"],
    ["1. Create and edit", "vectors + attributes",
     "Job one. Create and edit vector layers and their attributes, straight into a GeoPackage.",
     "qgis-02-vectors.jpg"],
    ["2. Imagery", "to features",
     "Job two. Extract features from imagery. Raster polygons, thresholds and segmentation models.",
     "qgis-03-imagery.jpg"],
    ["3. QA that", "proves the data",
     "Job three. Check the data against your acceptance rules. Duplicates, gaps, slivers, dangles.",
     "qgis-04-qa.jpg"],
    ["4. Metadata", "built in",
     "Job four. Write the metadata in the same run, so the layer ships documented.",
     "qgis-05-metadata.jpg"],
    ["5. Any format", "you need",
     "Job five. Convert between GeoPackage, Shapefile, GeoJSON, KML, GPX and GeoParquet.",
     "qgis-06-formats.jpg"],
    ["Proof, not", "promises",
     "One real run: a hundred and forty four poles, nine defects found, six repaired automatically.",
     "qgis-07-proof.jpg"],
    ["Headless.", "Repeatable.",
     "It runs headless, on the command line, with a log for every step.",
     "qgis-08-headless.jpg"],
    ["QGIS Automation Lab", "Free sample run",
     "QGIS Automation Lab. See the case studies and ask for a free sample run.",
     "qgis-09-cta.jpg"],
]

CAPTION = (
    "Five GIS jobs one command: create and edit vector data and attributes, extract features "
    "from imagery, check quality against acceptance criteria, write metadata, and convert "
    "between GIS formats. Headless QGIS 4 + PyQGIS pipelines by QGIS Automation Lab. "
    "See the case studies and request a free sample run: "
    "https://selrach84.github.io/QGIS-Automation-Lab/"
)


def dur(path):
    out = subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", str(path)], capture_output=True, text=True).stdout
    return float(out.strip())


def synth(text, out):
    if out.exists() and out.stat().st_size > 2000:
        return dur(out)
    r = subprocess.run([str(VOICE_PY), str(Path.home() / ".hermes/cache/scratch/tts_voice.py"),
                        text, str(out), "en-US-AndrewNeural", "+5%"],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"tts failed: {r.stderr[-400:]}")
    return dur(out)


def main():
    CACHE.mkdir(parents=True, exist_ok=True)
    clips, t = [], LEAD
    timing = []
    for top, hi, speech, _img in BEATS:
        h = hashlib.sha1(speech.encode()).hexdigest()[:10]
        mp3 = CACHE / f"{h}.mp3"
        d = synth(speech, mp3)
        clips.append((mp3, d))
        timing.append([round(t, 2), round(t + d, 2)])
        t += d + GAP

    # last cue must hold >= 2 s
    if timing[-1][1] - timing[-1][0] < 2.0:
        timing[-1][1] = round(timing[-1][0] + 2.0, 2)
    total = round(timing[-1][1] + TAIL, 2)

    # assemble the soundtrack: silence + mp3 + silence ... padded to `total`
    seq = []
    cur = 0.0
    for (mp3, d), (s, e) in zip(clips, timing):
        if s > cur:
            seq.append((None, round(s - cur, 3)))
        seq.append((mp3, None))
        cur = s + d
    if total > cur:
        seq.append((None, round(total - cur, 3)))

    parts, inputs, filt = [], [], []
    for i, (c, d) in enumerate(seq):
        if c is None:
            parts.append(f"anullsrc=r=48000:cl=mono:d={d:.3f}[s{i}]")
            inputs.append(None)
        else:
            inputs.append(str(c))
            parts.append(f"[{len([x for x in inputs if x]) - 1}:a]aresample=48000,aformat=channel_layouts=mono[s{i}]")
    for i in range(len(seq)):
        filt.append(f"[s{i}]")
    graph = (";".join(parts) + ";" + "".join(filt)
             + f"concat=n={len(seq)}:v=0:a=1,loudnorm=I=-14:TP=-1.5:LRA=11[out]")
    wav = VOX / "assets" / f"{KEY}.wav"
    cmd = [FFMPEG, "-y"]
    for x in inputs:
        if x:
            cmd += ["-i", x]
    cmd += ["-filter_complex", graph, "-map", "[out]", "-ac", "1", "-ar", "48000",
            "-c:a", "pcm_s16le", str(wav)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit("ffmpeg mix failed: " + r.stderr[-800:])

    job = {
        "template": "editorial",
        "brand": "QGIS Automation Lab",
        "language": "English",
        "caption": CAPTION,
        "sources": [
            "https://selrach84.github.io/QGIS-Automation-Lab/",
            "https://selrach84.github.io/QGIS-Automation-Lab/services.html",
        ],
        "notes": (
            "Five capabilities demonstrated in the QGIS Automation Lab case studies: "
            "vector editing + attributes, imagery feature extraction (raster to vector, "
            "thresholds, segmentation models), QA against acceptance rules, metadata, format "
            "conversion. Proof numbers from telecom-gis-demo out/metrics.json: 144 poles "
            "surveyed, 9 defects found, 6 auto-repaired, 3 flagged. Neural voice "
            "en-US-AndrewNeural +5%. Image assets from qgis-automation-lab case studies and "
            "make_reel_assets.py."
        ),
        "beats": [[a, b, c, d] for a, b, c, d in BEATS],
        "mix": f"{KEY}.wav",
        "timing": timing,
    }
    jp = VOX / "jobs" / f"{KEY}.json"
    jp.write_text(json.dumps(job, indent=2) + "\n")
    print(f"wav={wav} ({dur(wav):.2f}s, declared total {total}s)  job={jp}")
    for i, (b, tm) in enumerate(zip(BEATS, timing), 1):
        print(f"  {i:2d} {tm[0]:5.2f}-{tm[1]:5.2f}  {b[0]} / {b[1]}")


if __name__ == "__main__":
    main()
