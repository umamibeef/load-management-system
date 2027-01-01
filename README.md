# Load Management System (LMS)

![A two-circuit box with its door open](docs/images/front-box.jpg)

In a power outage, the house runs from solar panels and a battery through an inverter, and the inverter can only supply so much power. The LMS turns off large loads such as the heat pump, hot water tank, EV chargers and induction range so they do not overload it. You choose which loads come first, and the LMS can keep those running in an outage. It can also meter each circuit.

A base unit reads the shed signal. Up to four remote units switch up to 16 circuits each. Each can have its own cable, or the cable can go on from box to box. Most boxes need only one or two. Metering is optional: leave the sensors out and a circuit still switches. The controls run on 24 V DC, Class 2, and ordinary contactors switch the household circuits.

![Five cutaway pictures of a house with solar panels, a battery and an inverter. Grid on: everything runs. Outage without the LMS: the heat pump, hot water tank, EV chargers, induction range and everything else load the inverter at once, it overloads and the house goes dark. Outage with the LMS: those large loads are off, and the bedrooms, living room and kitchen still have power. Cooking in an outage: the range is on, and the other large loads stay off. Grid back: the inverter and the grid power the house together, and the LMS turns the large loads on again one at a time](docs/images/why.jpg)

Nothing has been built yet. Both boards are at REV A, and the firmware has only run on a computer.

![The same controller with 1, 4 and 16 switching modules clipped onto its rail](docs/images/rail-modules.jpg)

Each box has one controller and one switching module for each circuit. The modules clip onto the same rail and number themselves, so a circuit can be added later. Each one also has inputs for a voltage and a current sensor, to meter its circuit.

## Start here

- [LMS PRD](docs/LMS%20PRD.md): what the system must do
- [Remote unit design](docs/Remote%20unit%20design.md): controller board, firmware, box and wiring
- [Switching module design](docs/Switching%20module%20design.md): the board that switches one circuit and can also meter it
- Installation guide, for the electrician: [English](docs/Installation%20guide.pdf), [French](docs/Installation%20guide%20FR.pdf)
- Owner guide, for the people in the house: [English](docs/Owner%20guide.pdf), [French](docs/Owner%20guide%20FR.pdf)
- [My SolarEdge](docs/My%20SolarEdge.md): an add-on for one house that reads its inverter. The LMS does not need it

GitHub shows these pages as they are. The website adds the parts that move. Go to the [website](https://umamibeef.github.io/load-management-system/), or open `index.html` in a browser:

- `firmware/simulator.html`: the display and the base unit, running the real firmware
- `drawings/box-3d.html`: the remote unit's box in 3D, with every wire
- `drawings/base-3d.html`: the base unit in 3D, with every wire
- `sim/report.html`: the circuit simulations

## The website

The repository is the website: GitHub Pages serves its files as they are, with nothing to build. It updates a minute or two after each push to `main`. The setting is under **Settings > Pages**: **Deploy from a branch**, `main`, `/ (root)`.

## Folders

| Folder | What is in it |
| --- | --- |
| `docs/` | The five documents, their pictures, and the parts list for the 24 V side |
| `controller/` | The remote unit's main board. Open `LMS-C.kicad_pro` in KiCad 10 |
| `switching/` | The switching module, which can also meter its circuit. Open `LMS-S.kicad_pro` |
| `firmware/` | The programs for the remote unit and the base unit, their tests and the simulator |
| `drawings/` | Scripts that draw the boxes, wiring, covers, labels and timing charts, and the 3D view |
| `sim/` | Circuit simulations and their results |

## After a change

| Changed | Run |
| --- | --- |
| A document or `index.html` | `python3 docs/make_html.py`. Add a folder name to get single files to send, with their pictures inside |
| A guide | `python3 docs/make_guides.py` makes the PDFs, then `python3 docs/make_html.py` |
| The firmware | `firmware/test/test.sh` and `firmware/test/solaredge/test.sh`, then `python3 firmware/simulator/build.py` and `python3 drawings/make_power.py` for the timing charts |
| A wiring diagram | `python3 drawings/make_diagrams.py`, then make the PNG next to each SVG again |
| The base unit's box or wiring | `python3 drawings/make_base.py`, then make the PNG next to each SVG again. For the 3D view, `make_base_3d.py` in `drawings/`, then `check_base_fit.py` and `make_base_pictures.sh`. If its shape changed, also `make_lines.sh` and `docs/make_guides.py` |
| A box or its wiring | `make_box.py`, `make_box2.py`, `make_box4.py` and `make_box_3d.py` in `drawings/`, then `check_fit.py` and `make_pictures.sh`. If its shape changed, also `make_lines.sh` and `docs/make_guides.py` |
| Heat in a box | `python3 sim/heat.py` |
| A circuit | `python3 sim/report.py`, with the makers' files below |
| A board | See [Schematic](docs/Remote%20unit%20design.md#schematic). The scripts overwrite edits made by hand |

## Makers' files

The 3D view, its pictures and the simulation results are in the repository. Some of the files they were made from belong to other companies, so those are left out. You need them only to run these scripts again:

- **Rail pictures:** `drawings/make_pictures.sh` needs Google Chrome and Blender 5.
- **Base unit pictures:** `drawings/make_base_pictures.sh` needs the same two.
- **Guides:** `docs/make_guides.py` needs Node, Google Chrome and poppler. `drawings/make_lines.sh`, for their line drawings, needs Google Chrome and Blender 5.
- **House pictures:** `drawings/make_house.sh` needs Google Chrome and Blender 5.
- **3D views:** run `drawings/get_models.sh`, then `drawings/make_models.py` with FreeCAD. They write `drawings/part-models.json`, which `make_box_3d.py` and `make_base_3d.py` read.
- **Transistor simulations:** download the SPICE models of BCX5316, MMBT5551 and MMBT5401 from diodes.com and save each one in `sim/models/` as a `.txt` file.
