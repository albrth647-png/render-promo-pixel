#!/usr/bin/env python3
"""assemble_video.py — Final assembly: PNG frames + voice + music + captions → MP4.

Runs on ubuntu-latest in GitHub Actions (FFmpeg + Python, CPU only).

Usage:
    python promociones_de_videos/assemble_video.py \
        --frames /tmp/frames --voice /tmp/audio/voice.wav \
        --output /tmp/final/promo_pixel.mp4
"""

import argparse
import glob
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import wave

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import config


def _load_captions_module():
    """Load captions.py directly (modules/__init__ imports bpy for Blender)."""
    path = os.path.join(_HERE, "modules", "post_production", "captions.py")
    spec = importlib.util.spec_from_file_location("promo_captions", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


captions = _load_captions_module()
generate_captions = captions.generate_captions
write_ass = captions.write_ass


def synthesize_music(output_path, duration=None, sr=44100, bpm=84):
    """Synthesize a simple royalty-free lofi loop (pads + kick + hats)."""
    import numpy as np

    if duration is None:
        duration = float(config.VIDEO_DURATION)
    n = int(duration * sr)
    beat = 60.0 / bpm
    total_beats = int(duration / beat) + 1

    chords = [
        (220.00, 261.63, 329.63),  # A minor
        (174.61, 220.00, 261.63),  # F major
        (261.63, 329.63, 392.00),  # C major
        (196.00, 246.94, 293.66),  # G major
    ]

    out = np.zeros(n, dtype=np.float64)

    # Soft chord pads, 4 beats per chord.
    for start_beat in range(0, total_beats, 4):
        s = int(start_beat * beat * sr)
        e = min(n, int((start_beat + 4) * beat * sr))
        if s >= n or e <= s:
            break
        tt = np.arange(e - s) / sr
        seg_len = (e - s) / sr
        env = np.minimum(1.0, tt / 0.08) * np.minimum(1.0, (seg_len - tt) / 0.25)
        chord = chords[(start_beat // 4) % len(chords)]
        pad = np.zeros_like(tt)
        for f in chord:
            pad += np.sin(2 * np.pi * f * tt)
            pad += 0.25 * np.sin(2 * np.pi * f * 2 * tt)
        out[s:e] += pad * env * 0.035

    # Kick every beat (soft sine sweep).
    for b in range(total_beats):
        s = int(b * beat * sr)
        ln = int(0.18 * sr)
        e = min(n, s + ln)
        if s >= n:
            break
        tt = np.arange(e - s) / sr
        freq = 45.0 + 60.0 * np.exp(-tt / 0.04)
        phase = 2 * np.pi * np.cumsum(freq) / sr
        out[s:e] += np.sin(phase) * np.exp(-tt / 0.06) * 0.30

    # Snare-ish noise on beats 2 and 4.
    rng = np.random.default_rng(0)
    for b in range(total_beats):
        if b % 2 != 1:
            continue
        s = int(b * beat * sr)
        ln = int(0.09 * sr)
        e = min(n, s + ln)
        if s >= n:
            break
        tt = np.arange(e - s) / sr
        noise = rng.uniform(-1.0, 1.0, e - s)
        out[s:e] += noise * np.exp(-tt / 0.025) * 0.06

    # Hi-hat on offbeats (high-passed noise).
    for b in range(total_beats):
        s = int((b + 0.5) * beat * sr)
        ln = int(0.05 * sr)
        e = min(n, s + ln)
        if s >= n or e <= s:
            break
        tt = np.arange(e - s) / sr
        noise = rng.uniform(-1.0, 1.0, e - s)
        noise = np.diff(noise, prepend=0.0)
        out[s:e] += noise * np.exp(-tt / 0.015) * 0.08

    peak = float(np.max(np.abs(out))) or 1.0
    out = out / peak * 0.7
    pcm = (out * 32767).astype(np.int16)

    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    with wave.open(output_path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())
    return output_path


def count_frames(frames_dir):
    return len(glob.glob(os.path.join(frames_dir, f"{config.FRAME_PREFIX}*.png")))


def probe_video(path):
    result = subprocess.run(
        [
            "ffprobe", "-v", "error", "-print_format", "json",
            "-show_streams", "-show_format", path,
        ],
        capture_output=True, text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"ffprobe failed: {result.stderr.strip()}")
    return json.loads(result.stdout)


def build_mp4(frames_dir, voice_path, music_path, output_path, captions_path, work_dir):
    fps = config.VIDEO_FPS
    frame_pattern = os.path.join(frames_dir, f"{config.FRAME_PREFIX}%04d.png")
    voice_delay_ms = int(round(float(config.CAPTION_VOICE_START) * 1000))

    filter_complex = (
        f"[1:a]adelay={voice_delay_ms}|{voice_delay_ms},volume=1.0[voice];"
        f"[2:a]volume=0.26[music];"
        f"[voice][music]amix=inputs=2:duration=longest:dropout_transition=0,"
        f"loudnorm=I=-14:TP=-1.5:LRA=11[a]"
    )

    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "warning",
        "-framerate", str(fps), "-start_number", "1", "-i", frame_pattern,
        "-i", voice_path,
        "-i", music_path,
        "-filter_complex", filter_complex,
        "-map", "0:v", "-map", "[a]",
        "-vf", f"ass={os.path.basename(captions_path)}",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-pix_fmt", "yuv420p", "-r", str(fps),
        "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
        "-t", str(config.VIDEO_DURATION),
        "-movflags", "+faststart",
        output_path,
    ]
    print("FFmpeg:", " ".join(cmd))
    result = subprocess.run(cmd, cwd=work_dir)
    if result.returncode != 0:
        raise RuntimeError(f"ffmpeg failed with exit code {result.returncode}")
    return output_path


def qc_video(path, expected_frames=None):
    """Basic QC: resolution, fps, duration, audio stream, frame count."""
    issues = []
    info = probe_video(path)
    streams = info.get("streams", [])
    vstream = next((s for s in streams if s.get("codec_type") == "video"), None)
    astream = next((s for s in streams if s.get("codec_type") == "audio"), None)

    if vstream is None:
        issues.append("no_video_stream")
    else:
        if int(vstream.get("width", 0)) != config.VIDEO_WIDTH:
            issues.append(f"width={vstream.get('width')}")
        if int(vstream.get("height", 0)) != config.VIDEO_HEIGHT:
            issues.append(f"height={vstream.get('height')}")
        rate = vstream.get("avg_frame_rate", "0/1")
        try:
            num, den = rate.split("/")
            fps = float(num) / max(1.0, float(den))
            if abs(fps - config.VIDEO_FPS) > 0.1:
                issues.append(f"fps={fps:.2f}")
        except Exception:
            issues.append(f"fps_unparsed={rate}")
        if expected_frames:
            nb = int(vstream.get("nb_frames", 0) or 0)
            if nb and abs(nb - expected_frames) > 1:
                issues.append(f"frames={nb} expected={expected_frames}")

    if astream is None:
        issues.append("no_audio_stream")

    duration = float(info.get("format", {}).get("duration", 0.0) or 0.0)
    if abs(duration - config.VIDEO_DURATION) > 1.0:
        issues.append(f"duration={duration:.2f}s")

    return {"passed": len(issues) == 0, "issues": issues, "duration": duration}


def main():
    parser = argparse.ArgumentParser(description="Assemble Píxel promo MP4")
    parser.add_argument("--frames", required=True, help="Directory with frame_0001.png ...")
    parser.add_argument("--voice", required=True, help="Voice WAV file")
    parser.add_argument("--music", default=None, help="Optional music file")
    parser.add_argument("--output", default="/tmp/final/promo_pixel.mp4")
    parser.add_argument("--font", default="DejaVu Sans")
    args = parser.parse_args()

    n_frames = count_frames(args.frames)
    print(f"Frames found: {n_frames} / {config.TOTAL_FRAMES}")
    if n_frames < config.TOTAL_FRAMES:
        print("ERROR: missing frames")
        sys.exit(1)
    if not os.path.exists(args.voice) or os.path.getsize(args.voice) == 0:
        print(f"ERROR: voice file missing or empty: {args.voice}")
        sys.exit(1)

    with wave.open(args.voice, "rb") as wf:
        voice_duration = wf.getnframes() / float(wf.getframerate())
    print(f"Voice duration: {voice_duration:.2f}s")

    work_dir = tempfile.mkdtemp(prefix="assemble_")
    os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)

    music_path = args.music if args.music and os.path.exists(args.music) else None
    if music_path is None:
        music_path = synthesize_music(os.path.join(work_dir, config.MUSIC_TRACK.replace(".mp3", ".wav")))
        print(f"Music synthesized: {music_path}")
    else:
        print(f"Music file: {music_path}")

    cues = generate_captions(voice_duration=voice_duration)
    captions_path = write_ass(cues, os.path.join(work_dir, "captions.ass"), font=args.font)
    print(f"Captions: {len(cues)} cues -> {captions_path}")

    build_mp4(
        frames_dir=args.frames,
        voice_path=args.voice,
        music_path=music_path,
        output_path=os.path.abspath(args.output),
        captions_path=captions_path,
        work_dir=work_dir,
    )
    print(f"MP4 written: {args.output}")

    qc = qc_video(args.output, expected_frames=n_frames)
    print(f"QC: {json.dumps(qc)}")
    if not qc["passed"]:
        print("ERROR: QC failed")
        sys.exit(1)
    print("Assembly complete!")


if __name__ == "__main__":
    main()
