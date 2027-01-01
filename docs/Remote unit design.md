# LMS remote unit: design

How the remote unit is built, what has been checked and what is still open. What it must do is in the [PRD](LMS%20PRD.md). The switching module has its own [design document](Switching%20module%20design.md).

## Status

| Element | State |
| --- | --- |
| Controller and switching module | Boards laid out, rule checks pass, not built |
| Boxes | Drawn in 3D in nine versions, for one, two and four circuits. No parts collide. Heat calculated from estimates: it may be too warm on a hot day. Nothing drawn for more than four circuits |
| CAN and power cabling | Simulated and calculated, not measured |
| Display board | Not designed |
| Base unit | Parts chosen: PoE splitter, backup battery, protection, controller and box. Laid out and wired on paper. Only the controller is bought. The [first build](#base-unit-first-build) leaves out the battery and the protection |
| Trunk cable, buttons | Exact parts not picked |
| Firmware | Written, in English and French. 86 tests pass on a computer, and both units compile for the chip. Not run on a board |

Next steps: order prototype boards, bring them up against the PRD's requirements, then fit one in an indoor box.

## The controller

The Load Management System (LMS) turns off large loads in a power outage so they do not overload the inverter that powers the house. The controller is a small 24 V board that runs one remote unit. It listens to the base unit on CAN and switches up to 16 household circuits through switching modules that clip onto the same DIN rail below it. It also reads the buttons and drives the display. It sits on the 24 V Class 2 side of the box, in a Phoenix Contact BC 53,6 case.

![The controller in its case on the upright rail, with four switching modules below it and every plug fitted](images/rail-loaded.jpg)

| On the controller | On each switching module | Elsewhere in the box |
| --- | --- | --- |
| ESP32-S3 processor, CAN, 3.3 V supply | 24 V output for one interface relay, with a current limit | ABB contactors and their coil circuits |
| Watchdog and master switch, which cut the 24 V to every output | Isolated input for one contactor's feedback contact | Phoenix PLC-RSC-24DC/21 interface relays |
| ALL OFF, a wire that turns every module off | Takes its own command and passes the rest on |  |
| Inputs for four buttons, port for the display | Meter for volts, amps, watts and energy | Voltage and current sensors |
| USB-C for programming | Lights for power, output and feedback | Fuses, override switches, the display and buttons |

The same controller serves every remote unit. Fit one switching module for each circuit, 1 to 16. Most boxes need only one or two, and more can be clipped on later. The modules take their channel numbers from their order on the rail, so there is nothing to set. They have their own document: [switching module design](Switching%20module%20design.md).

## Circuits it switches

The box switches ordinary household branch circuits: single-phase, 120 V or 240 V, from a 15 A breaker up to a 60 A breaker. The circuit current flows only through the contactor. Our boards never carry it; a switching module drives the contactor’s coil through the interface relay, so the same boards serve the whole range.

| Circuit | Typical breaker | Contactor | Coil voltage |
| --- | --- | --- | --- |
| 120 V, one hot switched, neutral passes through | 15 or 20 A | ABB DP30C3P-1, 30 A | 110 to 120 V |
| 240 V, both hots switched | 15 to 40 A | ABB DP40C3P-2, 40 A | 230 to 240 V |
| 240 V, both hots switched | 50 or 60 A | ABB DP60C3P-2, 60 A | 230 to 240 V |
| 240 V range or dryer, both hots switched, neutral passes through | 30 to 60 A | DP40C3P-2 up to 40 A, DP60C3P-2 above | 230 to 240 V |

One controller handles up to 16 of these circuits, in any mix. The boxes drawn so far hold one, two or four. Each circuit has its own switching module, contactor, interface relay, coil fuse and override switch.

- The contactor’s coil is fed from the circuit it switches, so the coil voltage follows the circuit voltage.
- These are definite-purpose contactors. The currents are ABB’s full-load motor ratings. For heating-type loads they are rated 40, 50 and 75 A.
- **Motors:** ABB's [2020 catalogue](https://library.e.abb.com/public/790af83132a143be97b838939fa15958/1SXU100114C0201_Definite%20Purpose%20Contactors_DGT.pdf) allows 180, 240 and 360 A of locked-rotor current at 240 V, and up to 5, 7.5 and 10 hp. At 120 V the DP30 is listed for 2 hp. Compare these with the motor's nameplate.
- **Wire and torque:** the DP30's screws take 16 to 8 AWG, the DP40's lugs 14 to 4 and the DP60's 14 to 2, copper. ABB's own sheets disagree on the torque of the DP30 and DP40, so use the figure marked on the contactor.
- **Short circuits:** 5 kA as standard. ABB also lists 100 kA, with fuses or breakers it does not name, in an enclosure held at four points.
- Every power terminal has two 0.250 inch push-on tabs as well as the main connection. The thin wire to the coil fuses pushes onto a tab, so it never shares a screw with the full-size wire. The DP60 lug takes one 14 to 2 AWG wire. All three have three poles, because ABB offers the feedback contact block only on 3- and 4-pole models. The middle pole is not used.
- The interface relay’s contact, which switches the coil, is rated 250 V AC and 6 A. That covers every coil in the table.
- The last digit of the part number is the coil: 1 is 120 V and 2 is 208 to 240 V.
- ABB rates them for -40 to +65 C and lists CSA certification. Schneider’s 8910DPA was ruled out because it is rated from 0 C.
- Three-phase circuits are out of scope.

## Block diagram

```mermaid
flowchart LR
  J1[J1 trunk: 24 V and CAN] --> PROT[Fuse, clamp, diode] --> REG[3.3 V converter] --> CPU[ESP32-S3]
  J1 <--> CAN[Surge clamps, echo absorber, CAN chip] <--> CPU
  USB[J5 USB-C] --> REG
  USB <--> CPU
  CPU -- heartbeat --> WD[Watchdog] -- holds on --> MAIN[Master switch]
  PROT --> MAIN
  MAIN -- 24 V for the outputs --> BUS[Rail bus]
  CPU -- commands --> BUS
  BUS -- state --> CPU
  WD -- allows --> OFF[ALL OFF]
  CPU -- allows --> OFF --> BUS
  CPU <-- I2C --> BUS
  BUS <--> M[Switching modules, channels 0 to 15]
  CPU <-- I2C --> J4[J4 display]
  J3[J3 buttons] --> FIL[4 filters] --> CPU
```

An output is on only when three things agree: the controller commands it, the ALL OFF wire is held low, and the watchdog holds the master switch on. Commands and states travel on their own wires, from module to module. Only metering and the display use I2C, so a stuck I2C bus cannot change what is switched.

## Connectors and pinouts

J1 follows the pin numbers of the M12 connectors, so the five leads of each land in order. Each of its clamps holds two wires, one from the cable in and one from the cable out.

| Connector | Type | Pin | Signal |
| --- | --- | --- | --- |
| J1 TRUNK | 5-position pluggable terminal, Phoenix 1803455 with plug 1803604 | 1 SHLD | Shield: parked, not connected on the board |
|  |  | 2 24V | +24 V |
|  |  | 3 GND | GND |
|  |  | 4 CANH | CAN high |
|  |  | 5 CANL | CAN low |
| J2 rail bus | 2 x 9 pins on the back, into the connector in the rail | | See the next table |
| J3 BUTTONS | 5-position locking header | 1 COM | 24 V for the buttons, through a resettable fuse. The board supplies it, so never connect a supply to it. |
|  |  | 2 to 5 | B0 to B3, the four buttons, from top to bottom |
| J4 DISPLAY | 4-position locking header | 1 3V3 | +3.3 V, through a resettable fuse |
|  |  | 2 GND | GND |
|  |  | 3 SDA | I2C data |
|  |  | 4 SCL | I2C clock |
| J5 USB | USB-C receptacle, upright |  | Programming and logs, at the bench |
| J7 TEST | 6-pin header, not fitted | | 3V3, TX, RX, BEAT (heartbeat), GND, MSTR (the switched 24 V) |

**The rail bus.** Phoenix's HBUS connector has 16 contacts. Contacts 1 to 14 run straight through to every case. Contacts 15 and 16 stop at each case and start again, so data can pass from one module to the next.

| Contact | Signal | Contact | Signal |
| --- | --- | --- | --- |
| 1 | 24 V for the outputs, from the master switch | 9 | Chain clock |
| 2 | 24 V for the feedback contacts, through fuse F3 | 10 | Latch |
| 3 | GND | 11 | ALL OFF |
| 4 | GND | 12 | GND |
| 5 | 3.3 V, through fuse F5 | 13 | Spare |
| 6 | I2C data | 14 | Spare |
| 7 | I2C clock | 15 | Commands, down from module to module |
| 8 | GND | 16 | State, back up from module to module |

The two 24 V contacts touch only each other and GND in the connector.

**The chain.** Once a millisecond the controller sends 17 bytes down the rail, whatever the number of modules. Each module keeps the 8 bits meant for it and passes the rest on. At the same time every module sends 8 bits back up: the command it holds, whether its output is on, and whether its contactor is closed. The first module's bits arrive first, so the order on the rail is the channel number. The end of the chain reads 0, which is how the firmware counts the modules.

- **A wrong command** is seen on the next pass, because each module sends back the command it holds. Two bad passes in a row, or three in 20, turn everything off. An output follows its command only after about 4 ms, so a single bad pass switches nothing.
- **ALL OFF** (contact 11) turns every module off without any data. It is off when high and off when its wire is loose. The controller pulls it low only while the watchdog sees the heartbeat and the processor asks for it.
- **At start-up** the firmware commands every module on for 12 passes while ALL OFF forbids it. No output may turn on. This proves that ALL OFF works in each module.

The pin positions on both boards were compared with Phoenix's circuit diagram (data sheet 102981, figures 11, 12 and 57) for the rail standing upright with the controller at the top.

The shield is connected to earth at the base unit only, so J1 pin 1 is just a safe place to park it. J3 and J4 are the same family with five and four positions, and the display plug can be pushed onto J3 by mistake. See Wiring and setup mistakes.

## Circuit blocks and candidate parts

The parts list for the 24 V side, with alternates and what is still unchecked, is in `docs/parts.csv`. The line-voltage parts are under [Line-voltage parts](#line-voltage-parts).

Ratings in the “Checked” column come from the maker’s page or data sheet, linked under Sources. Anything else still has to be checked against the data sheet before boards are ordered.

| Block | Approach | Candidate | Checked |
| --- | --- | --- | --- |
| Processor | Module soldered directly to the board by its 1.27 mm edge pads. Espressif says the pad underneath need not be soldered, so leave it open to keep the module removable | [ESP32-S3-WROOM-1-N8](https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf) | Variants without PSRAM are rated -40 to 85 C. The R8 and R16V variants are only rated to 65 C, so avoid them. |
| CAN | 3.3 V transceiver, SOIC-8. Its standby and shutdown pins are both tied low; a high level on either one stops it. | [TI TCAN3414DR](https://www.ti.com/lit/ds/symlink/tcan3414.pdf) | 3.0 to 3.6 V supply, bus pins rated +/-58 V |
| 3.3 V supply | The only regulator on the board. A switching converter makes 3.3 V straight from the trunk or from USB, for the modules too: 16 take about 240 mA. 33 uH coil (SMNR5040-330MT), 2.2 uF 100 V input and two 22 uF output capacitors, 31.6 k and 10 k 1 percent feedback resistors. | [TI LMR51606XFDBVR](https://www.ti.com/lit/ds/symlink/lmr51606.pdf), SOT-23-6 | 4 to 65 V in, 70 V absolute maximum, 0.6 A, junction -40 to 150 C |
| 3.3 V over-voltage clamp | An SMF5.0A across the 3.3 V rail. If the converter fails shorted, it holds the rail down until the trunk fuse blows. Without it, 24 V would reach the processor and watchdog. | SMF5.0A, SOD-123FL | Starts to conduct at 6.4 V, so the processor would probably be damaged. The watchdog has its own clamp, so it survives and turns the outputs off. Test this fault on a spare board. |
| Input protection | Fuse in a holder, suppressor across the input, then a series Schottky diode for reverse polarity and a 63 V bulk capacitor | Littelfuse 0154001.DRT 1 A slow fuse and holder, SMBJ28CA, SS110 | SMBJ28CA: 28 V standoff, 45.4 V clamp at 13.3 A, works in both directions. SS110: 100 V, 1 A. Both are surface-mount with two large end pads. |
| Master switch | One PNP transistor that feeds the outputs of all the switching modules, turned on only by the watchdog chip through an MMBT5551. Its 3.3 k base resistor dissipates about 0.22 W at 28 V, so it is a 0.5 W 1210 part. | BCX53-16 | 80 V, 1 A, -55 to 150 C, SOT-89 |
| Watchdog (heartbeat detector) | A retriggerable timer. Every heartbeat pulse restarts its countdown. If the pulses stop, its output goes off and stays off until they return. It responds to edges, so a pin stuck high or low both count as stopped. The chip holds two timers: both watch the heartbeat, and the first also holds the second in reset, so either one timing out turns the outputs off. A 10 k resistor holds the heartbeat pin low while the processor is in reset. | Nexperia 74HC123D in SOIC-16. Each timer has a 110 k 1 percent resistor and a 1 uF X7R capacitor, both 1206. No discharge diode is fitted: its leakage when hot would shorten the timing, and the 3.3 V rail should fall slowly enough not to need one. Check this on the first board. A 220 ohm resistor and a 5.1 V zener clamp the chip’s own supply, and a 1 k resistor feeds its heartbeat input. | Worst case from `sim/watchdog.py`: outputs off about 25 to 92 ms after the last pulse, including the switch. No single timing part can keep the outputs on. A failed chip could hold the master switch on, but each module still turns off on command, and the master switch test finds it. |
| Button inputs | Four alike. The contact puts 24 V on a 3.3 k resistor, so about 6 mA flows with 20 V at J1 and 8 mA at 28 V. Then 100 k and 22 k scale the voltage for the processor, and 1 uF filters for about 20 ms. No optocouplers, because these wires never leave the low-voltage side. The 100 k limits a surge or a wiring mistake to a fraction of a milliamp at the pin. | Yageo RC1210FR-073K3L, 0.5 W, 1210 | At 28 V the resistor dissipates 0.24 W |
| ALL OFF | Q8 pulls the wire low only while the watchdog's output is on and the processor holds ALLOW low. A resistor on every module pulls it high. | MMBT5551 | Every fault of this wire is in `sim/chain.py` |
| Chain | The processor's SPI port at about 1 MHz, with a series resistor on each wire | | Logic simulated. Edges on a full rail not measured |
| Display port | 3.3 V I2C, shared with the metering chips, so a bad cable there stops only the display and metering. Pull-ups, protection array at the connector, resettable fuse F4 (Littelfuse 1206L020YR) on the 3.3 V pin | [Newhaven NHD-0420AZ-FSW-GBW-33V3](https://newhavendisplay.com/content/specs/NHD-0420AZ-FSW-GBW-33V3.pdf) | 3.0 to 3.5 V, 2.5 mA maximum plus a 20 mA typical backlight, 2.54 mm pins, -20 to +70 C operating, -30 to +80 C storage |
| Display board | Not designed yet. Small board on the display’s pins: a PCF8574 drives the display in 4-bit mode, wired like the common LCD adapter (P0 RS, P1 RW, P2 E, P3 backlight, P4 to P7 data), so ESPHome's own driver runs it. An AO3400A switches the backlight, because the chip's pin gives too little current for an ordinary transistor. A trimmer sets the contrast. Four loose wires with crimped plugs run to J4. | TI PCF8574DW, set to I2C address 0x27 | Its address must stay clear of the metering chips, which all use 0x74 |
| USB | Upright surface-mount USB-C receptacle in the right-hand strip of the case, between the DISPLAY and BUTTONS plugs, 5.1 k resistors on both CC pins. A protection array sits right behind the receptacle. USB and trunk power may be connected together: D3 (from the trunk) and D4 (from USB) feed the 3.3 V converter from whichever voltage is higher, so the trunk wins when both are present, and neither feeds back into the other. If D4 fails shorted, 24 V must pass a resettable fuse (1812L050/60) to reach the USB connector, where an SMF5.0A clamp holds it down until the fuse trips. Test this fault with a dummy load, not a computer. A 1 k resistor across the USB supply drains D4’s leakage. USB power never reaches the 24 V side, so the outputs cannot turn on from USB alone. Use a laptop on battery or a USB isolator when the trunk is connected, because USB ties the computer’s ground to the trunk’s GND. | G-Switch GT-USB-7051A, USBLC6-2SC6 | -40 to 85 C per the seller's page. The footprint is KiCad’s own for this part. USB data is on GPIO19 and GPIO20 of the module. |
| Status LED | Surface-mount 5 x 5 mm RGB LED, common cathode, about 3 mA per colour from its own pins, so a stuck display bus cannot freeze it. | GL5050RGB01-A | -40 to 85 C. Green and blue have little headroom on 3.3 V, so check brightness on the bench. |
| Echo absorber | 120 ohm (R1) in series with 4.7 nF, 100 V X7R (C32) across the CAN pair, next to J1. See CAN and trunk wiring. | KEMET C315C472K1R5TA | Voltage and type from the part number. Stock not checked. |
| CAN protection | One surge clamp from each CAN line to GND at J1, sized for a long outdoor cable. The 33 V standoff is above the trunk’s 28 V, so a trunk wire touching a CAN line does not make it conduct. | Two SMBJ33CA | 53.3 V clamp at 11.3 A, inside the CAN chip’s +/-58 V. Each adds about 390 pF, per LCSC’s listing, which is included in the cable simulation. |

**How the fail-safe works:** Each output passes through two switches in series. The master switch, on the controller, feeds all the modules and is enabled only while the watchdog chip sees heartbeat pulses. Each module has its own switch, which needs two command bits, one high and one low. A heartbeat pin stuck high or low gives no more edges, so the timer runs out, the master switch opens and every output drops. A module's switch that fails shorted is still cut off by the master switch. A master switch that fails shorted leaves each module under command and under ALL OFF, and the firmware finds it at start-up by reading the master rail before the heartbeat starts. The heartbeat must be toggled by the control loop itself. A hardware PWM channel would keep running after a crash and defeat the purpose.

## CAN and trunk wiring

![One trunk cable from the base unit to a remote unit, with every pin, the two 120 ohm resistors and the shield](images/diagram-trunk.png)

Each cable has 24 V on one twisted pair and CAN on the other. It feeds one remote unit, and a second cable can go on from there to the next. The CAN wires of all four sockets meet on the base unit's terminals.

![Three ways to run the trunk cables: a star, a chain and a mix, and the two connectors on each box](images/cable-layouts.svg)

Each box has two M12 connectors side by side in its bottom wall, in the low-voltage half. The cable in goes to one, and the next cable leaves from the other. Inside, the wires of both meet in the clamps of the controller's TRUNK plug, pin 1 with pin 1 and so on.

| | |
| --- | --- |
| Cable in | [Phoenix 1139804](https://www.digikey.ca/en/products/detail/phoenix-contact/1139804/17936979), M12 with pins, five positions, A-coded, M20 thread, 4 A, IP67 |
| Cable out | [Phoenix 1139805](https://www.digikey.ca/en/products/detail/phoenix-contact/1139805/17937351), its twin with a socket |
| Wires inside | 20 AWG (0.5 mm²), stranded. Crimp the two wires for each clamp into one twin ferrule. Phoenix's data sheet for the plug allows two 0.5 mm² wires this way |
| Cables | A plug at the base unit's end and a socket at the box's end, so no live pins are exposed when a cable is unplugged |
| Shield | On pin 1 at both ends of every cable. In the box it passes through clamp 1, which connects to nothing on the board |
| Last box on a cable, and unused sockets on the base unit | Close the open socket with an M12 cap |

To take a controller out, pull its TRUNK plug. The wires stay joined in the plug, so the boxes after it keep running. To take a whole box out, plug its two cables into each other.

By calculation, the wires and connectors inside the boxes lose about 0.17 V with four boxes on one cable. Every length in the PRD's tables still leaves 20 V at the last box.

One socket of the base unit gives 1 A, which is 20 W at 20 V, so power limits how many boxes one cable can feed. The PRD has the table of lengths.

R1 (120 ohm) and C32 (4.7 nF) at J1 are the echo absorber that the PRD asks for. `sim/can_star.py` ran 14 layouts with it: up to eight boxes on 100 m each, uneven lengths, and one cable that splits into four. All pass at 50 kbit/s, and up to four boxes settle within about 3 µs. Without the absorbers, 9 of the 14 fail. `sim/can_layouts.py` runs chains, 40 random mixes and cables with a box unplugged. All of them pass, and its results are within 0.33 µs and 0.004 V of ngspice in the 20 runs compared. `sim/can_star.py ways` makes the comparison of topologies in the PRD.

At 95 m on 22 AWG and full load, GND at the box sits about 1.4 V above GND at the base unit. The CAN chip reads correctly with the wires up to 30 V away from its own GND, per TI.

## Firmware

The firmware is written and passes its tests on a computer. Both units compile for the ESP32-S3 with ESPHome 2026.12.3 and ESP-IDF 6.1.1. It has not run on a board.

It is built with [ESPHome](https://esphome.io) 2026.12, on Espressif's ESP-IDF. ESPHome supplies the build, the display driver, I2C, logging, network, web page, Home Assistant link and updates. The switching is our own code in one ESPHome component, because ESPHome's loop can pause for a tenth of a second while it draws the display. A pause of 20 ms can drop every output.

**Try it:** open [firmware/simulator.html](../firmware/simulator.html) in a browser. It runs the same code for the remote unit and the base unit against a pretend house, with the four buttons and faults to switch on.

The display is simulated down to its controller chip. The page draws whatever that chip holds, in the size and colours of the Newhaven part: dark dots on grey with a white light, taking 150 ms to darken and 200 ms to clear. You can pull its cable or scramble it. **Every screen** shows all the different screens found by pressing every button on every page and causing every fault. Click one to open it and carry on from there.

The remote unit and the base unit run **two different programs**:

| Program | Runs on | What it does |
| --- | --- | --- |
| `remote-unit.yaml` | Our controller board, the same file in every remote unit | Contactors, metering, display, buttons |
| `base-unit.yaml` | The Waveshare board, one per system | Shed signal, permits, web page, history |
| `my-base-unit.yaml` | The same board in one particular house | The base unit, plus the readings of [a SolarEdge inverter](My%20SolarEdge.md). Not needed anywhere else |

Both are built from one source folder, so the CAN messages, the settings and the flash storage are written once. Each program contains only its own half of the rest.

| File in `firmware/` | What it is |
| --- | --- |
| `base-box.yaml`, `base-circuit.yaml`, `base-tools.yaml` | Parts of the base unit's page: one box, one circuit, and the settings and history. `common.yaml` is what both programs share |
| `words-en.yaml`, `words-fr.yaml` | The words on the base unit's page, in each language |
| `components/lms/lms_box` | Remote unit: permits, outputs, faults, wiring check, master switch test, energy |
| `.../lms_chain.h` | The chain to the modules: commands, states, counting and checking |
| `.../lms_ui.cpp` | The menus, and what each button does on each page |
| `.../lms_ui_draw.cpp` | What each page shows |
| `.../lms_words.cpp` | Every word on the display in French, beside the English |
| `.../lms_glyph.h` | The symbols, the accented letters and the pieces of bars, graphs and big digits, as dots |
| `.../lms_lcd.h` | When to start, check and redraw the display |
| `.../lms_base` | Base unit: shed signal, permits, priorities, numbers, names, monthly test |
| `.../lms_can.h`, `lms_settings.h` | Every CAN message, and every setting with its limits |
| `.../lms_meter.h`, `lms_store.h` | The metering chip's messages, and saving in flash |
| `.../remote_unit`, `base_unit`, `lms_port.h` | The only files that touch the ESP32: pins, CAN controller, analog input, tasks |
| `test/` | The pretend house and the tests. Run `test/test.sh`. `test/lcd_esphome.sh` compares the simulated display driver with ESPHome's |
| `simulator/` | Source of the page, the simulated display chip and the search for every screen. Run `simulator/build.py` |
| `.clang-format` | The code style, which is ESPHome's |

### Who does what on the chip

| Task | Runs | Does | If it hangs |
| --- | --- | --- | --- |
| Control task, high priority | Every 1 ms | Runs the chain to the modules, reads the buttons, 24 V and CAN, decides the outputs, toggles the heartbeat, sets the status light | The heartbeat stops and the outputs go off within 100 ms. The chip restarts after 5 seconds |
| ESPHome's loop, low priority | When there is time | Reads the meters, draws the display, saves settings, writes the log | Switching carries on. The chip restarts after 5 seconds |

The two exchange copies of the readings, the screen and the settings, held for a few microseconds.

- **Meters:** every metering chip has the same address. The loop picks one module over the chain, asks it, and reads the answer at least 20 ms later. That takes about 60 ms, so 16 modules take about a second. Three failed tries in a row mark a module as silent.
- **Meter set-up:** at the first start the firmware sets the chip's input gain to 1 and its ranges for our sensors, and saves that in the chip. The ratios are calculated from the data sheet's reference circuit, so readings may be some percent off until the module is calibrated.
- **Calibration:** run a plain heater, measure volts and amps with a good meter, and enter both under Circuits, Calibrate meter. The chip keeps the result. It needs more than 20 percent of the sensor's rating.
- **Sensor rating:** the chip always works as if the sensor were rated 100 A, and the controller scales. Changing the rating needs no new calibration.
- **Display:** ESPHome's `lcd_pcf8574` driver, at address 0x27. The component reads the display board's I2C chip every 2 seconds and before each redraw. That chip starts with all pins high, and the driver always leaves two of them low, so even a short loss of power shows, and the display is started again. It is also restarted every 10 minutes, in case static scrambled it.
- **Symbols and bars:** the display's controller holds 8 characters of our own at a time. The firmware loads the ones a screen needs, about 13 ms each, so it can have more than 8 in all. There are 36 symbols and 11 accented letters. No screen needs more than 8 symbols: the big digits take 3, and the graph 7. Accented letters take the places that are left. A letter without a place shows without its accent.
- **Graph:** 20 columns of 3 minutes each, kept in memory. It starts empty after a restart.
- **Names:** they can have the accented letters that French uses most. Other accented letters become plain ones, and other characters the display lacks become `?`.
- **Language:** the remote unit's display is in English or French, under Settings, Display, Language. Each unit starts in the language it was built with. The base unit's page stays in that language.
- **Saving:** settings go one after another into a 1 MB ring in flash, each with a checksum, so a cut during saving leaves the previous copy. Old space is erased at start, or one piece a second while every output is off. While erasing, no output may turn on. If the outputs are never all off, the space lasts at least five weeks of hourly saves, and the last places are kept for settings.
- **Pages:** with more than four circuits the home screen shows three at a time. The bottom line says `Page 1 of 6` and `More`, and the bottom button turns the page. After 10 seconds without a press, the pages turn by themselves every 5 seconds. If a circuit has a fault, only the pages with faults take turns.
- **CAN:** the ESP32's own controller, 50 kbit/s. With more than 8 circuits, a box sends its readings every 2 seconds, so that four full boxes fill about 21 percent of the bus. It leaves the bus after too many errors and comes back by itself.

### Menu map

Every screen as a picture: [images/lcd-every-screen.png](images/lcd-every-screen.png).

```
Top and bottom, 2 s
 Live readings    each circuit: V A, load bar, W, % of breaker / last hour as a graph /
                                kWh used, sent / why, contactor / power factor, Hz
                  All circuits: kW in big digits / last hour as a graph
                  The box: 24 V, temperature, running time / shed signal, permit, CAN
                           number, modules, accepted / master test, serial, version
 Faults           each fault, History, Clear
 Circuits         each circuit: Mode, Name, May force on, Voltage, Sensor rating, Breaker,
                                May send back, Check wiring, Calibrate meter, Zero the kWh
 Settings         Display:   Language, Home shows, Also show, Turns of, Light off, Home after, Scroll names, Status light
                  Buttons:   Hold to force, Forced for, Menu code
                  Switching: Permit limit, Rest time, Contactor, Test every
                  Warnings:  Low 24 V, Too cold, Too hot, Temp. adjust
                  Network:   Report every
 Set up the box   Circuits, Check wiring, Box name, Test master switch, Forget box number,
                  Restart, Factory reset
 Help
```

### Changing settings from the base unit

The base unit's page has the names, a switch that keeps a circuit off, priorities, sizes, legs, starting sizes, shed signal choice, box actions and its own settings, the three outage limits among them. Its part "Any setting of any box" changes everything else: pick a box, a circuit and a setting, and the page shows the value and what is allowed. Type the new value as the display shows it, such as `19.5 V`, `yes` or `none`. The page lists circuits 0 to 3 of each box. For a larger box, add a line for each further circuit in `base-unit.yaml`.

The Home Assistant action `change_setting` does the same with these numbers. The box refuses a value outside its limits.

| Whose | Setting numbers |
| --- | --- |
| The box, circuit 16 in the action | 0 Circuits, 1 Permit limit, 2 Rest time, 3 Hold to force, 4 Forced for, 5 Contactor, 6 Low 24 V, 7 Too cold, 8 Too hot, 9 Temp. adjust, 10 Test every, 11 Home shows, 12 Light off, 13 Home after, 14 Scroll names, 15 Status light, 16 Menu code, 17 Report every, 18 Also show, 19 Turns of, 20 Language |
| A circuit, 0 to 15 | 0 Mode, 1 Wiring checked, 2 Voltage, 3 Sensor rating, 4 Breaker, 5 May force on, 6 May send back, 7 Volts sensor, 8 Amps sensor |

Low 24 V is in tenths of a volt. Wiring checked can only be set by the wiring check. Volts sensor and Amps sensor say what the box has found, so they can be read but not set to yes.

**History:** the base unit keeps faults, switching and hourly energy in 2 MB of flash, enough for over a year at up to about 40 events a day. Its page shows that history ten lines at a time, newest first or from a chosen day. A button writes the last 30 days to the log. Home Assistant keeps its own history.

### What the tests cover

`firmware/test/test.sh` runs 86 tests against the pretend house in about half a minute. All pass. They cover:

- start, permits, the 60 second wait, turning on one at a time, and a permit whose counter stands still
- taps, holds, bounce, stuck buttons, two buttons together, and 20,000 random presses
- welded contactor, dead coil, shorted relay wire, output stuck on, master switch stuck on, a frozen program
- the chain to the modules: loose and shorted wires, wrong bits, a wrong count, and a module pulled out while running
- boxes with 16 circuits, their pages and their buttons, four such boxes on one base unit, and modules without metering parts
- a dead meter, reverse power, overload, low 24 V
- the wiring check, with six kinds of mistake
- circuits with both sensors, one or none, a sensor plugged in later, and one that is lost
- priorities in an outage: what fits in total and on each leg, room for a motor to start, making room for a forced circuit or one that will not turn off, missing sizes, and 400 random presses that never leave the limit exceeded for 0.1 second
- every setting changed from its menu to both limits, names from both ends, the menu code
- the display: every screen reaches the glass unchanged and no text is cut off or written over, it follows a button within half a second, and it comes back after a loose plug or static
- the base unit's page: every setting read and changed by name, and the history pages in both directions
- an inverter's readings, for the add-on in [My SolarEdge](My%20SolarEdge.md)
- a new box, a replacement, the monthly test, and requests over CAN, forcing a circuit on among them, which the box refuses
- a power cut at each of the 512 bytes of a save
- circuits that return 5 seconds apart after a power cut, lost messages or a hang, also when they are on four different boxes
- contactors that let go for 40 ms to 400 seconds, and a circuit whose breaker stays off for an hour

**Not covered:** the files that touch the ESP32. They compile, but the tests do not run them. Timing, the CAN controller, the real metering chip, the display and flash need a board.

### Base unit controller

A Waveshare ESP32-S3-POE-ETH-8DI-8DO, from 7 to 36 V, in a DIN rail case. The pins are from Waveshare's page.

| Signal | On the board | Pin |
| --- | --- | --- |
| Shed contact | Input DI1, isolated. Low when the contact is closed | GPIO4 |
| CAN to the four trunk sockets | Isolated CAN terminals | GPIO2 sends, GPIO3 receives |

Check these on the board before relying on it:

- **That closing the shed contact lights DI1.** The diagram joins COM to GND and puts 24 V on DI1 through the contact. Waveshare's text does not describe this, only its picture. If the input worked the other way round, an open contact would allow the circuits on.
- **The current through the contact.** Requirement G2 asks for at least 10 mA.
- **The CAN resistor.** The board has one 120 ohm resistor behind a jumper, which is off when new. The bus needs two at this end, so fit the jumper and add one across the terminals.
- **CAN ground.** The CAN side is isolated from the supply. Waveshare's drawing shows a ground terminal beside H and L, and the trunk's GND joins it there. Check its marking on the board.
- **Ethernet.** The board can also take its power from the network cable. PRD P3 forbids a second source of 24 V, so its cable comes from the splitter's DATA port. Measure that no power comes out of that port.

**Supply, battery and box.** None of it is tested.

The base unit is one box with no line voltage inside. PoE can reach 57 V, and everything after the splitter is at 24 V. One network cable brings power and data from a PoE switch. A splitter makes 24 V from the power and passes the data to the controller. A small battery unit on the rail carries the LMS when the switch is off.

![The base unit with its door open](images/base-unit.jpg)

![The base unit to scale: the controller, the backup battery, the protection, the terminals and the PoE splitter in one box, fed by a PoE switch](images/base-box.png)

![Wiring diagram of the base unit, from the PoE cable to the four trunk sockets](images/diagram-base.png)

| Part | Chosen | Why |
| --- | --- | --- |
| PoE splitter | [TRENDnet TI-SG104](https://www.trendnet.com/products/industrial-poe-splitter/TI-SG104), set to 24 V with DIP 1 down and DIP 2 up | 55 W from a 90 W port. Plain gigabit data on its second port. 32 mm wide on the rail, 104 high and 82 deep. -40 to +75 C |
| Backup battery | [Phoenix STEP-UPS/24DC/24DC/3/46WH](https://www.digikey.ca/en/products/detail/phoenix-contact/1081430/15283488), 1081430, 3 A, 108 x 90 x 71 mm | Charger, changeover and a 46 Wh lithium-ion battery in one unit. It gives 23 to 26.5 V on battery. The battery snaps out for replacement. 0 to 40 C |
| Protection of the four trunks | [Phoenix CBMC E4 24DC/1-4A NO](https://www.digikey.ca/en/products/detail/phoenix-contact/2906031/7558644), 2906031, set to 1 A each | Each output is limited to Class 2. It opens within 10 ms above twice its setting, and within 1 second from 1.2 times. A short at the end of a 95 m, 22 AWG cable draws about 2.3 A |
| Protection of the controller | [Phoenix PTCB E1 24DC/1A SI-R](https://www.digikey.ca/en/products/result?keywords=1135751), 1135751 | The same for one output, 6.2 mm wide |
| Terminals | Nine Phoenix PT 1,5/S-QUATTRO, 3208197, with FBS plug-in bridges | 3.5 mm wide, for 26 to 16 AWG. Four wires in each, and none of them shares a hole. The four 24 V feeds need none: they run from the protection straight to their sockets |
| Trunk sockets | [Amphenol M12A-05PFFS-SH8001](https://www.digikey.ca/en/products/detail/amphenol-ltw/M12A-05PFFS-SH8001/7102616), M12, five positions, A-coded, PG9 thread | About a third of the price of the Phoenix socket on the remote units. The wires are soldered, 20 to 22 AWG. 4 A, IP68, -40 to +105 C. For walls up to 4.5 mm thick |
| Box | [Bud NBF-32028](https://www.digikey.ca/en/products/detail/bud-industries/NBF-32028/2328201) with plate NBX-32928, 450 x 350 x 163 mm | The indoor version of the two-circuit remote unit's box, with a solid grey door. Everything sits on one rail: about 401 mm of the plate's 420, with a 5 mm Phoenix CLIPFIX 35-5 clamp, 3022276, at each end |

Open `drawings/base-3d.html` in a browser to turn the base unit around, close the door and pick out wires.

![The protection, terminals and splitter, with the lid off the wire duct](images/base-unit-power.jpg)

![The whole box from the front, with the lid off the wire duct](images/base-unit-front.jpg)

![The controller and the backup battery](images/base-unit-controller.jpg)

![The trunk sockets and the three glands, from below](images/base-unit-sockets.jpg)

| Where the shape comes from | Parts |
|---|---|
| Built from the maker's dimension drawing | Controller, backup battery, protection F1, box and plate |
| Built from the drawing of a similar model and the maker's photos | Splitter, protection F2 |
| Outline only, details guessed | Terminals, end clamps, M12 sockets and plugs, glands, wire duct, cable ties, ground studs |

Wire paths are ours. `drawings/check_base_fit.py` looks for parts or wires that run into each other, and finds none. What the 3D view showed:

- **Network plugs:** the splitter's two ports face the door, with about 50 mm between them and the door. A plug with a boot does not fit. A plug without one does, with its cable bent at once to a radius of about 24 mm. That leaves about 11 mm to the door.
- **PoE cable:** it enters through a gland, so its plug goes on after the cable is through.
- **Ground wire:** it has its own gland, between the signal and the PoE cable.
- **Ground studs:** there are two on the plate. GND from X1 goes to the one near the terminals, and the house ground wire to the one at the bottom. The steel plate joins them.
- **Wires:** those above the rail run in one bundle, held by six cable ties. Those below run in the wire duct.

**How long the battery lasts:** by calculation from Phoenix's figures for the smaller version, about 50 minutes with four full remote units, 42 W, and about 3 hours with one small one. When it is empty, the LMS stops with every circuit off, and starts again when the network cable has power.

**Setting:** turn the dial of the battery unit to ∞, so that it runs until it is empty. The link between R1 and R2 stays in. To turn everything off, turn the dial to Service, then unplug the network cable from the splitter.

**Power:** the whole system at full load takes about 42 W, and charging the battery up to 12 W more. Use a 90 W port (802.3bt), which gives 55 W at 24 V. A 60 W port gives 51 W. A 30 W port gives 23 W, enough for one or two small boxes but not while the battery charges at full rate.

**Ground:** a network cable brings no ground, so a ground wire runs from the plate to the house ground, and the 24 V negative joins it there. This design assumes that the splitter's 24 V is isolated from the PoE side.

**No reports:** the battery unit shows its state with its own lights, behind the solid door. Nothing from it goes to the controller.

**Heat:** by `sim/heat.py`, the air in the box gets about 10 C warmer than the room with everything on. The battery unit may run in air up to 40 C, and above 35 C it gives less current, so the room must stay at 30 C or less.

<a id="base-unit-first-build"></a>

**First build:** it leaves out the battery G1 and the protection F1 and F2, which can be added later. The splitter's 24 V goes to two bridged + terminals, and from there to the controller, the shed contact and the four sockets. That takes ten terminals instead of nine, and a third two-way bridge. The controller stays at the left end of the rail, and the terminals and splitter at the right end, with a clamp on each side of both groups. G1, F1 and F2 fit between them once the two inner clamps and the tenth terminal come out.

Until then, this unit does not meet PRD B7, P6, P7, P8 and P10. If the network cable loses power, every circuit turns off. A shorted trunk cable also turns every circuit off, until it is unplugged. P1 depends on the splitter, and TRENDnet does not say whether its output is Class 2.

Check these on the bench:

- **The changeover:** measure the 24 V while the network cable is unplugged. Below 17.8 V the protection turns its outputs off, and every box restarts.
- **After an empty battery:** see whether the four outputs come back by themselves. Phoenix's data sheet does not say.
- **The voltage at the sockets:** TRENDnet gives no tolerance for the 24 V. The battery unit takes 0.3 V and needs at least 22.5 V. PRD P9 asks for 22.8 V at the sockets, so the splitter must give about 23.3 V or more at full load.
- **The PTCB's GND terminal.** A smaller version in the same case has one, marked IN−. Look for it on this one.
- **The splitter's approval.** TRENDnet lists CE and FCC, and no safety approval for Canada. PRD P1 asks for one. Tripp Lite's NPOE-SPL-EXT, 65 W at 24 V, is the one to check next.

Waveshare gives no temperature range for its controller, so B15 needs an answer from them.

### Loading it

1. Install ESPHome 2026.12 or later.
2. Remote unit: `esphome run firmware/remote-unit.yaml` with USB-C connected. The 24 V is not needed.
3. Base unit: copy `secrets.example.yaml` to `secrets.yaml`, fill it in, and run `base-unit.yaml`.
   For French, put `-s lang fr` after `esphome`, for either unit: `esphome -s lang fr run firmware/base-unit.yaml`. The buttons and headings that ESPHome adds to the page stay in English.
4. On the bench, before any contactor: check with a scope that a stopped program drops the outputs within 100 ms, that saving settings does not, and that the display does not disturb the heartbeat.

### Still open in the firmware

- The base unit's controller has not been tried. See [its wiring](#base-unit-controller) for what to check first.
- The firmware cannot tell when two modules' wires are swapped. A person has to find that, by switching each circuit when the box is set up.

## Firmware behaviour in detail

How the firmware meets the PRD's required behaviours with this hardware.

1. **Start-up:** Every output stays off until a self-test passes, the modules have been counted and have obeyed ALL OFF, the control loop is running, the heartbeat is toggling, and a valid permit message has arrived from the base unit. The self-test confirms that the master rail is off before the heartbeat starts.
2. **Permit timeout:** The base unit sends each box its own permit once a second, with a separate flag for each circuit and a counter. A permit whose counter has not moved does not count. After 3 seconds without one, the firmware drops every output. This includes circuits that are forced on. A circuit that has opened waits at least 30 seconds before closing again. The box then closes its circuits 5 seconds apart. A circuit that is forced on does not wait for the others.
3. **Heartbeat:** The control loop toggles the heartbeat pin on every pass, once every 1 ms, only after its own health checks pass. If an output or the master rail reads on when it should be off, or a module stops answering, the firmware stops the heartbeat and leaves it stopped until the board is restarted. A stall of more than about 20 ms can drop the outputs, so nothing slow, such as the display or a flash write, may hold up this loop. It must not come from a free-running timer or PWM channel.
4. **Feedback check:** The firmware compares each circuit's feedback with its command. The feedback contact is normally closed, so its loop carries current while the contactor is open. No current while commanded open means a welded contactor, a welded interface relay, the override switch in use, or a broken feedback wire. Current while commanded closed means the contactor did not pull in, usually a lost coil supply. Both are reported on CAN and the display.
5. **Buttons:** each button works on the line beside it. A tap switches between automatic and forced off, and returns a forced-on circuit to automatic. Holding for 3 seconds forces the circuit on. Forced on overrides a shed command, but still needs a permit message from the base unit within the last 3 seconds. A forced-on mode can time out back to automatic, and ends at a restart. Forced off is remembered through a restart. It is saved in the processor’s own flash. Erasing flash can stop the program long enough to drop every output, so the firmware erases only while every output is off. Saving a button press is then two short writes of about 1 ms each. If the saved setting cannot be read, every circuit starts forced off and the fault is reported.
6. **Numbers, names and channels:**
   - **Number:** A new box sends its ESP32 serial number on CAN, with part of that number as the message ID and a random delay, so several new boxes do not collide. The base unit answers with a free number. Both ends store it, and it never changes by itself.
   - **Which box is where:** The boxes share one CAN bus, so the base unit cannot tell where a box is. Plug new boxes in one at a time. A person accepts each one once, on the base unit's page. Outputs stay off until then.
   - **Name:** The base unit keeps the names and sends them to the box, which stores a copy for its display.
   - **Replacement:** The base unit reports one box missing and one new. A person confirms the swap, and the new board takes over the number and the names.
   - **Channels:** The order on the rail gives the channel numbers. When the box is confirmed, a person confirms how many circuits it has, and that is stored. At every start, exactly that many modules must answer. If not, every output stays off, and the display and the base unit say how many were found. It starts by itself once the right number is there. If a module stops answering while the box is running, every output turns off and stays off until a restart, because every module below it is lost too. A metering chip that stops answering only loses its readings. The wiring check below has to pass before a channel is accepted.
7. **Temperature:** The box temperature is estimated from the processor’s built-in sensor and reported on CAN, with warning thresholds at or inside the box’s design limits of -25 and +55 C. The chip runs warmer than the air, so the difference is measured once on the bench and subtracted. This is a warning only, not a precise reading.
8. **Display:** A blank, missing or faulty display, or a stuck display bus, never delays or changes the switching of a circuit. The display recovers by itself when it warms up.
9. **RGB status LED:** Steady purple is starting or restarting, for about 3 seconds. After that, flashing red is a fault, blue is no permit from the base unit, yellow is a circuit forced on or off, and white is all circuits in automatic with no fault. White is the normal state because it lights all three colours alike, so they wear evenly. The first that applies wins. Blue, yellow and white breathe once every 5 seconds, 2 in and 3 out, along a bell curve. The shape and pace follow [Avital Pekker's measurements of a MacBook's light](https://avital.ca/notes/a-closer-look-at-apples-breathing-light). The chip's dimmer (LEDC) makes the brightness in 4,096 steps, and the control loop works out each one. Any other colour that stands still, purple that lasts, or no light means the firmware is not running. The control loop drives it, so it also shows that the loop is alive.
10. **Master switch test:** With every output commanded off, the firmware stops the heartbeat, confirms the master rail drops within 100 ms, then resumes. It leaves the pin high on one test and low on the next. If it does not drop, the firmware reports the fault and keeps every output off. The time since the last passed test is reported on CAN. Once a month the base unit sends a test request. The board then opens every circuit, including any forced on, runs the test, and closes them again after the usual 30 second wait. The base unit chooses the time and tests one box at a time. A board that has gone 35 days without a passed test reports it as a fault, but keeps its circuits running.
11. **Resets:** The task watchdog and brown-out detector are enabled, and the reset reason is reported after every restart.
12. **Shorted output:** An output that reads as shorted for 1 second is switched off and reported. The firmware tries it again once a minute. The hardware limits the current on its own, so this only keeps the transistor cool.
13. **Wiring check:** When a box is confirmed, and again whenever someone asks for it, the firmware tests one channel at a time. A person starts it, because it turns each load on for a few seconds. A channel that fails is never switched on, and the display and the base unit say which test failed.
    - Command off: the contactor must read open and the output off.
    - Command on: the contactor must read closed and the output on, and neither may flicker.
    - Turning on channel N must raise the amps on module N and on no other module, with positive watts. This finds a current sensor on the wrong circuit and reversed sensors. It needs a load that is drawing current, so without one the display says that this part was not tested.
    - No volts and no amps means that no sensors are plugged in. The check then passes on the feedback alone and ends with "Passed, no sensors". The contactor's coil is fed from the circuit it switches, so a closed contactor proves that the circuit is live.
    - The person confirms that the right load came on and went off. Nothing else can find two circuits that are swapped completely.

## State machines

The firmware's states, drawn from the code. The tests read the first, second, fourth and sixth diagram out of this file and run random situations against them. A step that a diagram lacks, or an arrow that never happens, fails the test.

### The box

```mermaid
stateDiagram-v2
  state "Prove off: heartbeat stopped" as ProveOff
  state "Prove on: heartbeat starts" as ProveOn
  state "Running" as Running
  state "Master switch test: all off" as Testing
  state "Locked out: all off, no heartbeat" as LockedOut
  state "Restarting: all off" as Restarting
  [*] --> ProveOff
  ProveOff --> ProveOn: 24 V is off after 0.2 s
  ProveOff --> LockedOut: 24 V is still on, or the modules do not answer
  ProveOn --> Running: after 0.2 s
  ProveOn --> LockedOut: an output is on when told to be off
  Running --> Testing: monthly, by hand, or daily when all is off
  Testing --> Running: 24 V dropped within 0.1 s
  Testing --> LockedOut: 24 V stayed on
  Running --> LockedOut: an output is on when told to be off, or a module is lost
  Running --> Restarting: menu or base unit
  LockedOut --> Restarting: menu or base unit
  Restarting --> ProveOff: after 0.8 s
```

- Circuits can only be on in **Running**, and only when exactly the right modules have answered.
- **Locked out** ends only with a restart, from the menu, the base unit, RESET or the power.
- A restart asked for during a test or a start also goes to **Restarting**. A crash or RESET goes straight to the beginning.

### One circuit

```mermaid
stateDiagram-v2
  state "Off: not allowed" as Off
  state "Waiting: allowed, but not yet" as Waiting
  state "On" as On
  state "Relay wire shorted: off for 60 s" as Shorted
  state "Contactor will not close: off for 1 or 5 min" as Dead
  [*] --> Off
  Off --> On: allowed, rested
  Off --> Waiting: allowed, not rested
  Waiting --> On: rested
  Waiting --> Off: not allowed
  On --> Off: not allowed
  On --> Waiting: for a test
  On --> Shorted: no 24 V at its relay for 1 s
  On --> Waiting: contactor let go by itself
  On --> Dead: still open after 1 s
  Dead --> Waiting: time over, allowed
  Dead --> Off: time over, not allowed
  Shorted --> Waiting: 60 s over, allowed
  Shorted --> Off: 60 s over, not allowed
  Shorted --> On: its wiring check
```

A circuit is **allowed** when all of these are true:

- the box is running, and exactly the right modules have answered
- the base unit has accepted the box, and its last permit is no more than 3 seconds old
- the circuit has passed its wiring check, or is in one now
- it is forced on, or it is automatic and its permit says yes

**Rested** means off for at least 30 seconds, or the rest time that is set. In automatic, 5 seconds must also have passed since another circuit of the box turned on.

**A contactor that lets go by itself** has lost the power of its own circuit, usually in a power dip. The box turns the output off within 50 ms, so the contactor cannot chatter or close with all the others when power is back. **A contactor that does not close** is reported, and its output turns off. The box tries again after a minute, and after three tries every 5 minutes. **A contactor that stays closed** is reported, and nothing else changes.

### What the button does

```mermaid
stateDiagram-v2
  direction LR
  state "Automatic" as Auto
  state "Forced off" as ForcedOff
  state "Forced on" as ForcedOn
  [*] --> Auto
  Auto --> ForcedOff: tap
  ForcedOff --> Auto: tap
  Auto --> ForcedOn: hold 3 s
  ForcedOff --> ForcedOn: hold 3 s
  ForcedOn --> Auto: tap, time limit or restart
```

Forced off is saved and survives a restart. The base unit can also set automatic or forced off. The box refuses forced on from it. A passed wiring check puts the circuit back to automatic. Holding does nothing when "May force on" is set to no.

### Wiring check of one circuit

```mermaid
stateDiagram-v2
  state "No check" as Idle
  state "Everything off" as MustBeOff
  state "This circuit on, measuring" as TurnedOn
  state "Asks: is it running?" as AskOn
  state "Turning off" as TurningOff
  state "Asks: did it stop?" as AskOff
  state "Shows the result" as Result
  [*] --> Idle
  Idle --> MustBeOff: a person starts it
  MustBeOff --> TurnedOn: off and quiet, 30 s rest over
  TurnedOn --> AskOn: 5 s, volts and amps are right
  AskOn --> TurningOff: yes
  TurningOff --> AskOff: opened within 2 s
  AskOff --> Result: yes means passed, no means failed
  MustBeOff --> Result: failed
  TurnedOn --> Result: failed
  AskOn --> Result: no, or 2 min without an answer
  TurningOff --> Result: failed, still on
  Result --> Idle: Back
```

A lost permit or a press on Stop also ends the check as failed. A circuit that fails stays off until it passes.

### A new box

```mermaid
stateDiagram-v2
  state "No number: sends its serial number" as NoNumber
  state "Waits for a choice at the base unit" as Choice
  state "Has a number, all off" as Numbered
  state "Accepted" as Accepted
  [*] --> NoNumber
  NoNumber --> Numbered: gets a free number
  NoNumber --> Choice: not clear
  Choice --> Numbered: an extra box
  Choice --> Accepted: replaces a box
  Choice --> NoNumber: silent for 15 s
  Numbered --> Accepted: a person accepts it
  Numbered --> NoNumber: forgotten
  Accepted --> NoNumber: forgotten
```

It is not clear when a known box is missing, because the new one may replace it, or when all four numbers are taken. A person then chooses, and also accepts the box, on the base unit's page. Both ends save the number. A box that the base unit already knows gets its old number back at once.

### Base unit: the shed signal

```mermaid
stateDiagram-v2
  state "Shedding: no permits, or only what fits" as Shedding
  state "Waiting: contact closed, no new permits yet" as Waiting
  state "Allowing: one more circuit every 5 s" as Allowing
  [*] --> Shedding
  Shedding --> Waiting: contact closed for 20 ms
  Waiting --> Allowing: closed for 60 s without a break
  Waiting --> Shedding: contact open for 20 ms
  Allowing --> Shedding: contact open for 20 ms
```

- Circuits that do not follow the shed signal keep their permits in all three states.
- With an outage limit set, some circuits get permits while shedding, after 60 seconds, one every 5 seconds. Those that are on when the contact closes stay on through the wait.
- **What fits:** the base unit starts with the circuits that are forced on, do not follow the signal, or have stayed on without a command for 3 seconds. If a forced or stuck one has no size, nothing else fits. It then goes down the list by priority and adds each circuit that still fits. A smaller one further down may fit where a larger one did not.
- **Four checks for "fits":** the sizes together stay under the outage limit, and the sizes on each leg under the leg's limit. With the largest motor start added, both must also stay under the starting limit. A 240 V circuit counts half on each leg, and a circuit without a leg counts in full on both.
- **An example:** with a limit of 8 kW, each leg has 4 kW. Two 120 V circuits of 3 kW and 2 kW on L1 do not fit together, although 5 kW is under the total.
- **A circuit that went off by itself** loses its permit. It gets one again after 30 seconds, when its turn comes. The base unit does this for all boxes, so circuits on different boxes do not return together after a power dip or lost messages.
- **Making room:** it works this out again on every pass, once a millisecond. A circuit that no longer fits loses its permit at once. A forced circuit turns on at its own box first, and the message about it reaches the base unit a few milliseconds later.
- A box that is silent for 5 seconds loses its permits. When it is back, the base unit waits 30 seconds, and its circuits then return one at a time.

### The display's pages

```mermaid
stateDiagram-v2
  state "Start-up page" as Splash
  state "Home: the circuits" as Home
  state "Home: total or graph" as Turns
  state "Home: next page" as Next
  state "Asks for the menu code" as Code
  state "Menu" as Menu
  state "Restarting" as Bye
  [*] --> Splash
  Splash --> Home: 2.5 s, or a press
  Home --> Turns: its turn
  Turns --> Home: turn over, press or fault
  Home --> Next: bottom button, or by itself
  Next --> Home: shown
  Home --> Menu: top and bottom held for 2 s
  Home --> Code: same, with a code set
  Code --> Menu: right code
  Code --> Home: wrong code
  Menu --> Home: Back, or 60 s without a press
  Menu --> Bye: Restart or Factory reset
```

A box with up to four circuits has one page of circuits, so it never goes to **next page**. Total and graph only take turns when "Also show" is on and nothing is wrong. The light goes off after 5 minutes without a press. The first press then only turns it on. The wiring check page stays until the check is over.

### The display's cable

```mermaid
stateDiagram-v2
  direction LR
  state "Missing" as Missing
  state "Found: wait 0.1 s" as Found
  state "Working" as Working
  [*] --> Missing
  Missing --> Found: it answers
  Found --> Working: still answers, set up again
  Found --> Missing: no answer
  Working --> Found: it lost power
  Working --> Missing: no answer
  Working --> Working: set up again every 10 min
```

Checked every 2 seconds and before each redraw. None of this touches the switching.

## Power-up and power loss

These charts come from the real firmware. `drawings/make_power.py` runs it against the pretend house and draws when each signal changes. Every chart shows one box with two circuits. A raised, filled line means on, and the time axis skips ahead at each pair of slashes.

The pretend house leaves out the time the hardware takes to start: the 3.3 V supply, the reset circuit and the ESP32's own start-up come before 0 on the first chart. The outputs stay off during that time, because the heartbeat pin is held low and ALL OFF is on. It also counts 60 ms for the watchdog, where the real one takes 25 to 87 ms, and 25 ms for a contactor to move. None of this has been measured on a board yet.

| What loses power | What opens the circuits | When they return, once power is back |
| --- | --- | --- |
| Nothing: the inverter takes over at once | The shed signal, within 0.1 second | 60 seconds after the contact closes, one every 5 seconds |
| The whole house, until the inverter starts | The contactors, because their coils have no supply. The LMS runs on its battery | 60 seconds after the contact closes, one every 5 seconds |
| The whole house, for a moment | The contactors, because their coils have no supply | After 30 seconds, one every 5 seconds |
| The 24 V supply and its battery | The box, because its outputs have no supply | 60 seconds after the base unit starts, one every 5 seconds |
| One trunk cable | Every box it feeds, because their outputs have no supply | After 30 seconds, one every 5 seconds |
| Only the data wires | The box, 3 seconds after the last permit | After 30 seconds, one every 5 seconds |
| The controller, because its program hangs | The watchdog, within 0.1 second | 30 seconds after it restarts, one every 5 seconds |
| One circuit, at its breaker | Its contactor, because its coil has no supply | After 30 seconds, or at the next try, at most 5 minutes later |
| One switching module | The box, which locks | 30 seconds after someone restarts it, one every 5 seconds |

**One limit:** the box does not notice a dip that is too short or too shallow to open a contactor. The load gets the dip as it would without the LMS. ABB gives 20 to 70 V as the drop-out voltage of the 120 V coil and 40 to 140 V for the 240 V coils.

### Power-up

![Timing chart of power-up inside the remote unit: the 24 V and 3.3 V, the heartbeat, the master switch, then ALL OFF released after 0.4 second](images/power-up-box.svg)

![Timing chart of power-up of the whole system: the first circuit turns on after 60 seconds and the next one 5 seconds later](images/power-up-system.svg)

### The house loses power

![Timing chart of an outage where the inverter takes over at once: the shed contact opens the circuits, and they return 60 seconds after it closes](images/power-loss-outage.svg)

![Timing chart of an outage where the whole house goes dark while the LMS runs on its battery, then the inverter starts, then the grid returns](images/power-loss-dark.svg)

![Timing chart of the house power gone for a moment while the 24 V stays on: both circuits open, rest for 30 seconds and return one at a time](images/power-loss-flicker.svg)

![Timing chart of one breaker turned off and on: only its own circuit goes off, and it returns 30 seconds later](images/power-loss-breaker.svg)

### The box loses power or messages

![Timing chart of one trunk cable unplugged for 10 seconds: the circuits return 30 seconds after it is plugged in](images/power-loss-cable.svg)

![Timing chart of the 24 V gone for a tenth of a second: the box restarts and the circuits return after 30 seconds](images/power-loss-blink.svg)

![Timing chart of the data wires cut: the circuits open 3 seconds after the last permit](images/power-loss-data.svg)

### The controller or a module stops

![Timing chart of a program that hangs: the watchdog opens the circuits, and the processor restarts after 5 seconds](images/power-loss-hang.svg)

![Timing chart of a switching module that fails: everything turns off until someone restarts the box](images/power-loss-module.svg)

## Failure review

Each part of these circuits was taken as failing open, shorted or stuck. The question each time was whether that one failure could turn an output on, or keep one on after it is told to turn off.

| What fails | What happens | Result |
| --- | --- | --- |
| Watchdog chip, output stuck on | The master switch stays on. Each output still follows its own command. | Outputs still turn off on command. A processor hang would no longer be caught. The master switch test finds it. |
| Watchdog chip, output stuck off, or its supply lost | The master switch turns off | Outputs off |
| One half of the watchdog stuck on, or its timing resistor open, or its timing capacitor shorted | The other half still times out | Outputs turn off as normal. No test finds this, so a second failure later could disable the watchdog. |
| Timing resistor shorted, or timing capacitor open | That half times out at once | Outputs off |
| 3.3 V supply dead or low | The processor resets, and the heartbeat stops | Outputs off |
| 3.3 V supply high: R2 open, R3 shorted, L1 shorted, or U2 shorted through | D7 holds the rail between about 6.4 and 9.2 V until the fuse blows or D7 itself fails. The processor is probably destroyed, and the chips on the modules may be. | R92, D11 and R98 keep the watchdog's own supply near 6 V, under its 7 V limit, so it turns the outputs off. |
| D7 shorted, or any 3.3 V capacitor shorted | The 3.3 V rail collapses | Outputs off |
| D7 open | Nothing, until the 3.3 V supply also fails high | Not found by any test. It takes two failures to matter. |
| D3 or D4 shorted | 24 V can reach the USB supply (D4), or USB can reach the 24 V rail (D3) | F2 and D8 protect the USB side. USB's 5 V is too low to work a relay. |
| Processor hangs, or its clock stops | The heartbeat stops | Outputs off within 92 ms |
| A module's command stuck on | Its output stays on. The module reports an output or a command that does not match | The firmware stops the heartbeat, and every output turns off |
| ALL OFF stuck low | Commands and the watchdog still turn the outputs off | The start-up trial finds it, and the box does not start |
| ALL OFF stuck high, or its wire loose | The modules it reaches turn off | They no longer hold their commands. The firmware sees that and turns everything off |
| Heartbeat pin bridged to CAN transmit next to it | CAN traffic could keep the watchdog fed during a partial hang | It takes two failures to matter. The master switch test finds it, because the 24 V does not drop. |
| Bus contact 1 bridged to contact 2 | The outputs' 24 V bypasses the master switch | The same as a master switch stuck on. The master switch test finds it. |
| Bus contact 1 bridged to contact 3, or 2 to 4 | 24 V is shorted to GND, limited by the trunk fuse or F3. No other contacts lie next to the 24 V ones | Outputs off, or feedback reads as if every contactor were closed and is reported |
| A chain contact loose or shorted: clock, latch, commands or state | Commands and states no longer match, or modules go missing | Everything turns off, or nothing changes. `sim/chain.py` tried 7,506 cases in boxes of 1 to 16 modules, and none held a wrong output for the 4 ms it takes to act |
| A module without power, or with a dead chip | It and every module below it stop answering | Everything turns off until a restart |
| BOOT or RESET stuck down | The processor stays in reset, or waits for programming at the next start | Outputs off |

What the review leaves open:

- **D7 can get hot.** If R2 opens, the converter feeds D7 about 5 W and the trunk fuse may not blow. D7 is expected to fail shorted, which turns everything off. Test this on a spare board and watch for burning.
- **Start-up of the watchdog chip.** Its output may come on briefly when power arrives. The commands are held low then, so the outputs stay off. Measure it on the first board.
- **Firmware bugs.** The watchdog catches a stopped program, not a wrong one. The base unit's permit messages are the second check.

## Wiring and setup mistakes

What happens if a wire goes to the wrong place or something is set wrong. The module's own terminals are covered in its design document.

| Mistake | What happens | How it is found |
| --- | --- | --- |
| Trunk 24V and GND reversed at J1 | The series diode blocks it. Nothing is damaged | The power light stays off |
| 24 V on CANH or CANL | No damage. The CAN chip withstands 58 V, the clamps do not conduct below 33 V, and C32 blocks steady current | No CAN light, and the base unit does not see any box |
| CANH and CANL swapped | No communication. Outputs stay off | As above |
| Display plug pushed onto J3 | 24 V reaches the display board and may destroy it. The controller is not harmed | The display stays blank. Switching carries on |
| Fewer or more modules than circuits set up | Every output stays off | The firmware counts the modules at start-up and says how many it found |
| A gap between two modules | The chain ends at the gap, so the modules past it are not found | As above |
| Two modules swapped, each place keeping its own wires | Nothing changes. The number belongs to the place on the rail | Nothing to find |
| Two modules' wires swapped, or a module moved together with its wires | The wrong circuit is shed. Metering, feedback and output all move together, so the firmware cannot tell | A person: at commissioning, switch each circuit and confirm that the right load goes off. Label each module with its circuit |
| A seventeenth module | It answers, and the count is wrong. The firmware accepts 16 circuits at most | As above |
| A module or the controller pulled out or clipped in with the power on | Phoenix's data sheet does not say that this is allowed. Taking out the controller or any module turns every output off | Turn off the 24 V first |
| Module clipped in upside down | It should not plug in, because its pins are off-centre. Check on a real case | The case does not seat |
| A second unit without its echo absorber, or two bus speeds | CAN errors | The base unit reports the error count |
| Override switch left on | The load stays on when shed | Feedback does not match the command, and it is reported |

The chain rows come from `sim/chain.py`. The rest were worked out from the circuit and the data sheets, not tested. The firmware's checks were tested in `firmware/test`.

## GPIO allocation

This is the allocation for the ESP32-S3-WROOM-1-N8, arranged so that signals leave the module on the side facing their parts. Do not substitute an R8 module: its memory uses GPIO35 to 37. The master rail sense must stay on GPIO1 to 10, which can still measure while wireless is on. Three strapping pins (GPIO3, GPIO45, GPIO46) are left unconnected, and the fourth, GPIO0, is used only for BOOT.

| Function | Pin | Direction | Note |
| --- | --- | --- | --- |
| Chain clock, latch | GPIO6, GPIO7 | Out | To every module |
| Commands down | GPIO15 | Out | To the first module |
| State up | GPIO16 | In | From the first module. Reads 0 without one |
| ALLOW | GPIO17 | Out | Low lets ALL OFF go low. Floats in reset, which means off |
| Buttons 0 to 3 | GPIO38, 37, 36, 35 | In | High when pressed |
| CAN light | GPIO9 | Out | Blinks for each message |
| Master rail sense | GPIO10 | Analog in | Divider from the switched 24 V, through its own 10 k protection resistor |
| Heartbeat | GPIO11 | Out | Feeds the watchdog chip; toggled by the control loop |
| CAN transmit, receive | GPIO12, GPIO13 | Out, in | The CAN controller can be routed to any pin |
| I2C data, clock | GPIO4, GPIO5 | Both, out | Display and metering chips |
| RGB status light | GPIO14, 21, 47 | Out | Red, green, blue |
| USB | GPIO19, GPIO20 |  | D- and D+ |
| BOOT button | GPIO0 | In | Strapping pin, pull-up |
| Console | GPIO43, GPIO44 |  | To the test header J7 only |
| Spare | GPIO1, 2, 8, 18, 39 to 42, 48 |  | Not connected |

The CAN chip's standby and shutdown pins are tied low.

## Display and buttons

**What the display shows and the buttons do**

- **Display:** four lines of 20 characters, one line for each circuit: its name, on or off, mode, and amps or watts. With more than four circuits, they come in pages of three. A fault takes over a line and stays until it is cleared. The box's name and number show for a few seconds at start-up.
- **Four buttons,** each beside its line. With pages, the bottom one turns the page. Tap for automatic or forced off, hold for 3 seconds for forced on. The full rules are in the PRD.
- **Cold:** the display may go blank below -20 C. Buttons and switching keep working.

**Parts**

| Part | Choice | Status |
| --- | --- | --- |
| Display | Newhaven NHD-0420AZ-FSW-GBW-33V3, 20 x 4 characters, 3.3 V, -20 to +70 C | Chosen |
| Display board, LMS-D | A small board on the display's own pins: PCF8574 I2C chip at address 0x27, a transistor for the backlight, a contrast trimmer | Not designed |
| Buttons | APEM IR series, 16 mm, IP67, momentary | Exact part not picked |
| Cables | Four wires from J4 to the display, five from J3 to the buttons, up to 0.5 m, with a loop at the hinge | Plugs and crimps not picked |

The display and buttons need holes or a window in the door. They must keep the box's weather rating, and their place is not fixed yet.

## Line-voltage parts

None of these is our own design. They sit on the line-voltage side of the partition, except for the low-voltage terminals of the relay and sensors. The contactors are under Circuits it switches.

| Part | What it does | Choice | Still open |
| --- | --- | --- | --- |
| Contactor | Switches the circuit | ABB DP30C3P-1, DP40C3P-2 or DP60C3P-2, by circuit | |
| Feedback contact | Shows that the contactor opened. Clips onto its side | ABB CADP40-11, normally closed side | Its smallest load, and its size |
| Interface relay | Lets 24 V switch the contactor's coil. 4 kV between its sides, 6 kV for surges | Phoenix PLC-RSC-24DC/21 | |
| Fuses | Protect the thin wires to the coil and voltage sensor. One for each hot wire, none in the neutral | Edison EHCC2DU for 240 V, EHCC1DU for 120 V | Fuse sizes; two wires in one terminal |
| Override switch | Turns the contactor on by hand if the electronics fail. It bypasses the relay | ABB E211-16-10 | Its approval mark |
| Voltage sensor | A small transformer: line voltage in, 0.333 V out | Magnelab SPT-0375-300. A reseller lists a 2500 V test between its sides | Temperature rating, Class 2 status |
| Current sensor | A ring around the hot wire, 0.333 V out. Two for a range or dryer | Continental CTML-0350, 600 V, category III | Rated for -20 to +55 C only, so 5 C short of the PRD |
| Terminals | Join the neutral and ground of each circuit | Konnect-It KN-T4, KN-P4-2-2 and KN-G4 | CSA acceptance |
| Box, plate, partition and duct | Hold it all and keep line voltage apart | Bud NBF box and steel plate, flame-rated sheet, steel duct | Heat on a hot day |

**Insulation of the feedback contact:** ABB publishes no test voltage for the CADP40-11. Its 2200 V figure is for the contactor. PRD requirement L12 therefore needs a test, or an answer from ABB.

**The override switch defeats shedding.** While it is on, the load stays on without the base unit's permission. The feedback check reports it at once.

## Mechanical

- **Case:** Phoenix Contact BC 53,6. It is 53.6 mm along the rail, 89.7 mm across it and 62.2 mm deep. The base is black, the upper part is light grey with vents, and a clear lid over the middle hinges open. The STATUS light shows through the lid. The PWR and CAN lights are under the grey part, so take that off to see them.
- **Rail:** upright, with the controller at the top and the switching modules below it, touching each other. An end bracket at each end stops them sliding. The modules must follow each other with no empty slot between them, because an empty slot breaks the chain.
- **Board:** 86.4 x 49.7 mm, 1.6 mm thick, two layers, black solder mask with white printing. The notches along the edges are for the case. No screws.
- **Plugs:** the case has an open strip at each end, 11 mm wide. The left one has the test header above TRUNK. The right one has DISPLAY at the top, USB in the middle and BUTTONS at the bottom.
- **Length on the rail:** 53.6 mm for the controller and 17.8 mm for each module: 71 mm with one, 125 mm with four and 338 mm with 16. The two end brackets and their gaps add about 25 mm.
- **Antenna:** the radio is off, and nothing depends on it. The processor's antenna is at the top edge, so wireless can be used later. The case is plastic, but its range inside this box, beside a steel plate, has not been checked.

Parts for one controller case:

| Part | Phoenix number |
| --- | --- |
| Lower part, BC 53,6 UT HBUS BK | 2896403 |
| Upper part, BC 53,6 OT U11 KMGY | 2896416 |
| Clear hinged lid, BC 53,6 DKL S TRANS | 2896445 |
| Rail connector for the controller, HBUS 53,6-16P-1S BK | 2896458 |
| Rail connectors for the modules: HBUS 35,6-16P-2S for two, HBUS 53,6-16P-3S for three. They push together, so any number up to 16 can be made up | 2896319, 2896322 |
| Cover caps for the open end of the bus and for an empty slot, HBUS-B SET BK | 2278173 |

With an odd slot left over, as in a box with one circuit, the last slot stays empty and gets a cover cap. Empty slots must be below the last module, never between two. Not confirmed: the case's temperature rating, which Phoenix has to give, and the fit of our board in a real case.

### Inside the single-circuit box

Open `drawings/box-3d.html` in a browser to turn the box around, open the door and pick out wires. `drawings/make_box_3d.py` builds it from the same positions as the drawings and from the real boards. The bought parts have their real shapes, from `drawings/make_models.py`:

| Where the shape comes from | Parts |
|---|---|
| The maker's own 3D file | Fuse holders, ground terminal, full-size neutral terminal, end brackets |
| Built from the maker's dimension drawing | Box and door, contactors, override switch, four-wire neutral terminal, current sensor, voltage sensor, lever connectors, cable glands, DIN rail, controller and module cases |
| Outline only, details guessed | Relay, feedback contact, M12 connectors |

ABB calls its own contactor drawings approximate, and some depths were scaled off the drawings, good to about 1 mm. Steel plate corners, wire paths and the display's position are ours. `drawings/check_fit.py` looks for parts or wires that run into each other in all nine versions, and finds none. `drawings/get_models.sh` downloads the makers' files, which stay out of git because no licence is stated for them.

![The box in 3D, range or dryer version](images/box-3d.png)

240 V circuit:

![Inside the box with a 240 V circuit](images/box-240v.png)

240 V range or dryer circuit, with a neutral:

![Inside the box with a 240 V range or dryer circuit](images/box-240v-neutral.png)

120 V circuit:

![Inside the box with a 120 V circuit](images/box-120v.png)

- **Box:** Bud NBF-32422, 350 x 250 x 150 mm outside and about 326 x 226 x 135 mm inside, with Bud's steel back plate NBX-32924, 324 x 223 mm. It is the outdoor version, UV-stabilized with a clear door, rated -40 to +75 C, NEMA 4X, UL 508. Bud's NBF-322xx boxes are for indoor use only. The next size down, about 280 x 178 mm inside, is too small. The NBF-32424 is the same box 30 mm deeper, if the display needs the room. The ground terminal's metal foot joins the plate through its rail, so put lock washers under that rail's screws and check the joint with a meter. The door hinges along the bottom edge and latches at the top. Everything fixes to the plate, so the only holes in the box are for the cable glands, the two M12 connectors, and the display and buttons in the door.
- **Heat:** about 14 to 28 C warmer inside than outside at 48 A. See [Heat](#heat).
- **Fits in line with the existing cable:** the installer cuts the cable once, where the box should go, and mounts the box over the cut. The breaker side enters through the top wall, straight above the contactor, and the load side leaves through the bottom wall, straight below it. No cable is added and no junction box is needed. With the cable running straight, about 226 mm of it crosses the inside of the box. L1 needs up to 220 mm of that, L2 155 mm, ground up to 201 mm and a neutral up to 194 mm, so trim each wire to its own length. L1 in the 120 V box has only about 5 mm to spare. `drawings/make_box.py` checks these lengths. The box's wall and glands take up cable outside that 226 mm, and are not counted.
- **Top entry:** outdoors, the top gland must be rated for the same weather as the box, because rain runs down the cable onto it.
- **Contactor:** 70 x 96 mm, screwed to the plate by its own base, not on a rail. It has about 50 mm above it, and 62 mm to the opening of its lug, for bending the full-size wires; the electrician confirms that is enough for the largest wire. Its terminals are live and exposed, so a clear cover goes over them. ABB's catalogue lists a cover only for the small 2-pole models, so this one is cut to size (see Covers and labels).
- **Taps:** 12 AWG wires push onto the contactor's own tabs with insulated crimp connectors, then go to the fuses. Keep them short, because only the circuit breaker protects them up to the fuse. After the fuses, the thin wires are 14 AWG. The electrician confirms both sizes.
- **No splits in a wire:** every wire runs from one terminal to another. Where three points connect, two wires share a terminal: at the fuse outputs, at both ends of the override switch, and at the neutral terminal in 120 V circuits. Choose parts whose terminals are rated for two wires, or use a twin ferrule the terminal accepts. The fuse holder's family sheet allows two 14 to 10 AWG wires per terminal, but the 2-pole part's own sheet says no, so ask Eaton. Not checked yet for the switch.
- **Partition:** one straight, flat sheet from top to bottom, 2.4 mm Formex-94BK (UL 94 V-0). The only opening is the one the wiring duct fills.
- **Wiring duct:** every low-voltage wire drops into one duct, 17 mm wide and about 25 mm deep, that passes through the partition. Mains wires cross over its lid and never go inside. It is a channel bent from 1.5 mm steel with a screw-on steel lid, screwed to the plate so it is grounded. Line the wire openings with edge trim. Ready-made plastic duct was ruled out for now: the thickest wall found is 1.52 mm, and the older rule text asks for 1.6 mm.
- **Wires sharing the duct:** the relay, feedback and sensor wires are all isolated from mains and each keeps its own insulation, so they can run together. Keep each sensor pair twisted. Relay and feedback wires need 600 V insulation, because they start beside mains.
- **Current sensor:** around L1, on the pole next to the partition.
- **Rails:** three pieces: one for the ground terminal, fuses and override switch, one for the relay, and an upright one for the controller and the switching module.
- **Rail parts:** Edison EHCC2DU fuse holder (EHCC1DU for 120 V), ABB E211-16-10 override switch, Konnect-It KN-G4 ground terminal and KN-EB3 end brackets. The KN-G4 takes one 12 to 4 AWG wire on each side: supply on top, load below.
- **Contactor tabs:** the full-size wire enters its lug between two push-on tabs, with under 1 mm to spare on each side for a 6 AWG wire. Try the insulated push-on connectors on a real contactor before ordering a quantity.
- **Voltage sensor:** 57 x 46 x 37 mm and about 490 g, flat on the plate, held by two #8-32 screws from behind into its own threaded holes.
- **Controller and switching module:** one below the other on the upright rail, joined through the rail. The sensor wires go into the module's left end, and the relay and feedback wires into its right end. The trunk wires run from the two M12 connectors in the bottom wall to the TRUNK plug. The button and display cables go to the door, on the hinge side, with a loop so that it can open.
- **Range or dryer circuit:** the same as the 240 V box, plus a neutral terminal and a second current sensor on L2, facing the other way. The neutral is never switched. Its terminal is a Konnect-It KN-T4, 12 to 4 AWG, one wire on each side. The two sensors' leads join in two 3-way lever connectors on the back plate, one for + and one for -, and a single pair goes on to the switching module. They are WAGO 221-413, 18.8 x 18.6 mm. The switching module design explains how the two sensors work together.
- **120 V circuit:** the same box, with the DP30C3P-1 (60 x 92 mm), one fuse instead of two, and a neutral terminal beside the ground terminal. Only the pole next to the partition is used. The neutral is cut with the rest of the cable, joined again at its terminal, and never switched. That terminal also feeds the coil and the voltage sensor, so it is a four-wire block, Konnect-It KN-P4-2-2, 28 to 10 AWG and 30 A. Its wires push in from the front.
- **Not confirmed:** the shapes of the CADP40-11 feedback contact and the relay are approximate. The Konnect-It terminals are UL Recognized, with no CSA file listed, so the evaluator has to accept them. Follow the markings on the parts. A UL or CSA mark for the override switch is not checked.

### Inside the two-circuit box

One box can hold two circuits: two 240 V, two 120 V, or one of each. `drawings/box-3d.html` has all three. `drawings/make_box2.py` draws them and checks the cable lengths.

![The box with two 240 V circuits in 3D](images/box-two-3d.png)

Two 240 V circuits, such as a range and a dryer:

![Inside the box with two 240 V circuits](images/box-two-240.png)

Two 120 V circuits:

![Inside the box with two 120 V circuits](images/box-two-120.png)

One 240 V circuit and one 120 V circuit:

![Inside the box with a 240 V and a 120 V circuit](images/box-two-mixed.png)

- **Box:** Bud NBF-32428, 450 x 350 x 163 mm outside and about 419 x 319 x 145 mm inside. Same outdoor type and ratings as the single-circuit box. Bud lists its steel back plate, NBX-32928, as 420 x 307 mm, about 1 mm longer than the inside of the box in Bud's own drawing. That is within the drawing's tolerance, so ask Bud or measure before ordering.
- **Boards:** one controller and two switching modules below it on the upright rail, channels 0 and 1.
- **Each circuit has its own** contactor, feedback contact, relay, fuses, override switch, voltage sensor and current sensors, chosen as in the single-circuit box.
- **Cables:** each is cut once and runs straight through, in at the top and out at the bottom. About 319 mm of cable crosses the box. The tightest wire is L2 of the second 240 V circuit, which needs 312 mm. In the other two versions it is ground or L2 of the first circuit, at 291 and 303 mm.
- **Neutrals:** each circuit has its own neutral terminal. Never join them, because each neutral must return on its own cable. The grounds are joined to each other and to the plate through the rail.
- **Wiring duct:** the same 17 mm steel channel as in the single-circuit box, running the width of the box. Sensor signals from the two circuits share the duct but are never joined.
- **Heat:** about 17 to 32 C warmer inside than outside with both circuits at 48 A. See [Heat](#heat).

### Inside the four-circuit box

`drawings/make_box4.py` draws four 240 V, four 120 V, or two of each, and `drawings/box-3d.html` shows all three.

![The box with four 240 V circuits in 3D](images/box-four-3d.png)

![Inside the box with four 240 V circuits](images/box-four-240.png)

![Inside the box with four 120 V circuits](images/box-four-120.png)

![Inside the box with two 240 V and two 120 V circuits](images/box-four-mixed.png)

- **Box:** Bud NBF-32440, 634 x 534 x 180 mm outside and about 593 x 493 x 160 mm inside. Bud lists a steel back plate, NBX-32940, of 575 x 465 mm. Its site does not say which box each plate fits, so confirm the pair before ordering.
- **Layout:** every circuit is the same column, 118 mm wide: contactor, current sensors, voltage sensor, then a rail with its fuses, override switch, relay, neutral and ground terminals. An installer learns one column and repeats it. A 120 V column has a smaller contactor, one fuse and one current sensor.
- **Cables:** each is cut once and runs straight through. About 493 mm of cable crosses the box. The longest wire needs 462 mm.
- **Wiring duct:** all low-voltage wires run in a 26 mm wide, 25 mm deep steel channel with a lid, made like the one in the single-circuit box, straight through the partition. Mains wires cross over the lid and never share the duct.
- **Boards:** one controller and four switching modules below it on the upright rail, channels 0 to 3.
- **Neutrals:** four separate terminals, never joined.
- **Heat:** about 18 to 32 C warmer inside than outside with all four circuits at 48 A. See [Heat](#heat).
- **Three circuits:** use this box, leave the last column empty and fit three modules, with no gap between them.

### More than four circuits

No box has been drawn for more than four circuits. The rail and the boards are ready for them. The contactors decide the size: 16 of them side by side, each with its own column of parts, would be about 1.9 m wide, so they would need several rows. The heat of that many contactors has to be calculated before a box is chosen. Two smaller boxes may be the better answer, because each box sits where its cables run.

### Heat

`python3 sim/heat.py` adds up the heat of the coils, contacts, wires, sensors and boards, and spreads it over the outside of the box at 3.5 W per square metre and degree, the figure in [AutomationDirect's enclosure guide](https://cdn.automationdirect.com/static/specs/enclheatingselection.pdf) for plastic. ABB does not publish the coil's watts or the contact resistance, so there is a high and a likely guess. All circuits carry 48 A, the most a 60 A breaker allows for hours.

| Box | Heat | Warmer than outside | Outside limit for +55 C inside |
| --- | --- | --- | --- |
| One circuit | 14 to 28 W | 14 to 28 C | 27 to 41 C |
| Two circuits | 27 to 50 W | 17 to 32 C | 23 to 38 C |
| Four circuits | 53 to 96 W | 18 to 32 C | 23 to 37 C |

The contactor coils give off the most heat, up to 13 W each while on. By the high guess, every box passes +55 C on a hot day. Measure a contactor's coil and contacts first, because those two figures decide it. If the box is too warm, use the next larger one. Vents would end its weather rating.

### Covers and labels

![Cutting drawing for the clear covers](images/covers.png)

- **Cover:** 3 mm clear polycarbonate rated UL 94 V-0, one per contactor. TUFFAK LF or FI are candidates. Neither data sheet states a lowest temperature, so ask before ordering. Lexan 9034 is only rated HB. The sheet covers the terminals and current sensors from the front, and its edges are open.
- **Posts:** four M4 nylon posts, 95 mm, stacked from 50, 35 and 10 mm pieces, such as Wurth 971500485 for the 50 mm one. Nylon keeps metal away from the live terminals. That nylon is rated UL 94 HB and -30 to +110 C. Each post clears the parts and wires in the 3D model by at least 1.3 mm, so tie nearby wires back.

![Warning labels and nameplate](images/labels.png)

- **Labels:** the warning label names every breaker that feeds the box and says a contactor is not a disconnect. Every line on the warning label and nameplate is in English and French. The short-circuit rating and approval on the nameplate stay blank until the evaluator sets them. The French terms come from [TERMIUM Plus](https://www.btb.termiumplus.gc.ca/), the Government of Canada's term bank, where it has them. It has no entry for "remote unit". Have a French speaker check the text before printing.

`drawings/make_labels.py` draws both.

### Wiring diagrams for the inside of the box

Each circuit gets its diagram inside the door, as on a furnace or a heat pump. There is one for each type of load. The left half shows every wire from terminal to terminal, the upper right the same circuit as a schematic, and the table the settings to fill in at installation. Dashed parts are only there with metering. The four circuits of a large box each get their own sheet.

![Wiring diagram for a 120 V load: one hot wire switched, neutral straight through](images/diagram-120v.png)

![Wiring diagram for a 240 V heating load such as a water heater](images/diagram-heating.png)

![Wiring diagram for a 240 V motor load such as a heat pump](images/diagram-motor.png)

![Wiring diagram for an electric vehicle charging station](images/diagram-ev.png)

![Wiring diagram for a range or dryer: both hot wires switched, neutral straight through, two current sensors](images/diagram-range.png)

The three 240 V diagrams without a neutral have the same wiring. The contactor, the largest load and the settings differ. `drawings/make_diagrams.py` draws all five on a grid, and stops if any text touches a wire or a part. The French terms are from TERMIUM Plus where it has them. "Commutateur de commande manuelle" and "tension du secteur" are not in it.

### Check against the Canadian Electrical Code

Done from public sources: safety authorities, trade articles and quoted rules. The Code itself is sold by CSA and was not read, and some of the quoted text is from older editions. This is not an approval. An evaluator or inspector decides.

| Topic | Rule | Result |
|---|---|---|
| Approval of the finished box | 2-024 | **Not met yet.** Approved parts do not make the box approved. [Ontario](https://esasafe.com/assets/files/esasafe/pdf/amendments/2024/2024-Ontario-Amendments-Final.pdf) says the whole assembly must be. The usual route for a one-off is a field evaluation to SPE-1000. |
| Low-voltage wires apart from mains | [16-212](https://electricalindustry.ca/latest-articles/guide-to-the-canadian-electrical-code-part-section-16-class-1-class-2-circuits/), 12-3030 | **Fixed in the design.** Every box now has a lidded steel duct for these wires, 1.5 mm thick, and a 2.4 mm flame-retardant partition. Older rule text asks for steel at least 1.3 mm or flame-retardant plastic at least 1.6 mm, rigidly fixed. **Still to ask:** the short open stretch between the duct and the relay, feedback contact and sensors. |
| Thin tap wires | [14-100](https://iaeimagazine.org/magazine/2016/may2016/when-is-overcurrent-protection-required-for-current-carrying-conductors) | **Size set:** 12 AWG to the fuses, 14 AWG after them. By the rule for control wires, the breaker may be up to 3 times the wire's rating, so 12 AWG covers breakers up to 60 A. The voltage sensor's tap may not count as a control wire, so the electrician confirms. |
| Several breakers feeding one box | [14-414](https://electricalindustry.ca/latest-articles/guide-to-the-canadian-electrical-code-part-1i-26th-edition-a-road-map-section-14-protection-and-control/) | **Label drawn.** It names every breaker and says to turn them all off. A contactor does not count as a disconnect. |
| Cable outdoors | Table 19 | **Affects the site.** [NMD90 is for dry or damp places only](https://esasafe.com/assets/files/esasafe/pdf/Electrical_Safety_Products/Bulletins/12-19-17.pdf). If the existing cable is NMD90, the box goes indoors at the cut, or the outdoor part needs wet-rated cable. |
| Range and dryer | 26-744 | **Ask first in Ontario.** Its text describes range and dryer wiring as running from the panelboard to the receptacle, and does not mention a controller in between. |
| Splices passing through | [12-3032](https://support.reliahome.abb.com/support/solutions/articles/72000644643-canadian-restrictions-on-splicing-in-a-load-center) | **Ask.** A controller's box may not be used as a junction box for wires feeding other equipment. Our neutral and ground belong to the switched circuit, but an inspector could raise it. |
| Neutral | 4-024, 14-016 | Fits: never switched or fused, one terminal per circuit. The neutral wire is white, also in the drawings. |
| Switching 240 V | 14-416 | Fits: the contactor opens both hot wires. |
| Live parts | 2-202 | **Cover designed.** It protects from the front only. The evaluator decides whether open edges are acceptable behind a door. |
| Bonding | 10-612, 10-616 | Fits in principle: all grounds, the steel plate and the duct are joined, and the PRD asks for 0.1 ohm or less (X7). No text found for a plate inside a plastic box. |
| Nameplate | 2-100 | **Drawn.** The short-circuit rating and approval are still to come from the evaluator. ABB rates the contactors 5 kA as standard. |
| Wire temperature | 4-006 | Terminals with no marked temperature are treated as 60 C. Size the full-size wires for that. |
| Continuous load | 8-104 | Now a requirement (L11): with most breakers, a load that runs for three hours or more is limited to 80 %. The box warns above it. |
| Credit for shedding loads | 8-106 | Outside Ontario, the rule found covers electric vehicle charging only. Do not count on a smaller service because of this system. |

Who may do the work also depends on the province. Ontario and BC let many homeowners do their own wiring with a notification or permit. Quebec requires a licensed contractor. Calgary does not let homeowners install load-management systems.

## The board

![The controller board from above](images/board-top.png)

![The back of the controller board](images/board-back.png)

`controller/make_board.py` places and builds it, and also checks for overlaps, for parts or printing too near the edge, and for any track or copper area that is not level, upright or at 45 degrees. The connectors, the processor, the buttons and the power section have chosen places. `controller/place.cpp` searched for the places of all other parts, for short connections with few crossings. All 104 parts fit.

- **Left edge:** the test header, then the trunk plug.
- **Lower left:** trunk power. It goes from the plug to the fuse, then through the surge clamp, the polarity diode and the bulk capacitor to the 3.3 V converter. The CAN chip, its clamps and the echo absorber sit beside the CAN pins.
- **Upper left:** the power and CAN lights and the watchdog with its timing parts. The master switch it controls is to its right.
- **Top middle:** the rail bus pins, on the back.
- **Upper right:** the processor, with its antenna at the top edge.
- **Right edge:** DISPLAY, USB and BUTTONS.
- **Lower right:** the status light, RESET and BOOT in one row, then the four button inputs, all alike.
- **Label:** on the back. A bare copper frame carries the names of the board and the system, the number of circuits, the revision and the rating, with a white strip to write the serial number on.
- **Printing:** connectors have a title and a name on every pin. Lights, buttons and the fuse are labelled with what they do. Other part names are in the KiCad files only.
- **Surface-mount** except for the connectors, the bulk capacitor and C32.
- The layout borrows from two Adafruit open designs, the [Metro ESP32-S3](https://github.com/adafruit/Adafruit-Metro-ESP32-S3-PCB) and the [RP2040 CAN Bus Feather](https://github.com/adafruit/Adafruit-RP2040-CAN-Bus-Feather-PCB): protection sits right behind its connector, power parts follow the order the current flows, and each regulator has its capacitors against it.

## Switching modules

![The same controller with 1, 4 and 16 switching modules](images/rail-modules.jpg)

One module switches one circuit, and meters it when sensors are plugged in. To add a circuit, clip another module onto the rail below the last one, up to 16. It has the output for the interface relay, the input for the contactor's feedback contact, and a metering chip for that circuit's voltage and current sensors. It never touches line voltage. See [switching module design](Switching%20module%20design.md).

## Schematic

The schematic is a KiCad 10 project in `controller/`: open `LMS-C.kicad_pro`. [`controller/LMS-C.pdf`](../controller/LMS-C.pdf) is a printout. The first page is a block diagram. The others are power, processor and USB, CAN, watchdog and master switch, rail bus and display, and buttons. Each box on a page holds one circuit and says what it does. The switching module's schematic is [`switching/LMS-S.pdf`](../switching/LMS-S.pdf), drawn the same way.

- Every part comes from the project's own library, `LMS-parts`, which holds its symbol, footprint and maker's part number.
- `controller/make_schematic.py` wrote the files and `controller/make_board.py` builds the board. Both overwrite edits made by hand, so stop running them once you edit in KiCad.
- `controller/route_board.py` draws the power copper. The other tracks are in `controller/tracks.json`. They came from our own router, `controller/route.cpp`. If a part moves, route again: the steps are at the top of `controller/route_board.py`.
- KiCad's electrical rule check passes with no errors or warnings. The design rule check passes with no errors and nothing left unconnected. Its remaining warnings are four notes about footprints that were changed on purpose.
- Every part has a 3D shape. The RGB light, fuse holder, resettable fuses and USB socket use simple shapes from `controller/make_3d.py`. The USB socket's height, 10.5 mm, comes from the seller's page and is not confirmed.

## Safety and certification

The boards stay certifiable by never touching line voltage. The two sides meet only at the Phoenix interface relays, the auxiliary contacts on the contactors, and the voltage and current sensors.

- **Class 2 only:** Every net on the controller and the modules is fed from a Class 2 output of the base unit. Ontario's safety authority states that equipment on the load side of an approved Class 2 supply needs no approval of its own. As parts of the finished box, the boards are still looked at when the box is evaluated. Technical Safety BC's position is still unconfirmed.
- **Isolation:** The PLC-RSC-24DC/21 is tested at 4 kV between coil and contact. The module only ever drives its 24 V coil.
- **Feedback wires:** They run through the line-voltage compartment, so use line-rated insulation on them and keep them away from the line conductors. If a line conductor did touch one, line voltage would reach the trunk cable. Bond the 24 V supply's GND to earth at the base unit so that such a fault trips the breaker. On the module, the feedback wire keeps 5 mm from every other circuit, except its own supply and the far side of its optocoupler, which is 4.3 mm away because of the part's size. The 5 mm is our design target, not a code figure. The button wires never enter the line-voltage compartment, so the rule does not cover them.
- **Markings on the boards:** Name and revision, “24 V DC Class 2”, maximum current, the fuse's type and rating beside it, and the name of every terminal.
- **Board material:** Order FR-4 rated UL 94 V-0 with the fabricator's UL mark on the board. A field evaluator is likely to look for it, but the evaluation code was not read.

## Risks

| Risk | Effect | How it is contained |
| --- | --- | --- |
| The watchdog’s timing values are wrong | Nuisance drop-outs, or an output that stays on after a hang | The worst case is calculated in `sim/watchdog.py`. Test both stuck states on the first board and check across part tolerances. |
| The master switch fails shorted while a circuit is on for weeks | The board still opens on command, but a processor hang would no longer open that circuit | The master switch test finds it. The test needs every output off, so the base unit asks for one once a month, and a fault can go unnoticed for about that long at most. |
| The trunk voltage at the far box falls below the relay’s 18.5 V | The contactor drops under load | Size the wire from the PRD's trunk cable requirements. The firmware reports the master rail voltage and warns below 19.0 V. |
| The inside of the box passes +55 C on a hot day | Parts age faster, and the current sensor is above its rating | The box warns at +55 C. Measure the first box at full load, then choose its size |
| CAN echoes are worse on the real cables than in the simulation | Lost messages, and boxes that open their circuits | 50 kbit/s leaves about five times the time needed. If errors still show, 20 kbit/s is the next step |
| A surge exceeds the output switch’s rating | Dead output | The output transistors are rated 80 V. By calculation, the clamp holds the surge in R26 to about 54 V |
| The first boards have an error | Weeks lost to a second order | Order spares, and test the first boards against the verification column of the PRD |
| A field evaluator does not accept an unmarked board | Rework or a certified substitute | Keep the board Class 2 only, order boards with the fabricator’s UL mark, ask the evaluator early |
| A capacitor loses value in the cold | Unstable supply | Use ceramic capacitors where the values allow |
| A chosen part is out of stock at the assembler | Delay or a late substitution | Name an alternate for every active part before ordering. For the display board's PCF8574, NXP makes the same chip. |

One controller runs up to 16 circuits, so its failure opens all of them at once. A failed module does the same, because the modules pass data to each other. That is the safe direction, but one fault takes the whole box down.

## Before ordering boards

1. Check the remaining footprints against the makers' drawings. The status light and coil are done. The USB socket is KiCad's own footprint for that part.
2. Try a bare board of each kind in a real case with a real rail connector.
3. Export fabrication files with a parts list and placement file for assembly.
4. On the first boards, measure what `sim/report.html` lists at its end.

## Design decisions and open points

- [x] **Output switches against the surge clamp:** PRD R1 is narrowed to 28 V. An SMBJ28CA suppressor clamps at 45.4 V at its 13.3 A peak rating, and at about 54 V in the surge of R26. The output transistors, input diode and 3.3 V converter are all rated 65 V or more.
- [x] **Master switch and module switches:** One BCX53 transistor as the master, on the controller, and one on each module with its own current limit.
- [x] **How many circuits:** 16. The first design had one command wire and one feedback wire for each circuit, which used up the rail's contacts at four. The chain needs four wires for any number. 16 is a limit set in the firmware and by the 3.3 V supply, the CAN messages and the trunk cable.
- [x] **Isolated buttons:** No. The optocouplers were dropped, and the PRD's R8 changed, to fit the smaller case.
- [x] **Protected switch chips:** Not used. They come in packages that are hard to replace by hand.
- [ ] **Feedback contact:** Use the normally closed side of ABB’s CADP40-11 block, rated 600 V, so a broken wire shows as a fault. It fits the DP60: ABB’s [2020 catalogue](https://library.e.abb.com/public/790af83132a143be97b838939fa15958/1SXU100114C0201_Definite%20Purpose%20Contactors_DGT.pdf), its 2020 control catalogue and its 2011 brochure all list it for the DP20 to DP60 3- and 4-pole contactors. The documents that disagree are from 2007 and 2009. They list a CADP60-11 for this size, or none, and the later ones no longer mention that part. Some shops still describe the CADP40-11 as for 20 to 40 A only. Still to get from ABB: its size, and its minimum load, because R8 gives it only about 24 V and 5 mA and a contact made for heavier loads may not switch that reliably. ABB does not call it a mirror contact, so weld detection is likely but not guaranteed. No safety function depends on it.
- [x] **Derating rule:** 80 percent for operating voltage, 60 percent for current and power.
- [x] **Lowest trunk voltage:** At least 20 V at the box. The longest cable depends on the number of circuits: see the table in the PRD.
- [ ] **Heat in the boxes:** Calculated with two guesses. A measurement of the coil and contacts decides.
- [ ] **Surges on the trunk:** 1 kV through 42 ohm (R26) pushes about 23 A into the SMBJ28CA, which then clamps at about 54 V by the slope in its data sheet. That is under the 65 V of the parts behind it. The two CAN wires are not calculated, and nothing is tested.
- [x] **Display supply and logic levels:** The Newhaven NHD-0420AZ-FSW-GBW-33V3 runs on 3.3 V and has an ordinary 2.54 mm pin row, so there is no ribbon and no level shifter. A small adapter board solders to its pins and turns its parallel interface into I2C.
- [x] **Display temperature rating:** The display is an LCD, not an OLED. The 20 x 4 LCDs checked are rated to operate from -20 to +70 C and to be stored from -30 to +80 C, so they fall 5 C short of the box’s -25 C. Accepted: the display may be slow, unreadable or blank below -20 C. Chosen: Newhaven NHD-0420AZ-FSW-GBW-33V3.
- [x] **Buttons:** Four buttons, one per line. Tap for automatic or forced off, hold 3 seconds for forced on.
- [ ] **Fuses F4 and F5:** Ratings from distributors' listings, 0.2 A and 24 V, and 0.5 A and 15 V. Take F5 as 1206L050/15YR, because the 6 V version is below the 9.2 V that the clamp allows. Its drop with 16 modules still has to be measured.
- [x] **Address switch or stored address:** No switch: the base unit gives each box a number, and the box stores it.
- [x] **RS-485 footprint:** Left out.
- [x] **Input clearance:** The 5 mm rule applies between the feedback wire and other circuits on the module. The exceptions are listed under safety and certification.
- [x] **Mounting:** Phoenix Contact BC cases on one upright DIN rail, joined by the HBUS connector in the rail.
- [x] **Daisy-chaining the boxes on CAN:** Yes, in and out of each box through two connectors, or a cable to each box, or a mix. Power limits how many boxes one cable can feed.
- [x] **Backup for the 24 V:** A small battery unit in the base unit's box. It keeps the displays, the page and the history going while the house is dark.
- [x] **Supply of the base unit:** PoE. One network cable brings power and data, and no line voltage enters the box.
- [ ] **Minimum cost of the case parts:** Phoenix sells most of them in packs of 10 or 50. Check the smallest quantity.

## Sources

- [BC series cases and rail connector, data sheet 102981, Phoenix Contact](https://media.digikey.com/pdf/data%20sheets/phoenix%20contact%20pdfs/bc_series_installation_component_housing.pdf)
- [ESP32-S3-WROOM-1 data sheet, Espressif](https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf)
- [BCX53 data sheet, Diodes Inc](https://www.diodes.com/datasheet/download/BCX53.pdf)
- [SMBJ series data sheet, Vishay](https://www.vishay.com/docs/88392/smbj.pdf)
- [Littelfuse 154 series fuse block](https://www.littelfuse.com/en/products/fuses-overcurrent-protection/fuse-holders-fuse-blocks-accessories/fuse-blocks/pcb-mount-fuse-blocks/154)
- [CD74HC123 data sheet, Texas Instruments](https://www.ti.com/lit/ds/symlink/cd74hc123.pdf), used for the timing formula and spread
- [NHD-0420AZ-FSW-GBW-33V3 data sheet, Newhaven](https://newhavendisplay.com/content/specs/NHD-0420AZ-FSW-GBW-33V3.pdf)
- [TCAN3414 data sheet, Texas Instruments](https://www.ti.com/lit/ds/symlink/tcan3414.pdf)
- [Definite purpose contactor catalogue, ABB](https://library.e.abb.com/public/790af83132a143be97b838939fa15958/1SXU100114C0201_Definite%20Purpose%20Contactors_DGT.pdf)
- [NBF-32422 box, with its steel back plate NBX-32924, Bud](https://www.budind.com/product/nema-ip-rated-boxes/nbf-series-fiberglass-enclosure/nbf-32422/)
- [PLC-RSC-24DC/21 product page, DigiKey](https://www.digikey.ca/en/products/detail/phoenix-contact/2966171/349700)
- [TI-SG104 page, TRENDnet](https://www.trendnet.com/products/industrial-poe-splitter/TI-SG104)
- [STEP-UPS 46WH data sheet, Phoenix Contact](https://media.digikey.com/pdf/Data%20Sheets/Phoenix%20Contact%20PDFs/1081430.pdf)
- [CBMC E4 product page, DigiKey](https://www.digikey.ca/en/products/detail/phoenix-contact/2906031/7558644)
- [MC 1,5/5-ST-3,81 plug data sheet, Phoenix Contact, on Octopart](https://datasheet.octopart.com/1803604-Phoenix-Contact-datasheet-23713069.pdf)

The data sheets for the parts in the “Checked” column, the display and the ABB catalogue were checked directly, except where a row says otherwise. The rest were read as search results and product-page extracts.
