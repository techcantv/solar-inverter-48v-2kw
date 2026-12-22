# Three 3-D bodies that are not included

The board file names three bodies that KiCad's library doesn't ship. We used the EasyEDA / LCSC models, which aren't
ours to redistribute, so these parts are missing from the 3-D view and from `manufacturing/rev-B/3_3d/`. The circuit,
copper and footprints are not affected. To get them, fetch each LCSC number with easyeda2kicad and save it under this name:

| File | Parts | LCSC |
|---|---|---|
| `Current_Sensor_ACS758_C82405.step` | U1, U11 | C82405 |
| `Relay_SLA-12VDC-SL-A_C55194.step` | K1, K2 | C55194 |
| `DCDC_MGJ2_C7598614.step` | PS1, PS2, PS3 | C7598614 |

We also moved each model to sit on KiCad's land pattern, so a freshly fetched one may need an offset or rotation.
