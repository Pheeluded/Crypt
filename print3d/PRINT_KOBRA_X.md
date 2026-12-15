# Klick — 3D-print på Anycubic Kobra X

Byggvolym Kobra X: **260 × 260 × 260 mm**. Delarna är små och får plats med marginal.

## Model previews

![Housing](images/klick_housing_preview.png)

![Clicker](images/klick_clicker_preview.png)

![Plate](images/klick_plate_preview.png)

## Filer

| Fil | Vad |
| --- | --- |
| `stl/klick_plate_kobra_x.stl` | Hus + Clicker på samma platta (rekommenderas) |
| `stl/klick_housing.stl` | Fyrkantigt hus med hål och flex-klick |
| `stl/klick_clicker.stl` | Liten Clicker som sätts i hålet |

Generera om STL:erna:

```bash
pip install -r print3d/requirements.txt
python3 print3d/generate_stl.py
```

## Slicer (Anycubic Slicer / Orca / Cura)

1. Importera `klick_plate_kobra_x.stl` (enheter: **millimeter**).
2. Orientering: redan med platt sida mot bädden — låt dem ligga som de är.
3. Rekommenderade inställningar (0,4 mm munstycke):

| Inställning | Värde |
| --- | --- |
| Material | PLA (PETG funkar också) |
| Lagerhöjd | 0,20 mm (0,16 mm ger snyggare detent) |
| Väggar | 3 |
| Fyllnad | 20–30 % gyroid/grid |
| Topp/botten | 4 lager |
| Hastighet | 300 mm/s ok på Kobra X; 150–200 mm/s om du vill ha snyggare yta |
| Bädd | 60 °C (PLA) |
| Munstycke | 200–210 °C (PLA) |
| Stöd | **Nej** — delarna är designade utan support |
| Brim | Valfritt 3–5 mm om du har dålig vidhäftning |

## Montering

1. Ta loss huset och Clickern från bädden. Putsa bort elephants foot på Clickerns ytterkanter om den sitter trögt.
2. Tryck ner Clickern i husets hål tills den knäpper förbi de fyra innertapparna.
3. Tryck på Clickern — stammen träffar flex-tungan i botten och ger klickkänsla.
4. Dra ut Clickern rakt upp när du vill ta loss den (lite motstånd från tapparna).

## Om det sitter för hårt / för löst

- **För hårt:** putsa Clickerns sidor lätt, eller skala Clickern till **99 %** i slicern.
- **För löst:** skala Clickern till **100,5–101 %**, eller huset till **99,5 %**.
- **Inget klickljud:** flex-tungan kan behöva lite mer frihet — rensa slotarna under huset från filamentsträngar.

## Mått (ungefär)

- Hus: 60 × 60 × 28 mm  
- Clicker: ~43 × 43 × 24 mm  
- Platta med båda: ~111 × 60 × 28 mm  
