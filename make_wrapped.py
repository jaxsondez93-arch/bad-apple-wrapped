#!/usr/bin/env python3
"""Create the credits-free Wrapped mosaic, cover image, and measured film stats."""
import argparse
from collections import deque
import json
from pathlib import Path
import subprocess

from mosaic import render

CUT_SECONDS = '217.6174'
FPS = 30000 / 1001
WIDTH, HEIGHT = 72, 54
AREA = WIDTH * HEIGHT
THRESHOLD = bytes(int(level >= 128) for level in range(256))


def run_ffmpeg(*args):
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', *args], check=True)


def analyze(video):
    frames = lit = busiest = peak_frame = 0
    window_frames = round(5 * FPS)
    motion = deque()
    window_total = 0
    previous = None
    with subprocess.Popen([
        'ffmpeg', '-nostdin', '-v', 'error', '-threads', '4', '-i', str(video), '-an',
        '-vf', f'scale={WIDTH}:{HEIGHT}:flags=area,format=gray',
        '-fps_mode', 'passthrough', '-f', 'rawvideo', '-'
    ], stdout=subprocess.PIPE) as reader:
        while raw := reader.stdout.read(AREA):
            if len(raw) != AREA:
                raise ValueError('Incomplete analysis frame')
            frames += 1
            mask = raw.translate(THRESHOLD)
            lit += mask.count(1)
            if previous is not None:
                changed = (int.from_bytes(mask, 'little') ^ previous).bit_count()
                motion.append(changed)
                window_total += changed
                if len(motion) > window_frames:
                    window_total -= motion.popleft()
                if len(motion) == window_frames and window_total > busiest:
                    busiest = window_total
                    peak_frame = frames - window_frames - 1
            previous = int.from_bytes(mask, 'little')
        if reader.wait() or not frames:
            raise ValueError('No complete frames decoded')

    return {
        'frames': frames,
        'seconds': round(frames / FPS, 3),
        'fps': round(FPS, 2),
        'lightPercent': round(100 * lit / (frames * AREA), 1),
        'peakMotionStart': round(peak_frame / FPS, 3),
        'peakMotionPercent': round(100 * busiest / (window_frames * AREA), 1),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    args = parser.parse_args()
    out = Path(__file__).resolve().parent
    build = out / 'build'
    build.mkdir(exist_ok=True)
    video = build / 'source-cut.mp4'
    run_ffmpeg('-i', str(args.source), '-t', CUT_SECONDS, '-map', '0:v:0', '-map', '0:a:0',
               '-map_metadata', '-1', '-c', 'copy', '-movflags', '+faststart', '-y', str(video))
    stats = analyze(video)
    mosaic = out / 'wrapped-mosaic.mp4'
    render(video, mosaic, stats)
    run_ffmpeg('-ss', '36.4', '-i', str(mosaic), '-vf', 'scale=720:-2,setsar=1',
               '-frames:v', '1', '-y', str(out / 'cover.webp'))
    (out / 'stats.js').write_text(f'export default {json.dumps(stats, indent=2)};\n')
    print(json.dumps(stats, indent=2))


if __name__ == '__main__':
    main()
