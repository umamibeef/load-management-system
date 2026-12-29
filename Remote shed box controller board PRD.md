# Remote shed box controller board: PRD

Dec 29, 2026 · @Michel Kakulphimp

## The board

The remote shed box controller is a small 24 V board that runs one remote shed box. It listens to the base station on the CAN trunk and switches up to four household circuits, each through its own interface relay and contactor. It reads each contactor’s feedback contact and the door buttons, and it drives the display on the lid. It sits entirely on the 24 V Class 2 side of the box.

| On the board | Stays off the board |
| --- | --- |
| ESP32-S3 module, CAN transceiver, power supply | ABB contactors and their coil circuits |
| Four fail-safe 24 V outputs, one per interface relay | Phoenix PLC-RSC-24DC/21 interface relays |
| Eight isolated inputs | Coil tap fuses and the ABB override switches |
| I2C port for the lid display | The 20 x 4 display and the door buttons |
| USB-C for programming | Anything at line voltage |

The same board serves every remote box. A box can hold one to four circuits of any size in the range below, because the contactors are the only parts that change.

## Safety principles

Safety outranks every other requirement in this document. Where a requirement conflicts with one of these principles, the principle wins.

1. The safe state is every contactor open. Loss of power, loss of the trunk, a reset, a firmware hang or any detected fault leads there.
2. No single component failure on the board can close a contactor or hold one closed. Each output passes through two switches in series: one per circuit under firmware command, and one shared master switch that only the heartbeat hardware can hold on.
3. The board never carries, switches or senses line voltage. The interface relays provide the isolation, and the feedback inputs are isolated on the board as a second barrier.
4. Power on the board is limited by a Class 2 supply, a fuse at the input and current-limited outputs. The board material is flame-rated.
5. Every part runs well inside its ratings: no more than 80 percent of rated operating voltage, and 60 percent of rated current and power. Clamped surges stay below every part’s absolute maximum.
6. Faults are visible. A mismatch between command and feedback, an output fault or a high box temperature is reported on CAN, shown on the display and lit on an LED.
7. The board cannot open a welded contactor, and it cannot open one whose interface relay contact has welded. Both show up as a contactor that stays closed when commanded open, and the board reports it when the feedback contact shows it. That contact is not guaranteed to follow a welded main contact. The breaker is the only remedy.
8. A nuisance trip is acceptable and a failure to open is not. When in doubt, the board opens.
9. The box is not a disconnect. The breaker remains the means of isolation for anyone working on a circuit, and the box is labelled to say so.
10. Forcing a circuit on is always a deliberate act by a person at the box. It overrides a shed command, but never a lost trunk or a detected fault. It is shown on the display and reported to the base station.
11. The design is reviewed for failure modes before layout, and the first boards are tested by inserting faults.

## Circuits it switches

The box switches ordinary household branch circuits: single-phase, 120 V or 240 V, from a 15 A breaker up to a 60 A breaker. The circuit current flows only through the contactor. The board never carries it; it drives the contactor’s coil through the interface relay, so the same board serves the whole range.

| Circuit | Typical breaker | Contactor | Coil voltage |
| --- | --- | --- | --- |
| 120 V, one hot switched, neutral passes through | 15 or 20 A | ABB ESB25..N, 25 A | 110 to 120 V |
| 240 V, both hots switched | 30 or 40 A | ABB ESB40..N, 40 A | 230 to 240 V |
| 240 V, both hots switched | 50 or 60 A | ABB ESB63..N, 63 A | 230 to 240 V |

One board handles up to four of these circuits in one box, in any mix. Each circuit has its own contactor, interface relay, coil fuse and override switch.

- The contactor’s coil is fed from the circuit it switches, so the coil voltage follows the circuit voltage.
- The currents are ABB’s general-use ratings. Motor loads are rated lower: 22 A for the ESB40 and 28 A for the ESB63 at 240 V single-phase.
- The ESB40 and ESB63 are both 54 mm wide and accept 16 to 4 AWG wire.
- The interface relay’s contact, which switches the coil, is rated 250 V AC and 6 A. That covers every coil in the table.
- Exact contactor part numbers, including the 120 V coil versions, are still to pick per box.
- ABB rates the ESB..N contactors for -25 to +55 C in operation. Confirm the same range for each exact part number picked.
- Three-phase circuits are out of scope.

## Goals and non-goals

**Goals**

1. Every contactor opens on any fault, loss of power, loss of communication or controller failure, and hardware enforces it.
2. One board controls one to four circuits, each independently.
3. All of the box’s 24 V electronics sit on one board, in no more than 100 mm of rail.
4. The box works unheated outdoors, mounted out of direct sun, with the air inside it from -25 to +55 C. The contactors set both limits. Every part on the board is rated wider, -40 to +85 C.
5. The board stays on the Class 2 side, so the box remains certifiable if a field evaluation is ever needed.
6. One board design and one firmware image serve every remote box, from a 120 V, 15 A circuit to a 240 V, 60 A one.
7. Each box can be operated and read locally: buttons on the door, status on the lid display. The display may stop working below -20 C; everything else keeps working.

**Non-goals**

- Switching or sensing line voltage on the board. The interface relays do that.
- Serving as a disconnect. The breaker isolates a circuit for anyone working on it.
- Control over Wi-Fi or any cloud service. The trunk is the only link the box depends on.
- Running the base station. That uses a different controller.
- A display or buttons on the board itself.
- An enclosure for the board.
- Isolated CAN. Every box shares the trunk’s 0 V.
- Measuring current or energy on the board itself. An optional add-in board does that through the expansion header.

## Use cases

| # | Situation | What the board does |
| --- | --- | --- |
| 1 | The grid fails and the base station sheds this circuit | Opens the contactor on command |
| 2 | The grid returns | Closes the contactor once permitted, and no sooner than 30 seconds after it opened |
| 3 | The trunk is unplugged or the base station stops | Opens the contactor after 3 seconds without a permit |
| 4 | The controller hangs | The heartbeat stops and hardware drops every output within 100 ms |
| 5 | The contactor welds shut, or someone uses the override switch | Reports the mismatch between command and feedback on CAN and the display |
| 6 | Someone at the box wants the circuit on or off | That circuit’s door button selects automatic, forced on or forced off; the display shows the mode |
| 7 | A new box is commissioned | Address set on the switch, trunk plugged in, LEDs show power, heartbeat and CAN |
| 8 | A board is replaced | Programmed at the bench from USB alone, then swapped on its pluggable terminals |

With more than one circuit on the board, every case above applies to each circuit separately. The base station commands circuits one by one.

## Requirements

“Must” means the board is not acceptable without it. “Should” means it is expected but can be traded. Items marked \[to confirm\] are my targets, not measured or looked-up values.

| ID | Requirement | Priority | How it is verified |
| --- | --- | --- | --- |
| R1 | Runs from the trunk’s 24 V DC. Operates from 10 to 28 V. Survives reversed polarity. Surges on the trunk are clamped on the board to below 48 V. | Must | Bench supply swept from 10 to 28 V with all outputs on. Leads reversed for one minute. Surge by analysis of the clamp. |
| R2 | Draws no more than 200 mA at 24 V with all four outputs on and the display lit \[to confirm\] | Should | Current measured at 24 V |
| R3 | One classic CAN port at 125 kbit/s, not isolated, referenced to trunk 0 V. Survives 24 V shorted onto either CAN line. 120 ohm termination fitted by jumper. | Must | Error-free traffic with the base station over the full trunk. 24 V applied to each CAN line for one minute, then traffic resumes. |
| R4 | Four independent 24 V high-side outputs, each current limited, each driving one Phoenix interface relay coil (9 mA typical). A fault on one output does not disturb the others. | Must | Each relay pulls in across R1’s range down to the relay’s own 18.5 V minimum. Each output shorted to 0 V in turn: its current limits, the fault is reported, the other three stay on, and it recovers. |
| R5 | An output is on only while firmware toggles a heartbeat pin. All four drop within 100 ms of the toggling stopping, whether the pin sticks high or low. They are off during reset, boot and programming. | Must | Test firmware holds the pin high, then low; drop-out time measured on a scope. Outputs watched through reset, boot and a firmware upload. |
| R6 | No single component failure can turn an output on or keep it on. Each output passes through a channel switch and a shared master switch in series, and the master switch is held on by the heartbeat hardware alone. | Must | On a test board, each switch is shorted in turn; the outputs still drop when the command or the heartbeat is removed. Failure mode review of the schematic. |
| R7 | The firmware can read back the master rail and each output’s own fault status. It tests the master switch at start-up and whenever all outputs have been off for a while, at most once a day. | Must | With the heartbeat stopped the master rail reads off. A shorted master switch is reported at start-up, and by the periodic test without a restart. Each output faulted in turn is named correctly. |
| R8 | Eight isolated inputs for dry contacts, wetted from the board’s 24 V with at least 5 mA whenever J1 is at 20 V or more, with about 10 ms of hardware filtering. IN1 to IN4 are the contactor feedbacks, from normally closed auxiliary contacts. IN5 to IN8 are the door buttons, one per circuit. | Must | Each contact closed and opened across R1’s range. Wetting current measured. |
| R9 | I2C port at 3.3 V for the 20 x 4 display on the lid, cable up to 0.5 m, 100 kHz | Must | Display runs for 24 hours on a 0.5 m cable with no corrupted characters |
| R10 | Node address set by a 4-position switch | Should | All 16 settings read correctly |
| R11 | USB-C for programming and logs, with BOOT and RESET buttons. The board can be programmed from USB alone, without 24 V. USB and trunk power can be connected at the same time. | Must | Firmware uploaded with only USB connected, then with both. No current flows back into the USB port or the trunk. |
| R12 | LEDs for power, heartbeat, CAN activity, each output and each input, plus one RGB status LED that sums up the state of the box | Should | Visual check, with each RGB state forced in turn |
| R13 | Every part rated -40 to +85 C or wider. An on-board temperature sensor reports box temperature. | Must | Parts list reviewed line by line against data sheets. A soak in a household freezer as a practical check. |
| R14 | Every part used at no more than 80 percent of its rated operating voltage and 60 percent of its rated current and power. Surge clamps are exempt from the voltage figure. | Should | Parts list reviewed against the schematic’s worst case |
| R15 | Open board on a DIN-rail carrier, no enclosure. No more than 100 mm along the rail. | Must | Fitted on the rail in the box, and checked in the box model |
| R16 | Field wiring on pluggable screw terminals that accept 22 to 16 AWG | Must | Both wire sizes terminated and pull-tested by hand |
| R17 | No continuous voltage above 36 V anywhere on the board. Surges are limited by R1. | Must | Schematic review |
| R18 | Works with Wi-Fi and Bluetooth switched off | Must | Full verification run with the radio disabled |
| R19 | The board and firmware are identical in every remote box; only the address and the number of circuits fitted differ | Must | Two boards swapped between boxes with only the address changed |
| R20 | Works on a trunk up to 150 m long with up to 4 remote boxes, on 14 AWG power conductors. At least 20 V at J1 of the farthest box. | Must | Voltage drop by calculation. On the bench, 4 boards at full load through a resistance equal to 150 m of 14 AWG, with the supply at 22.8 V. CAN traffic error-free over 150 m of the actual cable. |
| R21 | Repairable with ordinary soldering tools. Parts are surface-mount to keep the board compact, except connectors, which are through-hole for strength, and parts with no smaller surface-mount version. Every connection that must be soldered is visible at the part’s edge, the pin pitch is 0.95 mm or more, and nothing is smaller than 1206 or SOT-23. No chip sockets. Terminals and the fuse unplug. No ribbon cables anywhere in the box. | Must | Parts list review. On a test board, replace the processor module, one chip and one output transistor without damaging the board. |

## Trunk length and voltage

**Supported: up to 150 m of trunk with up to 4 remote boxes, on 14 AWG power conductors.** Other combinations are supported up to the lengths in the table.

The trunk must deliver at least 20 V at J1 of the farthest box. The interface relays need 18.5 V, the board’s input diode takes about 0.5 V, and 1 V is margin.

The table gives the longest one-way trunk that meets this in the worst case: the supply 5 percent low at 22.8 V, every box at the far end, every box drawing R2’s full 4.8 W, and the copper at 50 C. Lengths are calculated and rounded down to 5 m.

| Boxes on the trunk | 18 AWG | 16 AWG | 14 AWG | 12 AWG |
| --- | --- | --- | --- | --- |
| 2 | 120 m | 195 m | 315 m | 500 m |
| 4 | 60 m | 95 m | 155 m | 250 m |
| 8 | 30 m | 45 m | 75 m | 125 m |

- The gauge is that of the +24 V and 0 V conductors. The base station’s own load is not on the trunk.
- The 14 AWG trunk does not land on the board. The box plugs in through its M12 receptacle, and only that receptacle’s short leads reach J1, carrying about 0.25 A. M12 plugs of this type usually take 20 to 24 AWG, so each box needs a tee or junction where a thin drop cable leaves the 14 AWG trunk.
- If a run is too long for the table, use heavier wire or feed the 24 V from a point nearer the middle of the trunk.

## Safety and certification constraints

The board stays certifiable by never touching line voltage. The Phoenix interface relays are the only link between the two sides.

- **Class 2 only:** Every net on the board is fed from the trunk’s 24 V Class 2 supply. Ontario’s safety authority states that equipment on the load side of an approved Class 2 supply needs no approval of its own. Technical Safety BC’s position is still unconfirmed.
- **Isolation:** The PLC-RSC-24DC/21 is tested at 4 kV between coil and contact. The board only ever drives its 24 V coil.
- **Feedback inputs:** The contactor feedback wires run through the line-voltage compartment. Keep the terminal, resistor and optocoupler input of IN1 to IN4 at least 5 mm from all other copper, and use line-rated insulation on those wires. The 5 mm is my design target, not a code figure.
- **Markings on the silkscreen:** Board name and revision, “24 V DC Class 2”, maximum current, the fuse’s type and rating beside it, and every terminal’s name.
- **Board material:** Order FR-4 rated UL 94 V-0 with the fabricator’s UL mark on the board. A field evaluator is likely to look for it; this is from memory, not from the evaluation code.

## Required behaviours

These set what the circuit has to make possible; the firmware itself is a separate piece of work.

1. **Start-up:** Every output stays off until a self-test passes, the control loop is running, the heartbeat is toggling, and a valid permit message has arrived from the base station. The self-test confirms that the master rail is off before the heartbeat starts.
2. **Permit timeout:** The base station broadcasts a permit once a second, with a separate flag for each circuit. After 3 seconds without one, the firmware drops every output. This includes circuits that are forced on. A circuit that has opened waits at least 30 seconds before closing again.
3. **Heartbeat:** The control loop toggles the heartbeat pin on every pass, once every 1 ms, only after its own health checks pass. A stall of more than about 20 ms can drop the outputs, so nothing slow, such as the display or a flash write, may hold up this loop. It must not come from a free-running timer or PWM channel.
4. **Feedback check:** The firmware compares each feedback input with its command for that circuit. The feedback contact is normally closed, so the input is on when the contactor is open. Input off while commanded open means a welded contactor, a welded interface relay, the override switch in use, or a broken feedback wire. Input on while commanded closed means the contactor did not pull in, usually a lost coil supply. Both are reported on CAN and the display.
5. **Buttons:** IN5 to IN8 are one button each for circuits 1 to 4. A tap switches between automatic and forced off, and returns a forced-on circuit to automatic. Holding for 3 seconds forces the circuit on. Forced on overrides a shed command, but still needs a permit message from the base station within the last 3 seconds. A forced-on mode can time out back to automatic, and ends at a restart. Forced off is remembered through a restart.
6. **Address:** The node address is read from the switch at start-up.
7. **Temperature:** The box temperature is reported on CAN, with warning thresholds at or inside the contactors’ limits of -25 and +55 C.
8. **Display:** A blank, missing or faulty display, or a stuck display bus, never delays or changes the switching of a circuit. The display recovers by itself when it warms up.
9. **RGB status LED:** Flashing red is a fault, slow-flashing blue is no permit from the base station, steady yellow is a circuit forced on or off, and steady green is all circuits in automatic with no fault. The first that applies wins. Off means no power or no running firmware. The flashing makes the states readable without telling the colours apart. J7 can carry a second LED to the door.
10. **Master switch test:** With every output commanded off, the firmware stops the heartbeat, confirms the master rail drops within 100 ms, then resumes. It leaves the pin high on one test and low on the next. If it does not drop, the firmware reports the fault and keeps every output off. The time since the last passed test is reported on CAN.
11. **Resets:** The task watchdog and brown-out detector are enabled, and the reset reason is reported after every restart.

## Risks

| Risk | Effect | How it is contained |
| --- | --- | --- |
| The watchdog’s timing values are wrong | Nuisance drop-outs, or an output that stays on after a hang | Calculate the worst case before layout, test both stuck states on the first board, check across part tolerances |
| The trunk voltage at the far box falls below the relay’s 18.5 V | The contactor drops under load | Size the wire from the trunk length table. The firmware reports the master rail voltage and warns below 19.5 V. |
| A surge exceeds the output switch’s rating | Dead output | Choose the switch and the clamp together; see the open questions |
| The first boards have an error | Weeks lost to a second order | Order spares, bring up against the verification column, keep bought modules as the fallback |
| A field evaluator does not accept an unmarked board | Rework or a certified substitute | Keep the board Class 2 only, order boards with the fabricator’s UL mark, ask the evaluator early |
| A capacitor loses value in the cold | Unstable supply | Use ceramic capacitors where the values allow |
| A chosen part is out of stock at the assembler | Delay or a late substitution | Name an alternate for every active part before layout |

One board controls up to four circuits, so a board failure opens all four at once. That is the safe direction, and it takes four circuits down together.

## Milestones

No dates are set yet. Each step is a gate: the next one starts when it passes.

1. This PRD agreed, with every open question below answered or accepted.
2. Schematic complete, with the watchdog’s worst-case timing checked.
3. Failure mode review of the schematic against the safety principles.
4. Layout complete and reviewed against the carrier drawing and the feedback input clearance.
5. Prototype boards ordered, with spares.
6. Bench bring-up: every row of the requirements table verified, including the fault-insertion tests.
7. One board fitted in one indoor box and run on a real circuit.
8. Boards fitted in the remaining boxes.

## Open questions

- [x] **Output switches against the surge clamp:** R1 is narrowed to 28 V. An SMBJ28CA suppressor clamps at 45.4 V at its 13.3 A peak rating. The output transistors, input diode and 3.3 V converter are all rated 65 V or more, so the margin is wide.
- [x] **Master switch and four channels:** Five MJD32C transistors, one as the master and one per channel, each channel with its own current limit. These replace the protected switch chips chosen earlier, which came in packages that are hard to replace by hand.
- [x] **Feedback contact:** Use the normally closed contact of ABB’s EH04-11N add-on block, so a broken wire shows as a fault. ABB’s catalogue lists it for every ESB..N contactor from ESB16 to ESB100, with a minimum load of 17 V and 5 mA, which R8 meets. ABB’s catalogue does not call it a mirror contact, so weld detection is treated as likely but not guaranteed. No safety function depends on it, because the board cannot open a welded contactor in any case.
- [x] **Derating rule:** 80 percent for operating voltage, 60 percent for current and power.
- [x] **Lowest trunk voltage:** At least 20 V at the farthest box, with worst-case wire lengths in the trunk length and voltage section. The headline figure is 150 m with 4 boxes on 14 AWG.
- [x] **Box layout for four circuits:** Tracked outside this PRD, because it does not hold up the board. It must include a heat check, and ABB’s spacers between adjacent contactors that stay on for over an hour above 40 C.
- [x] **Display supply and logic levels:** The Newhaven NHD-0420AZ-FSW-GBW-33V3 runs on 3.3 V and has an ordinary 2.54 mm pin row, so there is no ribbon and no level shifter. A small adapter board solders to its pins and turns its parallel interface into I2C.
- [x] **Display temperature rating:** The display is an LCD, not an OLED. The 20 x 4 LCDs checked are rated to operate from -20 to +70 C and to be stored from -30 to +80 C, so they fall 5 C short of the box’s -25 C. Accepted: the display may be slow, unreadable or blank below -20 C. Chosen: Newhaven NHD-0420AZ-FSW-GBW-33V3.
- [x] **Door buttons:** Four buttons, one per circuit. Tap for automatic or forced off, hold 3 seconds for forced on.
- [x] **Address switch or stored address:** The switch stays.
- [x] **RS-485 footprint:** Left out.
- [ ] **Input clearance:** The 5 mm rule for IN1 to IN4 cannot be met at J3 itself, where 3.81 mm terminals leave only about 2 mm between neighbouring pads. Decide whether to leave empty positions between them or to apply the rule only between the inputs and the rest of the board.
- [x] **Carrier dimensions:** The carrier is Phoenix Contact 1310939, UM-PRO-KIT-B108-L80-7035. Phoenix’s catalogue gives 83.8 mm along the rail, which meets R15, 127.8 mm across it and 39.45 mm deep. Its ordering example puts the board at 107.5 mm wide in the 108 mm profile. The profile is 16.2 mm shorter than the board, and the kit is listed with 6500 mm² of board surface, so the usable area is taken as 63.8 x 101.9 mm: 8.1 mm lost at each end and 2.8 mm along each long edge. The split is worked out from those figures, not read off a drawing. The single-circuit box, the Bud NBF-32218, is about 280 x 178 x 148 mm inside, which leaves about 25 mm above and below a centred carrier.

## Proposed design

The sections from here down describe one design that meets the requirements. They are a starting point for schematic capture, not requirements. Where a design detail and a requirement disagree, the requirement wins.

## Block diagram

![Diagram: One board links the trunk to the relays, inputs and display (controller board · 10 blocks)](images/chart-e5600c7e5c6c20e3.png)

+ J1 Trunk · +24 V and 0 V · CAN high and low
+ Input protection · Fuse, diode, clamp
+ 3.3 V converter
+ CAN transceiver
+ ESP32-S3 module · No-PSRAM variant, rated -40 to 85 C
+ Heartbeat detector · Holds the master switch on
+ Master switch and 4 output switches, J2 (highlighted) · 24 V to interface relays
+ 8 isolated inputs, J3 · 4 feedback, 4 buttons
+ Display port, J4 · 3.3 V I2C to the lid display
+ USB-C, J5 · Programming and logs
+ J1 Trunk → Input protection
+ Input protection → 3.3 V converter
+ 3.3 V converter → ESP32-S3 module
+ J1 Trunk ↔ CAN transceiver
+ CAN transceiver ↔ ESP32-S3 module
+ ESP32-S3 module → Heartbeat detector
+ Heartbeat detector → 4 output switches, J2
+ ESP32-S3 module → 4 output switches, J2
+ 8 isolated inputs, J3 → ESP32-S3 module
+ ESP32-S3 module ↔ Display port, J4
+ ESP32-S3 module ↔ USB-C, J5

Power and CAN arrive on J1. The four output switches, shown highlighted, close only when the controller commands them and the heartbeat detector (the watchdog chip) holds the master switch on. The diagram shows the outputs as one block and does not draw the master switch separately. The picture is out of date in two places. It shows an I2C level shifter and 5 V display supply, but J4 is now a direct 3.3 V port. It also shows separate 5 V and 3.3 V regulators, but there is now one 3.3 V converter.

## Connectors and pinouts

J1 follows the M12 receptacle’s pin numbers, so its five leads land in order.

| Connector | Type | Pin | Signal |
| --- | --- | --- | --- |
| J1 Trunk | 5-position pluggable terminal | 1 | Drain: parked, not connected on the board |
|  |  | 2 | +24 V |
|  |  | 3 | 0 V |
|  |  | 4 | CAN high |
|  |  | 5 | CAN low |
| J2 Outputs | 5-position pluggable terminal | 1 to 4 | OUT1 to OUT4, each to one interface relay’s A1 |
|  |  | 5 | 0 V, common to every interface relay’s A2 |
| J3 Inputs | 9-position pluggable terminal | 1 | +24 V wetting supply, through a resettable fuse |
|  |  | 2 to 5 | IN1 to IN4, contactor feedback for circuits 1 to 4 |
|  |  | 6 to 9 | IN5 to IN8, door buttons |
| J4 Display | 6-position locking header | 1 | +3.3 V, through a resettable fuse |
|  |  | 2 | 0 V |
|  |  | 3 | SDA |
|  |  | 4 | SCL |
|  |  | 5 and 6 | Not used. The 6-way size keeps it from being swapped with J7. |
| J5 USB | USB-C receptacle |  | Programming and logs |
| J7 Door LED | 4-position header | 1 to 4 | Red, green, blue, 0 V. Optional. |

Each contact wires between J3 pin 1 and its input. The shield’s drain lead is grounded at the base station only, so J1 pin 1 is just a safe place to park it.

J1, J2 and J3 are 3.81 mm terminals. J1 and J2 are the same size, so fit Phoenix coding pins to stop their plugs being swapped.

## Circuit blocks and candidate parts

The full parts list, with alternates and what is still unchecked, is in `parts.csv`.

Ratings in the “Checked” column come from the maker’s page or data sheet, linked under Sources. Everything else is a starting suggestion to check in the data sheet before it goes in the schematic.

| Block | Approach | Candidate | Checked |
| --- | --- | --- | --- |
| Controller | Module soldered directly to the board by its 1.27 mm edge pads. Espressif says the pad underneath need not be soldered, so leave it open to keep the module removable | [ESP32-S3-WROOM-1-N8](https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf) | Variants without PSRAM are rated -40 to 85 C. The R8 and R16V variants are only rated to 65 C, so avoid them. |
| CAN | 3.3 V transceiver, SOIC-8. Its standby pin is tied low. | [TI TCAN3414DR](https://www.ti.com/lit/ds/symlink/tcan3414.pdf) | 3.0 to 3.6 V supply, bus pins rated +/-58 V |
| 3.3 V supply | The only regulator on the board. A switching converter makes 3.3 V straight from the trunk or from USB. 33 uH coil (SMNR5040-330MT), 2.2 uF 100 V input and two 22 uF output capacitors, 31.6 k and 10 k 1 percent feedback resistors. | [TI LMR51606XFDBVR](https://www.ti.com/lit/ds/symlink/lmr51606.pdf), SOT-23-6 | 4 to 65 V in, 70 V absolute maximum, 0.6 A, junction -40 to 150 C |
| 3.3 V over-voltage clamp | An SMF5.0A across the 3.3 V rail. If the converter fails shorted, it holds the rail down until the trunk fuse blows. Without it, 24 V would reach the processor and watchdog. | SMF5.0A, SOD-123FL | Starts to conduct at 6.4 V, so the board may still be damaged. It is there to protect R6. Test this fault on a spare board. |
| Input protection | Fuse in a holder, suppressor across the input, then a series Schottky diode for reverse polarity and a 63 V bulk capacitor | Littelfuse 0154001.DRT 1 A slow fuse and holder, SMBJ28CA, SS110 | SMBJ28CA: 28 V standoff, 45.4 V clamp at 13.3 A, works in both directions. SS110: 100 V, 1 A. Both are surface-mount with two large end pads. |
| Master switch | One PNP transistor feeding all four channels, turned on only by the watchdog chip through an MMBT5551 | MJD32CT4G | 100 V, 3 A, -65 to 150 C, DPAK |
| Output switches | Per channel: a PNP transistor, a 22 ohm sense resistor and an MMBT5401 that limit the current, and an MMBT5551 driver. A 100 k and 10 k divider lets the firmware read each output’s voltage. | MJD32CT4G, MMBT5401, MMBT5551 | Simulated in `sim/output_stage.py`: a shorted output is held to 27 to 36 mA indefinitely. In a 55 C box that is about 0.8 W and a 120 C junction on the smallest pads, against a 150 C limit. Give each transistor a copper area on its tab to bring it inside R14. With 20 V at J1 the relay gets 19.1 V. |
| Load | Interface relay coil | [Phoenix PLC-RSC-24DC/21](https://www.phoenixcontact.com/product/2966171) | 9 mA typical at 24 V, input range 18.5 to 33.6 V, built-in freewheeling diode, 4 kV test voltage between coil and contact |
| Watchdog (heartbeat detector) | A retriggerable timer. Every heartbeat pulse restarts its countdown. If the pulses stop, its output goes off and stays off until they return. It responds to edges, so a pin stuck high or low both count as stopped. The chip holds two timers: both watch the heartbeat, and the first also holds the second in reset, so either one timing out turns the outputs off. A 10 k resistor holds the heartbeat pin low while the processor is in reset. | Nexperia 74HC123D in SOIC-16. Each timer has a 110 k 1 percent resistor and a 1 uF X7R capacitor, both 1206. No discharge diode is fitted: its leakage when hot would shorten the timing, and the 3.3 V rail should fall slowly enough not to need one. Check this on the first board. | Worst case from `sim/watchdog.py`: outputs off about 25 to 92 ms after the last pulse, including the switch. No single timing part can keep the outputs on. A failed chip could hold the master switch on, but the channel switches still turn off, and the master switch test finds it. |
| Inputs | One optocoupler per input, AC-input type so polarity does not matter. Series resistor of 3.3 k, which gives about 5.5 mA with 20 V at J1 and 8 mA at 28 V, 0.2 W. Use a 0.5 W part in 1210. Filter on the collector, pull-up to 3.3 V. | Lite-On LTV-354T-A, SOP-4 with 2.54 mm pitch | -55 to 110 C, AC input, 3.75 kV, per LCSC’s listing |
| Display port | 3.3 V I2C with pull-ups, protection array at the connector, resettable fuse on the 3.3 V pin | [Newhaven NHD-0420AZ-FSW-GBW-33V3](https://newhavendisplay.com/content/specs/NHD-0420AZ-FSW-GBW-33V3.pdf) | 3.0 to 3.5 V, 2.5 mA maximum plus a 20 mA typical backlight, 2.54 mm pins, -20 to +70 C operating, -30 to +80 C storage |
| Display adapter | Small board on the display’s pins: an MCP23008 drives the display in 4-bit mode and an MMBT3904 switches the backlight, with a trimmer for contrast. Four loose wires with crimped plugs run to J4. | Microchip MCP23008-E/SO, set to I2C address 0x21 | Same chip as the one on the main board, which is at 0x20 |
| Temperature | One-wire sensor on its own pin, away from the display bus | DS18B20Z+ | SOIC-8, -55 to 125 C |
| USB | Upright through-hole USB-C receptacle facing the lid, next to J1, 5.1 k resistors on both CC pins. A protection array sits beside the receptacle. USB and trunk power may be connected together: D3 (from the trunk) and D4 (from USB) feed the 3.3 V converter from whichever voltage is higher, so the trunk wins when both are present, and neither feeds back into the other. If D4 fails shorted, 24 V must pass a resettable fuse (1812L050/60) to reach the USB connector, where an SMF5.0A clamp holds it down until the fuse trips. Test this fault with a dummy load, not a computer. A 1 k resistor across the USB supply drains D4’s leakage. USB power never reaches the 24 V side, so the outputs cannot turn on from USB alone. Use a laptop on battery or a USB isolator when the trunk is connected, because USB ties the computer’s ground to the trunk’s 0 V. | TYPE-C 16PLC-H10.0 (LCSC C3151747), USBLC6-2SC6 | -40 to 85 C per LCSC’s listing. Check the pinout and footprint against its drawing. USB data is on GPIO19 and GPIO20 of the module. |
| Address | 4-position switch read through an I2C expander. An address that cannot be read keeps every output off. | Microchip MCP23008-E/SO, SOIC-18 | -40 to 125 C, 25 mA per pin |
| Status LED | Surface-mount 5 x 5 mm RGB LED, common cathode, about 3 mA per colour from its own pins, so a stuck display bus cannot freeze it. J7 repeats it for the door. | GL5050RGB01-A | -40 to 85 C. Green and blue have little headroom on 3.3 V, so check brightness on the bench. |
| Termination | 120 ohm across the CAN pair through a 2-pin jumper, next to J1 |  |  |
| CAN protection | Two-line surge protector at J1. Its 36 V standoff is above the trunk’s 28 V, so a trunk wire touching a CAN line does not make it conduct. | Nexperia PESD2CANFD36LT-QR, SOT-23 | 36 V standoff per LCSC’s listing. Check that its clamp voltage stays inside the CAN chip’s +/-58 V. |

**How the fail-safe works:** Each output passes through two switches in series. The master switch feeds all four channels and is enabled only while the watchdog chip sees heartbeat pulses. Each channel switch is enabled by its own command pin. A heartbeat pin stuck high or low gives no more edges, so the timer runs out, the master switch opens and every output drops. A channel switch that fails shorted is still cut off by the master switch. A master switch that fails shorted leaves each channel under command, and the firmware finds it at start-up by reading the master rail before the heartbeat starts. The heartbeat must be toggled by the control loop itself. A hardware PWM channel would keep running after a crash and defeat the purpose.

## GPIO allocation

This is a proposed allocation for the ESP32-S3-WROOM-1-N8. It avoids the four strapping pins (GPIO0, GPIO3, GPIO45, GPIO46), the USB pins and the console UART. Check it against the pin table in the Espressif data sheet when placing the symbol.

| Function | Pin | Direction | Note |
| --- | --- | --- | --- |
| CAN transmit | GPIO17 | Out | The CAN controller can be routed to any pin |
| CAN receive | GPIO18 | In |  |
| I2C data | GPIO8 | Both | Display and expander |
| I2C clock | GPIO9 | Out |  |
| Heartbeat | GPIO10 | Out | Feeds the watchdog chip; toggled by the control loop |
| OUT1 to OUT4 command | GPIO11, 12, 13, 14 | Out | Pull-down on each |
| Output voltage 1 to 4 | GPIO2, 4, 5, 6 | Analog in | Low while commanded on means a short or overload. High while commanded off means a shorted switch. |
| Master rail sense | GPIO1 | Analog in | Divider from the master rail, read at start-up and while running |
| IN1 to IN4 | GPIO7, 15, 16, 21 | In | Contactor feedback, low when the normally closed contact is closed, meaning the contactor is open |
| IN5 to IN8 | GPIO38, 39, 40, 41 | In | Door buttons |
| Temperature | GPIO42 | Both | One-wire |
| RGB status LED | GPIO37, 47, 48 | Out | Red, green, blue. The heartbeat and CAN LEDs are driven by hardware. |
| USB | GPIO19, GPIO20 |  | D- and D+ |
| BOOT button | GPIO0 | In | Strapping pin, pull-up |
| Console | GPIO43, GPIO44 |  | To test pads only |

GPIO39 to GPIO42 double as the module’s JTAG pins. They are free here because debugging runs over USB. The transceiver’s standby pin is tied low.

## Mechanical

The board has no enclosure. It snaps into an open DIN-rail carrier and sits on the level rail beside the interface relay.

- **Carrier:** Phoenix Contact 1310939, UM-PRO-KIT-B108-L80-7035, an open carrier that clips to the rail and holds a bare board. The same range’s 72 mm kit is listed at -40 to +105 C and UL 94 V0.
- **Board outline:** 107.5 x 80 mm, with the 80 mm along the rail, two layers. Parts stay inside the 63.8 x 101.9 mm usable area.
- **Terminals:** J1 (trunk) on the bottom edge, toward the M12 receptacle in the bottom wall. J2 (outputs) on the top edge, toward the interface relays’ coil terminals. J3 (inputs) and J4 (display) on the edge facing away from the contactors. With only about 25 mm above and below the carrier, use vertical headers so the plugs and wires point toward the lid, not at the box walls.
- **Antenna:** The radio is off, so antenna placement does not matter. Leave room around the module’s edge pads for a soldering iron.
- **Height:** No limit that matters. The interface relays already stand 101.5 mm off the mounting plate.

In a single-circuit box, the level rail carries the bond terminal, contactor, coil fuse, override switch, partition, interface relay, this board and one end bracket: about 190 of the 254 mm available in the Bud NBF-32218. A box with more circuits needs a longer rail and a larger enclosure, which is not laid out yet.

## Rough placement

![Rough placement of the parts on the 80 x 107.5 mm board, to scale](images/placement.png)

Drawn to scale by `layout/placement.py`, which also checks for overlaps. Everything fits, using about 61 percent of the usable area.

- Outputs, their transistors and the watchdog are grouped at the top, close to the interface relays’ wiring.
- The line-side wiring of the inputs stays on the right edge, with the isolators between it and the processor.
- All the power parts are in one rectangle in the bottom right corner, next to the trunk connector. Power runs right along the bottom row through the fuse, surge clamp and polarity diode, then left along the top row through the bulk capacitor, D3 and the 3.3 V converter. USB power joins from the left through its fuse and D4. The surge current stays in the corner, away from the processor.
- Everything except the connectors and the bulk capacitor is surface-mount, to keep the board compact. The surface-mount version of the capacitor takes more board area.
- The usable area comes from Phoenix’s catalogue figures; see the carrier entry in the open questions.
- USB-C is directly below the processor, with its protection chip between the two. It is an upright socket facing the lid, so the cable plugs in from the front.
- Everything on the CAN lines is lined up behind the trunk connector: surge protection and the 120 ohm resistor with its jumper first, then the CAN chip.
- The layout borrows from two Adafruit open designs, the [Metro ESP32-S3](https://github.com/adafruit/Adafruit-Metro-ESP32-S3-PCB) and the [RP2040 CAN Bus Feather](https://github.com/adafruit/Adafruit-RP2040-CAN-Bus-Feather-PCB). Protection and termination sit right behind their connector, power parts follow the order the current flows, each regulator has its capacitors against it, and BOOT and RESET sit side by side. As on their boards, print a label at every terminal, button and light.

## Metering add-in board

Power metering is a separate, optional board. The controller carries only an expansion header for it, so a box without metering pays for one connector and nothing else. A controller with no add-in fitted reports no power figures and otherwise behaves the same.

**What the add-in does:** it measures current on up to six conductors and voltage on one, and gives the controller volts, amps, watts, power factor and energy per circuit. The controller reports them on CAN and shows them on the display. It also uses the current reading as a second check that an opened contactor has stopped carrying load.

**Safety position:** the add-in has no conductive connection to line voltage. Every input is the isolated 0.333 V output of a listed sensor, so safety principle 3 holds for it as well. A fault on the add-in must not be able to turn an output on or hold one on; it connects to the controller through the header only.

| Part | Candidate | Checked |
| --- | --- | --- |
| Metering chip | Analog Devices ADE7816 | Six current inputs and one voltage input, computes energy and RMS values itself, I2C or SPI, 3.3 V supply, -40 to 85 C per distributor listing, about US$7 in thousands |
| Current sensor | Continental Control Systems CTML-0350 | 0.333 V output, UL Listed to UL 2808, 600 V leads, about US$45 each |
| Current sensor, alternative | Magnelab SCT-0750-050 | 50 A, 0.333 V output, UL recognized, 600 V, about US$41 |
| Voltage sensor | Magnelab SPT-0375 | 0.333 V output, 115 V and 230 V versions, UL Recognized, about US$75 |

**Expansion header on the controller (J6):**

| Pin | Signal | Note |
| --- | --- | --- |
| 1 | 3.3 V | Current limited, for the add-in only |
| 2 | 0 V |  |
| 3 | SDA | GPIO8, shared with the display bus |
| 4 | SCL | GPIO9 |
| 5 | IRQ | GPIO35 \[to confirm free on the N8 module\] |
| 6 | RESET | GPIO36 \[to confirm\] |
| 7 | Not used |  |
| 8 | 0 V |  |

**Sensor connector on the add-in:** one pluggable terminal with seven two-wire inputs, six current and one voltage. Each input has a series resistor, a clamp and a resistor-capacitor filter.

**Open points:**

- One voltage input gives exact power for 240 V circuits. A 120 V circuit is computed from half the hot-to-hot voltage. Two ATM90E32AS chips would measure both legs; that part’s temperature rating and price are not checked.
- The ADE7816’s I2C address has to be checked against the display’s.
- How the add-in mounts: stacked above the controller on standoffs, or on its own length of carrier. Stacking keeps the rail length inside R15 but needs the depth to the cover checked.
- Where the voltage sensor mounts in the line-voltage compartment, and its fused tap. It has flying leads and no rail mount.
- Filter and clamp values, taken from the chip maker’s reference design.

## First steps in KiCad

1. Create the project with one hierarchical sheet per block: power, controller, CAN, output and heartbeat, inputs, display and USB.
2. Pull symbols and footprints for the checked parts, and confirm each “not looked up” part against its data sheet as it is placed.
3. Check the watchdog’s worst-case timing. Done: see `sim/watchdog.py`. Run it again if a timing value changes, and measure the time on the first board.
4. Set net classes for 24 V, the CAN pair and the feedback input clearance before routing.
5. Draw the outline and terminal positions from the carrier drawing, then place the processor module with room for an iron at its edge pads.
6. Run the electrical and design rule checks, then export fabrication files with a parts list and placement file for assembly.

## Sources

- [ESP32-S3-WROOM-1 data sheet, Espressif](https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf)
- [Electronics housings catalogue, Phoenix Contact](https://www.phoenixcontact.com/assets/be97e48b-d02b-4c50-879f-c680183873b5/epaper/1803327_EN_Elektronikgehaeuse_.pdf), pages 163 and 167
- [MJD32C data sheet, onsemi](https://www.onsemi.com/pdf/datasheet/mjd31-d.pdf)
- [Littelfuse 154 series fuse block](https://www.littelfuse.com/en/products/fuses-overcurrent-protection/fuse-holders-fuse-blocks-accessories/fuse-blocks/pcb-mount-fuse-blocks/154)
- [CD74HC123 data sheet, Texas Instruments](https://www.ti.com/lit/ds/symlink/cd74hc123.pdf), used for the timing formula and spread
- [NHD-0420AZ-FSW-GBW-33V3 data sheet, Newhaven](https://newhavendisplay.com/content/specs/NHD-0420AZ-FSW-GBW-33V3.pdf)
- [ESB..N installation contactor catalogue, ABB](https://new.abb.com/docs/librariesprovider22/default-document-library/2cdc103051c0201_en_i_catalog_installation_contactors.pdf?sfvrsn=9dc5c60a_0)
- [PLC-RSC-24DC/21 product page, Phoenix Contact](https://www.phoenixcontact.com/product/2966171)
- [UM-PRO extruded profile housings, Phoenix Contact](https://www.phoenixcontact.com/en-us/products/electronics-housings/um-pro-extruded-profile-housings)
- [DeviceNet M12 receptacle data sheet, Lumberg](https://www.mouser.com/datasheet/2/46/DN0936DMC151-1314797.pdf)

The data sheets for the parts in the “Checked” column, the display and the ABB catalogue were checked directly, except where a row says otherwise. The rest were read as search results and product-page extracts.
