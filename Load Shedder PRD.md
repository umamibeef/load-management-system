# Load Shedder: PRD

Dec 30, 2026 · @Michel Kakulphimp

## The system

The Load Shedder turns off chosen household circuits when there is not enough power for them, and turns them back on when there is. One base unit makes the decisions. Up to four remote units do the switching, each placed where the cables of its appliances run. Everything fails towards off: a remote unit that stops hearing from the base unit opens its circuits.

![One base unit with a cable to each remote unit](images/trunk-star.svg)

| Element | What it does | How far it is | Where it is described |
| --- | --- | --- | --- |
| Base unit, LS-BU | Decides what to shed, powers the remote units, keeps names and history | **Not designed.** What it must do is written down | Base unit |
| 24 V supply | Feeds the base unit's cables, Class 2 | Requirements only, part not chosen | 24 V supply |
| Trunk cables | One to each remote unit: 24 V and CAN | Lengths calculated, cable type not chosen | Trunk cables |
| CAN network | Carries permits, commands, states and readings | Wiring simulated, messages proposed | CAN network |
| Remote unit, LS-RU | A box with one to four circuits | Drawn in 3D in nine versions | Mechanical, Inside the boxes |
| Controller, LS-RU-CTRL | Runs one remote unit | Board laid out, not built | The controller and most of this document |
| Circuit module, LS-RU-METER | Switches and meters one circuit | Board laid out, not built | Its own [PRD](metering/LS-RU-METER%20PRD.md) |
| Rail bus | Joins the controller and modules through the DIN rail | Pinout fixed | Connectors and pinouts |
| Door: display and buttons | Shows the state, lets a person force a circuit on or off | Parts chosen, display board not designed | Door display and buttons |
| Line-voltage parts | Contactors, interface relays, fuses, override switches, sensors | Parts chosen, some points to confirm with the makers | Line-voltage parts |
| Firmware | Runs the controller and the base unit | **Not written.** Behaviour is specified for the controller | Required behaviours |

**How one shed happens**

1. The base unit decides that circuit 2 of remote unit 1 must go off, and clears that circuit's permit in its next message.
2. The controller in remote unit 1 turns off command wire 2 on the rail bus.
3. Circuit module 2 turns off its 24 V output, so the interface relay opens.
4. The relay cuts the contactor's coil and the contactor opens the circuit.
5. The contactor's feedback contact closes. The module passes that on, and the controller reports “open, confirmed” to the base unit. Amps on that module should now read zero.

**What is safe without what**

| If this stops | Then |
| --- | --- |
| Base unit, or its power | Every remote unit opens its circuits, within 3 seconds or at once if the 24 V goes |
| One trunk cable broken | That remote unit opens its circuits. The others carry on |
| CAN shorted anywhere | Every remote unit opens its circuits after 3 seconds |
| A controller hangs | Its outputs drop within 100 ms, by hardware |
| One circuit module fails | That circuit usually goes off. A single failed part cannot hold it on against the master switch |
| Display, buttons or metering | Switching carries on |

## Base unit

The base unit is not designed yet, and nothing in this project says so far how it learns that power is short. This section is what the rest of the design needs from it. Rows marked \[proposed\] are my suggestions.

| ID | The base unit must | Why |
| --- | --- | --- |
| B1 | Decide for each circuit whether it may be on, and send that as a permit once a second | Remote units open after 3 seconds without one |
| B2 | Build each permit in the same loop that makes the decisions, with a counter that goes up by one each time | A crashed program whose CAN hardware keeps repeating the last message must not look alive. Remote units ignore a permit whose counter has not moved |
| B3 | Have one CAN port at 50 kbit/s with two 120 ohm resistors across it, at the point where the cables meet | See CAN network |
| B4 | Have one socket for each remote unit, four in all, with 24 V, GND, CAN high, CAN low and shield | Each remote unit has its own cable |
| B5 | Fuse the 24 V of each socket separately \[proposed: 1 A slow\] | A damaged cable takes down one remote unit, not all |
| B6 | Connect the shields and the supply's GND to earth, here and nowhere else | One earth point avoids current through the shields. A line wire touching a low-voltage wire then trips a breaker |
| B7 | Give new remote units a number, keep it, and hold them off until a person confirms them | See Required behaviours, 6 |
| B8 | Keep the names of remote units and circuits, and the number of circuits in each | The remote units show them |
| B9 | Ask each remote unit for a master switch test once a month, one at a time, at a time that suits the household | It is the only way to find a master switch that has failed on |
| B10 | Show and record every fault, mode change, switching and energy reading \[proposed: at least a year\] | Faults have to reach a person |
| B11 | Turn circuits back on one at a time \[proposed: 5 seconds apart\] | Several large loads starting together could overload the source again |
| B12 | Start with every permit off after its own restart, until it knows how much power there is | The safe state is off |

**Priorities \[proposed\]:** each circuit gets a priority from 1 to 10 and a rated load. When power is short, the base unit sheds from the lowest priority up until the metered load fits. When there is room again, it restores from the highest priority down, using the load measured before the shed.

**Decisions that are still yours:**

- **What tells it to shed:** a contact or data link from a transfer switch or generator, a battery inverter's data, or its own meter on the main service.
- **Hardware:** a ready-made industrial controller with CAN, or a board of our own. Four sockets, their fuses and the two resistors could go on a small board either way.
- **How people use it:** its own screen, a web page on the home network, or both. The remote units need neither network nor internet.

## 24 V supply

- **Class 2, approved, 24 V DC, within 5 percent.** The whole low-voltage side depends on this supply being Class 2, so it needs that marking and a CSA or cUL mark.
- **Power:** each remote unit takes at most 4.8 W, so four take 19.2 W at the boxes and about 22 W at the supply on the longest cables. A 60 W supply leaves more than half for the base unit and for start-up. Class 2 allows up to 100 W.
- **One supply only.** Two in parallel could exceed the Class 2 limit.
- **It must keep running when the grid is down,** so its feed belongs on the backed-up side. If it stops, every contactor opens.
- **Output negative to earth:** needed for B6. Some supplies do not allow it, so check before choosing.
- **Part:** not chosen.

## The controller

The controller is a small 24 V board that runs one remote unit of the Load Shedder. It listens to the base unit on CAN and switches up to four household circuits through circuit modules that clip onto the same DIN rail below it. It also reads the door buttons and drives the display on the door. It sits on the 24 V Class 2 side of the box, in a Phoenix Contact BC 71,6 case.

![The controller in its case, with one circuit module below it](images/controller-3d.png)

| On the controller | On each circuit module | Elsewhere in the box |
| --- | --- | --- |
| ESP32-S3 processor, CAN, 3.3 V supply | 24 V output for one interface relay, with a current limit | ABB contactors and their coil circuits |
| Watchdog and master switch, which cut the 24 V to every output | Isolated input for one contactor's feedback contact | Phoenix PLC-RSC-24DC/21 interface relays |
| Inputs for four door buttons, port for the display | Meter for volts, amps, watts and energy | Voltage and current sensors |
| USB-C for programming | Lights for power, output and feedback | Fuses, override switches, the display and buttons |

The same controller serves every remote unit. Fit one circuit module for each circuit, one to four. The modules take their channel numbers from their order on the rail, so there is nothing to set. They have their own document: [LS-RU-METER PRD](metering/LS-RU-METER%20PRD.md).

## Names

Every name goes from the system, to the unit, to the board. Each thing has one name, used the same way on the boards, in the drawings and in the firmware.

| Name | What it is | Short code |
| --- | --- | --- |
| Load Shedder | The whole system | LS |
| Base unit | The one box that decides what to shed and powers the remote units | LS-BU |
| Remote unit 1, 2, 3... | A box with four channels, so it can switch up to four circuits. The base unit gives it its number, and a person can give it a name. | LS-RU |
| Controller | The main board, one in each remote unit | LS-RU-CTRL |
| Circuit module | The plug-in board that switches and meters one circuit, one to four in each remote unit | LS-RU-METER |
| Display board | The small board behind the door display | LS-RU-DISP |
| Rail bus | The Phoenix HBUS connectors that lie in the DIN rail and join the controller to the circuit modules |  |
| Trunk cable | The cable that carries 24 V and CAN from the base unit to one remote unit. Each remote unit has its own. |  |
| Channel 0 to 3 | Everything that belongs to one circuit: its circuit module and its door button. The module next to the controller is channel 0. |  |
| Circuit 0 to 3 | The household circuit that the channel with the same number switches |  |

- “Box” means only the enclosure.
- The module's short code says METER because metering came first. It is kept so that the files do not have to move.
- Order codes and files use the short code and the revision, for example `LS-RU-CTRL rev B`. Serial numbers add three digits: `LS-RU-CTRL-B-001`.

## Safety principles

Safety outranks every other requirement in this document. Where a requirement conflicts with one of these principles, the principle wins.

1. The safe state is every contactor open. Loss of power, loss of the trunk, a reset, a firmware hang or any detected fault leads there.
2. No single component failure on the boards can close a contactor or hold one closed. Each output passes through two switches in series: one per circuit under firmware command, and one shared master switch that only the heartbeat hardware can hold on.
3. Our boards never carry, switch or sense line voltage. The interface relays isolate the outputs, the contactors’ auxiliary contacts isolate the feedback wiring, and the voltage and current sensors isolate the metering. The optocouplers protect the processor from wiring faults. They are not a second barrier to line voltage, because the feedback contacts are fed from our own 24 V.
4. Power on the board is limited by a Class 2 supply, a fuse at the input and current-limited outputs. The board material is flame-rated.
5. Every part runs well inside its ratings: no more than 80 percent of rated operating voltage, and 60 percent of rated current and power. Clamped surges stay below every part’s absolute maximum.
6. Faults are visible. A mismatch between command and feedback, an output fault or a high box temperature is reported on CAN, shown on the display and lit on an LED.
7. The board cannot open a welded contactor, and it cannot open one whose interface relay contact has welded. Both show up as a contactor that stays closed when commanded open, and the board reports it when the feedback contact shows it. That contact is not guaranteed to follow a welded main contact. The breaker is the only remedy.
8. A nuisance trip is acceptable and a failure to open is not. When in doubt, the board opens.
9. The box is not a disconnect. The breaker remains the means of isolation for anyone working on a circuit, and the box is labelled to say so.
10. Forcing a circuit on is always a deliberate act by a person at the box. It overrides a shed command, but never a lost trunk or a detected fault. It is shown on the display and reported to the base unit.
11. The design is reviewed for failure modes before the tracks are drawn, and the first boards are tested by inserting faults.

## Circuits it switches

The box switches ordinary household branch circuits: single-phase, 120 V or 240 V, from a 15 A breaker up to a 60 A breaker. The circuit current flows only through the contactor. Our boards never carry it; a circuit module drives the contactor’s coil through the interface relay, so the same boards serve the whole range.

| Circuit | Typical breaker | Contactor | Coil voltage |
| --- | --- | --- | --- |
| 120 V, one hot switched, neutral passes through | 15 or 20 A | ABB DP30C3P-1, 30 A | 110 to 120 V |
| 240 V, both hots switched | 30 or 40 A | ABB DP40C3P-2, 40 A | 230 to 240 V |
| 240 V, both hots switched | 50 or 60 A | ABB DP60C3P-2, 60 A | 230 to 240 V |
| 240 V range or dryer, both hots switched, neutral passes through | 30 to 60 A | DP40C3P-2 up to 40 A, DP60C3P-2 above | 230 to 240 V |

One controller handles up to four of these circuits in one box, in any mix. Each circuit has its own circuit module, contactor, interface relay, coil fuse and override switch.

- The contactor’s coil is fed from the circuit it switches, so the coil voltage follows the circuit voltage.
- These are definite-purpose contactors. The currents are ABB’s full-load motor ratings. For heating-type loads they are rated 40, 50 and 75 A.
- Every power terminal has two 0.250 inch push-on tabs as well as the main connection. The thin wire to the coil fuses pushes onto a tab, so it never shares a screw with the full-size wire. The DP60 lug takes one 14 to 2 AWG wire. All three have three poles, because ABB offers the feedback contact block only on 3- and 4-pole models. The middle pole is not used.
- The interface relay’s contact, which switches the coil, is rated 250 V AC and 6 A. That covers every coil in the table.
- The last digit of the part number is the coil: 1 is 120 V and 2 is 208 to 240 V.
- ABB rates them for -40 to +65 C and lists CSA certification. Schneider’s 8910DPA was ruled out because it is rated from 0 C.
- Three-phase circuits are out of scope.

## Goals and non-goals

These are for the remote units.

**Goals**

1. Every contactor opens on any fault, loss of power, loss of communication or controller failure, and hardware enforces it.
2. One controller and one to four circuit modules control one to four circuits, each independently.
3. The box’s 24 V electronics clip onto one rail: 71.6 mm for the controller and 17.8 mm for each circuit.
4. The box works unheated outdoors, mounted out of direct sun, with the air inside it from -25 to +55 C. The contactors are rated wider, -40 to +65 C. Every part on the board is rated wider, -40 to +85 C, except the pin headers at +80 C.
5. The boards stay on the Class 2 side, so the box remains certifiable if a field evaluation is ever needed.
6. One controller design, one module design and one firmware image serve every remote unit, from a 120 V, 15 A circuit to a 240 V, 60 A one.
7. Each box can be operated and read locally: buttons on the door, status on the lid display. The display may stop working below -20 C; everything else keeps working.

**Non-goals**

- Switching or sensing line voltage on the board. The interface relays do that.
- Serving as a disconnect. The breaker isolates a circuit for anyone working on it.
- Control over Wi-Fi or any cloud service. The trunk is the only link the box depends on.
- Designing the base unit. This document only says what it must do.
- A display or buttons on the controller itself.
- Isolated CAN. Every box shares the trunk’s GND.

## Use cases

| # | Situation | What the board does |
| --- | --- | --- |
| 1 | The grid fails and the base unit sheds this circuit | Opens the contactor on command |
| 2 | The grid returns | Closes the contactor once permitted, and no sooner than 30 seconds after it opened |
| 3 | The trunk cable is unplugged or the base unit stops | Opens the contactor after 3 seconds without a permit |
| 4 | The controller hangs | The heartbeat stops and hardware drops every output within 100 ms |
| 5 | The contactor welds shut, or someone uses the override switch | Reports the mismatch between command and feedback on CAN and the display |
| 6 | Someone at the box wants the circuit on or off | That circuit’s door button selects automatic, forced on or forced off; the display shows the mode |
| 7 | A new box is commissioned | Trunk cable plugged in. The box announces itself, the base unit gives it a number, and a person confirms which box it is and names it. LEDs show power, CAN and the box’s state |
| 8 | The monthly test is due | On the base unit’s request, opens every circuit for about 30 seconds, tests the master switch and closes them again |
| 9 | A controller or module is replaced | A controller is programmed at the bench from USB alone, then swapped on its plugs. A module has no program: unclip it, move its eight wires to the new one, and clip that in at the same place |

With more than one circuit in the box, every case above applies to each circuit separately. The base unit commands circuits one by one.

## Requirements

These are for the remote units. The base unit's are under Base unit. “Must” means the board is not acceptable without it. “Should” means it is expected but can be traded. Items marked \[to confirm\] are my targets, not measured or looked-up values.

| ID | Requirement | Priority | How it is verified |
| --- | --- | --- | --- |
| R1 | Runs from the trunk’s 24 V DC. Operates from 10 to 28 V. Survives reversed polarity. Surges on the trunk are clamped on the board to below 48 V. | Must | Bench supply swept from 10 to 28 V with all outputs on. Leads reversed for one minute. Surge by analysis of the clamp. |
| R2 | Draws no more than 200 mA at 24 V with all four outputs on and the display lit \[to confirm\] | Should | Current measured at 24 V |
| R3 | One classic CAN port at 50 kbit/s, not isolated, referenced to trunk GND. Survives 24 V shorted onto either CAN line. Echo absorber always fitted. | Must | Error-free traffic with the base unit over the real cables, all boxes connected. 24 V applied to each CAN line for one minute, then traffic resumes. |
| R4 | Four independent 24 V high-side outputs, one on each circuit module, each current limited, each driving one Phoenix interface relay coil (9 mA typical). A fault on one output does not disturb the others. | Must | Each relay pulls in across R1’s range down to the relay’s own 18.5 V minimum. Each output shorted to GND in turn: its current limits, the fault is reported, the other three stay on, and it recovers. |
| R5 | An output is on only while firmware toggles a heartbeat pin. All four drop within 100 ms of the toggling stopping, whether the pin sticks high or low. They are off during reset, boot and programming. | Must | Test firmware holds the pin high, then low; drop-out time measured on a scope. Outputs watched through reset, boot and a firmware upload. |
| R6 | No single component failure can turn an output on or keep it on. Each output passes through a channel switch and a shared master switch in series, and the master switch is held on by the heartbeat hardware alone. | Must | On a test board, each switch is shorted in turn. With the channel switch shorted, the output drops when the heartbeat stops. With the master switch shorted, it drops when the command is removed. Failure mode review of the schematic. |
| R7 | The firmware can read back the master rail and whether each output is on. It tests the master switch at start-up, when the base unit asks for it once a month, and whenever all outputs have been off for a while, at most once a day. | Must | With the heartbeat stopped the master rail reads off. A shorted master switch is reported at start-up, and by the periodic test without a restart. Each output faulted in turn is named correctly. |
| R8 | One isolated input on each module for its contactor's feedback, from a normally closed auxiliary contact, and four on the controller for the door buttons. Fed from 24 V with at least 5 mA whenever J1 is at 20 V or more, with about 10 ms of hardware filtering. | Must | Each contact closed and opened across R1’s range. Current measured. |
| R9 | I2C port at 3.3 V for the 20 x 4 display on the door, cable up to 0.5 m, 100 kHz, shared with the circuit modules | Must | Display and four modules run for 24 hours with no corrupted characters or readings |
| R10 | No address to set. Each box announces its factory serial number on CAN, and the base unit gives it a number that it keeps. The circuit modules number themselves by their place on the rail. No output turns on until a person has confirmed the box once. | Must | Three new boxes plugged in together all get different numbers, and keep them after a power cut. The channels found match the modules fitted, and a missing module or a gap keeps every output off |
| R11 | USB-C for programming and logs, with BOOT and RESET buttons. The board can be programmed from USB alone, without 24 V. USB and trunk power can be connected at the same time. | Must | Firmware uploaded with only USB connected, then with both. No current flows back into the USB port or the trunk. |
| R12 | LEDs for power, CAN activity, each button, and on each module power, output and feedback, plus one RGB status LED that sums up the state of the box | Should | Visual check, with each RGB state forced in turn |
| R13 | Every part rated -40 to +85 C or wider, except the pin headers, which are rated to +80 C. The processor’s built-in sensor gives an estimate of box temperature. | Must | Parts list reviewed line by line against data sheets. A soak in a household freezer as a practical check. Reported temperature compared with a thermometer in the box after an hour of running. |
| R14 | Every part used at no more than 80 percent of its rated operating voltage and 60 percent of its rated current and power. Surge clamps are exempt from the voltage figure. | Should | Parts list reviewed against the schematic’s worst case |
| R15 | The controller and the circuit modules sit in rail cases on one upright DIN rail and connect to each other through the rail. No more than 143 mm of rail for a controller and four modules. | Must | Fitted on the rail in the box, and checked in the box model |
| R16 | Wiring from the field on screw terminals that accept 22 to 16 AWG. The controller unplugs without loosening a wire | Must | Both wire sizes terminated and pull-tested by hand |
| R17 | No continuous voltage above 36 V anywhere on the board. Surges are limited by R1. | Must | Schematic review |
| R18 | Works with Wi-Fi and Bluetooth switched off | Must | Full verification run with the radio disabled |
| R19 | The controller and firmware are identical in every remote unit. Nothing is set by hand on the controller or the modules. | Must | Two controllers swapped between boxes, confirmed at the base unit, with nothing else changed |
| R20 | Works with a separate cable of up to 95 m from the base unit to each of up to 4 remote units, on 22 AWG. At least 20 V at J1. | Must | Voltage drop by calculation. On the bench, one controller at full load through a resistance equal to 95 m of 22 AWG, with the supply at 22.8 V. CAN traffic error-free with four boxes on the real cables. |
| R21 | Repairable with ordinary soldering tools. Parts are surface-mount to keep the board compact, except connectors, which are through-hole for strength, and parts with no smaller surface-mount version. Every connection that must be soldered is visible at the part’s edge, the pin pitch is 0.95 mm or more (the USB socket and three chips on the module are finer, at 0.5 to 0.65 mm), and nothing is smaller than 0805 or SOT-23. No chip sockets. Terminals and the fuse unplug. No ribbon cables anywhere in the box. | Must | Parts list review. On a test board, replace the processor module, one chip and one output transistor without damaging the board. |
| R22 | A person can name each box and each channel at the base unit, up to 20 characters each. The names show on the box’s display and in every report and alarm. | Must | Name changed at the base unit appears on the display. A replacement board takes over the old name |

## Trunk cables

Each remote unit has its own cable from the base unit, because the boxes sit where the appliance cables run. The cable carries four wires and a shield: 24 V, GND, CAN high and CAN low. It ends at an M12 socket in the bottom wall of the box, and five short wires go from there to J1.

**Length:** each cable must deliver at least 20 V at J1. The interface relays need 18.5 V, the input diode takes about 0.5 V, and 1 V is margin. The table is the worst case: the supply 5 percent low at 22.8 V, the box drawing R2's full 4.8 W, and the copper at 50 C.

| Wire for 24 V and GND | Longest cable to a box |
| --- | --- |
| 22 AWG | 95 m |
| 20 AWG | 100 m |
| 18 AWG | 100 m |

- The copper would allow more than 100 m on 20 AWG and thicker, but the CAN simulation stops there.
- **Cable type:** two twisted pairs, one for power and one for CAN, with a shield. The CAN pair should be 120 ohm. Cable sold for DeviceNet or CANopen is made this way. Outdoors or in the ground it must be rated for that. The part is not chosen.
- **Keep CAN high and CAN low in the same pair.** Split across two pairs, they pick up noise.
- **GND shift:** at 95 m on 22 AWG and full load, GND at the box sits about 1.4 V above GND at the base unit. CAN tolerates that: the CAN chip reads correctly with the wires up to 30 V away from its own GND, per TI.
- **Shield:** earth it at the base unit only. At the box it is parked on J1 pin 1.
- **Plugging in while live:** simulated for the outputs, which stay off. Contact wear and the surge have not been tested, so turn the supply off when you can.

## CAN network

### Why CAN

CAN lets every unit share one pair of wires. Each message has a priority and is checked, and the sender repeats it if anyone reports an error. It works over long cables and in electrical noise, and a unit that keeps failing takes itself off the bus. The ESP32-S3 has it built in. The other option considered, RS-485, needs one unit to ask each of the others in turn, and those checks would have to be written by hand.

### Why the wiring matters

A signal runs down a cable at about 5 ns per metre and bounces off any end that is not absorbed. CAN normally avoids this with one line and a 120 ohm resistor at each end. Our boxes cannot sit along one line, so the layouts were compared for four boxes. A layout is usable if every unit reads every bit correctly in time, and if the signal is strong enough (1.5 V).

![Five ways to wire CAN to four boxes](images/can-topologies.svg)

| Layout | Echoes gone after | Signal | 50 kbit/s | 125 kbit/s | For this project |
| --- | --- | --- | --- | --- | --- |
| Line from box to box, 50 m each | 1.2 µs | 1.64 V | Works | Works | The textbook way. Does not fit where the boxes are |
| Line with 2 m branches | 1.5 µs | 1.64 V | Works | Works | The same problem: the line would have to pass near every box |
| Line with 30 m branches | 25.7 µs | 1.59 V | **Fails** | **Fails** | Long branches echo |
| Star, resistors at the base unit only, 100 m each | More than 39 µs | 1.64 V | **Fails** | **Fails** | Every cable end echoes |
| Star, 120 ohm in every box | 3.0 µs | 1.09 V | **Fails** | **Fails** | No echoes, but five or six resistors load the signal down |
| **Star with an echo absorber in every box** | 3.2 µs | 1.64 V | Works | Works | **Chosen** |
| Out and back: the line goes to each box and returns in the same cable | 3.7 µs | 1.62 V | Works | Works | Works, but needs two more wires in each cable, and one unplugged box cuts the line for all |

From `sim/can_star.py ways`. The cables are ideal, without loss, which makes echoes last longer than in real ones. The driver and cable are typical values.

### The layout we use

- **At the base unit:** two 120 ohm resistors side by side across the pair, 60 ohm together, where the cables meet.
- **In every box:** R1 (120 ohm) in series with C32 (4.7 nF), at J1. While the signal changes, the capacitor passes it and the resistor absorbs the echo. Once the signal is steady, the capacitor blocks it, so the absorbers do not load the bus. They are always fitted, so there is no jumper to set.
- **Speed:** 50 kbit/s for every unit. A bit lasts 20 µs and is read after about 16 µs. For up to four boxes everything has settled after about 3 µs.
- **Checked:** 14 layouts with up to eight boxes, 100 m each, uneven lengths, and one cable that splits into four. All pass at 50 kbit/s. Without the absorbers, 9 of the 14 fail.
- **Splitting a cable** on the way is allowed for CAN. For power, the shared part carries both boxes, so allow half the length.
- **More than four boxes:** eight pass the CAN simulation, but the power supply, sockets and base unit are planned for four.
- **Nothing else on the pair:** a laptop adapter with its own 120 ohm resistor loads the bus. Switch its resistor off.

**The weak point of a shared bus:** a short in any one cable stops CAN for every box, and all circuits open after 3 seconds. That is safe, but it takes everything down. A separate CAN chip and controller for each socket in the base unit would keep the fault to one box. The remote units would stay the same, so this can be decided with the base unit.

### Messages \[proposed\]

Classic CAN, up to 8 bytes in a message. A lower ID wins when two units start together, so the permit always goes first. N is the remote unit's number, 1 to 4, and C the channel, 0 to 3.

| ID | From | Message | How often |
| --- | --- | --- | --- |
| 0x010 | Base unit | Permit: counter, and one bit for each circuit of every remote unit | Once a second |
| 0x100 + N | Remote unit | Alarm: a new fault, with its code | When it happens, then once a minute while it lasts |
| 0x200 + N | Remote unit | State: each circuit's command, feedback and mode, 24 V level, temperature, counter | Once a second, and on a change |
| 0x300 + 16N + C | Remote unit | Volts, amps and watts of one circuit | Once a second |
| 0x400 + 16N + C | Remote unit | Energy of one circuit, and its power factor | Once a second |
| 0x500 + N | Base unit | Requests: master switch test, wiring check, number of circuits, restart | When needed |
| 0x600 + N | Base unit | Names, in several parts | When changed, and at start-up |
| 29-bit ID with the end of the serial number | New remote unit | “I am new”, with the full serial number | Every few seconds, at a random moment, until answered |
| 0x7E0 | Base unit | “Serial number X, you are number N” | In answer |

- **Load:** one permit, four states and 32 readings a second, with two to spare, make 39 messages. At up to 2.7 ms each that is about 11 percent of the bus. Below about 30 percent, waiting times stay short.
- **How fast a shed is:** the base unit sends an extra permit at once when something changes, so a circuit goes off a few milliseconds later, plus the relay and contactor. The once-a-second rhythm only covers a lost message.
- **Two units with the same number** would send the same ID with different contents and cause errors. The serial number in the answer prevents it, and a unit that sees its own ID from another unit stops sending and reports a fault.
- **Software updates over CAN:** not planned. At this speed 1 MB takes at least six minutes with nothing else on the bus. Use USB.

### When CAN fails

| Event | What a remote unit does | What the base unit does |
| --- | --- | --- |
| One message damaged | Nothing. CAN repeats it | Counts it |
| No valid permit for 3 seconds | Opens every circuit, slow blue flash | Reports the unit missing |
| Permit counter stuck | The same as no permit | Restarts itself with its own watchdog |
| Too many errors: the CAN controller takes itself off the bus | Opens its circuits after 3 seconds and tries again every second | Reports it |
| A unit talks without stopping | The CAN chip cuts it off after a few milliseconds | Reports the unit missing |
| CAN comes back | Waits for permits, and for 30 seconds since each circuit opened | Turns circuits on one at a time |

**To check on real cables:** the signal at the far end of the longest and shortest cable with an oscilloscope, then the error counters for 24 hours with all four boxes connected and their contactors switching. If errors show, 20 kbit/s is the next step.

## Safety and certification constraints

The boards stay certifiable by never touching line voltage. The two sides meet only at the Phoenix interface relays, the auxiliary contacts on the contactors, and the voltage and current sensors.

- **Class 2 only:** Every net on the controller and the modules is fed from the trunk's 24 V Class 2 supply. Ontario's safety authority states that equipment on the load side of an approved Class 2 supply needs no approval of its own. Technical Safety BC's position is still unconfirmed.
- **Isolation:** The PLC-RSC-24DC/21 is tested at 4 kV between coil and contact. The module only ever drives its 24 V coil.
- **Feedback wires:** They run through the line-voltage compartment, so use line-rated insulation on them and keep them away from the line conductors. If a line conductor did touch one, line voltage would reach the trunk cable. Bond the 24 V supply's GND to earth at the base unit so that such a fault trips the breaker; whether the supply chosen there allows this is still to check. On the module, the feedback wire keeps 5 mm from every other circuit, except its own supply and the far side of its optocoupler, which is 4.3 mm away because of the part's size. The 5 mm is my design target, not a code figure. The button wires never enter the line-voltage compartment, so the rule does not cover them.
- **Markings on the boards:** Name and revision, “24 V DC Class 2”, maximum current, the fuse's type and rating beside it, and the name of every terminal.
- **Board material:** Order FR-4 rated UL 94 V-0 with the fabricator's UL mark on the board. A field evaluator is likely to look for it; this is from memory, not from the evaluation code.

## Required behaviours

These set what the circuit has to make possible; the firmware itself is a separate piece of work.

1. **Start-up:** Every output stays off until a self-test passes, the control loop is running, the heartbeat is toggling, and a valid permit message has arrived from the base unit. The self-test confirms that the master rail is off before the heartbeat starts.
2. **Permit timeout:** The base unit broadcasts a permit once a second, with a separate flag for each circuit and a counter. A permit whose counter has not moved does not count. After 3 seconds without one, the firmware drops every output. This includes circuits that are forced on. A circuit that has opened waits at least 30 seconds before closing again.
3. **Heartbeat:** The control loop toggles the heartbeat pin on every pass, once every 1 ms, only after its own health checks pass. If an output’s check pin or the master rail reads on when it should be off, the firmware stops the heartbeat and leaves it stopped until the board is restarted. A stall of more than about 20 ms can drop the outputs, so nothing slow, such as the display or a flash write, may hold up this loop. It must not come from a free-running timer or PWM channel.
4. **Feedback check:** The firmware compares each feedback input with its command for that circuit. The feedback contact is normally closed, so the input is on when the contactor is open. Input off while commanded open means a welded contactor, a welded interface relay, the override switch in use, or a broken feedback wire. Input on while commanded closed means the contactor did not pull in, usually a lost coil supply. Both are reported on CAN and the display.
5. **Buttons:** one button each for circuits 0 to 3. A tap switches between automatic and forced off, and returns a forced-on circuit to automatic. Holding for 3 seconds forces the circuit on. Forced on overrides a shed command, but still needs a permit message from the base unit within the last 3 seconds. A forced-on mode can time out back to automatic, and ends at a restart. Forced off is remembered through a restart. It is saved in the processor’s own flash. Erasing flash can stop the program long enough to drop every output, so the firmware erases spare space only at start-up, while the outputs are off. Saving a button press is then a short write of about 3 ms. If the saved setting cannot be read, every circuit starts forced off and the fault is reported.
6. **Numbers, names and channels:**
   - **Number:** A new box sends its ESP32 serial number on CAN, with part of that number as the message ID and a random delay, so several new boxes do not collide. The base unit answers with a free number. Both ends store it, and it never changes by itself.
   - **Which box is where:** The boxes share one CAN bus, so the base unit cannot tell where a box is. A person confirms each new box once, by plugging boxes in one at a time or by pressing a button on the box. Outputs stay off until then.
   - **Name:** The base unit keeps the names and sends them to the box, which stores a copy for its display.
   - **Replacement:** The base unit reports one box missing and one new. A person confirms the swap, and the new board takes over the number and the names.
   - **Channels:** Each circuit module answers on I2C at an address that comes from its number: 0x28, 0x29, 0x2B and 0x2A for channels 0 to 3. When the box is confirmed, a person confirms how many circuits it has, and that is stored. At every start, exactly the modules 0 to n-1 must answer. If not, every output stays off, and the display and the base unit say which are missing. If a module stops answering while running, that is reported and its readings are marked missing, but its circuit keeps following commands, because those have their own wire. The wiring check below has to pass before a channel is accepted.
7. **Temperature:** The box temperature is estimated from the processor’s built-in sensor and reported on CAN, with warning thresholds at or inside the box’s design limits of -25 and +55 C. The chip runs warmer than the air, so the difference is measured once on the bench and subtracted. This is a warning only, not a precise reading.
8. **Display:** A blank, missing or faulty display, or a stuck display bus, never delays or changes the switching of a circuit. The display recovers by itself when it warms up.
9. **RGB status LED:** Flashing red is a fault, slow-flashing blue is no permit from the base unit, steady yellow is a circuit forced on or off, and a brief green blink every 2 seconds is all circuits in automatic with no fault. The first that applies wins. Off, or green that does not blink, means the firmware is not running. The control loop drives it, so it also shows that the loop is alive.
10. **Master switch test:** With every output commanded off, the firmware stops the heartbeat, confirms the master rail drops within 100 ms, then resumes. It leaves the pin high on one test and low on the next. If it does not drop, the firmware reports the fault and keeps every output off. The time since the last passed test is reported on CAN. Once a month the base unit sends a test request. The board then opens every circuit, including any forced on, runs the test, and closes them again after the usual 30 second wait. The base unit chooses the time and tests one box at a time. A board that has gone 35 days without a passed test reports it as a fault, but keeps its circuits running.
11. **Resets:** The task watchdog and brown-out detector are enabled, and the reset reason is reported after every restart.
12. **Shorted output:** An output that reads as shorted for 1 second is switched off and reported. The firmware tries it again once a minute. The hardware limits the current on its own, so this only keeps the transistor cool.
13. **Wiring check:** When a box is confirmed, and again whenever someone asks for it, the firmware tests one channel at a time. A person starts it, because it turns each load on for a few seconds. A channel that fails is never switched on, and the display and the base unit say which test failed.
    - Command off: the feedback input must be on, and the output's check pin must read low.
    - Command on: the feedback input must go off, the check pin must read high, and neither may flicker.
    - Turning on channel N must raise the amps on module N and on no other module, with positive watts. This finds a current sensor on the wrong circuit and reversed sensors. It needs a load that is drawing current, so without one the display says that this part was not tested.
    - The person confirms that the right load came on and went off. Nothing else can find two circuits that are swapped completely.

## Risks

| Risk | Effect | How it is contained |
| --- | --- | --- |
| The watchdog’s timing values are wrong | Nuisance drop-outs, or an output that stays on after a hang | The worst case is calculated in `sim/watchdog.py`. Test both stuck states on the first board and check across part tolerances. |
| The master switch fails shorted while a circuit is on for weeks | The board still opens on command, but a processor hang would no longer open that circuit | The master switch test finds it. The test needs every output off, so the base unit asks for one once a month, and a fault can go unnoticed for about that long at most. |
| The trunk voltage at the far box falls below the relay’s 18.5 V | The contactor drops under load | Size the wire from the trunk cable table. The firmware reports the master rail voltage and warns below 19.0 V. |
| CAN echoes are worse on the real cables than in the simulation | Lost messages, and boxes that open their circuits | 50 kbit/s leaves about five times the time needed. If errors still show, 20 kbit/s is the next step |
| A surge exceeds the output switch’s rating | Dead output | The output transistors are rated 80 V and the clamp holds surges to 45.4 V |
| The first boards have an error | Weeks lost to a second order | Order spares, bring up against the verification column, keep bought modules as the fallback |
| A field evaluator does not accept an unmarked board | Rework or a certified substitute | Keep the board Class 2 only, order boards with the fabricator’s UL mark, ask the evaluator early |
| A capacitor loses value in the cold | Unstable supply | Use ceramic capacitors where the values allow |
| A chosen part is out of stock at the assembler | Delay or a late substitution | Name an alternate for every active part before ordering. The MCP23008 still needs one. |

One controller runs up to four circuits, so its failure opens all four at once. That is the safe direction, and it takes four circuits down together.

## Milestones

No dates are set yet. Each step is a gate: the next one starts when it passes. Step 2 is done. The failure review and the board layout with its tracks are done too. Nothing has been built or tested yet.

1. This PRD agreed, with every open question below answered or accepted.
2. Schematic complete, with the watchdog’s worst-case timing checked.
3. Failure mode review of the schematic against the safety principles. Done. The transistor circuits, the module numbering and the CAN cables are in `sim/report.html`, and the watchdog chip, 3.3 V supply and processor are in the failure review section.
4. Layout complete and reviewed against the case drawings and the feedback wire clearance.
5. Prototype boards ordered, with spares.
6. Bench bring-up: every row of the requirements table verified, including the fault-insertion tests.
7. One board fitted in one indoor box and run on a real circuit.
8. Boards fitted in the remaining boxes.

## Open questions

- [x] **Output switches against the surge clamp:** R1 is narrowed to 28 V. An SMBJ28CA suppressor clamps at 45.4 V at its 13.3 A peak rating. The output transistors, input diode and 3.3 V converter are all rated 65 V or more, so the margin is wide.
- [x] **Master switch and four channels:** Five BCX53 transistors, one as the master and one per channel, each channel with its own current limit. The master is on the controller and each channel's is on its module. These replace the protected switch chips chosen earlier, which came in packages that are hard to replace by hand.
- [ ] **Feedback contact:** Use the normally closed side of ABB’s CADP40-11 block, rated 600 V, so a broken wire shows as a fault. It fits the DP60: ABB’s [2020 catalogue](https://library.e.abb.com/public/790af83132a143be97b838939fa15958/1SXU100114C0201_Definite%20Purpose%20Contactors_DGT.pdf), its 2020 control catalogue and its 2011 brochure all list it for the DP20 to DP60 3- and 4-pole contactors. The documents that disagree are from 2007 and 2009. They list a CADP60-11 for this size, or none, and the later ones no longer mention that part. Some shops still describe the CADP40-11 as for 20 to 40 A only. Still to get from ABB: its size, and its minimum load, because R8 gives it only about 24 V and 5 mA and a contact made for heavier loads may not switch that reliably. ABB does not call it a mirror contact, so weld detection is likely but not guaranteed. No safety function depends on it.
- [x] **Derating rule:** 80 percent for operating voltage, 60 percent for current and power.
- [x] **Lowest trunk voltage:** At least 20 V at the box, up to 95 m on 22 AWG. See Trunk cables.
- [x] **Box layout for four circuits:** Tracked outside this PRD, because it does not hold up the board. It must include a heat check.
- [x] **Display supply and logic levels:** The Newhaven NHD-0420AZ-FSW-GBW-33V3 runs on 3.3 V and has an ordinary 2.54 mm pin row, so there is no ribbon and no level shifter. A small adapter board solders to its pins and turns its parallel interface into I2C.
- [x] **Display temperature rating:** The display is an LCD, not an OLED. The 20 x 4 LCDs checked are rated to operate from -20 to +70 C and to be stored from -30 to +80 C, so they fall 5 C short of the box’s -25 C. Accepted: the display may be slow, unreadable or blank below -20 C. Chosen: Newhaven NHD-0420AZ-FSW-GBW-33V3.
- [x] **Door buttons:** Four buttons, one per circuit. Tap for automatic or forced off, hold 3 seconds for forced on.
- [x] **Address switch or stored address:** Changed. No switch: the base unit gives each box a number, and the box stores it.
- [x] **RS-485 footprint:** Left out.
- [x] **Input clearance:** The 5 mm rule applies between the feedback wire and other circuits on the module. The exceptions are listed under safety and certification.
- [x] **Mounting:** Phoenix Contact BC cases on one upright DIN rail, joined by the HBUS connector in the rail.
- [x] **Daisy-chaining the boxes on CAN:** No. The boxes sit where the appliance cables are, so each has its own cable from the base unit.
- [ ] **Base unit:** what tells it to shed, its hardware, and how people use it. See Base unit.
- [ ] **24 V supply and trunk cable:** parts not chosen.
- [ ] **CAN for each socket:** one shared bus, or one CAN port for each remote unit so that a damaged cable affects only one.
- [ ] **Minimum cost of the case parts:** Phoenix sells most of them in packs of 10 or 50. Check the smallest quantity.

## Proposed design

The sections from here down describe one design that meets the requirements. They describe the schematic and board as they stand, and they are not requirements. Where a design detail and a requirement disagree, the requirement wins.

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
  CPU -- 4 command wires --> BUS
  BUS -- 4 feedback wires --> CPU
  CPU <-- I2C --> BUS
  BUS <--> M[Circuit modules, channels 0 to 3]
  CPU <-- I2C --> J4[J4 display]
  J3[J3 buttons] --> ISO[4 optocouplers] --> CPU
```

An output is on only when the controller commands it and the watchdog holds the master switch on. Each command and each feedback signal has its own wire on the bus. Only metering, the output check and the display use I2C, so a stuck I2C bus cannot change what is switched.

## Connectors and pinouts

J1 follows the M12 receptacle's pin numbers, so its five leads land in order.

| Connector | Type | Pin | Signal |
| --- | --- | --- | --- |
| J1 TRUNK | 5-position pluggable terminal, Phoenix 1803455 with plug 1803604 | 1 SHLD | Shield: parked, not connected on the board |
|  |  | 2 24V | +24 V |
|  |  | 3 GND | GND |
|  |  | 4 CANH | CAN high |
|  |  | 5 CANL | CAN low |
| J2 rail bus | 2 x 9 pins on the back, into the connector in the rail | | See the next table |
| J3 BUTTONS | 5-position locking header | 1 COM | 24 V for the buttons, through a resettable fuse. The board supplies it, so never connect a supply to it. |
|  |  | 2 to 5 | B0 to B3, the door buttons for channels 0 to 3 |
| J4 DISPLAY | 4-position locking header | 1 3V3 | +3.3 V, through a resettable fuse |
|  |  | 2 GND | GND |
|  |  | 3 SDA | I2C data |
|  |  | 4 SCL | I2C clock |
| J5 USB | USB-C receptacle, upright |  | Programming and logs, at the bench |
| J7 TEST | 6-pin header, not fitted | | 3V3, TX, RX, BEAT (heartbeat), GND, MSTR (the switched 24 V) |

**The rail bus.** Phoenix's HBUS connector has 16 contacts. Contacts 1 to 14 run straight through to every case. Contacts 15 and 16 stop at each case and start again, so each module can pass something to the next one. That is how they number themselves.

| Contact | Signal | Contact | Signal |
| --- | --- | --- | --- |
| 1 | 24 V for the outputs, from the master switch | 9 | Feedback 1 |
| 2 | 24 V for the feedback contacts, through fuse F3 | 10 | Feedback 2 |
| 3 | GND | 11 | Feedback 3 |
| 4 | Command 3 | 12 | Command 0 |
| 5 | 3.3 V, through fuse F4 | 13 | Command 1 |
| 6 | I2C data | 14 | Command 2 |
| 7 | I2C clock | 15 | Number, first wire. The controller ties it to GND |
| 8 | Feedback 0 | 16 | Number, second wire. The controller ties it to GND |

Each module reads the two number wires as 00, 10, 11 or 01, for channels 0, 1, 2 and 3, and sends the next number on. It then connects itself to the command and feedback wires with that number. The pin positions on both boards were compared with Phoenix's circuit diagram (data sheet 102981, figures 11, 12 and 57) for the rail standing upright with the controller at the top.

The shield is connected to earth at the base unit only, so J1 pin 1 is just a safe place to park it. J3 and J4 are the same family with five and four positions, and the display plug can be pushed onto J3 by mistake. See Wiring and setup mistakes.

## Circuit blocks and candidate parts

The full parts list, with alternates and what is still unchecked, is in `parts.csv`.

Ratings in the “Checked” column come from the maker’s page or data sheet, linked under Sources. Anything else still has to be checked against the data sheet before boards are ordered.

| Block | Approach | Candidate | Checked |
| --- | --- | --- | --- |
| Processor | Module soldered directly to the board by its 1.27 mm edge pads. Espressif says the pad underneath need not be soldered, so leave it open to keep the module removable | [ESP32-S3-WROOM-1-N8](https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf) | Variants without PSRAM are rated -40 to 85 C. The R8 and R16V variants are only rated to 65 C, so avoid them. |
| CAN | 3.3 V transceiver, SOIC-8. Its standby and shutdown pins are both tied low; a high level on either one stops it. | [TI TCAN3414DR](https://www.ti.com/lit/ds/symlink/tcan3414.pdf) | 3.0 to 3.6 V supply, bus pins rated +/-58 V |
| 3.3 V supply | The only regulator on the board. A switching converter makes 3.3 V straight from the trunk or from USB. 33 uH coil (SMNR5040-330MT), 2.2 uF 100 V input and two 22 uF output capacitors, 31.6 k and 10 k 1 percent feedback resistors. | [TI LMR51606XFDBVR](https://www.ti.com/lit/ds/symlink/lmr51606.pdf), SOT-23-6 | 4 to 65 V in, 70 V absolute maximum, 0.6 A, junction -40 to 150 C |
| 3.3 V over-voltage clamp | An SMF5.0A across the 3.3 V rail. If the converter fails shorted, it holds the rail down until the trunk fuse blows. Without it, 24 V would reach the processor and watchdog. | SMF5.0A, SOD-123FL | Starts to conduct at 6.4 V, so the processor would probably be damaged. The watchdog has its own clamp, so it survives and turns the outputs off. Test this fault on a spare board. |
| Input protection | Fuse in a holder, suppressor across the input, then a series Schottky diode for reverse polarity and a 63 V bulk capacitor | Littelfuse 0154001.DRT 1 A slow fuse and holder, SMBJ28CA, SS110 | SMBJ28CA: 28 V standoff, 45.4 V clamp at 13.3 A, works in both directions. SS110: 100 V, 1 A. Both are surface-mount with two large end pads. |
| Master switch | One PNP transistor that feeds the outputs of all the circuit modules, turned on only by the watchdog chip through an MMBT5551. Its 3.3 k base resistor dissipates about 0.22 W at 28 V, so it is a 0.5 W 1210 part. | BCX53-16 | 80 V, 1 A, -55 to 150 C, SOT-89 |
| Watchdog (heartbeat detector) | A retriggerable timer. Every heartbeat pulse restarts its countdown. If the pulses stop, its output goes off and stays off until they return. It responds to edges, so a pin stuck high or low both count as stopped. The chip holds two timers: both watch the heartbeat, and the first also holds the second in reset, so either one timing out turns the outputs off. A 10 k resistor holds the heartbeat pin low while the processor is in reset. | Nexperia 74HC123D in SOIC-16. Each timer has a 110 k 1 percent resistor and a 1 uF X7R capacitor, both 1206. No discharge diode is fitted: its leakage when hot would shorten the timing, and the 3.3 V rail should fall slowly enough not to need one. Check this on the first board. A 220 ohm resistor and a 5.1 V zener clamp the chip’s own supply, and a 1 k resistor feeds its heartbeat input. | Worst case from `sim/watchdog.py`: outputs off about 25 to 92 ms after the last pulse, including the switch. No single timing part can keep the outputs on. A failed chip could hold the master switch on, but the channel switches still turn off, and the master switch test finds it. |
| Button inputs | One optocoupler per button, AC-input type so polarity does not matter. Series resistor of 3.3 k, which gives about 5.5 mA with 20 V at J1 and 8 mA at 28 V, 0.2 W. Use a 0.5 W part in 1210. Filter on the collector, pull-up to 3.3 V. The input’s light is on this side too, because in series with the contact it would cut the current below 5 mA. | Lite-On LTV-354T-A, SOP-4 with 2.54 mm pitch | -55 to 110 C, AC input, 3.75 kV, per LCSC’s listing |
| Feedback inputs | The optocouplers are on the modules. On the controller, each wire has a 10 k pull-up to 3.3 V, then 10 k and 1 uF, which filters for about 10 to 20 ms. | | |
| Display port | 3.3 V I2C, shared with the circuit modules, so a bad cable there stops only the display and metering. Pull-ups, protection array at the connector, resettable fuse on the 3.3 V pin | [Newhaven NHD-0420AZ-FSW-GBW-33V3](https://newhavendisplay.com/content/specs/NHD-0420AZ-FSW-GBW-33V3.pdf) | 3.0 to 3.5 V, 2.5 mA maximum plus a 20 mA typical backlight, 2.54 mm pins, -20 to +70 C operating, -30 to +80 C storage |
| Display board | Not designed yet. Small board on the display’s pins: an MCP23008 drives the display in 4-bit mode and an MMBT3904 switches the backlight, with a trimmer for contrast. Four loose wires with crimped plugs run to J4. | Microchip MCP23008-E/SO, set to I2C address 0x21 | Its address must stay clear of the modules, 0x28 to 0x2B |
| USB | Upright surface-mount USB-C receptacle in the right-hand strip of the case, behind the filler plug, 5.1 k resistors on both CC pins. A protection array sits right behind the receptacle. USB and trunk power may be connected together: D3 (from the trunk) and D4 (from USB) feed the 3.3 V converter from whichever voltage is higher, so the trunk wins when both are present, and neither feeds back into the other. If D4 fails shorted, 24 V must pass a resettable fuse (1812L050/60) to reach the USB connector, where an SMF5.0A clamp holds it down until the fuse trips. Test this fault with a dummy load, not a computer. A 1 k resistor across the USB supply drains D4’s leakage. USB power never reaches the 24 V side, so the outputs cannot turn on from USB alone. Use a laptop on battery or a USB isolator when the trunk is connected, because USB ties the computer’s ground to the trunk’s GND. | G-Switch GT-USB-7051A, USBLC6-2SC6 | -40 to 85 C per the seller's page. The footprint is KiCad’s own for this part. USB data is on GPIO19 and GPIO20 of the module. |
| Status LED | Surface-mount 5 x 5 mm RGB LED, common cathode, about 3 mA per colour from its own pins, so a stuck display bus cannot freeze it. | GL5050RGB01-A | -40 to 85 C. Green and blue have little headroom on 3.3 V, so check brightness on the bench. |
| Echo absorber | 120 ohm (R1) in series with 4.7 nF, 100 V X7R (C32) across the CAN pair, next to J1. See Trunk cables. | KEMET C315C472K1R5TA | Voltage and type from the part number. Stock not checked. |
| CAN protection | One surge clamp from each CAN line to GND at J1, sized for a long outdoor cable. The 33 V standoff is above the trunk’s 28 V, so a trunk wire touching a CAN line does not make it conduct. | Two SMBJ33CA | 53.3 V clamp at 11.3 A, inside the CAN chip’s +/-58 V. Each adds about 390 pF, per LCSC’s listing, which is included in the cable simulation. |

**How the fail-safe works:** Each output passes through two switches in series. The master switch, on the controller, feeds all the modules and is enabled only while the watchdog chip sees heartbeat pulses. Each module has its own switch, enabled by its own command wire. A heartbeat pin stuck high or low gives no more edges, so the timer runs out, the master switch opens and every output drops. A channel switch that fails shorted is still cut off by the master switch. A master switch that fails shorted leaves each channel under command, and the firmware finds it at start-up by reading the master rail before the heartbeat starts. The heartbeat must be toggled by the control loop itself. A hardware PWM channel would keep running after a crash and defeat the purpose.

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
| One command wire stuck high | That output stays on, and its check pin shows it | The firmware stops the heartbeat, and every output turns off |
| Heartbeat pin bridged to CAN transmit next to it | CAN traffic could keep the watchdog fed during a partial hang | It takes two failures to matter. The master switch test finds it, because the 24 V does not drop. |
| Bus contact 1 bridged to contact 3, or 2 to 3 | 24 V is shorted to GND, limited by the trunk fuse or F3 | Outputs off, or feedback reads as if every contactor were closed and is reported |
| Bus contact 1 bridged to contact 2 | The outputs' 24 V bypasses the master switch | The same as a master switch stuck on. The master switch test finds it. |
| Bus contact 2 bridged to contact 4 | 24 V reaches command 3. It may destroy the processor and the selector chip on each module | The heartbeat stops with the processor, so the outputs go off |
| A module's selector chip, U4, connects the wrong command wire | That module follows another channel's command | Its feedback goes to the wrong wire too, so the wiring check at commissioning finds it only if metering shows the current in the wrong place. Later, it shows as a mismatch whenever the two channels differ. |
| A number contact loose | Two modules take the same number, or nothing changes | Caught at start-up. See `sim/report.html` |
| A number contact on the first of four modules shorted to 3.3 V | All four modules take the wrong number | **Not caught by the firmware.** It would switch the wrong circuits. Confirming each circuit at commissioning finds it. A short that appears later shows as the wrong load turning off. |
| BOOT or RESET stuck down | The processor stays in reset, or waits for programming at the next start | Outputs off |

What the review leaves open:

- **D7 can get hot.** If R2 opens, the converter feeds D7 about 5 W and the trunk fuse may not blow. D7 is expected to fail shorted, which turns everything off. Test this on a spare board and watch for burning.
- **Start-up of the watchdog chip.** Its output may come on briefly when power arrives. The commands are held low then, so the outputs stay off. Measure it on the first board.
- **Firmware bugs.** The watchdog catches a stopped program, not a wrong one. The base unit's permit messages are the second check.

## Wiring and setup mistakes

What happens if a wire goes to the wrong place or something is set wrong. The module's own terminals are covered in its PRD.

| Mistake | What happens | How it is found |
| --- | --- | --- |
| Trunk 24V and GND reversed at J1 | The series diode blocks it. Nothing is damaged | The power light stays off |
| 24 V on CANH or CANL | No damage. The CAN chip withstands 58 V, the clamps do not conduct below 33 V, and C32 blocks steady current | No CAN light, and the base unit does not see any box |
| CANH and CANL swapped | No communication. Outputs stay off | As above |
| Display plug pushed onto J3 | 24 V reaches the display board and may destroy it. The controller is not harmed | The display stays blank. Switching carries on |
| Fewer modules than circuits set up, or a gap between them | A gap breaks the numbering, so two modules can take the same number | The firmware counts the modules at start-up and keeps every output off until the count and numbers are right |
| Two modules swapped, each place keeping its own wires | Nothing changes. The number belongs to the place on the rail | Nothing to find |
| Two modules' wires swapped, or a module moved together with its wires | The wrong circuit is shed. Metering, feedback and output all move together, so the firmware cannot tell | A person: at commissioning, switch each circuit and confirm that the right load goes off. Label each module with its circuit |
| A fifth module | It has no slot. The rail connectors for four circuits have four slots, and a module gets its power, command and number only through one. If someone added another connector, the fifth would take number 0 again and follow channel 0 | Prevented by the parts fitted. The firmware could not tell |
| A module or the controller pulled out or clipped in with the power on | Phoenix's data sheet does not say that this is allowed. Taking the controller out turns every output off | Turn off the 24 V first |
| Module clipped in upside down | It should not plug in, because its pins are off-centre. Check on a real case | The case does not seat |
| A second unit without its echo absorber, or two bus speeds | CAN errors | The base unit reports the error count |
| Override switch left on | The load stays on when shed | Feedback does not match the command, and it is reported |

The numbering rows come from `sim/numbering.py`. The rest were worked out from the circuit and the data sheets, not tested. The firmware checks still have to be written.

## GPIO allocation

This is the allocation for the ESP32-S3-WROOM-1-N8, arranged so that signals leave the module on the side facing their parts. Do not substitute an R8 module: its memory uses GPIO35 to 37. The master rail sense must stay on GPIO1 to 10, which can still measure while wireless is on. Three strapping pins (GPIO3, GPIO45, GPIO46) are left unconnected, and the fourth, GPIO0, is used only for BOOT.

| Function | Pin | Direction | Note |
| --- | --- | --- | --- |
| Command 0 to 3 | GPIO18, 8, 9, 4 | Out | Each module has its own pull-down |
| Feedback 0 to 3 | GPIO7, 15, 16, 17 | In | Low when the normally closed contact is closed, meaning the contactor is open |
| Buttons 0 to 3 | GPIO38, 37, 36, 35 | In | Low when pressed |
| Master rail sense | GPIO10 | Analog in | Divider from the switched 24 V, through its own 10 k protection resistor |
| Heartbeat | GPIO11 | Out | Feeds the watchdog chip; toggled by the control loop |
| CAN transmit, receive | GPIO12, GPIO13 | Out, in | The CAN controller can be routed to any pin |
| I2C data, clock | GPIO5, GPIO6 | Both, out | Display and circuit modules |
| RGB status light | GPIO14, 21, 47 | Out | Red, green, blue. The CAN light is driven by hardware. |
| USB | GPIO19, GPIO20 |  | D- and D+ |
| BOOT button | GPIO0 | In | Strapping pin, pull-up |
| Console | GPIO43, GPIO44 |  | To the test header J7 only |
| Spare | GPIO1, 2, 39 to 42, 48 |  | Not connected |

The CAN chip's standby and shutdown pins are tied low.

## Door display and buttons

**What the door shows and does**

- **Display:** four lines of 20 characters, one line for each circuit: its name, on or off, mode, and amps or watts. A fault takes over a line and stays until it is cleared. The box's name and number show for a few seconds at start-up and while a button is held.
- **Four buttons,** one for each circuit, beside its line. Tap for automatic or forced off, hold for 3 seconds for forced on. The full rules are under Required behaviours, 5.
- **Cold:** the display may go blank below -20 C. Buttons and switching keep working.

**Parts**

| Part | Choice | Status |
| --- | --- | --- |
| Display | Newhaven NHD-0420AZ-FSW-GBW-33V3, 20 x 4 characters, 3.3 V, -20 to +70 C | Chosen |
| Display board, LS-RU-DISP | A small board on the display's own pins: MCP23008 I2C chip at address 0x21, a transistor for the backlight, a contrast trimmer | Not designed |
| Buttons | APEM IR series, 16 mm, IP67, momentary | Exact part not picked |
| Cables | Four wires from J4 to the display, five from J3 to the buttons, up to 0.5 m, with a loop at the hinge | Plugs and crimps not picked |

The display and buttons need holes or a window in the door. They must keep the box's weather rating, and their place is not fixed yet.

## Line-voltage parts

None of these is our own design. They sit on the line-voltage side of the partition, except for the low-voltage terminals of the relay and sensors. The contactors are under Circuits it switches.

| Part | What it does | Choice | Still open |
| --- | --- | --- | --- |
| Contactor | Switches the circuit | ABB DP30C3P-1, DP40C3P-2 or DP60C3P-2, by circuit | |
| Feedback contact | Shows that the contactor opened. Clips onto its side | ABB CADP40-11, normally closed side | Its smallest load, and its size |
| Interface relay | Lets 24 V switch the contactor's coil. 4 kV between its sides | Phoenix PLC-RSC-24DC/21 | |
| Fuses | Protect the thin wires to the coil and voltage sensor. One for each hot wire, none in the neutral | Edison EHCC2DU for 240 V, EHCC1DU for 120 V | Fuse sizes; two wires in one terminal |
| Override switch | Turns the contactor on by hand if the electronics fail. It bypasses the relay | ABB E211-16-10 | Its approval mark |
| Voltage sensor | A small transformer: line voltage in, 0.333 V out | Magnelab SPT-0375-300 | Temperature rating, Class 2 status |
| Current sensor | A ring around the hot wire, 0.333 V out. Two for a range or dryer | Continental CTML-0350 | -25 C, supply |
| Terminals | Join the neutral and ground of each circuit | Konnect-It KN-T4, KN-P4-2-2 and KN-G4 | CSA acceptance |
| Box, plate, partition and duct | Hold it all and keep line voltage apart | Bud NBF box and steel plate, flame-rated sheet, steel duct | Heat |

**The override switch defeats shedding.** While it is on, the load stays on without the base unit's permission. The feedback check reports it at once.

## Mechanical

- **Case:** Phoenix Contact BC 71,6. It is 71.6 mm along the rail, 89.7 mm across it and 62.2 mm deep. The base is black, the upper part is light grey with vents, and a clear lid over the middle hinges open. The STATUS light shows through the lid. The PWR and CAN lights are under the grey part, so take that off to see them.
- **Rail:** upright, with the controller at the top and the circuit modules below it, touching each other. An end bracket at each end stops them sliding. **Fit only as many module slots as the box has circuits, up to four, and cut the rail to length:** 97 mm plus 17.8 mm for each module. That leaves no slot, and no room beside the end bracket, for a fifth module.
- **Board:** 86.4 x 67.7 mm, 1.6 mm thick, two layers, black solder mask with white printing. The notches at the sides are for the case. No screws.
- **Plugs:** the case has an open strip at each end, 11 mm wide. TRUNK is in the lower half of the left strip. BUTTONS and DISPLAY are in the lower half of the right one. Snap-in filler plugs close the upper halves. USB and the test header are behind the right-hand filler plug.
- **Antenna:** the radio is off, and nothing depends on it. The processor's antenna is at the top edge, so wireless can be used later. The case is plastic, but its range inside this box, beside a steel plate, has not been checked.

Parts for one controller case:

| Part | Phoenix number |
| --- | --- |
| Lower part, BC 71,6 UT HBUS BK | 2896267 |
| Upper part, BC 71,6 OT U11 KMGY | 2896050 |
| Clear hinged lid, BC 71,6 DKL S TRANS | 2896128 |
| Two filler plugs, BC 35,6 BS U11 KMGY | 2896209 |
| Rail connector for the controller, HBUS 71,6-16P-1S BK | 2896296 |
| Rail connector for the modules: HBUS 35,6-16P-2S for one or two, HBUS 53,6-16P-3S for three, two of the 2-slot ones for four | 2896319, 2896322 |
| Cover caps for the open end of the bus and for an empty slot, HBUS-B SET BK | 2278173 |

With one circuit, the second slot of the 2-slot connector stays empty and gets a cover cap. Not confirmed: the case's temperature rating, which Phoenix has to give, and the fit of our board in a real case.

### Inside the single-circuit box

Open `images/box-3d.html` in a browser to turn the box around, open the door and pick out wires. `images/make_box_3d.py` builds it from the same positions as the drawings and from the real boards. The bought parts have their real shapes, from `images/make_models.py`:

| Where the shape comes from | Parts |
|---|---|
| The maker's own 3D file | Fuse holders, ground terminal, full-size neutral terminal, end brackets |
| Built from the maker's dimension drawing | Box and door, contactors, override switch, four-wire neutral terminal, current sensor, voltage sensor, lever connectors, cable glands, DIN rail, controller and module cases |
| Outline only, details guessed | Relay, feedback contact, M12 socket |

ABB calls its own contactor drawings approximate, and some depths were scaled off the drawings, good to about 1 mm. Steel plate corners, wire paths and the door display's position are ours. `images/check_fit.py` looks for parts or wires that run into each other in all nine versions, and finds none. `images/get_models.sh` downloads the makers' files, which stay out of git because no licence is stated for them.

![The box in 3D, range or dryer version](images/box-3d.png)

240 V circuit:

![Inside the box with a 240 V circuit](images/box-240v.png)

240 V range or dryer circuit, with a neutral:

![Inside the box with a 240 V range or dryer circuit](images/box-240v-neutral.png)

120 V circuit:

![Inside the box with a 120 V circuit](images/box-120v.png)

- **Box:** Bud NBF-32422, 350 x 250 x 150 mm outside and about 326 x 226 x 135 mm inside, with Bud's steel back plate NBX-32924, 324 x 223 mm. It is the outdoor version, UV-stabilized with a clear door, rated -40 to +75 C, NEMA 4X, UL 508. Bud's NBF-322xx boxes are for indoor use only. The next size down, about 280 x 178 mm inside, is too small. The NBF-32424 is the same box 30 mm deeper, if the door display needs the room. The ground terminal's metal foot joins the plate through its rail, so put lock washers under that rail's screws and check the joint with a meter. The door hinges along the bottom edge and latches at the top. Everything fixes to the plate, so the only holes in the box are for the cable glands, the M12 socket, and the display and buttons in the door.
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
- **Rails:** three pieces: one for the ground terminal, fuses and override switch, one for the relay, and an upright one for the controller and the circuit module.
- **Rail parts:** Edison EHCC2DU fuse holder (EHCC1DU for 120 V), ABB E211-16-10 override switch, Konnect-It KN-G4 ground terminal and KN-EB3 end brackets. The KN-G4 takes one 12 to 4 AWG wire on each side: supply on top, load below.
- **Contactor tabs:** the full-size wire enters its lug between two push-on tabs, with under 1 mm to spare on each side for a 6 AWG wire. Try the insulated push-on connectors on a real contactor before ordering a quantity.
- **Voltage sensor:** 57 x 46 x 37 mm and about 490 g, flat on the plate, held by two #8-32 screws from behind into its own threaded holes.
- **Controller and circuit module:** one below the other on the upright rail, joined through the rail. The sensor wires go into the module's left end, and the relay and feedback wires into its right end. The trunk cable runs from the M12 socket in the bottom wall to the TRUNK plug. The button and display cables go to the door, on the hinge side, with a loop so that it can open.
- **Range or dryer circuit:** the same as the 240 V box, plus a neutral terminal and a second current sensor on L2, facing the other way. The neutral is never switched. Its terminal is a Konnect-It KN-T4, 12 to 4 AWG, one wire on each side. The two sensors' leads join in two 3-way lever connectors on the back plate, one for + and one for -, and a single pair goes on to the circuit module. They are WAGO 221-413, 18.8 x 18.6 mm. The circuit module PRD explains how the two sensors work together.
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
- **Boards:** one controller and two circuit modules below it on the upright rail, channels 0 and 1.
- **Each circuit has its own** contactor, feedback contact, relay, fuses, override switch, voltage sensor and current sensors, chosen as in the single-circuit box.
- **Cables:** each is cut once and runs straight through, in at the top and out at the bottom. About 319 mm of cable crosses the box. The tightest wire is L2 of the second 240 V circuit, which needs 312 mm. In the other two versions it is ground or L2 of the first circuit, at 291 and 303 mm.
- **Neutrals:** each circuit has its own neutral terminal. Never join them, because each neutral must return on its own cable. The grounds are joined to each other and to the plate through the rail.
- **Wiring duct:** the same 17 mm steel channel as in the single-circuit box, running the width of the box. Sensor signals from the two circuits share the duct but are never joined.
- **Heat:** not calculated. Two contactors and two loads give off more heat than one, so check the inside temperature with both circuits at full load.

### Inside the four-circuit box

Four circuits use every channel. `images/make_box4.py` draws four 240 V, four 120 V, or two of each, and `images/box-3d.html` shows all three.

![The box with four 240 V circuits in 3D](images/box-four-3d.png)

![Inside the box with four 240 V circuits](images/box-four-240.png)

![Inside the box with four 120 V circuits](images/box-four-120.png)

![Inside the box with two 240 V and two 120 V circuits](images/box-four-mixed.png)

- **Box:** Bud NBF-32440, 634 x 534 x 180 mm outside and about 593 x 493 x 160 mm inside. Bud lists a steel back plate, NBX-32940, of 575 x 465 mm. Its site does not say which box each plate fits, so confirm the pair before ordering.
- **Layout:** every circuit is the same column, 118 mm wide: contactor, current sensors, voltage sensor, then a rail with its fuses, override switch, relay, neutral and ground terminals. An installer learns one column and repeats it. A 120 V column has a smaller contactor, one fuse and one current sensor.
- **Cables:** each is cut once and runs straight through. About 493 mm of cable crosses the box. The longest wire needs 462 mm.
- **Wiring duct:** all low-voltage wires run in a 26 mm wide, 25 mm deep steel channel with a lid, made like the one in the single-circuit box, straight through the partition. Mains wires cross over the lid and never share the duct.
- **Boards:** one controller and four circuit modules below it on the upright rail, channels 0 to 3.
- **Neutrals:** four separate terminals, never joined.
- **Heat:** not calculated. This is the hottest version, with four contactors and four loads.
- **Three circuits:** use this box, leave the last column empty and fit three modules, with no gap between them.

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

## The board

![The controller board from above](images/board-top.png)

`hardware/make_board.py` places and builds it, and also checks for overlaps. All 121 parts fit. `images/board-3d.png` shows it in 3D.

- **Lower left:** trunk power. It goes from J1 to the fuse, then through the surge clamp, the polarity diode and the bulk capacitor to the 3.3 V converter. The CAN clamps, the echo absorber and the CAN chip sit beside the CAN pins.
- **Upper left:** the label, the power and CAN lights, the watchdog with its timing parts, and the master switch it controls.
- **Top middle:** the rail bus pins, on the back, with the filters for the four feedback wires below them.
- **Upper right:** the processor, the test header and USB.
- **Lower right:** the status light, RESET and BOOT in one row, then four identical rows for the buttons, next to their plug.
- **Label:** a bare copper frame carries the names of the system, unit and board, the number of channels, the revision and the rating, with a white strip to write the serial number on.
- **Printing:** connectors have a title and a name on every pin. Lights, buttons and the fuse are labelled with what they do. Other part names are in the KiCad files only.
- **Surface-mount** except for the connectors, the bulk capacitor and C32.
- The layout borrows from two Adafruit open designs, the [Metro ESP32-S3](https://github.com/adafruit/Adafruit-Metro-ESP32-S3-PCB) and the [RP2040 CAN Bus Feather](https://github.com/adafruit/Adafruit-RP2040-CAN-Bus-Feather-PCB): protection sits right behind its connector, power parts follow the order the current flows, and each regulator has its capacitors against it.

## Circuit modules

![A circuit module](images/metering-3d.png)

One module switches and meters one circuit. It has the output for the interface relay, the input for the contactor's feedback contact, and a metering chip for that circuit's voltage and current sensors. It never touches line voltage. See [LS-RU-METER PRD](metering/LS-RU-METER%20PRD.md).

## Schematic

The schematic is a KiCad 10 project in `hardware/`: open `LS-RU-CTRL.kicad_pro`. `hardware/LS-RU-CTRL.pdf` is a printout. There is one sheet each for power, processor and USB, CAN, master switch, rail bus, watchdog, buttons and display.

- Every part comes from the project's own library, `LS-parts`, which holds its symbol, footprint and maker's part number.
- `hardware/make_schematic.py` wrote the files and `hardware/make_board.py` builds the board. Both overwrite edits made by hand, so stop running them once you edit in KiCad.
- `hardware/route_board.py` draws the power copper. The other tracks are in `hardware/tracks.json`. They came from [KiCadRoutingTools](https://github.com/drandyhaas/KiCadRoutingTools) and a small router of our own. If a part moves, run `hardware/prepare_route.py` and route again.
- KiCad's electrical rule check passes with no errors or warnings. The design rule check passes with no errors and nothing left unconnected. Its remaining warnings are short track ends, one doubled hole and three notes about footprints.
- Every part has a 3D shape. The RGB light, fuse holder, resettable fuses and USB socket use simple shapes from `hardware/make_3d.py`. The USB socket's height, 10.5 mm, comes from the seller's page and is not confirmed.

## Before ordering boards

1. Check the remaining footprints against the makers' drawings. The status light, optocouplers and coil are done. The USB socket is KiCad's own footprint for that part.
2. Try a bare board of each kind in a real case with a real rail connector.
3. Export fabrication files with a parts list and placement file for assembly.
4. On the first boards, measure what `sim/report.html` lists at its end.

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
- [PLC-RSC-24DC/21 product page, Phoenix Contact](https://www.phoenixcontact.com/product/2966171)
- [DeviceNet M12 receptacle data sheet, Lumberg](https://www.mouser.com/datasheet/2/46/DN0936DMC151-1314797.pdf)

The data sheets for the parts in the “Checked” column, the display and the ABB catalogue were checked directly, except where a row says otherwise. The rest were read as search results and product-page extracts.
