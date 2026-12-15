# Dumpling Clicker — Anycubic Kobra X

Two-color dumpling fidget: cream **shell** + lime **core** (Clicker).

![How it looks](images/dumpling-clicker-look.jpg)

## Files

| File | Color | Role |
| --- | --- | --- |
| `stl/dumpling_shell.stl` | Cream / dough PLA | Outer dumpling wrapper |
| `stl/dumpling_core.stl` | Lime / green PLA | Pressable filling / Clicker |
| `stl/dumpling_plate_kobra_x.stl` | Both on one bed | Full plate layout (~92 × 44 mm) |
| `layout_dumpling_kobra_x.svg` | — | Bed diagram for Kobra X |

Regenerate:

```bash
pip install -r print3d/requirements.txt
python3 print3d/generate_dumpling.py
```

## Print layout (Kobra X 260 × 260 mm)

```
┌──────────────── Kobra X bed 260 × 260 ────────────────┐
│                                                       │
│          [ cream SHELL ]     [ lime CORE ]            │
│             ~60×48 mm          ~24×20 mm              │
│                                                       │
│   File: dumpling_plate_kobra_x.stl  (centered OK)     │
└───────────────────────────────────────────────────────┘
```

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

**Option B — one plate + filament swap**  
1. Load `dumpling_plate_kobra_x.stl`.  
2. In the slicer, add a **pause** after the shell finishes its solid height (or print shell first by hiding the core object, then resume with the core).  
3. Or paint/assign objects if you use a multi-color capable workflow.

## Assembly

1. Push the lime core into the top opening of the cream shell.  
2. Press the core — it is the Clicker.  
3. Pull straight up to remove if you want to swap colors later.

## Fit tips

- Core too tight: scale core to **99 %** or sand the equator lightly.  
- Core too loose: scale core to **100.5–101 %**.  
