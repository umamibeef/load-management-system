# Load Shedder remote unit, control board: PRD

Dec 29, 2026 · @Michel Kakulphimp

## The board

The control board is a small 24 V board that runs one remote unit of the Load Shedder. It listens to the base unit on the CAN trunk and switches up to four household circuits, each through its own interface relay and contactor. It reads each contactor’s feedback contact and the door buttons, and it drives the display on the lid. It sits entirely on the 24 V Class 2 side of the box.

| On the board | Stays off the board |
| --- | --- |
| ESP32-S3 module, CAN transceiver, power supply | ABB contactors and their coil circuits |
| Four fail-safe 24 V outputs, one per interface relay | Phoenix PLC-RSC-24DC/21 interface relays |
| Eight isolated inputs | Coil tap fuses and the ABB override switches |
| I2C port for the lid display | The 20 x 4 display and the door buttons |
| USB-C for programming | Anything at line voltage |

The same board serves every remote unit. A box can hold one to four circuits of any size in the range below, because the contactors are the only parts that change.

## Names

Every name goes from the system, to the unit, to the board. Each thing has one name, used the same way on the boards, in the drawings and in the firmware.

| Name | What it is | Short code |
| --- | --- | --- |
| Load Shedder | The whole system | LS |
| Base unit | The one box that decides what to shed and powers the trunk | LS-BU |
| Remote unit 1, 2, 3... | A box with four channels, so it can switch up to four circuits. The base unit gives it its number, and a person can give it a name. | LS-RU |
| Control board | The board in this document, one in each remote unit | LS-RU-CTRL |
| Display board | The small board behind the lid display | LS-RU-DISP |
| Metering board 1 to 4 | The optional power metering board, one per channel, with the same number | LS-RU-METER |
| Metering case | The Phoenix Contact BC 17,8 rail housing that holds one metering board |  |
| Metering link | The cable from J6 to the first metering case, and the connector in the rail that joins the cases to each other. Labelled LINK |  |
| Trunk | The cable that carries 24 V and CAN from the base unit to the remote units |  |
| Channel 1 to 4 | The part of the control board that switches one circuit. Channel 1 is plug CHANNEL 1 (output OUT1 and contactor feedback IN1) and button B1 (IN5). |  |
| Circuit 1 to 4 | The household circuit that the channel with the same number switches |  |

- “Box” means only the enclosure.
- Order codes and files use the short code and the revision, for example `LS-RU-CTRL rev A`. Serial numbers add three digits: `LS-RU-CTRL-A-001`.

## Safety principles

Safety outranks every other requirement in this document. Where a requirement conflicts with one of these principles, the principle wins.

1. The safe state is every contactor open. Loss of power, loss of the trunk, a reset, a firmware hang or any detected fault leads there.
2. No single component failure on the board can close a contactor or hold one closed. Each output passes through two switches in series: one per circuit under firmware command, and one shared master switch that only the heartbeat hardware can hold on.
3. The board never carries, switches or senses line voltage. The interface relays isolate the outputs, and the contactors’ auxiliary contacts isolate the feedback wiring. The optocouplers on the board protect the processor from wiring faults. They are not a second barrier to line voltage, because the feedback contacts are fed from the board’s own 24 V.
4. Power on the board is limited by a Class 2 supply, a fuse at the input and current-limited outputs. The board material is flame-rated.
5. Every part runs well inside its ratings: no more than 80 percent of rated operating voltage, and 60 percent of rated current and power. Clamped surges stay below every part’s absolute maximum.
6. Faults are visible. A mismatch between command and feedback, an output fault or a high box temperature is reported on CAN, shown on the display and lit on an LED.
7. The board cannot open a welded contactor, and it cannot open one whose interface relay contact has welded. Both show up as a contactor that stays closed when commanded open, and the board reports it when the feedback contact shows it. That contact is not guaranteed to follow a welded main contact. The breaker is the only remedy.
8. A nuisance trip is acceptable and a failure to open is not. When in doubt, the board opens.
9. The box is not a disconnect. The breaker remains the means of isolation for anyone working on a circuit, and the box is labelled to say so.
10. Forcing a circuit on is always a deliberate act by a person at the box. It overrides a shed command, but never a lost trunk or a detected fault. It is shown on the display and reported to the base unit.
11. The design is reviewed for failure modes before the tracks are drawn, and the first boards are tested by inserting faults.

## Circuits it switches

The box switches ordinary household branch circuits: single-phase, 120 V or 240 V, from a 15 A breaker up to a 60 A breaker. The circuit current flows only through the contactor. The board never carries it; it drives the contactor’s coil through the interface relay, so the same board serves the whole range.

| Circuit | Typical breaker | Contactor | Coil voltage |
| --- | --- | --- | --- |
| 120 V, one hot switched, neutral passes through | 15 or 20 A | ABB DP30C3P-1, 30 A | 110 to 120 V |
| 240 V, both hots switched | 30 or 40 A | ABB DP40C3P-2, 40 A | 230 to 240 V |
| 240 V, both hots switched | 50 or 60 A | ABB DP60C3P-2, 60 A | 230 to 240 V |
| 240 V range or dryer, both hots switched, neutral passes through | 30 to 60 A | DP40C3P-2 up to 40 A, DP60C3P-2 above | 230 to 240 V |

One board handles up to four of these circuits in one box, in any mix. Each circuit has its own contactor, interface relay, coil fuse and override switch.

- The contactor’s coil is fed from the circuit it switches, so the coil voltage follows the circuit voltage.
- These are definite-purpose contactors. The currents are ABB’s full-load motor ratings. For heating-type loads they are rated 40, 50 and 75 A.
- Every power terminal has two 0.250 inch push-on tabs as well as the main connection. The thin wire to the coil fuses pushes onto a tab, so it never shares a screw with the full-size wire. The DP60 lug takes one 14 to 2 AWG wire. All three have three poles, because ABB offers the feedback contact block only on 3- and 4-pole models. The middle pole is not used.
- The interface relay’s contact, which switches the coil, is rated 250 V AC and 6 A. That covers every coil in the table.
- The last digit of the part number is the coil: 1 is 120 V and 2 is 208 to 240 V.
- ABB rates them for -40 to +65 C and lists CSA certification. Schneider’s 8910DPA was ruled out because it is rated from 0 C.
- Three-phase circuits are out of scope.

## Goals and non-goals

**Goals**

1. Every contactor opens on any fault, loss of power, loss of communication or controller failure, and hardware enforces it.
2. One board controls one to four circuits, each independently.
3. All of the box’s 24 V electronics sit on one board, in no more than 100 mm of rail.
4. The box works unheated outdoors, mounted out of direct sun, with the air inside it from -25 to +55 C. The contactors are rated wider, -40 to +65 C. Every part on the board is rated wider, -40 to +85 C, except the pin headers at +80 C.
5. The board stays on the Class 2 side, so the box remains certifiable if a field evaluation is ever needed.
6. One board design and one firmware image serve every remote unit, from a 120 V, 15 A circuit to a 240 V, 60 A one.
7. Each box can be operated and read locally: buttons on the door, status on the lid display. The display may stop working below -20 C; everything else keeps working.

**Non-goals**

- Switching or sensing line voltage on the board. The interface relays do that.
- Serving as a disconnect. The breaker isolates a circuit for anyone working on it.
- Control over Wi-Fi or any cloud service. The trunk is the only link the box depends on.
- Running the base unit. That uses a different controller.
- A display or buttons on the board itself.
- An enclosure for the board.
- Isolated CAN. Every box shares the trunk’s GND.
- Measuring current or energy on the board itself. An optional metering board does that through its own header.

## Use cases

| # | Situation | What the board does |
| --- | --- | --- |
| 1 | The grid fails and the base unit sheds this circuit | Opens the contactor on command |
| 2 | The grid returns | Closes the contactor once permitted, and no sooner than 30 seconds after it opened |
| 3 | The trunk is unplugged or the base unit stops | Opens the contactor after 3 seconds without a permit |
| 4 | The control board hangs | The heartbeat stops and hardware drops every output within 100 ms |
| 5 | The contactor welds shut, or someone uses the override switch | Reports the mismatch between command and feedback on CAN and the display |
| 6 | Someone at the box wants the circuit on or off | That circuit’s door button selects automatic, forced on or forced off; the display shows the mode |
| 7 | A new box is commissioned | Trunk plugged in. The box announces itself, the base unit gives it a number, and a person confirms which box it is and names it. LEDs show power, CAN and the box’s state |
| 8 | The monthly test is due | On the base unit’s request, opens every circuit for about 30 seconds, tests the master switch and closes them again |
| 9 | A board is replaced | Programmed at the bench from USB alone, then swapped on its pluggable terminals |

With more than one circuit on the board, every case above applies to each circuit separately. The base unit commands circuits one by one.

## Requirements

“Must” means the board is not acceptable without it. “Should” means it is expected but can be traded. Items marked \[to confirm\] are my targets, not measured or looked-up values.

| ID | Requirement | Priority | How it is verified |
| --- | --- | --- | --- |
| R1 | Runs from the trunk’s 24 V DC. Operates from 10 to 28 V. Survives reversed polarity. Surges on the trunk are clamped on the board to below 48 V. | Must | Bench supply swept from 10 to 28 V with all outputs on. Leads reversed for one minute. Surge by analysis of the clamp. |
| R2 | Draws no more than 200 mA at 24 V with all four outputs on and the display lit \[to confirm\] | Should | Current measured at 24 V |
| R3 | One classic CAN port at 125 kbit/s, not isolated, referenced to trunk GND. Survives 24 V shorted onto either CAN line. 120 ohm termination fitted by jumper. | Must | Error-free traffic with the base unit over the full trunk. 24 V applied to each CAN line for one minute, then traffic resumes. |
| R4 | Four independent 24 V high-side outputs, each current limited, each driving one Phoenix interface relay coil (9 mA typical). A fault on one output does not disturb the others. | Must | Each relay pulls in across R1’s range down to the relay’s own 18.5 V minimum. Each output shorted to GND in turn: its current limits, the fault is reported, the other three stay on, and it recovers. |
| R5 | An output is on only while firmware toggles a heartbeat pin. All four drop within 100 ms of the toggling stopping, whether the pin sticks high or low. They are off during reset, boot and programming. | Must | Test firmware holds the pin high, then low; drop-out time measured on a scope. Outputs watched through reset, boot and a firmware upload. |
| R6 | No single component failure can turn an output on or keep it on. Each output passes through a channel switch and a shared master switch in series, and the master switch is held on by the heartbeat hardware alone. | Must | On a test board, each switch is shorted in turn. With the channel switch shorted, the output drops when the heartbeat stops. With the master switch shorted, it drops when the command is removed. Failure mode review of the schematic. |
| R7 | The firmware can read back the master rail and each output’s own fault status. It tests the master switch at start-up, when the base unit asks for it once a month, and whenever all outputs have been off for a while, at most once a day. | Must | With the heartbeat stopped the master rail reads off. A shorted master switch is reported at start-up, and by the periodic test without a restart. Each output faulted in turn is named correctly. |
| R8 | Eight isolated inputs for dry contacts, wetted from the board’s 24 V with at least 5 mA whenever J1 is at 20 V or more, with about 10 ms of hardware filtering. IN1 to IN4 are the contactor feedbacks, from normally closed auxiliary contacts. IN5 to IN8 are the door buttons, one per circuit. | Must | Each contact closed and opened across R1’s range. Wetting current measured. |
| R9 | I2C port at 3.3 V for the 20 x 4 display on the lid, cable up to 0.5 m, 100 kHz | Must | Display runs for 24 hours on a 0.5 m cable with no corrupted characters |
| R10 | No address to set. Each box announces its factory serial number on CAN, and the base unit gives it a number that it keeps. It finds its own channels from the contactor feedback contacts. No output turns on until a person has confirmed the box once. | Must | Three new boxes plugged in together all get different numbers, and keep them after a power cut. The channels found match the contactors fitted |
| R11 | USB-C for programming and logs, with BOOT and RESET buttons. The board can be programmed from USB alone, without 24 V. USB and trunk power can be connected at the same time. | Must | Firmware uploaded with only USB connected, then with both. No current flows back into the USB port or the trunk. |
| R12 | LEDs for power, CAN activity, each output and each input, plus one RGB status LED that sums up the state of the box | Should | Visual check, with each RGB state forced in turn |
| R13 | Every part rated -40 to +85 C or wider, except the pin headers, which are rated to +80 C. The processor’s built-in sensor gives an estimate of box temperature. | Must | Parts list reviewed line by line against data sheets. A soak in a household freezer as a practical check. Reported temperature compared with a thermometer in the box after an hour of running. |
| R14 | Every part used at no more than 80 percent of its rated operating voltage and 60 percent of its rated current and power. Surge clamps are exempt from the voltage figure. | Should | Parts list reviewed against the schematic’s worst case |
| R15 | Open board held on the DIN rail by two clips, no enclosure. No more than 100 mm along the rail. | Must | Fitted on the rail in the box, and checked in the box model |
| R16 | Field wiring on pluggable screw terminals that accept 22 to 16 AWG | Must | Both wire sizes terminated and pull-tested by hand |
| R17 | No continuous voltage above 36 V anywhere on the board. Surges are limited by R1. | Must | Schematic review |
| R18 | Works with Wi-Fi and Bluetooth switched off | Must | Full verification run with the radio disabled |
| R19 | The board and firmware are identical in every remote unit; the only thing set by hand is the termination jumper at the two ends of the trunk | Must | Two boards swapped between boxes, confirmed at the base unit, with nothing else changed |
| R20 | Works on a trunk up to 150 m long with up to 4 remote units, on 14 AWG power conductors. At least 20 V at J1 of the farthest box. | Must | Voltage drop by calculation. On the bench, 4 boards at full load through a resistance equal to 150 m of 14 AWG, with the supply at 22.8 V. CAN traffic error-free over 150 m of the actual cable. |
| R21 | Repairable with ordinary soldering tools. Parts are surface-mount to keep the board compact, except connectors, which are through-hole for strength, and parts with no smaller surface-mount version. Every connection that must be soldered is visible at the part’s edge, the pin pitch is 0.95 mm or more (0.85 mm on the USB socket), and nothing is smaller than 0805 or SOT-23. No chip sockets. Terminals and the fuse unplug. No ribbon cables anywhere in the box. | Must | Parts list review. On a test board, replace the processor module, one chip and one output transistor without damaging the board. |
| R22 | A person can name each box and each channel at the base unit, up to 20 characters each. The names show on the box’s display and in every report and alarm. | Must | Name changed at the base unit appears on the display. A replacement board takes over the old name |

## Trunk length and voltage

**Supported: up to 150 m of trunk with up to 4 remote units, on 14 AWG power conductors.** Other combinations are supported up to the lengths in the table.

The trunk must deliver at least 20 V at J1 of the farthest box. The interface relays need 18.5 V, the board’s input diode takes about 0.5 V, and 1 V is margin.

The table gives the longest one-way trunk that meets this in the worst case: the supply 5 percent low at 22.8 V, every box at the far end, every box drawing R2’s full 4.8 W, and the copper at 50 C. Lengths are calculated and rounded down to 5 m.

| Boxes on the trunk | 18 AWG | 16 AWG | 14 AWG | 12 AWG |
| --- | --- | --- | --- | --- |
| 2 | 120 m | 195 m | 315 m | 500 m |
| 4 | 60 m | 95 m | 155 m | 250 m |
| 8 | 30 m | 45 m | 75 m | 125 m |

- The gauge is that of the +24 V and GND conductors. The base unit’s own load is not on the trunk.
- The 14 AWG trunk does not land on the board. The box plugs in through its M12 receptacle, and only that receptacle’s short leads reach J1, carrying about 0.25 A. M12 plugs of this type usually take 20 to 24 AWG, so each box needs a tee or junction where a thin drop cable leaves the 14 AWG trunk.
- If a run is too long for the table, use heavier wire or feed the 24 V from a point nearer the middle of the trunk.

## Safety and certification constraints

The board stays certifiable by never touching line voltage. The two sides meet in only two places: the Phoenix interface relays, and the auxiliary contacts on the contactors.

- **Class 2 only:** Every net on the board is fed from the trunk’s 24 V Class 2 supply. Ontario’s safety authority states that equipment on the load side of an approved Class 2 supply needs no approval of its own. Technical Safety BC’s position is still unconfirmed.
- **Isolation:** The PLC-RSC-24DC/21 is tested at 4 kV between coil and contact. The board only ever drives its 24 V coil.
- **Feedback inputs:** The contactor feedback wires run through the line-voltage compartment, so use line-rated insulation on them and keep them away from the line conductors. If a line conductor did touch one, line voltage would reach the trunk. Bond the trunk’s GND to earth at the base unit so that such a fault trips the breaker; whether the supply chosen there allows this is still to check. On the board, keep the four feedback wires, from the channel plugs to their optocouplers, at least 5 mm from every other circuit, including any GND copper fill. The exceptions are their own 24 V supply, their own GND return, and the far side of each optocoupler, which is 4.3 mm away because of the part’s size. Inside a channel plug the pins are 3.81 mm apart, and COM sits between the feedback pin and the other two. The button wires never enter the line-voltage compartment, so the rule does not cover them. The 5 mm is my design target, not a code figure.
- **Markings on the silkscreen:** Board name and revision, “24 V DC Class 2”, maximum current, the fuse’s type and rating beside it, and every terminal’s name.
- **Board material:** Order FR-4 rated UL 94 V-0 with the fabricator’s UL mark on the board. A field evaluator is likely to look for it; this is from memory, not from the evaluation code.

## Required behaviours

These set what the circuit has to make possible; the firmware itself is a separate piece of work.

1. **Start-up:** Every output stays off until a self-test passes, the control loop is running, the heartbeat is toggling, and a valid permit message has arrived from the base unit. The self-test confirms that the master rail is off before the heartbeat starts.
2. **Permit timeout:** The base unit broadcasts a permit once a second, with a separate flag for each circuit. After 3 seconds without one, the firmware drops every output. This includes circuits that are forced on. A circuit that has opened waits at least 30 seconds before closing again.
3. **Heartbeat:** The control loop toggles the heartbeat pin on every pass, once every 1 ms, only after its own health checks pass. If an output or the master rail reads on when it should be off, the firmware stops the heartbeat and leaves it stopped until the board is restarted. A stall of more than about 20 ms can drop the outputs, so nothing slow, such as the display or a flash write, may hold up this loop. It must not come from a free-running timer or PWM channel.
4. **Feedback check:** The firmware compares each feedback input with its command for that circuit. The feedback contact is normally closed, so the input is on when the contactor is open. Input off while commanded open means a welded contactor, a welded interface relay, the override switch in use, or a broken feedback wire. Input on while commanded closed means the contactor did not pull in, usually a lost coil supply. Both are reported on CAN and the display.
5. **Buttons:** IN5 to IN8 are one button each for circuits 1 to 4. A tap switches between automatic and forced off, and returns a forced-on circuit to automatic. Holding for 3 seconds forces the circuit on. Forced on overrides a shed command, but still needs a permit message from the base unit within the last 3 seconds. A forced-on mode can time out back to automatic, and ends at a restart. Forced off is remembered through a restart. It is saved in the processor’s own flash. Erasing flash can stop the program long enough to drop every output, so the firmware erases spare space only at start-up, while the outputs are off. Saving a button press is then a short write of about 3 ms. If the saved setting cannot be read, every circuit starts forced off and the fault is reported.
6. **Numbers, names and channels:**
   - **Number:** A new box sends its ESP32 serial number on CAN, with part of that number as the message ID and a random delay, so several new boxes do not collide. The base unit answers with a free number. Both ends store it, and it never changes by itself.
   - **Which box is where:** The trunk is one shared cable, so the base unit cannot tell where a box is. A person confirms each new box once, by plugging boxes in one at a time or by pressing a button on the box. Outputs stay off until then.
   - **Name:** The base unit keeps the names and sends them to the box, which stores a copy for its display.
   - **Replacement:** The base unit reports one box missing and one new. A person confirms the swap, and the new board takes over the number and the names.
   - **Channels:** At power-up every output is off, so a fitted contactor’s feedback input is on. Those channels are in use. The list is shown and stored when the box is confirmed. Channels not on it are never switched on. At later starts, a stored channel that does not show up is a fault, and it stays on the list. A welded contactor or an override switch left on looks like a missing channel, so check the list at commissioning. The wiring check below has to pass before a channel is accepted.
7. **Temperature:** The box temperature is estimated from the processor’s built-in sensor and reported on CAN, with warning thresholds at or inside the box’s design limits of -25 and +55 C. The chip runs warmer than the air, so the difference is measured once on the bench and subtracted. This is a warning only, not a precise reading.
8. **Display:** A blank, missing or faulty display, or a stuck display bus, never delays or changes the switching of a circuit. The display recovers by itself when it warms up.
9. **RGB status LED:** Flashing red is a fault, slow-flashing blue is no permit from the base unit, steady yellow is a circuit forced on or off, and a brief green blink every 2 seconds is all circuits in automatic with no fault. The first that applies wins. Off, or green that does not blink, means the firmware is not running. The control loop drives it, so it also shows that the loop is alive.
10. **Master switch test:** With every output commanded off, the firmware stops the heartbeat, confirms the master rail drops within 100 ms, then resumes. It leaves the pin high on one test and low on the next. If it does not drop, the firmware reports the fault and keeps every output off. The time since the last passed test is reported on CAN. Once a month the base unit sends a test request. The board then opens every circuit, including any forced on, runs the test, and closes them again after the usual 30 second wait. The base unit chooses the time and tests one box at a time. A board that has gone 35 days without a passed test reports it as a fault, but keeps its circuits running.
11. **Resets:** The task watchdog and brown-out detector are enabled, and the reset reason is reported after every restart.
12. **Shorted output:** An output that reads as shorted for 1 second is switched off and reported. The firmware tries it again once a minute. The hardware limits the current on its own, so this only keeps the transistor cool.
13. **Wiring check:** When a box is confirmed, and again whenever someone asks for it, the firmware tests one channel at a time. A person starts it, because it turns each load on for a few seconds. A channel that fails is never switched on, and the display and the base unit say which test failed.
    - Command off: the feedback input must be on, and the output's sense pin must read low.
    - Command on: the feedback input must go off, the sense pin must read high, with no short, and neither may flicker.
    - With metering: turning on channel N must raise the amps on metering board N and on no other board, with positive watts. This finds swapped CHANNEL plugs, a wrong dial, a current sensor on the wrong circuit, and reversed sensors. It needs a load that is drawing current, so without one the display says that this part was not tested.

## Risks

| Risk | Effect | How it is contained |
| --- | --- | --- |
| The watchdog’s timing values are wrong | Nuisance drop-outs, or an output that stays on after a hang | The worst case is calculated in `sim/watchdog.py`. Test both stuck states on the first board and check across part tolerances. |
| The master switch fails shorted while a circuit is on for weeks | The board still opens on command, but a processor hang would no longer open that circuit | The master switch test finds it. The test needs every output off, so the base unit asks for one once a month, and a fault can go unnoticed for about that long at most. |
| The trunk voltage at the far box falls below the relay’s 18.5 V | The contactor drops under load | Size the wire from the trunk length table. The firmware reports the master rail voltage and warns below 19.0 V. |
| A surge exceeds the output switch’s rating | Dead output | The output transistors are rated 80 V and the clamp holds surges to 45.4 V |
| The first boards have an error | Weeks lost to a second order | Order spares, bring up against the verification column, keep bought modules as the fallback |
| A field evaluator does not accept an unmarked board | Rework or a certified substitute | Keep the board Class 2 only, order boards with the fabricator’s UL mark, ask the evaluator early |
| A capacitor loses value in the cold | Unstable supply | Use ceramic capacitors where the values allow |
| A chosen part is out of stock at the assembler | Delay or a late substitution | Name an alternate for every active part before ordering. The MCP23008 still needs one. |

One board controls up to four circuits, so a board failure opens all four at once. That is the safe direction, and it takes four circuits down together.

## Milestones

No dates are set yet. Each step is a gate: the next one starts when it passes. Step 2 is done. The failure review and the board layout with its tracks are done too. Nothing has been built or tested yet.

1. This PRD agreed, with every open question below answered or accepted.
2. Schematic complete, with the watchdog’s worst-case timing checked.
3. Failure mode review of the schematic against the safety principles. Done. The transistor circuits are in `sim/report.html`, and the watchdog chip, 3.3 V supply and processor are in the failure review section.
4. Layout complete and reviewed against the clip drawing and the feedback input clearance.
5. Prototype boards ordered, with spares.
6. Bench bring-up: every row of the requirements table verified, including the fault-insertion tests.
7. One board fitted in one indoor box and run on a real circuit.
8. Boards fitted in the remaining boxes.

## Open questions

- [x] **Output switches against the surge clamp:** R1 is narrowed to 28 V. An SMBJ28CA suppressor clamps at 45.4 V at its 13.3 A peak rating. The output transistors, input diode and 3.3 V converter are all rated 65 V or more, so the margin is wide.
- [x] **Master switch and four channels:** Five BCX53 transistors, one as the master and one per channel, each channel with its own current limit. These replace the protected switch chips chosen earlier, which came in packages that are hard to replace by hand.
- [ ] **Feedback contact:** Use the normally closed side of ABB’s CADP40-11 block, rated 600 V, so a broken wire shows as a fault. It fits the DP60: ABB’s [2020 catalogue](https://library.e.abb.com/public/790af83132a143be97b838939fa15958/1SXU100114C0201_Definite%20Purpose%20Contactors_DGT.pdf), its 2020 control catalogue and its 2011 brochure all list it for the DP20 to DP60 3- and 4-pole contactors. The documents that disagree are from 2007 and 2009. They list a CADP60-11 for this size, or none, and the later ones no longer mention that part. Some shops still describe the CADP40-11 as for 20 to 40 A only. Still to get from ABB: its size, and its minimum load, because R8 gives it only about 24 V and 5 mA and a contact made for heavier loads may not switch that reliably. ABB does not call it a mirror contact, so weld detection is likely but not guaranteed. No safety function depends on it.
- [x] **Derating rule:** 80 percent for operating voltage, 60 percent for current and power.
- [x] **Lowest trunk voltage:** At least 20 V at the farthest box, with worst-case wire lengths in the trunk length and voltage section. The headline figure is 150 m with 4 boxes on 14 AWG.
- [x] **Box layout for four circuits:** Tracked outside this PRD, because it does not hold up the board. It must include a heat check.
- [x] **Display supply and logic levels:** The Newhaven NHD-0420AZ-FSW-GBW-33V3 runs on 3.3 V and has an ordinary 2.54 mm pin row, so there is no ribbon and no level shifter. A small adapter board solders to its pins and turns its parallel interface into I2C.
- [x] **Display temperature rating:** The display is an LCD, not an OLED. The 20 x 4 LCDs checked are rated to operate from -20 to +70 C and to be stored from -30 to +80 C, so they fall 5 C short of the box’s -25 C. Accepted: the display may be slow, unreadable or blank below -20 C. Chosen: Newhaven NHD-0420AZ-FSW-GBW-33V3.
- [x] **Door buttons:** Four buttons, one per circuit. Tap for automatic or forced off, hold 3 seconds for forced on.
- [x] **Address switch or stored address:** Changed. No switch: the base unit gives each box a number, and the box stores it.
- [x] **RS-485 footprint:** Left out.
- [x] **Input clearance:** The 5 mm rule applies between the feedback wires and other circuits on the board, not between neighbouring pins of a plug. The exceptions are listed under safety and certification.
- [x] **Mounting:** Two DIN-rail clips screwed to the back of the board. The Phoenix carrier chosen earlier is no longer made, and it cost 8 mm of space at each side. The clips are Hammond 1427DINCLIP, sold as a pair with screws. Hammond’s drawing gives two holes 29.75 mm apart, a 10 mm wide clip, and 14 mm of height. It says only “plastic”, so check that they suit -25 to +55 C. The single-circuit box, the Bud NBF-32422, is about 326 x 226 x 135 mm inside, which leaves about 12 mm above the board and about 91 mm below it, where the metering board goes.

## Proposed design

The sections from here down describe one design that meets the requirements. They describe the schematic and board as they stand, and they are not requirements. Where a design detail and a requirement disagree, the requirement wins.

## Block diagram

```mermaid
flowchart LR
  J1[J1 trunk: 24 V and CAN] --> PROT[Fuse, clamp, diode] --> REG[3.3 V converter] --> CPU[ESP32-S3]
  J1 <--> CAN[CAN surge clamps and chip] <--> CPU
  USB[J5 USB-C] --> REG
  USB <--> CPU
  PROT --> MAIN[Master switch] --> OUT[4 output switches] --> CH[Channel plugs J11 to J14: relay and feedback contact]
  CPU -- heartbeat --> WD[Watchdog] -- holds on --> MAIN
  CPU -- commands --> OUT
  PROT -- 24 V --> J3[Feedback on the channel plugs, buttons on J3] --> ISO[8 optocouplers] --> CPU
  CPU <-- lid bus --> J4[J4 display, J6 metering]
```

Power and CAN arrive on J1. An output is on only when the control board commands it and the watchdog holds the master switch on.

## Connectors and pinouts

J1 follows the M12 receptacle’s pin numbers, so its five leads land in order.

| Connector | Type | Pin | Signal |
| --- | --- | --- | --- |
| J1 Trunk | 5-position pluggable terminal | 1 | Drain: parked, not connected on the board |
|  |  | 2 | +24 V |
|  |  | 3 | GND |
|  |  | 4 | CAN high |
|  |  | 5 | CAN low |
| J11 to J14, printed CHANNEL 1 to 4 | 4-position pluggable terminal, one per channel | 1 | OUT, to the interface relay’s A1 |
|  |  | 2 | GND, to the interface relay’s A2 |
|  |  | 3 | COM, to one side of the contactor’s feedback contact. The board supplies its 24 V through a resettable fuse, so never connect a supply to it. |
|  |  | 4 | FB, back from the other side of the feedback contact |
| J3 Buttons | 5-position locking header | 1 | COM, the same supply as on the channel plugs |
|  |  | 2 to 5 | B1 to B4, the door buttons for channels 1 to 4 |
| J4 Display | 4-position locking header | 1 | +3.3 V, through a resettable fuse |
|  |  | 2 | GND |
|  |  | 3 | SDA |
|  |  | 4 | SCL |
| J5 USB | USB-C receptacle |  | Programming and logs |
| J6 Metering | JST SM04B-SRSS-TB, the Qwiic / STEMMA QT socket | 1 | GND |
|  |  | 2 | +3.3 V, through the same resettable fuse as J4 |
|  |  | 3 | SDA |
|  |  | 4 | SCL. See the metering section. |

Each contact or button wires between COM and its input. When it closes, the 24 V comes back on the input and the board reads it as on. The shield’s drain lead is connected to earth at the base unit only, so J1 pin 1 is just a safe place to park it.

J1 and the channel plugs are 3.81 mm terminals. J1 has five positions and the channel plugs have four, so they cannot be swapped with each other. The four channel plugs are the same, and swapping two would shed the wrong circuit without any fault showing, because each relay moves with its own feedback. Label the four cables and fit Phoenix coding pins. The wiring check at commissioning finds a swap when metering is fitted. J3 and J4 are the same family with five and four positions. The display plug can be pushed onto J3 by mistake, see Wiring and setup mistakes.

## Circuit blocks and candidate parts

The full parts list, with alternates and what is still unchecked, is in `parts.csv`.

Ratings in the “Checked” column come from the maker’s page or data sheet, linked under Sources. Anything else still has to be checked against the data sheet before boards are ordered.

| Block | Approach | Candidate | Checked |
| --- | --- | --- | --- |
| Controller | Module soldered directly to the board by its 1.27 mm edge pads. Espressif says the pad underneath need not be soldered, so leave it open to keep the module removable | [ESP32-S3-WROOM-1-N8](https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf) | Variants without PSRAM are rated -40 to 85 C. The R8 and R16V variants are only rated to 65 C, so avoid them. |
| CAN | 3.3 V transceiver, SOIC-8. Its standby and shutdown pins are both tied low; a high level on either one stops it. | [TI TCAN3414DR](https://www.ti.com/lit/ds/symlink/tcan3414.pdf) | 3.0 to 3.6 V supply, bus pins rated +/-58 V |
| 3.3 V supply | The only regulator on the board. A switching converter makes 3.3 V straight from the trunk or from USB. 33 uH coil (SMNR5040-330MT), 2.2 uF 100 V input and two 22 uF output capacitors, 31.6 k and 10 k 1 percent feedback resistors. | [TI LMR51606XFDBVR](https://www.ti.com/lit/ds/symlink/lmr51606.pdf), SOT-23-6 | 4 to 65 V in, 70 V absolute maximum, 0.6 A, junction -40 to 150 C |
| 3.3 V over-voltage clamp | An SMF5.0A across the 3.3 V rail. If the converter fails shorted, it holds the rail down until the trunk fuse blows. Without it, 24 V would reach the processor and watchdog. | SMF5.0A, SOD-123FL | Starts to conduct at 6.4 V, so the processor would probably be damaged. The watchdog has its own clamp, so it survives and turns the outputs off. Test this fault on a spare board. |
| Input protection | Fuse in a holder, suppressor across the input, then a series Schottky diode for reverse polarity and a 63 V bulk capacitor | Littelfuse 0154001.DRT 1 A slow fuse and holder, SMBJ28CA, SS110 | SMBJ28CA: 28 V standoff, 45.4 V clamp at 13.3 A, works in both directions. SS110: 100 V, 1 A. Both are surface-mount with two large end pads. |
| Master switch | One PNP transistor feeding all four channels, turned on only by the watchdog chip through an MMBT5551. Its 3.3 k base resistor dissipates about 0.22 W at 28 V, so it is the same 0.5 W 1210 part as the inputs use. | BCX53-16 | 80 V, 1 A, -55 to 150 C, SOT-89 |
| Output switches | Per channel: a PNP transistor, a 33 ohm sense resistor and an MMBT5401 that limit the current, and an MMBT5551 driver. A 100 k and 10 k divider lets the firmware read each output’s voltage. A 10 k resistor between each divider and the processor protects the pin if the 100 k resistor shorts. | BCX53-16, MMBT5401, MMBT5551 | Simulated with Diodes Inc’s transistor models, see `sim/report.html`: a shorted output is held to 15 to 23 mA. If the firmware did not switch it off, that is up to 0.47 W and a 114 C junction in a 55 C box, against a 150 C limit. This uses 125 C/W, my allowance for about 15 x 15 mm of copper; [Diodes Inc](https://www.diodes.com/datasheet/download/BCX53.pdf) gives 83 C/W for 25 x 25 mm. Each transistor has about 180 mm² of copper, split over both layers and joined by vias. That is a little under the allowance, so the real temperature may be a few degrees higher. With 20 V at J1 the relay gets 19.1 V. |
| Load | Interface relay coil | [Phoenix PLC-RSC-24DC/21](https://www.phoenixcontact.com/product/2966171) | 9 mA typical at 24 V, input range 18.5 to 33.6 V, built-in freewheeling diode, 4 kV test voltage between coil and contact |
| Watchdog (heartbeat detector) | A retriggerable timer. Every heartbeat pulse restarts its countdown. If the pulses stop, its output goes off and stays off until they return. It responds to edges, so a pin stuck high or low both count as stopped. The chip holds two timers: both watch the heartbeat, and the first also holds the second in reset, so either one timing out turns the outputs off. A 10 k resistor holds the heartbeat pin low while the processor is in reset. | Nexperia 74HC123D in SOIC-16. Each timer has a 110 k 1 percent resistor and a 1 uF X7R capacitor, both 1206. No discharge diode is fitted: its leakage when hot would shorten the timing, and the 3.3 V rail should fall slowly enough not to need one. Check this on the first board. A 220 ohm resistor and a 5.1 V zener clamp the chip’s own supply, and a 1 k resistor feeds its heartbeat input. | Worst case from `sim/watchdog.py`: outputs off about 25 to 92 ms after the last pulse, including the switch. No single timing part can keep the outputs on. A failed chip could hold the master switch on, but the channel switches still turn off, and the master switch test finds it. |
| Inputs | One optocoupler per input, AC-input type so polarity does not matter. Series resistor of 3.3 k, which gives about 5.5 mA with 20 V at J1 and 8 mA at 28 V, 0.2 W. Use a 0.5 W part in 1210. Filter on the collector, pull-up to 3.3 V. The input’s light is on this side too, because in series with the contact it would cut the current below 5 mA. | Lite-On LTV-354T-A, SOP-4 with 2.54 mm pitch | -55 to 110 C, AC input, 3.75 kV, per LCSC’s listing |
| Display port | 3.3 V I2C on its own bus, shared only with the metering header, so a bad cable there stops only the display and metering. Pull-ups, protection array at the connector, resettable fuse on the 3.3 V pin | [Newhaven NHD-0420AZ-FSW-GBW-33V3](https://newhavendisplay.com/content/specs/NHD-0420AZ-FSW-GBW-33V3.pdf) | 3.0 to 3.5 V, 2.5 mA maximum plus a 20 mA typical backlight, 2.54 mm pins, -20 to +70 C operating, -30 to +80 C storage |
| Display board | Not designed yet. Small board on the display’s pins: an MCP23008 drives the display in 4-bit mode and an MMBT3904 switches the backlight, with a trimmer for contrast. Four loose wires with crimped plugs run to J4. | Microchip MCP23008-E/SO, set to I2C address 0x21 | Its address must stay clear of the metering boards |
| USB | Through-hole USB-C receptacle at the top right corner, facing right, 5.1 k resistors on both CC pins. A protection array sits right behind the receptacle. USB and trunk power may be connected together: D3 (from the trunk) and D4 (from USB) feed the 3.3 V converter from whichever voltage is higher, so the trunk wins when both are present, and neither feeds back into the other. If D4 fails shorted, 24 V must pass a resettable fuse (1812L050/60) to reach the USB connector, where an SMF5.0A clamp holds it down until the fuse trips. Test this fault with a dummy load, not a computer. A 1 k resistor across the USB supply drains D4’s leakage. USB power never reaches the 24 V side, so the outputs cannot turn on from USB alone. Use a laptop on battery or a USB isolator when the trunk is connected, because USB ties the computer’s ground to the trunk’s GND. | GCT USB4085-GF-A, USBLC6-2SC6 | -40 to 85 C. The footprint is KiCad’s own for this part. USB data is on GPIO19 and GPIO20 of the module. |
| Status LED | Surface-mount 5 x 5 mm RGB LED, common cathode, about 3 mA per colour from its own pins, so a stuck display bus cannot freeze it. | GL5050RGB01-A | -40 to 85 C. Green and blue have little headroom on 3.3 V, so check brightness on the bench. |
| Termination | 120 ohm across the CAN pair through a 2-pin jumper, next to J1 |  |  |
| CAN protection | One surge clamp from each CAN line to GND at J1, sized for a long outdoor cable. The 33 V standoff is above the trunk’s 28 V, so a trunk wire touching a CAN line does not make it conduct. | Two SMBJ33CA | 53.3 V clamp at 11.3 A, inside the CAN chip’s +/-58 V. Each adds about 390 pF, per LCSC’s listing, which should be harmless at 125 kbit/s. |

**How the fail-safe works:** Each output passes through two switches in series. The master switch feeds all four channels and is enabled only while the watchdog chip sees heartbeat pulses. Each channel switch is enabled by its own command pin. A heartbeat pin stuck high or low gives no more edges, so the timer runs out, the master switch opens and every output drops. A channel switch that fails shorted is still cut off by the master switch. A master switch that fails shorted leaves each channel under command, and the firmware finds it at start-up by reading the master rail before the heartbeat starts. The heartbeat must be toggled by the control loop itself. A hardware PWM channel would keep running after a crash and defeat the purpose.

## Failure review

Each part of these three circuits was taken as failing open, shorted or stuck. The question each time was whether that one failure could turn an output on, or keep one on after it is told to turn off.

| What fails | What happens | Result |
| --- | --- | --- |
| Watchdog chip, output stuck on | The master switch stays on. Each output still follows its own command. | Outputs still turn off on command. A processor hang would no longer be caught. The master switch test finds it. |
| Watchdog chip, output stuck off, or its supply lost | The master switch turns off | Outputs off |
| One half of the watchdog stuck on, or its timing resistor open, or its timing capacitor shorted | The other half still times out | Outputs turn off as normal. No test finds this, so a second failure later could disable the watchdog. |
| Timing resistor shorted, or timing capacitor open | That half times out at once | Outputs off |
| 3.3 V supply dead or low | The processor resets, and the heartbeat stops | Outputs off |
| 3.3 V supply high: R2 open, R3 shorted, L1 shorted, or U2 shorted through | D7 holds the rail between about 6.4 and 9.2 V until the fuse blows or D7 itself fails. The processor is probably destroyed. | **Changed.** The watchdog could have been damaged by the same fault. R92, D11 and R98 now keep its supply near 6 V, under its 7 V limit, so it turns the outputs off. |
| D7 shorted, or any 3.3 V capacitor shorted | The 3.3 V rail collapses | Outputs off |
| D7 open | Nothing, until the 3.3 V supply also fails high | Not found by any test. It takes two failures to matter. |
| D3 or D4 shorted | 24 V can reach the USB supply (D4), or USB can reach the 24 V rail (D3) | F2 and D8 protect the USB side. USB’s 5 V is too low to work a relay. |
| Processor hangs, or its clock stops | The heartbeat stops | Outputs off within 92 ms |
| One command pin stuck high | That output stays on, and its sense pin shows it | The firmware stops the heartbeat, and every output turns off |
| Command 4 bridged to the heartbeat pin next to it | Output 4 may turn on part of the time | Its sense pin shows it, and the firmware stops the heartbeat |
| BOOT or RESET stuck down | The processor stays in reset, or waits for programming at the next start | Outputs off |

What the review leaves open:

- **D7 can get hot.** If R2 opens, the converter feeds D7 about 5 W and the trunk fuse may not blow. D7 is expected to fail shorted, which turns everything off. Test this on a spare board and watch for burning.
- **Start-up of the watchdog chip.** Its output may come on briefly when power arrives. The command pins are held low then, so the outputs stay off. Measure it on the first board.
- **Firmware bugs.** The watchdog catches a stopped program, not a wrong one. The base unit’s permit messages are the second check.

## Wiring and setup mistakes

What happens if a wire goes to the wrong place or something is set wrong. The metering PRD has the same list for its own terminals.

| Mistake | What happens | How it is found |
| --- | --- | --- |
| Trunk +24V and GND reversed at J1 | The series diode blocks it. Nothing is damaged | The power light stays off |
| 24 V on CANH or CANL | No damage. The CAN chip withstands 58 V, and the clamps do not conduct below 33 V | No CAN light, and the base unit does not see the box |
| CANH and CANL swapped | No communication. Outputs stay off | As above |
| Wires of a CHANNEL plug in the wrong order | There are 24 possible orders. Two work, because the contact's two wires can go either way round. The current limit protects the board in the orders that short an output | The wiring check catches all 22 in simulation |
| Relay between COM and GND | **The relay is on all the time, so the load is on with the command off.** Two of the 24 orders do this | The wiring check: feedback reads off while the command is off. The channel is refused, but the load stays on until the plug is corrected. Do this before connecting the load, or with its breaker off |
| OUT shorted to GND | The current limit holds it at a safe level | Reported as a short after 1 second |
| OUT touching COM | The relay is on, and stays on until the wire is freed | The sense pin reads high while the command is off. The firmware stops the heartbeat, which turns the other channels off too, and reports it |
| Two CHANNEL plugs swapped | The wrong circuit is shed. Each relay moves with its own feedback, so feedback alone cannot show it | The wiring check, if metering is fitted and the load is drawing current. Without metering, shed each circuit and look |
| Trunk plug on a CHANNEL header, or the reverse | Does not fit: five positions against four | |
| Display plug pushed onto J3 | 24 V reaches the display board and may destroy it. The control board is not harmed | The display stays blank. Switching carries on |
| Termination jumper missing or fitted in the middle of the trunk | CAN errors on a long trunk | The base unit reports the error count |
| Override switch left on | The load stays on when shed | Feedback does not match the command, and it is reported |

The CHANNEL results come from `sim/miswired_channel.py`. The rest were worked out from the circuit and the data sheets, not tested. The wiring check still has to be written in the firmware.

## GPIO allocation

This is the allocation for the ESP32-S3-WROOM-1-N8, arranged so most signals leave the module on the side facing their parts. The status light is the exception. Do not substitute an R8 module: its memory uses GPIO35 to 37. The voltage-sensing pins must stay on GPIO1 to 10, which can still measure while wireless is on. Three strapping pins (GPIO3, GPIO45, GPIO46) are left unconnected, and the fourth, GPIO0, is used only for BOOT.

| Function | Pin | Direction | Note |
| --- | --- | --- | --- |
| CAN transmit | GPIO35 | Out | The CAN controller can be routed to any pin |
| CAN receive | GPIO36 | In |  |
| Lid I2C data | GPIO15 | Both | Display and metering header |
| Lid I2C clock | GPIO5 | Out |  |
| Spare | GPIO47, GPIO48 |  | Not connected |
| Heartbeat | GPIO21 | Out | Feeds the watchdog chip; toggled by the control loop |
| OUT1 to OUT4 command | GPIO11, 12, 13, 14 | Out | Pull-down on each |
| Output voltage 1 to 4 | GPIO7, 8, 9, 10 | Analog in | Low while commanded on means a short or overload. High while commanded off means a shorted switch. |
| Master rail sense | GPIO6 | Analog in | Divider from the master rail through its own 10 k protection resistor, read at start-up and while running |
| IN1 to IN4 | GPIO37, 38, 39, 40 | In | Contactor feedback, low when the normally closed contact is closed, meaning the contactor is open |
| IN5 to IN8 | GPIO41, 42, 2, 1 | In | Door buttons |
| RGB status LED | GPIO16, 17, 18 | Out | Red, green, blue. The CAN LED is driven by hardware. |
| USB | GPIO19, GPIO20 |  | D- and D+ |
| BOOT button | GPIO0 | In | Strapping pin, pull-up |
| Console | GPIO43, GPIO44 |  | To the test header J7 only |

GPIO39 to GPIO42 double as the module’s JTAG pins. They are free here because debugging runs over USB. The transceiver’s standby and shutdown pins are tied low.

## Mechanical

The board has no enclosure. It clips to the DIN rail and sits on the level rail beside the interface relay.

- **Clips:** Two [Hammond 1427DINCLIP](https://www.hammfg.com/files/parts/pdf/1427DINCLIP.pdf), across the rail, one at each side edge. Four 4.3 mm holes take their #6 screws. Each clip sticks out about 0.7 mm past the board, so the board takes about 88 mm of rail. Each clip goes on with its spring tab at the top. The back of the board shows the outline of both clips, which way up they go, and where the rail runs. Keep solder joints, and tracks on the back, out from under them. `hardware/make_board.py` warns if a through-hole part lands there.
- **Board outline:** 109 mm tall and 86 mm along the rail, two layers, black solder mask with white printing. The top right corner is cut away, 6.1 mm wide and 36.6 mm tall, so the antenna has no board under it. The four clip screws need clear circles of 7.4 mm.
- **Terminals:** Every wired connector is in a row along the top or bottom edge, and none are on the sides except USB. The four channel plugs fill the bottom edge. J1 (trunk), J3 (buttons), J4 (display) and J6 (metering) are on the top edge. The trunk cable has to come up from the M12 receptacle in the bottom wall, past the side of the board. With only about 12 mm above the board, use vertical headers so the plugs and wires point toward the lid, not at the box walls. J5 (USB) faces right, over the cut-away corner. It is only used for programming at the bench, because on the rail the part to its right may block the plug.
- **Antenna:** The radio is off, and nothing depends on it. The module still points its antenna to the right, over the cut-away corner, so wireless can be used later. The antenna stays inside the board’s 86 x 109 mm rectangle. Keep metal and wires away from that corner, and do not lift the board by the antenna. Leave room around the module’s edge pads for a soldering iron.
- **Height:** No limit that matters. The interface relays already stand 101.5 mm off the mounting plate.

### Inside the single-circuit box

Open `images/box-3d.html` in a browser to turn the box around, open the door and pick out wires. `images/make_box_3d.py` builds it from the same positions as the drawings and from the real boards. The bought parts have their real shapes, from `images/make_models.py`:

| Where the shape comes from | Parts |
|---|---|
| The maker's own 3D file | Fuse holders, ground terminal, full-size neutral terminal, end brackets, control board clip |
| Built from the maker's dimension drawing | Box and door, contactors, override switch, four-wire neutral terminal, current sensor, voltage sensor, lever connectors, cable glands, DIN rail |
| Outline only, details guessed | Relay, feedback contact, M12 socket |

ABB calls its own contactor drawings approximate, and some depths were scaled off the drawings, good to about 1 mm. Steel plate corners, wire paths and the door display's position are ours. `images/check_fit.py` looks for parts or wires that run into each other in all nine versions, and finds none. `images/get_models.sh` downloads the makers' files, which stay out of git because no licence is stated for them.

![The box in 3D, range or dryer version](images/box-3d.png)

240 V circuit:

![Inside the box with a 240 V circuit](images/box-240v.png)

240 V range or dryer circuit, with a neutral:

![Inside the box with a 240 V range or dryer circuit](images/box-240v-neutral.png)

120 V circuit:

![Inside the box with a 120 V circuit](images/box-120v.png)

- **Box:** Bud NBF-32422, 350 x 250 x 150 mm outside and about 326 x 226 x 135 mm inside, with Bud's steel back plate NBX-32924, 324 x 223 mm. It is the outdoor version, UV-stabilized with a clear door, rated -40 to +75 C, NEMA 4X, UL 508. Bud's NBF-322xx boxes are for indoor use only. The next size down, about 280 x 178 mm inside, is too small. The NBF-32424 is the same box 30 mm deeper, if the door display needs the room. The ground terminal's metal foot joins the plate through its rail, so put lock washers under that rail's screws and check the joint with a meter. The door hinges along the bottom edge and latches at the top. Everything fixes to the plate, so the only holes in the box are for cable glands and the M12 socket.
- **Heat:** not calculated for this box. The contactor's coil alone gives off heat whenever the circuit is on, so check the inside temperature at full load before relying on the +55 C limit.
- **Fits in line with the existing cable:** the installer cuts the cable once, where the box should go, and mounts the box over the cut. The breaker side enters through the top wall, straight above the contactor, and the load side leaves through the bottom wall, straight below it. No cable is added and no junction box is needed. With the cable running straight, about 226 mm of it crosses the inside of the box. L1 needs up to 220 mm of that, L2 155 mm, ground up to 201 mm and a neutral up to 194 mm, so trim each wire to its own length. L1 in the 120 V box has only about 5 mm to spare. `images/make_box.py` checks these lengths. The box's wall and glands take up cable outside that 226 mm, and are not counted.
- **Top entry:** outdoors, the top gland must be rated for the same weather as the box, because rain runs down the cable onto it.
- **Contactor:** 70 x 96 mm, screwed to the plate by its own base, not on a rail. It has about 50 mm above it, and 62 mm to the opening of its lug, for bending the full-size wires; the electrician confirms that is enough for the largest wire. Its terminals are live and exposed, so a clear cover goes over them. ABB's catalogue lists a cover only for the small 2-pole models, so this one is cut to size (see Covers and labels).
- **Taps:** 12 AWG wires push onto the contactor's own tabs with insulated crimp connectors, then go to the fuses. Keep them short, because only the circuit breaker protects them up to the fuse. After the fuses, the thin wires are 14 AWG. The electrician confirms both sizes.
- **No splits in a wire:** every wire runs from one terminal to another. Where three points connect, two wires share a terminal: at the fuse outputs, at both ends of the override switch, and at the neutral terminal in 120 V circuits. Choose parts whose terminals are rated for two wires, or use a twin ferrule the terminal accepts. The fuse holder's family sheet allows two 14 to 10 AWG wires per terminal, but the 2-pole part's own sheet says no, so ask Eaton. Not checked yet for the switch.
- **Partition:** one straight, flat sheet from top to bottom, 2.4 mm Formex-94BK (UL 94 V-0). The only opening is the one the wiring duct fills.
- **Wiring duct:** every low-voltage wire drops into one duct, 17 mm wide and about 25 mm deep, that passes through the partition. Mains wires cross over its lid and never go inside. It is a channel bent from 1.5 mm steel with a screw-on steel lid, screwed to the plate so it is grounded. Line the wire openings with edge trim. Ready-made plastic duct was ruled out for now: the thickest wall found is 1.52 mm, and the older rule text asks for 1.6 mm.
- **Wires sharing the duct:** the relay, feedback and sensor wires are all isolated from mains and each keeps its own insulation, so they can run together. Keep each sensor pair twisted. Relay and feedback wires need 600 V insulation, because they start beside mains.
- **Current sensor:** around L1, on the pole next to the partition.
- **Rails:** four short pieces: one for the ground terminal, fuses and override switch, one for the relay, one for the control board, and one for the metering case.
- **Rail parts:** Edison EHCC2DU fuse holder (EHCC1DU for 120 V), ABB E211-16-10 override switch, Konnect-It KN-G4 ground terminal and KN-EB3 end brackets. The KN-G4 takes one 12 to 4 AWG wire on each side: supply on top, load below.
- **Contactor tabs:** the full-size wire enters its lug between two push-on tabs, with under 1 mm to spare on each side for a 6 AWG wire. Try the insulated push-on connectors on a real contactor before ordering a quantity.
- **Voltage sensor:** 57 x 46 x 37 mm and about 490 g, flat on the plate, held by two #8-32 screws from behind into its own threaded holes.
- **Metering board:** in a Phoenix Contact BC 17,8 case, 17.8 mm wide, 89.7 mm tall and 62.2 mm deep, on its own short rail below the control board. The sensor wires go into its bottom terminals and the link from J6 into its top terminals.
- **Range or dryer circuit:** the same as the 240 V box, plus a neutral terminal and a second current sensor on L2, facing the other way. The neutral is never switched. Its terminal is a Konnect-It KN-T4, 12 to 4 AWG, one wire on each side. The two sensors' leads join in two 3-way lever connectors on the back plate, one for + and one for -, and a single pair goes on to the metering board. They are WAGO 221-413, 18.8 x 18.6 mm. The metering board PRD explains how the two sensors work together.
- **120 V circuit:** the same box, with the DP30C3P-1 (60 x 92 mm), one fuse instead of two, and a neutral terminal beside the ground terminal. Only the pole next to the partition is used. The neutral is cut with the rest of the cable, joined again at its terminal, and never switched. That terminal also feeds the coil and the voltage sensor, so it is a four-wire block, Konnect-It KN-P4-2-2, 28 to 10 AWG and 30 A. Its wires push in from the front.
- **Not confirmed:** the shapes of the CADP40-11 feedback contact and the relay are approximate. The Konnect-It terminals are UL Recognized, with no CSA file listed, so the evaluator has to accept them. Follow the markings on the parts. A UL or CSA mark for the override switch is not checked.

### Inside the two-circuit box

One box can hold two circuits: two 240 V, two 120 V, or one of each. `images/box-3d.html` has all three. `images/make_box2.py` draws them and checks the cable lengths.

![The box with two 240 V circuits in 3D](images/box-two-3d.png)

Two 240 V circuits, such as a range and a dryer:

![Inside the box with two 240 V circuits](images/box-two-240.png)

Two 120 V circuits:

![Inside the box with two 120 V circuits](images/box-two-120.png)

One 240 V circuit and one 120 V circuit:

![Inside the box with a 240 V and a 120 V circuit](images/box-two-mixed.png)

- **Box:** Bud NBF-32428, 450 x 350 x 163 mm outside and about 419 x 319 x 145 mm inside. Same outdoor type and ratings as the single-circuit box. Bud lists its steel back plate, NBX-32928, as 420 x 307 mm, about 1 mm longer than the inside of the box in Bud's own drawing. That is within the drawing's tolerance, so ask Bud or measure before ordering.
- **Boards:** one control board, using CHANNEL 1 and CHANNEL 2, and two metering cases side by side, with their dials at 1 and 2. One cable runs from J6 to one of them, and a connector in the rail joins the two.
- **Each circuit has its own** contactor, feedback contact, relay, fuses, override switch, voltage sensor and current sensors, chosen as in the single-circuit box.
- **Cables:** each is cut once and runs straight through, in at the top and out at the bottom. About 319 mm of cable crosses the box. The tightest wire is L2 of the second 240 V circuit, which needs 312 mm. In the other two versions it is ground or L2 of the first circuit, at 291 and 303 mm.
- **Neutrals:** each circuit has its own neutral terminal. Never join them, because each neutral must return on its own cable. The grounds are joined to each other and to the plate through the rail.
- **Wiring duct:** the same 17 mm steel channel as in the single-circuit box, running the width of the box. Sensor signals from the two circuits share the duct but are never joined.
- **Heat:** not calculated. Two contactors and two loads give off more heat than one, so check the inside temperature with both circuits at full load.

### Inside the four-circuit box

Four circuits use every channel on the control board. `images/make_box4.py` draws four 240 V, four 120 V, or two of each, and `images/box-3d.html` shows all three.

![The box with four 240 V circuits in 3D](images/box-four-3d.png)

![Inside the box with four 240 V circuits](images/box-four-240.png)

![Inside the box with four 120 V circuits](images/box-four-120.png)

![Inside the box with two 240 V and two 120 V circuits](images/box-four-mixed.png)

- **Box:** Bud NBF-32440, 634 x 534 x 180 mm outside and about 593 x 493 x 160 mm inside. Bud lists a steel back plate, NBX-32940, of 575 x 465 mm. Its site does not say which box each plate fits, so confirm the pair before ordering.
- **Layout:** every circuit is the same column, 118 mm wide: contactor, current sensors, voltage sensor, then a rail with its fuses, override switch, relay, neutral and ground terminals. An installer learns one column and repeats it. A 120 V column has a smaller contactor, one fuse and one current sensor.
- **Cables:** each is cut once and runs straight through. About 493 mm of cable crosses the box. The longest wire needs 462 mm.
- **Wiring duct:** all low-voltage wires run in a 26 mm wide, 25 mm deep steel channel with a lid, made like the one in the single-circuit box, straight through the partition. Mains wires cross over the lid and never share the duct.
- **Boards:** one control board and four metering cases side by side, with their dials at 1 to 4. One cable runs from J6 to one of them, and connectors in the rail join the four.
- **Neutrals:** four separate terminals, never joined.
- **Heat:** not calculated. This is the hottest version, with four contactors and four loads.
- **Three circuits:** use this box and leave one column empty.

### Covers and labels

![Cutting drawing for the clear covers](images/covers.png)

- **Cover:** 3 mm clear polycarbonate rated UL 94 V-0, one per contactor. TUFFAK LF or FI are candidates. Neither data sheet states a lowest temperature, so ask before ordering. Lexan 9034 is only rated HB. The sheet covers the terminals and current sensors from the front, and its edges are open.
- **Posts:** four M4 nylon posts, 95 mm, stacked from 50, 35 and 10 mm pieces, such as Wurth 971500485 for the 50 mm one. Nylon keeps metal away from the live terminals. That nylon is rated UL 94 HB and -30 to +110 C. Each post clears the parts and wires in the 3D model by at least 1.3 mm, so tie nearby wires back.

![Warning labels and nameplate](images/labels.png)

- **Labels:** the warning label names every breaker that feeds the box and says a contactor is not a disconnect. The short-circuit rating and approval on the nameplate stay blank until the evaluator sets them. Have the French text checked.

`images/make_labels.py` draws both.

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
| Bonding | 10-612, 10-616 | Fits in principle: all grounds and the steel plate are joined. No text found for a plate inside a plastic box. |
| Nameplate | 2-100 | **Drawn.** The short-circuit rating and approval are still to come from the evaluator. |
| Wire temperature | 4-006 | Terminals with no marked temperature are treated as 60 C. Size the full-size wires for that. |
| Continuous load | 8-104 | Electrician to check: with most breakers, a continuous load is limited to 80 %. |
| Credit for shedding loads | 8-106 | Outside Ontario, the rule found covers electric vehicle charging only. Do not count on a smaller service because of this system. |

Who may do the work also depends on the province. Ontario and BC let many homeowners do their own wiring with a notification or permit. Quebec requires a licensed contractor. Calgary does not let homeowners install load-management systems.

## Rough placement

![The board from above, with parts and tracks](images/board-top.png)

Placed by `hardware/make_board.py`, which also checks for overlaps. All 197 parts fit. `images/board-3d.png` shows it in 3D.

- Each channel is one column: its plug at the bottom, then its output driver on the left and its feedback circuit on the right. The four columns are the same.
- The four button circuits are at the left, below the power section. The fuse for COM, F3, is beside them.
- All the power parts are in one block at the top left, under J1. Trunk power goes from J1 to the fuse, then through the surge clamp, the polarity diode, the bulk capacitor and D3 to the 3.3 V converter. USB power comes across from the USB socket in the top right corner, where its clamp D8 sits, through its fuse and D4.
- **Keep signals away from the converter:** Only power tracks run within 3 mm of U2. Three slow signals, the sense line of output 1 and two button wires, pass within 3 mm of the coil, L1. They are on/off signals and L1 is a shielded part, so I expect no trouble, but it has not been measured. The noisy part is the short connection between U2 and L1, so keep that as small as possible.
- The display and metering connectors are side by side on the top edge, with the power and CAN lights below them. The processor is at the top right. The RGB status light, BOOT and RESET are in one row below it, with the test header to their left. The watchdog is to the left of the test header, above the master switch it controls. J6 opens at the board edge, so its cable leaves flat.
- Repeated circuits are laid out as identical columns: four for the channels and four for the buttons.
- The printing covers what someone at the box needs. Connectors have a title, and the terminals people wire by hand (J1, J3 and the channel plugs) have a name on every pin. Below the status light and buttons, a label with a bare copper frame carries the names of the system, unit and board, the number of channels, the revision and the rating, with a white strip to write the box and serial numbers on. The frame is connected to GND, and top-side tracks have to go around it or change to the back. A white band runs down each side edge. Lights, buttons, the fuse and the test header are labelled with what they do. The main chips have their part names. All other part names are in the KiCad files only.
- Everything except the connectors and the bulk capacitor is surface-mount, to keep the board compact. The surface-mount version of the capacitor takes more board area.
- USB-C is in the top right corner, above the processor, with its protection chip and clamp right behind it. It faces right. The metal socket is about 8 mm from the antenna. That is closer than Espressif recommends, so check the range if wireless is ever turned on.
- J7 is a 6-pin 2.54 mm test header, left empty. Solder one in if you need it. Its pins are 3V3, TX, RX, BEAT (the heartbeat), GND and MASTER (the switched 24 V that feeds the outputs). GND sits between MASTER and the 3.3 V pins, so a slipped probe cannot join them. The 24 V supply is not on it. Measure that at J1.
- J1’s power pins are on its right and its CAN pins on its left, so power goes down the right side of the power section and the CAN parts sit under the CAN pins: the two surge clamps, then the CAN chip and the 120 ohm resistor with its jumper.
- The layout borrows from two Adafruit open designs, the [Metro ESP32-S3](https://github.com/adafruit/Adafruit-Metro-ESP32-S3-PCB) and the [RP2040 CAN Bus Feather](https://github.com/adafruit/Adafruit-RP2040-CAN-Bus-Feather-PCB). Protection and termination sit right behind their connector, power parts follow the order the current flows, each regulator has its capacitors against it, and BOOT and RESET sit together. As on their boards, print a label at every terminal, button and light.

## Metering board

Power metering is a separate, optional board with its own document: [LS-RU-METER PRD](metering/LS-RU-METER%20PRD.md). It measures volts, amps, watts and energy, and it never touches line voltage.

Each metering board covers one circuit and sits in its own 17.8 mm wide case on the rail. Up to four cases clip on side by side and connect to each other through the rail. One Qwiic cable, with one end cut and fitted with ferrules, runs from J6 to any one of them. A numbered dial on each board sets its channel. They use I2C addresses 0x29 to 0x2C, clear of the display at 0x21.

## Schematic

The schematic is a KiCad 10 project in `hardware/`: open `LS-RU-CTRL.kicad_pro`. `hardware/LS-RU-CTRL.pdf` is a printout. There is one sheet each for power, processor and USB, CAN, outputs, watchdog, inputs, and display with metering.

- Every part comes from the project’s own library, `LS-parts`, which holds its symbol, footprint and maker’s part number.
- `hardware/make_schematic.py` wrote the files. It checks that KiCad reads the same connections that were intended, and that every pin has a matching pad. Stop running it once the schematic is edited by hand, because it overwrites.
- KiCad’s electrical rule check passes with no errors or warnings.
- `hardware/make_board.py` builds the board: parts, printing, tracks and copper areas. The 3D view is `images/board-3d.png`. Every part has a 3D shape. The RGB light, fuse holder and resettable fuses use simple shapes made in `hardware/make_3d.py`.

- `hardware/route_board.py` draws the copper that matters by hand: power, the converter, the outputs’ cooling areas and the input wires. The other tracks are in `hardware/tracks.json`. They came from a small router of our own and [KiCadRoutingTools](https://github.com/drandyhaas/KiCadRoutingTools), with a few moved by hand. If a part moves, those tracks no longer fit. Run `hardware/prepare_route.py` and route again, or edit the board in KiCad and stop running the scripts.
- KiCad’s design rule check passes with no errors and nothing left unconnected. It includes the 5 mm rule around the input wires, from `hardware/LS-RU-CTRL.kicad_dru`.

## First steps in KiCad

Done:

1. The project, with one sheet per block.
2. Symbols and footprints for every part. The status light, optocouplers and coil are checked against their makers’ drawings. The rest are still to check.
3. The watchdog’s worst-case timing, in `sim/watchdog.py`. Run it again if a timing value changes, and measure the time on the first board.
4. The outline, the clip holes and the placement of every part.
5. The spacing and width rules, and all the tracks and copper areas.
6. The electrical and design rule checks.

Still to do:

1. Check the remaining footprints against the makers’ drawings.
2. Export fabrication files with a parts list and placement file for assembly.

## Sources

- [ESP32-S3-WROOM-1 data sheet, Espressif](https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf)
- [1427DINCLIP drawing, Hammond](https://www.hammfg.com/files/parts/pdf/1427DINCLIP.pdf)
- [BCX53 data sheet, Diodes Inc](https://www.diodes.com/datasheet/download/BCX53.pdf)
- [SMBJ series data sheet, Vishay](https://www.vishay.com/docs/88392/smbj.pdf)
- [Littelfuse 154 series fuse block](https://www.littelfuse.com/en/products/fuses-overcurrent-protection/fuse-holders-fuse-blocks-accessories/fuse-blocks/pcb-mount-fuse-blocks/154)
- [CD74HC123 data sheet, Texas Instruments](https://www.ti.com/lit/ds/symlink/cd74hc123.pdf), used for the timing formula and spread
- [NHD-0420AZ-FSW-GBW-33V3 data sheet, Newhaven](https://newhavendisplay.com/content/specs/NHD-0420AZ-FSW-GBW-33V3.pdf)
- [Definite purpose contactor catalogue, ABB](https://library.e.abb.com/public/790af83132a143be97b838939fa15958/1SXU100114C0201_Definite%20Purpose%20Contactors_DGT.pdf)
- [NBF-32422 box, with its steel back plate NBX-32924, Bud](https://www.budind.com/product/nema-ip-rated-boxes/nbf-series-fiberglass-enclosure/nbf-32422/)
- [PLC-RSC-24DC/21 product page, Phoenix Contact](https://www.phoenixcontact.com/product/2966171)
- [DeviceNet M12 receptacle data sheet, Lumberg](https://www.mouser.com/datasheet/2/46/DN0936DMC151-1314797.pdf)

The data sheets for the parts in the “Checked” column, the display and the ABB catalogue were checked directly, except where a row says otherwise. The rest were read as search results and product-page extracts.
