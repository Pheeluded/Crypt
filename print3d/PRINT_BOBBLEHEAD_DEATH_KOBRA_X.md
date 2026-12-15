# Bobblehead Death — Anycubic Kobra X (with supports)

Grim Reaper bobblehead with **scythe**: body, skull head, spring, scythe.

![Look](images/bobblehead-death-look.jpg)

![Model previews](images/death_models_preview.png)

## Files

| File | Role | Supports? |
| --- | --- | --- |
| `stl/death_body.stl` | Hooded cloak + hand grip for scythe | **Yes** — arms / hood |
| `stl/death_head.stl` | Oversized skull bobble | Light supports OK |
| `stl/death_spring.stl` | Coil spring | **Yes** |
| `stl/death_scythe.stl` | Staff + curved blade | **Yes** — blade overhangs |
| `stl/death_bobblehead_plate_kobra_x.stl` | All parts (~157 × 59 mm) | **Supports ON** |

```bash
pip install -r print3d/requirements.txt
python3 print3d/generate_bobblehead_death.py
```

## Print settings (Kobra X 260³)

| Setting | Value |
| --- | --- |
| Material | PLA — black cloak + bone/cream skull (two colors ideal) |
| Layer height | 0.16–0.20 mm |
| Walls | 3 |
| Infill | 15–20 % |
| **Supports** | **On** (tree or normal) |
| Bed / nozzle | 60 °C / 200–210 °C |

Scythe lies flat on the plate so it fits the bed; keep supports for the blade.

## Assembly

1. Remove supports carefully (blade and arms).
2. Spring onto body neck peg.
3. Skull onto spring.
4. Slide scythe staff through the right-hand grip hole until the stop ring rests on the hand.
5. Tap the skull — bobble.

## Color tip

Print body + scythe in black, skull in cream/bone, spring in any accent color.
