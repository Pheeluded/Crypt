# Klick — 3D-utskrivbar klick-leksak

Handhållen fidget-klicker med taktil “klick”-känsla via flexure-armar (inga metallfjädrar).

## Interaktiv förhandsvisning

Öppna `preview-app/` i en webbläsare (eller den publicerade appen) för att rotera modellen som färdig PLA/PETG-plast:

```bash
cd click-toy/preview-app && python3 -m http.server 8765
# öppna http://127.0.0.1:8765
```

![Färdig one-piece](preview/klick_finished_onepiece.png)

## Varianter

| Fil | Beskrivning |
|---|---|
| `stl/click_toy_body.stl` | Hus med styrskenor + klick-ribbor |
| `stl/click_toy_button.stl` | Knapp med två flexure-hakar |
| `stl/click_toy_onepiece.stl` | **Print-in-place** — en del, ingen montering |
| `stl/click_toy_preview_assembly.stl` | Endast förhandsvisning (skriv inte ut) |

Parametrisk källa: `src/click_toy.scad` (OpenSCAD) och `src/generate_click_toy.py`.

![Print-in-place](preview/onepiece.png)

## Rekommenderad start

Börja med **`click_toy_onepiece.stl`** — den skrivs ut i ett stycke och klickar direkt från byggytan.

Vill du ha en mer “riktig knapp”-känsla: skriv ut `body` + `button` och knäpp ihop dem.

## Utskriftsinställningar (FDM)

- **Material:** PLA (enklast) eller PETG (mer hållbara flexure-armar)
- **Munstycke:** 0.4 mm
- **Lagerhöjd:** 0.16–0.20 mm
- **Väggar/perimeters:** 3–4
- **Fyllnad:** 20–30 % (body), 40–100 % (button / onepiece för styvare klick)
- **Supports:** nej (delarna är designade utan)
- **Orientering:**
  - *onepiece:* liggande plant på sängen
  - *body:* botten mot sängen
  - *button:* knapptyta mot sängen (flexure-armar uppåt)

## Montering (tvådelad)

1. Skriv ut body + button.
2. Rikta in knappens sidospår mot husets skenor.
3. Tryck ner knappen tills flänsarna knäpper under kanten.
4. Klicka — hakarna ska snäppa över ribborna inne i huset.

Om det är för hårt: slipa lätt på hakarna eller öka `CLEAR` i `.scad` och exportera om.

## Generera om STL

```bash
pip install -r click-toy/requirements.txt
python3 click-toy/src/generate_click_toy.py
```

I OpenSCAD: sätt `part = "body"`, `"button"`, `"onepiece"` eller `"preview"`, tryck F6, exportera STL.

## Mått

- Tvådelad: ca **56 × 34 × 22 mm**
- One-piece: ca **50 × 36 × 8 mm**
