"""Sample a local video for wardrobe review. Requires ffmpeg and ffprobe on PATH."""

import argparse
import json
import math
from pathlib import Path
import re
import shutil
import subprocess


def timestamp(value):
    """Parse seconds, MM:SS or HH:MM:SS, including fractional seconds."""
    if not re.fullmatch(r"(?:[0-9]+:){0,2}[0-9]+(?:\.[0-9]+)?", value):
        raise argparse.ArgumentTypeError(f"Invalid timestamp: {value!r}")
    fields = [float(item) for item in value.split(":")]
    seconds = 0
    for part in fields:
        seconds = seconds * 60 + part
    if not math.isfinite(seconds) or any(v >= 60 for v in fields[1:]):
        raise argparse.ArgumentTypeError(f"Invalid timestamp: {value!r}")
    return seconds


def run(command):
    result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8",
                            errors="replace", timeout=120, stdin=subprocess.DEVNULL)
    if result.returncode:
        raise ValueError(result.stderr.strip() or f"{command[0]} failed")
    return result.stdout


def sample_times(args, duration):
    if args.at:
        if any(v is not None for v in (args.start, args.end, args.count)):
            raise ValueError("Use --at alone or use --start/--end/--count.")
        if any(t >= duration for t in args.at):
            raise ValueError(f"Choose times before the end of the video ({duration:g}s).")
        times = list(dict.fromkeys(args.at))
        if len(times) > 60:
            raise ValueError("Use up to 60 timestamps per batch.")
        return times

    start = args.start or 0
    end = duration if args.end is None else args.end
    count = args.count if args.count is not None else min(10, math.ceil((end - start) * 2))
    if not 0 <= start < end <= duration:
        raise ValueError(f"Use 0 <= start < end <= {duration:g} seconds.")
    if not 1 <= count <= 60:
        raise ValueError("Choose 1–60 frames per batch.")
    return [start + (i + 0.5) * (end - start) / count for i in range(count)]


def extract(args):
    if not args.video.is_file():
        raise ValueError("Supply a local video file.")
    if args.new_folder.exists():
        raise ValueError("Output already exists. Choose a new folder.")
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            raise ValueError(f"Install FFmpeg with {tool} on PATH to sample local videos.")
    # Limit input to local containers and ignore cover art, subtitles and audio.
    source = ["-v", "error", "-protocol_whitelist", "file", "-format_whitelist",
              "mov,mp4,m4a,3gp,3g2,mj2,matroska,webm,avi,mpeg,mpegts,flv,asf,ogg",
              "-i", str(args.video.resolve())]
    info = json.loads(run(["ffprobe", "-select_streams", "V:0", "-show_entries",
                           "stream=index,duration:format=duration", "-of", "json", *source]))
    if not info.get("streams"):
        raise ValueError("No video stream found.")
    stream = info["streams"][0]
    duration = float(stream.get("duration") or info.get("format", {}).get("duration") or 0)
    if not math.isfinite(duration) or duration <= 0:
        raise ValueError("The video has no usable duration.")

    times = sample_times(args, duration)
    args.new_folder.mkdir(parents=True)
    frames = []
    for i, sec in enumerate(times, start=1):
        name = f"frame_{i:03d}_{sec:010.3f}s.png"
        out = args.new_folder.resolve() / name
        # Keep frames preceding the seek point. Rounding up to the first output
        # tick at zero selects the frame *on screen*, even just before a cut/EOF.
        run(["ffmpeg", "-nostdin", "-n", "-ss", f"{sec:.6f}", "-noaccurate_seek", *source,
             "-map", f"0:{stream['index']}", "-an", "-sn", "-dn",
             "-vf", "fps=fps=1:start_time=0:round=up", "-frames:v", "1",
             "-map_metadata", "-1", "-c:v", "png", "-update", "1", str(out)])
        if not out.is_file() or not out.stat().st_size:
            raise ValueError(f"No decodable frame at {sec:.3f}s. Try a slightly earlier time.")
        frames.append({"file": name, "seconds": round(sec, 6)})
        print(name)

    manifest = {"duration_seconds": duration, "time_basis": "requested seek time", "frames": frames}
    with (args.new_folder / "manifest.json").open("x", encoding="utf-8") as file:
        json.dump(manifest, file, indent=2)
    print(f"Sampled {len(frames)} frame(s) from {duration:g}s of video.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("new_folder", type=Path)
    parser.add_argument("--at", nargs="+", type=timestamp, help="seconds, MM:SS or HH:MM:SS.sss")
    parser.add_argument("--start", type=timestamp, help="start of the sampling window")
    parser.add_argument("--end", type=timestamp, help="end of the sampling window")
    parser.add_argument("--count", type=int, help="uniform samples, 1–60 (default up to 10)")
    args = parser.parse_args()
    try:
        extract(args)
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
