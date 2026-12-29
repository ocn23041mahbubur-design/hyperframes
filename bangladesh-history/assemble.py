"""Composite captions over the Blender frames at 1080p and mux the score.
usage: python assemble.py FRAMES CAPTIONS music.wav out.mp4 [--check sheet.jpg t,t,...]"""
import sys, json, os, subprocess, numpy as np
from PIL import Image, ImageFilter
fr, cap, wav, out = sys.argv[1:5]; H = os.path.dirname(os.path.abspath(__file__)); TL = json.load(open(H + '/timeline.json')); FPS = TL['fps']; W = (1920, 1080)
C = {}
for s in TL['shots']:
    im = np.asarray(Image.open(f"{cap}/{s['id']}.png").convert('RGBA'), np.float32); al = im[..., 3:] / 255
    C[s['id']] = (im[..., :3] * al, al)   # premultiplied
sm = lambda x: (lambda q: q * q * (3 - 2 * q))(max(0, min(1, x)))
CUTS = (7.5, 57.5, 67.5); D = TL['duration']
def frame(f):
    t = f / FPS; im = Image.open(f'{fr}/{f:05d}.jpg').convert('RGB').resize(W, Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.4, 60, 2)); a = np.asarray(im, np.float32)
    s = next(s for s in TL['shots'] if s['t0'] <= t < s['t1']); lead = {'title': 1.6, 'end': 1.7}.get(s['id'], .85)
    k = sm((t - s['t0'] - lead) / .5) * (1 if s['id'] == 'end' else sm((s['t1'] - .25 - t) / .4))
    if k > 0: c, al = C[s['id']]; a = a * (1 - al * k) + c * k
    d = min([sm(abs(t + .5 / FPS - c) / .28) for c in CUTS] + [sm(t / .6), sm((D - 1 / FPS - t) / 1.1)])   # dips at hard cuts, fade in/out
    return (a * d).clip(0, 255).astype(np.uint8)
if '--check' in sys.argv:
    ts = [int(float(x) * FPS) for x in sys.argv[-1].split(',')]; ims = [Image.fromarray(frame(f)).resize((950, 534), Image.LANCZOS) for f in ts]
    o = Image.new('RGB', (1900, 534 * -(-len(ims) // 2)))
    for i, m in enumerate(ims): o.paste(m, (i % 2 * 950, i // 2 * 534))
    o.save(sys.argv[-2]); sys.exit()
n = int(D * FPS); miss = [f for f in range(n) if not os.path.exists(f'{fr}/{f:05d}.jpg')]; assert not miss, f'missing {len(miss)} frames, first {miss[0]}'
p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', str(FPS), '-i', '-', '-i', wav, '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709', '-c:a', 'aac', '-b:a', '256k', '-t', str(D), '-movflags', '+faststart', out], stdin=subprocess.PIPE)
for f in range(n): p.stdin.write(frame(f).tobytes())
p.stdin.close(); sys.exit(p.wait())
