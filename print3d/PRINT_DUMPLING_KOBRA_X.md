# Dumpling Clicker — Anycubic Kobra X

Two-color dumpling fidget: cream **shell** + lime **core** (Clicker).

## How it looks

![Assembled dumpling Clicker](images/dumpling-clicker-look.jpg)

## 3D model previews

![Shell, core, and plate previews](images/dumpling_models_preview.png)

| Part | Preview |
| --- | --- |
| Shell (cream) | ![Shell](images/dumpling_shell_preview.png) |
| Core / Clicker (lime) | ![Core](images/dumpling_core_preview.png) |
| Kobra X plate | ![Plate](images/dumpling_plate_preview.png) |

## Files

| File | Color | Role |
| --- | --- | --- |
| `stl/dumpling_shell.stl` | Cream / dough PLA | Outer dumpling wrapper |
| `stl/dumpling_core.stl` | Lime / green PLA | Pressable filling / Clicker |
| `stl/dumpling_plate_kobra_x.stl` | Both on one bed | Full plate layout (~95 × 48 mm) |
| `layout_dumpling_kobra_x.svg` | — | Bed diagram for Kobra X |

Regenerate STLs:

```bash
pip install -r print3d/requirements.txt
python3 print3d/generate_dumpling.py
```

## Print layout (Kobra X 260 × 260 mm)

![Bed layout diagram](layout_dumpling_kobra_x.svg)

Both parts sit flat on the bed, **no supports**, well inside the 260 mm square.

## Recommended settings

| Setting | Value |
| --- | --- |
| Layer height | 0.16–0.20 mm |
| Walls | 3 |
| Infill | 15–25 % |
| Supports | None |
| Bed / nozzle (PLA) | 60 °C / 200–210 °C |
| Speed | 150–300 mm/s (Kobra X) |

### Two colors on a single-extruder Kobra X

**Option A — separate prints (easiest)**  
1. Print `dumpling_shell.stl` in cream.  
2. Swap filament to lime, print `dumpling_core.stl`.  
3. Snap the core into the shell until the nubs click.

**Option B — one plate**  
Load `dumpling_plate_kobra_x.stl`, print shell in cream and core in lime (separate runs or filament swap).

## Assembly

1. Push the lime core into the top opening of the cream shell.  
2. Press the core — it is the Clicker.  
3. Pull straight up to remove if you want to swap colors later.

## Fit tips

- Core too tight: scale core to **99 %** or sand the equator lightly.  
- Core too loose: scale core to **100.5–101 %**.  
