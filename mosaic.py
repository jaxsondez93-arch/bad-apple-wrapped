"""Replace every source frame with a mosaic of miniature Wrapped cards."""
from pathlib import Path
import subprocess
from PIL import Image, ImageDraw, ImageFont

FPS = '30000/1001'
COLS, ROWS = 60, 30
CELL_W, CELL_H = 24, 36
SIZE = (COLS * CELL_W, ROWS * CELL_H)
BACK = '#120e19'
MASK = bytes(max(0, min(255, (gray - 68) * 255 // 119)) for gray in range(256))


def chapter_styles(stats):
    seconds = int(stats['seconds'])
    motion = int(stats['peakMotionStart'])
    return (
        (0, '#d3ff44', '#534e20', 'TOP', '01'),
        (40, '#c9adff', '#483064', 'FRAMES', f"{stats['frames'] / 1000:.1f}K"),
        (80, '#ffa9d7', '#563148', 'LIGHT', f"{stats['lightPercent']:.0f}%"),
        (122, '#80f5d1', '#23514a', 'MOTION', f'{motion // 60}:{motion % 60:02d}'),
        (174, '#ffac64', '#593921', 'WRAP', f'{seconds // 60}:{seconds % 60:02d}'),
    )


def card(bg, ink, label, value, variant, fonts):
    tile = Image.new('RGB', (CELL_W, CELL_H), BACK)
    pen = ImageDraw.Draw(tile)
    pen.rounded_rectangle((1, 1, CELL_W - 2, CELL_H - 2), radius=2, fill=bg)
    pen.text((3, 3), label if variant != 3 else 'RECAP', font=fonts[5], fill=ink)
    pen.text((3, 10), value, font=fonts[10 if len(value) <= 3 else 8], fill=ink)
    if variant == 0:
        for x in (3, 8, 13):
            pen.polygon(((x, 31), (x + 4, 31), (x + 9, 23), (x + 5, 23)), fill=ink)
    elif variant == 1:
        for x, h in enumerate((4, 7, 5, 9, 7, 3)):
            pen.line((4 + 3 * x, 31, 4 + 3 * x, 31 - h), fill=ink, width=2)
    elif variant == 2:
        pen.ellipse((10, 22, 20, 32), fill=ink)
        pen.ellipse((13, 25, 17, 29), fill=bg)
        pen.line((3, 30, 8, 30), fill=ink, width=2)
    else:
        for y in (24, 27, 30):
            pen.line((3, y, 20 - (y - 24), y), fill=ink)
    return tile


def sheet(bg, ink, label, value, fonts):
    tiles = [card(bg, ink, label, value, variant, fonts) for variant in range(4)]
    field = Image.new('RGB', SIZE)
    for y in range(ROWS):
        for x in range(COLS):
            field.paste(tiles[(x + 2 * y + x * y // 3) % 4], (x * CELL_W, y * CELL_H))
    return field


def render(source: Path, target: Path, stats):
    styles = chapter_styles(stats)
    font_path = subprocess.check_output(['fc-match', '-f', '%{file}', 'sans-serif:style=Bold'], text=True)
    fonts = {size: ImageFont.truetype(font_path, size) for size in (5, 8, 10)}
    base = ['ffmpeg', '-nostdin', '-v', 'error']
    decoder = base + ['-threads', '4', '-i', str(source), '-map', '0:v:0', '-an',
                      '-vf', f'scale={COLS}:{ROWS}:flags=area,format=gray', '-fps_mode', 'passthrough',
                      '-f', 'rawvideo', '-']
    encoder = base + ['-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{SIZE[0]}x{SIZE[1]}',
                      '-r', FPS, '-i', '-', '-i', str(source), '-map', '0:v:0', '-map', '1:a:0',
                      '-map_metadata', '-1', '-c:v', 'libopenh264', '-threads', '6',
                      '-pix_fmt', 'yuv420p', '-b:v', '2850k', '-maxrate', '3300k', '-bufsize', '8M',
                      '-g', '90', '-c:a', 'copy', '-movflags', '+faststart', '-y', str(target)]
    frames, chapter, prepared = 0, 0, -1
    with subprocess.Popen(decoder, stdout=subprocess.PIPE) as dec, subprocess.Popen(encoder, stdin=subprocess.PIPE) as enc:
        while raw := dec.stdout.read(COLS * ROWS):
            if len(raw) != COLS * ROWS:
                raise ValueError('Truncated source frame')
            if chapter + 1 < len(styles) and frames * 1001 >= styles[chapter + 1][0] * 30000:
                chapter += 1
            if chapter != prepared:
                _, bright, dim, label, value = styles[chapter]
                light = sheet(bright, '#22172b', label, value, fonts)
                dark = sheet('#1d1527', dim, label, value, fonts)
                prepared = chapter
            mask = Image.frombytes('L', (COLS, ROWS), raw.translate(MASK)).resize(SIZE, Image.Resampling.NEAREST)
            enc.stdin.write(Image.composite(light, dark, mask).tobytes())
            frames += 1
        dec.stdout.close()
        enc.stdin.close()
        if dec.wait() or enc.wait() or frames != stats['frames']:
            raise RuntimeError(f'Expected {stats["frames"]} complete frames, processed {frames}')
    print(f'Rendered {frames} frames of {COLS * ROWS:,} Wrapped cards each.', flush=True)
