# Store video of Farm Machinery Full (STORE-13, 24, 25) from the Unity frames of FarmMachineryFullMedia.
#   python build_video_full.py <AnimationShowcase frames> <Intro frames> [<mechanisms master.mp4>]
# Order: quick montage of the mechanisms (cut from the showcase frames), header pick-up and the view from the cab while
# driving, then every animated machine. Product name and tagline on the first two seconds; nothing else is added.
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE.parent.parent / 'Full/Media/video'
UPLOAD_BYTES = 8_700_000          # 8.8 MB went through the portal, 20 MB did not (STORE-25)
SHOT = 87                         # frames per machine in AnimationShowcase (2.9 s)
# (shot of the showcase, first frame inside it): plough, tipper, baler gate, booms, combine auger, rake, corn header, boards
MONTAGE = [(3, 36), (7, 40), (4, 40), (5, 30), (0, 36), (6, 22), (8, 36), (12, 34)]
CUT = 18


def font(size, weight):
    face = ImageFont.truetype(str(HERE / 'fonts/Montserrat.ttf'), size)
    face.set_variation_by_name(weight)
    return face


def title_overlay(path):
    cream, shadow = (255, 247, 226), (24, 28, 34)
    lines = (('FARM MACHINERY', 150, font(104, 'ExtraBold'), 6), ('ANIMATED LOW POLY', 252, font(48, 'SemiBold'), 4))
    image = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0))
    mask = Image.new('L', image.size, 0)
    for value, y, face, stroke in lines:
        ImageDraw.Draw(mask).text((960, y), value, font=face, anchor='mm', fill=255, stroke_width=stroke, stroke_fill=255)
    image.paste((*shadow, 255), (0, 0), mask.filter(ImageFilter.GaussianBlur(12)).point(lambda v: int(v * 0.8)))
    for value, y, face, _ in lines:
        ImageDraw.Draw(image).text((960, y), value, font=face, anchor='mm', fill=(*cream, 255))
    image.save(path)


def upload_copy(master, target):
    """two passes under 9 MB, yuv420p with TV range (the masters made from JPEG frames are full range), silent AAC"""
    seconds = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(master)],
                                   check=True, capture_output=True, text=True).stdout)
    rate = str(int(UPLOAD_BYTES * 8 / seconds - 64000))
    full = 'pc' if 'yuvj' in subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=pix_fmt',
                                              '-of', 'csv=p=0', str(master)], check=True, capture_output=True, text=True).stdout else 'tv'
    picture = ['-vf', f'scale=in_range={full}:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p',
               '-c:v', 'libx264', '-preset', 'veryslow', '-b:v', rate, '-profile:v', 'high', '-level', '4.0',
               '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709']
    source = ['ffmpeg', '-y', '-loglevel', 'error', '-i', str(master)]
    with tempfile.TemporaryDirectory() as work:
        log = ['-passlogfile', str(Path(work) / 'pass')]
        subprocess.run([*source, *picture, '-pass', '1', *log, '-an', '-f', 'null', '-'], check=True)
        subprocess.run([*source, '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', *picture, '-pass', '2', *log,
                        '-c:a', 'aac', '-b:a', '64k', '-shortest', '-movflags', '+faststart', str(target)], check=True)
    size = target.stat().st_size
    if size > 9_000_000:
        raise SystemExit(f'{target.name}: {size} bytes, over 9 MB')
    print(target.name, size, 'bytes', round(seconds, 1), 's')


def main():
    show, intro = Path(sys.argv[1]), Path(sys.argv[2])
    OUT.mkdir(parents=True, exist_ok=True)
    frames = [show / f'f{shot * SHOT + first + i:05d}.jpg' for shot, first in MONTAGE for i in range(CUT)]
    frames += sorted(intro.glob('f*.jpg')) + sorted(show.glob('f*.jpg'))
    master = OUT / 'FarmMachinery_Full_video.mp4'
    with tempfile.TemporaryDirectory() as work:
        listing = Path(work) / 'frames.txt'
        listing.write_text(''.join(f"file '{f.resolve().as_posix()}'\nduration {1 / 30:.9f}\n" for f in frames), encoding='utf-8')
        overlay = Path(work) / 'title.png'
        title_overlay(overlay)
        graph = "[1]fade=out:st=1.6:d=0.4:alpha=1[t];[0][t]overlay=enable='lt(t,2.0)':shortest=1,format=yuv420p"
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-r', '30', '-i', str(listing),
                        '-loop', '1', '-framerate', '30', '-i', str(overlay), '-filter_complex', graph, '-r', '30',
                        '-frames:v', str(len(frames)), '-c:v', 'libx264', '-preset', 'slow', '-crf', '26',
                        '-movflags', '+faststart', str(master)], check=True)
    print(master.name, master.stat().st_size, 'bytes', len(frames), 'frames')
    upload_copy(master, OUT / 'FarmMachinery_Full_video_upload.mp4')
    if len(sys.argv) > 3:
        upload_copy(Path(sys.argv[3]), OUT / 'FarmMachinery_Full_mechanisms_upload.mp4')


main()
