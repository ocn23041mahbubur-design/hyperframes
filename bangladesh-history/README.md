# A History of Bangladesh (Blender film)

107.5 s, 1080p, 24 fps, Bangla narration (`voice/`, ElevenLabs) and Bangla on-screen text. Everything is procedural; `timeline.json` drives picture, captions and score.

    pip install bpy uharfbuzz fonttools brotli pillow numpy skia-pathops   # Python 3.13
    python film.py frames --range 0 2580          # Blender/Cycles, resumable
    node captions.js captions                     # needs playwright
    ENGINE=<animation-studio>/engine node song.js music.wav
    python assemble.py frames captions music.wav bangladesh-history.mp4

`python film.py out --stills 28.5,68` renders single moments; `--blend scene.blend` saves the scene.
Map data: Natural Earth via world-atlas. Fonts: Noto Serif Bengali, Hind Siliguri (OFL).
Buildings are stylised, not survey-accurate; the upper part of the Paharpur temple is conjectural.
