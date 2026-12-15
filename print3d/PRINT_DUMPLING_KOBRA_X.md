# Dumpling Clicker — Anycubic Kobra X

Cream **dumpling shell** with a pocket where you **insert the lime Clicker mechanism**.

## How it works

1. Print the cream shell and the lime Clicker mechanism (separate colors).
2. Push the mechanism into the top hole until it snaps under the retention nubs.
3. Press the button on the mechanism to click.
4. Pull straight up to take the mechanism out again.

![Insert mechanism into dumpling](images/dumpling_insert_preview.png)

![Assembled look](images/dumpling-clicker-look.jpg)

## Model previews

| Part | Preview |
| --- | --- |
| Shell (cream) — pocket for mechanism | ![Shell](images/dumpling_shell_preview.png) |
| Clicker mechanism (lime) — insertable | ![Mechanism](images/clicker_mechanism_preview.png) |
| Kobra X plate | ![Plate](images/dumpling_plate_preview.png) |

## Files

| File | Color | Role |
| --- | --- | --- |
| `stl/dumpling_shell.stl` | Cream PLA | Dumpling body with ~20.7 mm pocket |
| `stl/clicker_mechanism.stl` | Lime PLA | Print-in-place Clicker you set into the shell |
| `stl/dumpling_core.stl` | Lime PLA | Same as `clicker_mechanism.stl` (alias) |
| `stl/dumpling_plate_kobra_x.stl` | Both | Bed layout (~96 × 48 mm) |

```bash
pip install -r print3d/requirements.txt
python3 print3d/generate_dumpling.py
```

## Pocket / mechanism size

| | mm |
| --- | --- |
| Mechanism outer diameter | 20.0 |
| Shell pocket diameter | ≈ 20.7 |
| Mechanism height | ≈ 18 |

This is the insertable **Clicker-mekanism** for the dumpling — not glued in.

## Print settings (Kobra X 260³)

| Setting | Value |
| --- | --- |
| Layer height | 0.16–0.20 mm |
| Walls | 3 |
| Infill | 15–25 % |
| Supports | None |
| Bed / nozzle (PLA) | 60 °C / 200–210 °C |
| Glue on bed | Recommended for the small mechanism |

Print shell in cream, mechanism in lime (two runs, or one plate + filament swap).

## Fit tips

- Mechanism too tight in shell: sand the outer wall lightly, or scale mechanism to **99 %**.
- Weak click: try 0.16 mm layers; let the part cool fully before first clicks.
