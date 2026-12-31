# Load Shedder

![A two-circuit box with its door open](docs/images/front-box.jpg)

Switches off large electric loads when the house needs the power for something else, and meters each one. A base unit reads the shed signal. Up to four remote units, each with its own cable, switch and meter up to four circuits each. Everything we build runs on 24 V DC, Class 2.

Nothing has been built yet. Both boards are at REV A, and the firmware has only run on a computer.

## Start here

- [Load Shedder PRD](docs/Load%20Shedder%20PRD.md): what the system must do
- [Remote unit design](docs/Remote%20unit%20design.md): controller board, firmware, box and wiring
- [Metering module design](docs/Metering%20module%20design.md): the board that switches and meters one circuit

GitHub shows these pages as they are. The website adds the parts that move. Open `index.html` in a browser, or go to the website once it is switched on:

- `firmware/simulator.html`: the door display and the base unit, running the real firmware
- `drawings/box-3d.html`: the box in 3D, with every wire
- `sim/report.html`: the circuit simulations

## The website

The repository is the website: GitHub Pages serves its files as they are, with nothing to build. To switch it on, open **Settings > Pages** on GitHub, choose **Deploy from a branch**, then `main` and `/ (root)`. The address is `https://<account>.github.io/<repository>/`.

A Pages site is open to anyone, even when the repository is private.

## Folders

| Folder | What is in it |
| --- | --- |
| `docs/` | The three documents, their pictures, and the parts list for the whole system |
| `controller/` | The remote unit's main board. Open `LS-RU-CTRL.kicad_pro` in KiCad 10 |
| `metering/` | The metering module. Open `LS-RU-METER.kicad_pro` |
| `firmware/` | The programs for the remote unit and the base unit, their tests and the simulator |
| `drawings/` | Scripts that draw the boxes, wiring, covers and labels, and the 3D view |
| `sim/` | Circuit simulations and their results |

## After a change

| Changed | Run |
| --- | --- |
| A document or `index.html` | `python3 docs/make_html.py`. Add a folder name to get single files to send, with their pictures inside |
| The firmware | `firmware/test/test.sh`, then `python3 firmware/simulator/build.py` |
| A box or its wiring | `make_box.py`, `make_box2.py`, `make_box4.py` and `make_box_3d.py` in `drawings/`, then `check_fit.py` |
| A circuit | `python3 sim/report.py` |
| A board | See [Schematic](docs/Remote%20unit%20design.md#schematic). The scripts overwrite edits made by hand |
