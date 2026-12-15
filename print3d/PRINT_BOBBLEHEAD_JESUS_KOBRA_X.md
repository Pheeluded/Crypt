# Bobblehead Jesus — Anycubic Kobra X (with supports)

Three-part bobblehead: **body**, **head**, **spring**. Designed for the Kobra X 260 × 260 × 260 mm bed.

![Look](images/bobblehead-jesus-look.jpg)

Head motion demo: [`bobblehead_jesus_head_motion.mp4`](images/bobblehead_jesus_head_motion.mp4)

![Model previews](images/jesus_models_preview.png)

## Files

| File | Role | Supports? |
| --- | --- | --- |
| `stl/jesus_body.stl` | Robed body + base + neck peg | **Yes** — under arms / robe overhangs |
| `stl/jesus_head.stl` | Oversized bobble head | **Yes** — under chin / hair overhang if needed |
| `stl/jesus_spring.stl` | Plastic coil spring | **Yes** — under coil overhangs |
| `stl/jesus_bobblehead_plate_kobra_x.stl` | All three on one plate (~122 × 45 mm) | Enable supports for whole plate |

```bash
pip install -r print3d/requirements.txt
python3 print3d/generate_bobblehead_jesus.py
```

## Print settings (Kobra X)

| Setting | Value |
| --- | --- |
| Material | PLA (white/cream looks good) |
| Layer height | 0.16–0.20 mm |
| Walls | 3 |
| Infill | 15–20 % |
| **Supports** | **On** — tree or normal, 45–50° overhang |
| Support interface | On (easier removal under arms) |
| Bed / nozzle | 60 °C / 200–210 °C |
| Orientation | As exported (standing on flat bases) |

### Why supports?

- Arms stick forward off the torso.
- Spring coils overhang.
- Chin / beard on the head can need light support depending on orientation.

Do **not** print this plate with supports disabled.

## Assembly

1. Remove supports carefully (especially under arms and spring).
2. Press the spring onto the body’s neck peg.
3. Press the head onto the top of the spring (socket under the head).
4. Tap the head — it should bobble.

## Fit tips

- Spring too tight on pegs: sand pegs lightly or scale spring to **101 %**.
- Head too loose: scale head socket peg side by using a wrap of tape, or reprint spring at **99 %** inner holes (sand pegs less).
- Weak bobble: use PETG for the spring only for more flex durability.
