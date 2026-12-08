# Synergy Mill door

![Plate on the receiving stile, with the arm, limit switch, D1 mini, and relay](preview.png)

Printed plate and ESP8266 firmware for the front door at Synergy Mill.

The plate sticks to the outside face of the leaf that receives the lock. A stainless strip hangs in the gap between the doors. The door's tongue flips up through that gap and lifts the strip. A limit switch reads that position. A Wemos D1 mini posts to Slack when the door locks or unlocks, and a relay follows the switch to turn the lights on and off.

The switch says the tongue is up. It does not measure the thumbturn.

## Layout

| Path | What it is |
| --- | --- |
| `tongue_model.py` | FreeCAD model of the plate, arm, clamps, and reference hardware |
| `synergy-door.FCStd` | Saved FreeCAD document, including the Parameters spreadsheet |
| `RebuildSynergyDoor.FCMacro` | Reloads `tongue_model.py` and rebuilds without wiping Parameters |
| `door-code/` | Firmware. Wiring, Slack, and OTA are in [door-code/README.md](door-code/README.md) |
| `export/` | Generated STLs and preview PNGs. Git ignores this folder. A rebuild writes it again. |

## Printed parts

Print on a Prusa Core One in PETG at 0.2 mm. The rebuild writes one STL per part, already in printing orientation, lowest face on the bed.

| File | Pose | Supports |
| --- | --- | --- |
| `export/base.stl` | Flat back on the bed | None |
| `export/arm.stl` | Flat top face on the bed, hole left to right | Support the feeler slope |
| `export/esp_clamp.stl` | Flat | None |
| `export/relay_clamp.stl` | Flat | None |

The flat plate is 2.7 mm. The hinge and the boards sit on a 3.6 mm deck so the pin does not move when you change plate thickness.

## Rebuild

Open `synergy-door.FCStd` in FreeCAD and run `RebuildSynergyDoor`. The macro calls `tongue_model.rebuild(overwrite_params=False)`, so edits in the Parameters spreadsheet stay. A rebuild saves the document, writes the four STLs, and saves preview images under `export/`.

Coordinates are millimetres. The origin is the outside corner where the receiving stile meets the other door, at the rest height of the feeler. +X runs across the outside face, away from the gap. +Y is up. +Z is out from the outside face. The gap is x < 0.

## Hardware

- Limit switch, eBay V-153-1C25. Two M3 heat-set inserts and two M3x16 button screws. No nuts.
- Wemos D1 mini, about 34.2 x 25.6 mm (Amazon B081PX9YFV). One M3x8 button screw and one insert hold the clamp.
- AZKO 1-channel relay, listed 50 x 26 x 18.5 mm (Amazon B09G6H7JDT). Jumper on H. One M3x6 button screw and one insert hold the clamp. This module switches the lights.
- Heat-set inserts are the M3 that is 4.2 mm across and 4 mm long. A 5 mm insert does not fit the bosses. Four inserts total: two for the switch, one for the ESP clamp, one for the relay clamp.
- Stainless strip, about 0.71 mm thick and 20.3 mm wide. No holes. Cut about 70 mm.
- Hinge pin: about 30 mm of 1.75 mm filament, running left to right.
- Rubber band to return the feeler. Start with one 2.25 x 0.5 in band in the spool groove.
- Command strips hold the plate on the stile.

Wiring is in the firmware readme. The switch is on D1 (GPIO5) with the internal pull-up, other side to ground. Closed means the tongue is up. The relay signal is on D2 (GPIO4). High turns the coil on.

## Firmware

`door-code/door-code.ino` targets a LOLIN(WEMOS) D1 R2 & mini. The copy in git uses `REPLACE_ME` for the hostname, WiFi name, WiFi password, Slack webhook, and OTA login. Fill those in on the machine you flash from. Leave them out of commits.

See [door-code/README.md](door-code/README.md) for the board settings, dependencies, and OTA steps.
