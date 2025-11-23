from pathlib import Path
import subprocess
import requests
from flask import Flask, request, render_template, send_file

FFMPEG_PATH = r"C:\ffmpeg\bin\ffmpeg.exe"  # <-- full path to your ffmpeg.exe

app = Flask(__name__)

PEXELS_API_KEY = "0w20DgYOl76NfdKUh7VE7TV0YWkgcsWdWPLCpvPsileG7Y5h8nC9QNn6"
CLIPS_DIR = Path("clips")
OUTPUT_DIR = Path("static/output")

CLIPS_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/generate", methods=["POST"])
def generate_video():
    prompt = request.form.get("prompt")
    if not prompt:
        return "No prompt provided", 400

    # 1️⃣ Search Pexels for videos
    headers = {"Authorization": PEXELS_API_KEY}
    params = {"query": prompt, "per_page": 3}  # 3 clips
    response = requests.get(
        "https://api.pexels.com/videos/search", headers=headers, params=params)
    data = response.json()
    videos = data.get("videos", [])

    if not videos:
        return "No videos found for this prompt", 404

    clip_paths = []

    # 2️⃣ Download clips
    for idx, video in enumerate(videos):
        video_url = video["video_files"][0]["link"]
        clip_path = CLIPS_DIR / f"clip{idx}.mp4"
        r = requests.get(video_url, stream=True)
        with open(clip_path, "wb") as f:
            for chunk in r.iter_content(chunk_size=1024*1024):
                if chunk:
                    f.write(chunk)
        clip_paths.append(str(clip_path))

    # 3️⃣ Merge clips
    list_file = CLIPS_DIR / "list.txt"
    with open(list_file, "w") as f:
        for path in clip_paths:
            f.write(f"file '{Path(path).resolve()}'\n")

    output_file = OUTPUT_DIR / "final_video.mp4"

    # FFmpeg command: merge, add text with background, trim to 30s, no audio
    cmd = [
        FFMPEG_PATH,
        "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", str(list_file),
        "-t", "30",  # max 30 seconds
        "-c:v", "libx264",
        "-an",  # disable audio
        "-vf", f"drawtext=text='{prompt}':fontcolor=white:fontsize=40:box=1:boxcolor=black@0.6:boxborderw=10:x=(w-text_w)/2:y=(h-text_h)/2",
        str(output_file)
    ]

    subprocess.call(cmd)

    return send_file(str(output_file), as_attachment=True)


if __name__ == "__main__":
    app.run(debug=True)
