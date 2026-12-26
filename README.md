# Diploma Engineering Students: 25-Second Promo Video

A silent 2D motion-graphics video (1920x1080, 30 FPS, MP4) made with Python.

## Storyboard
| Time | Scene | Message |
|---|---|---|
| 0–5 s | Hook | Who builds tomorrow? |
| 5–10 s | Skills | They don't just study. They build. |
| 10–15 s | Departments | Computer, Civil, Electrical, Mechanical |
| 15–20 s | Journey | SSC → 4 years → Internship → Career |
| 20–25 s | Call to action | Start your journey today |

## Requirements
- Python 3.9+
- Pillow 10.1+ (`pip install --upgrade pillow`)
- FFmpeg available on your PATH (check with `ffmpeg -version`)

## Run
```bash
python diploma_video.py   # writes diploma_engineers.mp4 next to the script
```

## Customize
- **Text:** edit the `scene_...` functions.
- **Colors:** edit the color values under `Settings`.
- **Departments:** edit the `cards` list in `scene_departments`.
- **Vertical video (Reels/TikTok):** changing `W` and `H` is not enough; the positions must be rearranged too.

## Fonts
The script uses Poppins if it is installed, otherwise Arial or DejaVu Sans, so the text may look slightly different on another computer.
