# Klick

En fyrkantig klickleksak. Dra in den lilla **Clickern** i fyrkanten, tryck för att klicka, dubbelklicka för att ta ut den.

## Webb

Öppna `index.html` i webbläsaren, eller starta en enkel server:

```bash
python3 -m http.server 8000 --bind 127.0.0.1
```

Gå till `http://127.0.0.1:8000`.

## 3D-print (Anycubic Kobra X)

STL-filer och printguide finns i [`print3d/`](print3d/).

- Importera `print3d/stl/klick_plate_kobra_x.stl` i Anycubic Slicer
- PLA, 0,2 mm lager, **utan support** — se [`print3d/PRINT_KOBRA_X.md`](print3d/PRINT_KOBRA_X.md)

## Övriga projekt

- **[click-toy](click-toy/)** — 3D-utskrivbar fidget-klickleksak med STL, OpenSCAD och interaktiv förhandsvisning
