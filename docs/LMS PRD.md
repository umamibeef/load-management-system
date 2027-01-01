# Load Management System (LMS): PRD

Dec 31, 2026 · @Michel Kakulphimp

This document says what the Load Management System (LMS) must do and why. How it is built is in the [remote unit design](Remote%20unit%20design.md) and the [switching module design](Switching%20module%20design.md).

## Purpose

When a signal says so, the LMS must turn off chosen circuits, and it must turn them back on when the signal ends. The first use is a home with solar panels, a battery and an inverter. In an outage the inverter powers the whole house, and it can only supply so much. A heat pump, a hot water tank, EV chargers and an induction range running together can overload it, and if it shuts down, the house loses all its power. Turning the large loads off eases the strain on the inverter and keeps the rest of the house running. The LMS must do this without anyone touching a breaker, and it must fail towards off.

![Five cutaway pictures of a house with solar panels, a battery and an inverter. Grid on: everything runs. Outage without the LMS: the heat pump, hot water tank, EV chargers, induction range and everything else load the inverter at once, it overloads and the house goes dark. Outage with the LMS: those large loads are off, and the bedrooms, living room and kitchen still have power. Cooking in an outage: the range is on, and the other large loads stay off. Grid back: the LMS turns the large loads on again one at a time](images/why.jpg)

## The system

![A shed signal into the base unit, and a cable to each remote unit](images/trunk-star.svg)

What each part does when the grid fails and when it returns:

![The house with the grid on and in a power outage. In the outage the battery keeps the lights and fridge on, and the remote unit opens the contactor of the range or dryer. When the grid is back, circuits return one at a time](images/power-outage.svg)

| Element | Purpose |
| --- | --- |
| Shed signal | A dry contact from other equipment that says when to shed |
| Base unit, LMS-B | Passes the shed signal on to the circuits, powers the remote units, keeps names and history |
| 24 V supply | Comes in on the network cable (PoE) and powers everything on the low-voltage side, with a battery as backup |
| Trunk cables | One to each remote unit, with 24 V and CAN |
| CAN network | Carries permits, states and readings |
| Remote unit, LMS-R | A box that switches 1 to 16 circuits, placed where their cables run |
| Controller, LMS-C | Runs one remote unit |
| Switching module, LMS-S | Switches one circuit, and meters it when sensors are plugged in |
| Display board, LMS-D | Behind the display, on the front of the box. Shows the state and lets a person force a circuit on or off |
| Line-voltage parts | Contactors, interface relays, fuses, override switches and, where metering is wanted, sensors |

**How one shed must work**

1. The shed signal's contact opens.
2. The base unit clears the permits and sends them on CAN at once.
3. The controller turns off each circuit's command.
4. The switching module turns off its 24 V output, and the interface relay opens.
5. The relay cuts the contactor's coil, and the contactor opens the circuit.
6. The contactor's feedback contact confirms it, as do the metered amps where there are sensors, and the remote unit reports it to the base unit.

**What must happen when something stops**

| If this stops | Then |
| --- | --- |
| The shed signal: wire broken, or its source without power | Every circuit is shed |
| The base unit | Every remote unit opens its circuits within 3 seconds |
| The house power | The LMS carries on from its battery. The contactors open, because their coils are fed by the circuits they switch |
| The 24 V, battery included | Every contactor opens at once |
| One trunk cable, broken or unplugged | That remote unit opens its circuits. The others carry on |
| CAN, shorted anywhere | Every remote unit opens its circuits after 3 seconds |
| A controller, hung | Its outputs drop within 100 ms, by hardware |
| One part of a switching module | It cannot hold its circuit on when both the command and the master switch are off |
| The link between the controller and its modules, broken or shorted | Every circuit of that remote unit opens and stays open until the box restarts |
| Display, buttons or metering | Switching carries on |

## Names

Each thing must have one name, used the same way on the boards, in the drawings and in the firmware.

| Name | What it is | Short code |
| --- | --- | --- |
| Load Management System | The whole system | LMS |
| Shed signal | The dry contact that tells the base unit when to shed. Closed means that the circuits may be on |  |
| Base unit | The one box that takes the shed signal and powers the remote units | LMS-B |
| Remote unit 1 to 4 | A box with one switching module for each of its circuits, up to 16. The base unit gives it its number, and a person can give it a name. | LMS-R |
| Controller | The main board, one in each remote unit | LMS-C |
| Switching module | The plug-in board that switches one circuit and can also meter it, 1 to 16 in each remote unit | LMS-S |
| Display board | The small board behind the display | LMS-D |
| Rail bus | The connection in the DIN rail that joins the controller to the switching modules |  |
| Trunk cable | The cable that carries 24 V and CAN from the base unit to one remote unit. Each remote unit has its own. |  |
| Channel 0 to 15 | Everything that belongs to one circuit in a remote unit. The module next to the controller is channel 0, the one below it is channel 1, and so on. |  |
| ALL OFF | The wire in the rail bus that turns every module off at once |  |
| Circuit 0 to 15 | The household circuit that the channel with the same number switches |  |
| Button | One of the four buttons beside the display. Each works on the line next to it |  |
| Contactor | The part that opens and closes the circuit's own wires |  |
| Interface relay | The small relay between a switching module and a contactor's coil |  |
| Override switch | The switch inside the box that turns a contactor on without the controller |  |
| Current sensor | The ring around a circuit's wire, one or two for each circuit. Optional |  |
| Voltage sensor | The sealed transformer that gives the switching module a small copy of the circuit's voltage. Optional |  |
| Priority | A circuit's place in the order in which circuits may be on. 1 comes first |  |
| Size | How many watts a circuit counts for in an outage. A person enters it, for example from the nameplate |  |
| Outage limit | How much the LMS circuits may use together in an outage. A person sets it for the house |  |
| Inverter limit | How much the inverter may supply to the whole house in an outage before circuits go off. Optional |  |

- “Box” means only the enclosure.
- Order codes and files use the short code and the revision, for example `LMS-C rev A`. Serial numbers add three digits: `LMS-C-A-001`.

## Safety principles

Safety outranks every other requirement here. Where a requirement conflicts with one of these principles, the principle wins.

1. The safe state is every contactor open. Loss of power or of the trunk, a reset, a firmware hang and any detected fault must lead there.
2. No single failed part on our boards may close a contactor or hold one closed.
3. Our boards must never carry, switch or sense line voltage.
4. Power on our boards must be limited by a Class 2 output, a fuse at the input and current-limited outputs.
5. Every part must run well inside its ratings, surges included.
6. Every fault must be visible: on CAN, on the display and on a light.
7. A nuisance trip is acceptable and a failure to open is not. When in doubt, the circuit must open.
8. Forcing a circuit on must be a deliberate act by a person at the box. It may override a shed, but never a lost trunk or a detected fault. The override switch (L5) is the one exception. It bypasses the electronics, for use when they have failed, and its use must show as a fault.
9. The box must not be relied on as a disconnect. The breaker is the means of isolation for anyone working on a circuit.
10. A contactor that has welded shut, or an interface relay that has stuck closed, must be reported. Nothing in this system can open that circuit: the breaker is the only remedy.
11. The design must be reviewed for failure modes before boards are ordered, and the first boards tested by inserting faults.

## Scope

**Circuits it must switch**

| Circuit | Breaker | Poles switched |
| --- | --- | --- |
| 120 V | 15 or 20 A | The hot |
| 240 V | 15 to 60 A | Both hots |
| 240 V range or dryer with a neutral | 30 to 60 A | Both hots. The neutral passes through |

- One remote unit must take 1 to 16 of these in any mix, each fully independent of the others.
- One system must take up to four remote units, so up to 64 circuits.
- Most boxes will switch one or two circuits. A small box must not cost more, or be larger, because a large one is possible.
- Our boards must never carry the circuit's current.
- Each of these loads must have its own wiring diagram: a 120 V load, a 240 V heating load, a 240 V motor, an electric vehicle charging station, and a range or dryer with a neutral.
- The installer must be able to cut the existing cable once, exactly where the box goes, with the supply side entering at the top and the load side leaving at the bottom, and no added cable.

**Not in scope**

- Three-phase circuits.
- Serving as a disconnect. The breaker isolates a circuit for anyone working on it.
- Protecting the inverter, the wiring or a load from overload. The inverter's own protection and the breakers do that. The LMS lowers how much the inverter is asked to supply.
- Control that depends on Wi-Fi, a cloud service or the internet.
- Isolated CAN. All units share one GND.

## Use cases

| # | When | The remote unit must |
| --- | --- | --- |
| 1 | The base unit sheds a circuit | Open its contactor at once |
| 2 | The base unit permits it again | Close the contactor, but no sooner than 30 seconds after it opened |
| 3 | The trunk cable is unplugged or the base unit stops | Open every contactor after 3 seconds without a permit |
| 4 | The controller hangs | Drop every output within 100 ms, by hardware |
| 5 | A contactor welds shut, or someone uses the override switch | Report that the circuit is on when it should be off, on CAN and on the display |
| 6 | Someone at the box wants a circuit on or off | Let them choose automatic, forced on or forced off with that circuit's button, and show it |
| 7 | A new box is plugged in | Announce itself, take a number from the base unit, and stay off until a person has confirmed and named it |
| 8 | The monthly test is due | Open its circuits for about 30 seconds, test the master switch, and close them again |
| 9 | A controller or module is replaced | Take over the old number and names, with nothing to set. A controller must be programmable at the bench from USB alone |

Each case must work for each circuit on its own.

## Shed signal requirements

The base unit does not decide when to shed. Other equipment decides, and tells it with one contact. The base unit does decide which circuits may come back during an outage, by the [priority requirements](#priority-requirements).

| ID | Requirement | Why |
| --- | --- | --- |
| G1 | The base unit must take its shed signal from a dry contact. Closed means that the circuits may be on, and open means shed | Any equipment with a relay can drive it. A broken wire then sheds, and so does a relay that lets go when it loses power |
| G2 | The base unit must feed the contact from its own 24 V, with at least 10 mA, through an isolated input | Relay contacts need some current to stay clean. A wiring fault must not reach the processor |
| G3 | When the contact opens, every circuit that follows the signal must be told to open within 0.2 seconds | The inverter carries those loads until they are off |
| G4 | The contact must have been closed for 60 seconds without a break before the circuits return to normal. The same wait applies after the base unit starts | Power can come and go when an outage begins or ends. The equipment that drives the contact may also need time to start |
| G5 | The state of the signal, and every change of it, must be shown and recorded | It tells a shed apart from a fault |
| G6 | The wires to the contact must have line-rated insulation wherever they share an enclosure with line voltage | The source is powered from the line |

**Example: a SolarEdge Home Load Controller** (SEM-DCS-N08-00, [data sheet](https://knowledge-center.solaredge.com/sites/kc/files/se-home-load-controller-datasheet-nam.pdf)):

- **Contact:** wire the signal to NO and COM of one of its two outputs. The contacts are potential-free and rated 8 A at 30 V DC.
- **Set it as Nonessential,** which is SolarEdge's default. It then [switches off for the whole outage](https://knowledge-center.solaredge.com/sites/kc/files/se-smart-energy-configurations-and-operations-application-note-nam.pdf) and returns to its earlier state when the grid is back.
- **Leave it switched on, with no time limit,** when the grid is up. Any schedule or solar-surplus mode set on it would shed the circuits too.
- **Place:** indoors, in its own enclosure. It is rated for -10 to +50 C and has no protection against water. It needs 120 or 240 V that stays on in an outage.
- **Compatible inverters:** SolarEdge Home Hub and Home Wave, with the SolarEdge Home Network card.

SolarEdge does not say how quickly the contact opens after the grid fails, what the contact does when the radio link or its own power is lost, how much current the contact needs, or whether its isolation is enough for a Class 2 circuit. These must be tested or confirmed with SolarEdge before the design is fixed.

## Base unit requirements

| ID | The base unit must | Why |
| --- | --- | --- |
| B1 | Turn the shed signal into a permit for each circuit, and send the permits once a second and at every change | Remote units open after 3 seconds without one |
| B2 | Build each permit in the same loop that reads the shed signal, with a counter that goes up by one each time | A crashed program whose CAN hardware keeps repeating the last message must not look alive |
| B3 | Let a person choose which circuits follow the shed signal, and give each circuit a priority. By default every circuit follows it | A circuit may be in a box for metering or control only |
| B4 | Turn circuits back on one at a time, by priority, 5 seconds apart. Each remote unit must keep its own circuits 5 seconds apart too, also after it was without power or messages | Several large loads starting together could overload the source again |
| B5 | Start with every permit off after a restart, until G4 is met, or until the wait in O2 is over | The safe state is off |
| B6 | Have a socket for each of four remote units, with 24 V, GND, CAN high, CAN low and shield | Each remote unit has its own cable |
| B7 | Protect the 24 V of each socket separately, at about 1 A. It must open for a short at the far end of the longest cable, and a short must not stop the other sockets | A damaged cable must take down one remote unit, not all. The cable itself limits a far short to about 2.3 A, which a 2 A fuse may carry for a long time |
| B8 | Meet the CAN network requirements, with the bus resistors where the cables meet | |
| B9 | Connect the shields and the supply's GND to earth, there and nowhere else | It keeps current out of the shields, and a line wire touching a low-voltage wire then trips a breaker |
| B10 | Give each new remote unit a number, keep it, and hold it off until a person confirms it | No address switches, and no unknown box switching loads |
| B11 | Let a person name each remote unit and circuit, and keep the names | The names appear on the displays and in every report |
| B12 | Ask each remote unit for a master switch test once a month, one at a time, at an hour the household picks | A master switch that has failed on shows in no other way |
| B13 | Show and keep every fault, mode change, switching and energy reading for at least a year | Faults have to reach a person |
| B14 | Take back the permit of a circuit in automatic that has gone off by itself, and return it like the others: after 30 seconds, one at a time, by priority | After a power dip, circuits in different boxes would otherwise start together |
| B15 | Sit in one box, indoors, in air from 0 to 30 C, with nothing above 60 V inside | It can then be opened without turning off a breaker |
| B16 | Take its power and its network connection from one network cable with PoE, from a switch that stays on in an outage. It must be possible to turn the battery off too | No wall socket is needed at the base unit, and no line voltage enters it |
| B17 | Serve a page on the home network, over the cable, behind a password, to set up the system and to see every circuit. Neither the page nor any other network command may force a circuit on | It has no screen of its own. A person who forces a load on must be at its box |

## Priority requirements

In an outage the inverter may have room for some of the large loads, but not for all of them at once. Priorities decide which ones run. They must work without any sensors.

| ID | Requirement | Why |
| --- | --- | --- |
| O1 | A person must be able to give each circuit a priority, a size, a size while its motor starts and the leg it is on, and set one outage limit for all LMS circuits together | The size of a load and the room to leave for the rest of the house differ from house to house |
| O2 | When the shed signal opens, every circuit that follows it must still go off at once. After 60 seconds, circuits may come back one at a time, by priority, as long as they fit under the limits in O1, O9 and O10 | The inverter gets time to settle first |
| O3 | With no outage limit set, every circuit must stay off until the shed signal ends. A circuit without a size must stay off too | Nothing may be assumed to fit |
| O4 | When a person forces a circuit on during an outage, circuits with the lowest priority must go off within 0.2 seconds until the rest fits. If the forced circuit has no size, all the others must go off | Turning on the range to cook can then pause the heat pump |
| O5 | When the person ends it, the other circuits must come back by the same rules, after their rest time | |
| O6 | A circuit that a person has forced off must take up no room | Its place can go to another |
| O7 | A circuit that does not follow the shed signal must stay on, and its size must count | It uses the same inverter |
| O8 | Every circuit turned off to make room must be recorded | It tells this apart from a fault |
| O9 | Each leg of the 240 V supply must have its own limit, half of the outage limit unless a person sets it. A 240 V circuit counts half on each leg. A circuit whose leg is not set must count in full on both | Two 120 V loads on the same leg can overload it while the total still fits |
| O10 | There must be room for the largest motor to start while every other permitted circuit runs, in total and on each leg. A person may set a higher limit for that moment | A motor draws several times its running power for a second or so, and a thermostat can start it at any time |
| O11 | A circuit that stays on without a command for 3 seconds must count at its size, and others must go off until the rest fits. If it has no size, all the others must go off | A contactor may weld, or someone may use the override switch. The inverter carries that load either way |

- **The limit depends on the sizes being right.** It counts what a person entered, not what is measured.
- **One motor at a time.** The room kept is for the largest start alone. The LMS cannot stop two motors that are already permitted from starting in the same second.
- **The LMS does not see the rest of the house,** unless it [reads the inverter](#inverter-reading-requirements). The limit must leave room for the lights, the fridge and everything else that is not on an LMS circuit.
- **Forcing on more than the limit is possible.** The person at the box has the last word, as in the safety principles.

## Inverter reading requirements

In an outage the inverter supplies the whole house, so its power shows what the sizes cannot: the loads that are not on an LMS circuit, and sizes that are wrong. Reading it is optional, and the LMS must work without it. The first inverter to support is a SolarEdge, over Modbus TCP.

| ID | Requirement | Why |
| --- | --- | --- |
| I1 | The base unit must be able to read the inverter's power, the charge of the house battery and the grid's state over the home network, and show them on its page | One place shows why circuits are off |
| I2 | Readings may only turn circuits off or delay their return. They must never replace the shed signal or allow a circuit that the other requirements keep off | The network is not reliable enough to switch loads on |
| I3 | A person must be able to set an inverter limit. When two readings in a row are over it in an outage, the circuit with the lowest priority must go off, then the next one every few seconds until the readings are under it. One that its sensors show to be idle goes last | The entered sizes may be too low, and the rest of the house changes |
| I4 | After I3 has turned a circuit off, none may come back for 15 minutes after the last reading over the limit. A circuit must not come back in an outage if its size and the last reading together are over the limit | Otherwise a circuit would come back, overload the inverter and go off again, over and over |
| I5 | A person must be able to set a charge to keep. Below it in an outage, every circuit that follows the shed signal must go off, until the charge is 10 points higher or the outage ends | It saves the battery for the lights and the fridge |
| I6 | A circuit that a person has forced on must stay on | Only the person at the box knows what has to run |
| I7 | Without a reading for 10 seconds, the other requirements apply as if there were no inverter. A circuit that I3 has turned off stays off for its 15 minutes, and one that I5 has turned off stays off until the outage ends or a reading shows enough charge | A lost network must not turn loads on |
| I8 | The base unit must only read from the inverter and never change a setting in it. A slow or broken network must not delay the shed signal | G3 |

**What is known about a SolarEdge,** from its maker's [technical note](https://knowledge-center.solaredge.com/sites/kc/files/sunspec-implementation-technical-note.pdf) unless another source is named:

- Modbus TCP is off until an installer turns it on. It works over the network cable and not over Wi-Fi.
- The inverter takes one connection at a time, so nothing else may read it this way. Home Assistant can take the same readings from the base unit.
- The note does not say how often the values change. It does not list the battery's charge or the grid's state. The registers for those two come from [an open-source project](https://github.com/WillCodeForCats/solaredge-modbus-multi), and some inverters refuse them.

With more than one inverter, only the one at the address entered is read, and its power is then not the whole house's.

## 24 V supply requirements

The supply has a small battery as backup. In an outage the house can go dark for a while before the inverter takes over. The battery keeps the displays and the history going through that gap. The page also needs the network switch and router to stay on. The battery cannot keep a large load on, because each contactor takes its power from the circuit it switches.

| ID | The supply must | Why |
| --- | --- | --- |
| P1 | Be approved for Canada, and limit each 24 V output that leaves the base unit, and the one to its controller, to Class 2, on mains and on battery | Only behind a Class 2 output can the low-voltage side do without an approval of its own |
| P2 | Give at least 54 W, which includes charging the battery | Four remote units with 16 circuits each take about 34 W on the longest cables. The base unit takes about 8 W and the battery up to 12 W |
| P3 | Be the only source of 24 V. The network cable must carry no power past the splitter | A second source could exceed the Class 2 limit |
| P4 | Be fed by a switch on the side that stays powered in an outage | The battery is for gaps, not for the whole outage |
| P5 | Have its negative connected to the house ground at the base unit | B9 needs it, and a network cable brings no ground |
| P6 | Keep the 24 V up when one trunk cable is shorted, until that cable's protection opens, on mains and on battery | Otherwise one damaged cable restarts every box |
| P7 | Run the whole system at full load for at least 30 minutes from a full battery | It covers the gap until the inverter starts |
| P8 | Change over to the battery and back without restarting the base unit or any remote unit | A restart holds every circuit off and ends every forced-on |
| P9 | Give 22.8 to 28 V at each trunk socket, on mains and on battery | The boards take up to 28 V (R1), and the cable lengths count on 22.8 V |
| P10 | Charge the battery by itself and protect it from running too low, and keep working from the mains when the battery is empty, worn out or missing | Nobody looks after it |

## Trunk cable requirements

| ID | Each cable must | Why |
| --- | --- | --- |
| T1 | Run from the base unit to one remote unit | There is no route for a cable from one box to the next |
| T2 | Be no longer than the table below allows | At least 20 V must reach the box, and CAN is simulated up to 100 m |
| T3 | Have two twisted pairs, one for power and one for CAN, and a shield. The CAN pair must be 120 ohm | The wrong pair picks up noise and echoes |
| T4 | Be rated for where it runs: outdoors, or in the ground | |
| T5 | End in an M12 connector at the box | A box must unplug without tools |
| T6 | Have its shield earthed at the base unit only | |

Longest cable, by the number of circuits in the box:

| Circuits | Power at the box | 22 AWG | 20 AWG | 18 AWG or thicker |
| --- | --- | --- | --- | --- |
| Up to 4 | 4.8 W | 95 m | 100 m | 100 m |
| 5 to 8 | 6.0 W | 75 m | 100 m | 100 m |
| 9 to 12 | 7.3 W | 60 m | 100 m | 100 m |
| 13 to 16 | 8.5 W | 50 m | 85 m | 100 m |

Worst case: 22.8 V at the supply, every circuit on, copper at 50 C. If a cable splits, the shared part carries both boxes, so allow half the length.

## CAN network requirements

### Bus

The base unit and all remote units must share one CAN bus: classic CAN, 11-bit and 29-bit IDs, 50 kbit/s.

CAN lets every unit share one pair of wires. Each message has a priority and is checked, and the sender repeats it if anyone reports an error. It works over long cables and in electrical noise, and a unit that keeps failing takes itself off the bus. The ESP32-S3 has it built in. RS-485 would need one unit to ask each of the others in turn, and those checks would have to be written by hand.

### Topology

Each remote unit must connect to the base unit by its own cable, a star. Each box is cut into the cable of the appliance it switches, so the appliances decide where the boxes go. There is no route for a cable from one box to the next, only from the base unit to each box. The bus must also work if a cable splits on the way.

A signal runs down a cable at about 5 ns per metre and bounces off any end that is not absorbed. CAN normally avoids this with one line and a 120 ohm resistor at each end. A star has more than two ends, so it needs another way to absorb the echoes. The table compares layouts for four boxes. A layout is usable if every unit reads every bit correctly in time, and if the signal is strong enough (1.5 V).

![Five ways to wire CAN to four boxes](images/can-topologies.svg)

| Layout | Echoes gone after | Signal | 50 kbit/s | 125 kbit/s | For this project |
| --- | --- | --- | --- | --- | --- |
| Line from box to box, 50 m each | 1.2 µs | 1.64 V | Works | Works | Rejected: it needs a cable from each box to the next, and there is no route between them |
| Line with 2 m branches | 1.5 µs | 1.64 V | Works | Works | Rejected: one cable would have to pass within 2 m of every box |
| Line with 30 m branches | 25.7 µs | 1.59 V | **Fails** | **Fails** | Long branches echo |
| Star, resistors at the base unit only, 100 m each | More than 39 µs | 1.64 V | **Fails** | **Fails** | Every cable end echoes |
| Star, 120 ohm in every box | 3.0 µs | 1.09 V | **Fails** | **Fails** | No echoes, but five or six resistors load the signal down |
| **Star with an echo absorber in every box** | 3.2 µs | 1.64 V | Works | Works | **Required** |
| Out and back: the line goes to each box and returns in the same cable | 3.7 µs | 1.62 V | Works | Works | Works, but needs two more wires in each cable, and one unplugged box cuts the line for all |

Simulated with `sim/can_star.py ways`, for ideal cables without loss, which is the worst case for echoes.

### Termination and speed

- **At the base unit:** there must be two 120 ohm resistors side by side across the pair, 60 ohm together, where the cables meet.
- **In every box:** there must be 120 ohm in series with 4.7 nF across the pair, where the cable enters the controller. While the signal changes, the capacitor passes it and the resistor absorbs the echo. Once the signal is steady, the capacitor blocks it, so the absorbers do not load the bus. They must always be fitted, with no jumper to set.
- **Speed:** every unit must run at 50 kbit/s. A bit lasts 20 µs and is read after about 16 µs. For up to four boxes everything has settled after about 3 µs.
- **Range:** it must work with one to four boxes on cables of any length up to 100 m each.
- **Splitting a cable** on the way is allowed for CAN. For power, the shared part carries both boxes, so allow half the length.
- **Nothing else on the pair:** a laptop adapter with its own 120 ohm resistor loads the bus. Switch its resistor off.

**Limit of a shared bus:** a short in any one cable stops CAN for every box, and all circuits must open after 3 seconds. A separate CAN port for each socket in the base unit would keep the fault to one box, with the same remote units. See Open questions.

### Messages

A message carries up to 8 bytes. A lower ID wins when two units start together, so the permit always goes first. N is the remote unit's number, 1 to 4, and C the channel, 0 to 15.

| ID | From | Message | How often |
| --- | --- | --- | --- |
| 0x010 + N | Base unit | Permit for one remote unit: counter, one bit for each of its circuits, state of the shed signal, whether the box is accepted | Once a second, and at every change |
| 0x100 + N | Remote unit | Alarm: a new fault, with its code | When it happens, then once a minute while it lasts |
| 0x200 + N | Remote unit | State of the box: 24 V level, temperature, faults, number of circuits, counter | Once a second, and on a change |
| 0x280 + N | Remote unit | State of the circuits: the command, feedback and mode of each | Once a second, and on a change |
| 0x300 + 16N + C | Remote unit | Volts, amps and watts of one circuit | Once a second. Every 2 seconds in a box with more than 8 circuits |
| 0x400 + 16N + C | Remote unit | Energy of one circuit, and its power factor | The same |
| 0x500 + N | Base unit | Requests: master switch test, wiring check, number of circuits, restart, circuit mode (automatic or forced off), and reading or changing any setting | When needed |
| 0x580 + N | Remote unit | Answer to a request: done or refused, and the value | In answer |
| 0x600 + N | Base unit | Names, in three parts | When changed, at start-up, and one every 2 seconds in turn |
| 0x680 + N | Remote unit | A name changed at the remote unit, in three parts | When changed |
| 29-bit ID with the end of the serial number | New remote unit | “I am new”, with the full serial number | Every few seconds, at a random moment, until answered |
| 0x7E0 | Base unit | “Serial number X, you are number N” | In answer |

- **Load:** four boxes with 16 circuits each send 64 readings a second. With 4 permits, 8 states and two parts of names that makes 78 messages. At up to 2.7 ms each they fill about 21 percent of the bus. Below about 30 percent, waiting times stay short.
- **How fast a shed is:** the base unit sends an extra permit at once when something changes, so a circuit goes off a few milliseconds later, plus the relay and contactor. The once-a-second rhythm only covers a lost message.
- **Two units with the same number** would send the same ID with different contents and cause errors. The serial number in the answer prevents it, and a unit that sees its own ID from another unit stops sending and reports a fault.
- **Software updates over CAN:** out of scope. At this speed 1 MB takes at least six minutes with nothing else on the bus. Use USB.

### When CAN fails

| Event | What a remote unit does | What the base unit does |
| --- | --- | --- |
| One message damaged | Nothing. CAN repeats it | Counts it |
| No valid permit for 3 seconds | Opens every circuit, slow blue flash | Reports the unit missing |
| Permit counter stuck | The same as no permit | Restarts itself with its own watchdog |
| Too many errors: the CAN controller takes itself off the bus | Opens its circuits after 3 seconds and tries again every second | Reports it |
| A unit talks without stopping | The CAN chip cuts it off after a few milliseconds | Reports the unit missing |
| CAN comes back | Waits for permits, and for 30 seconds since each circuit opened. Then turns circuits on 5 seconds apart | Takes back the permits of circuits that went off, waits 30 seconds, then permits them one at a time |

**Verification:** on the real cables, measure the signal at the far end of the longest and shortest cable with an oscilloscope, then run for 24 hours with all four boxes connected and their contactors switching. No message may be lost.

## Remote unit requirements

“Must” means the remote unit is not acceptable without it. “Should” means it is expected but can be traded.

| ID | The remote unit must | Priority | How it is verified |
| --- | --- | --- | --- |
| R1 | Run from 10 to 28 V DC, survive reversed polarity, and clamp surges on the trunk to below 60 V | Must | Supply swept from 10 to 28 V with all outputs on. Leads reversed for one minute. Surge by analysis, then R26 |
| R2 | Draw no more than 200 mA at 24 V with four outputs on and the display lit, and no more than 400 mA with 16 | Should | Current measured |
| R3 | Meet the CAN network requirements, and survive 24 V on either CAN wire | Must | 24 V applied to each CAN wire for one minute, then traffic resumes |
| R4 | Drive the relay of each of its circuits independently, up to 16. A short on one output must be limited, must be reported, and must not disturb the others | Must | Each output shorted to GND in turn while the others stay on |
| R5 | Keep an output on only while the firmware proves that it is running. All outputs must drop within 100 ms when it stops, and stay off during reset, start and programming | Must | Firmware stopped with its signal high, then low, and the time measured. Outputs watched through reset, start and an upload |
| R6 | Pass each output through two switches in series: one for the circuit, and a master switch that only the watchdog hardware can hold on. No single failed part may turn an output on or keep it on | Must | Each switch shorted in turn on a test board. Failure review of the schematic |
| R7 | Detect a failed output or master switch: at start, once a month on request, and whenever all outputs have been off for a while, at most once a day | Must | Each switch shorted in turn is reported and named correctly |
| R8 | Put at least 5 mA through each contactor's feedback contact and each button, and ignore bounce of up to 10 ms. The feedback contacts must be read through isolated inputs. The buttons need none, because their wires stay in the low-voltage side of the box | Must | Each contact opened and closed at 10 and 28 V. Current measured |
| R9 | Drive the display over a cable of up to 0.5 m | Must | 24 hours with 16 modules and no wrong character or reading |
| R10 | Need no address setting. Boxes must be told apart by serial number, and modules by their place on the rail | Must | Three new boxes plugged in together get different numbers and keep them after a power cut. A missing module keeps every output off |
| R11 | Be programmed over USB-C without the 24 V, and allow both at once with no current flowing from one into the other | Must | Firmware uploaded with USB only, then with both connected |
| R12 | Show power, CAN activity and the box's overall state with lights | Should | Each light and state forced in turn |
| R13 | Work with the air in the box from -25 to +55 C, with parts rated at least -40 to +80 C, and report an estimate of the box temperature | Must | Parts list checked against data sheets. A night in a freezer |
| R14 | Use parts at no more than 80 percent of rated voltage and 60 percent of rated current and power. Surge clamps are exempt from the voltage figure | Should | Parts list checked against the worst case in the schematic |
| R15 | Clip onto one upright DIN rail in cases that connect through the rail, using no more than 125 mm of it with four modules and 340 mm with 16 | Must | Fitted in the box |
| R16 | Take field wires of 22 to 16 AWG, and let the controller be removed without loosening a wire | Must | Both sizes fitted and pulled by hand |
| R17 | Have no steady voltage above 36 V on any board | Must | Schematic review |
| R18 | Work with Wi-Fi and Bluetooth off | Must | Every test run with the radio off |
| R19 | Use the same controller, module and firmware in every remote unit, with nothing set by hand | Must | Two controllers swapped between boxes |
| R20 | Work at 20 V at its trunk connector, and so at the end of the longest cable allowed | Must | Remote units with 4 and 16 modules at full load, from 22.8 V, each through a resistance equal to its longest 22 AWG cable |
| R21 | Be repairable: every joint visible except under the metering chip, no part smaller than 0805 or SOT-23, no chip sockets, no ribbon cables, connectors through-hole, terminals and trunk fuse replaceable without soldering. Pins at least 0.95 mm apart, except on the USB socket and on chips made only finer, down to 0.5 mm. Only the metering chip may need hot air to replace | Must | The processor, one chip and one transistor replaced on a test board without damage |
| R22 | Show the names given at the base unit, up to 20 characters, on the display and in every report | Must | A name changed at the base unit appears on the display, and passes to a replacement board |
| R23 | Take 1 to 16 switching modules on one rail, and take more later without changing the controller | Must | Run with 1, 2, 4, 8 and 16 modules |
| R24 | Check every command to its modules and every answer from them. A broken wire, a short or a wrong bit between them must not turn a circuit on, and must be reported | Must | Each rail contact opened and shorted in turn, at both ends of a row of 16 modules |
| R25 | Be able to turn every module off with one wire of its own. A break in that wire must turn them off too | Must | The wire opened, then shorted to GND and to 3.3 V, with outputs on |
| R26 | Survive a surge of 1 kV through 42 ohm on each trunk wire, and static of 4 kV by contact and 8 kV through air on every plug, button and door part. An output may drop out, but none may turn on | Must | On a prototype: five surges of each polarity on each wire, a minute apart, then ten static discharges of each polarity at each point |
| R27 | With its cables connected, radiate no more than this at 3 m: 40 dBµV/m from 30 to 88 MHz, 43.5 to 216 MHz, 46 to 960 MHz and 54 above | Must | Measured on a prototype |
| R28 | Open a circuit's output when its contactor lets go by itself, and rest it like any other circuit that opened | Must | House power interrupted for 40 ms, 150 ms, 2 s and 45 s with the 24 V on |

## Switching module requirements

| ID | The switching module must |
| --- | --- |
| M1 | Serve one circuit, clip onto the rail below the controller, and connect to it through the rail |
| M2 | Take its channel number, 0 to 15, from its place on the rail, with nothing to set and no program to load |
| M3 | Drive one interface relay from its own command, through a current limit, with the 24 V under the controller's master switch |
| M4 | Read the contactor's feedback contact through an isolated input |
| M5 | Measure volts, amps, watts and energy of its circuit when both sensors are plugged in, with power counted separately in each direction, for 120 V and 240 V, through sensors that keep it isolated from line voltage |
| M6 | Keep switching when its metering fails. No metering fault may turn an output on or hold one on |
| M7 | Survive 24 V on any sensor terminal and any order of its four contactor wires |
| M8 | Show power, output and feedback on its front, visible with the case closed, with room for a label with its channel number |
| M9 | Be repairable by the same rules as R21 |
| M10 | Switch its circuit in full with either sensor or both left out, with nothing to set and no fault reported. The same must hold for a module built without its metering parts |
| M11 | Keep its output off when it starts, when ALL OFF says so, and when its command is not a valid one |

A box must have no more modules than circuits, and never more than 16. If one is missing or one too many is there, every output must stay off.

## Display and button requirements

| ID | The display and buttons must |
| --- | --- |
| D1 | Show each circuit's name, on or off, mode, and amps or watts, on a display of 4 lines of 20 characters |
| D2 | Show a fault in place of a line until it is cleared, and the box's name and number at start-up |
| D3 | Have four buttons, each beside its line. With up to four circuits, each button works on one of them: tap for automatic or forced off, hold 3 seconds for forced on |
| D4 | Keep the box's weather rating around the display and buttons |
| D5 | Keep the buttons working at -25 C. The display may go blank below -20 C |
| D6 | Show the right text again within 3 seconds after its cable was loose or unplugged, however short the break |
| D7 | Show the load of each circuit as a bar, full at the rating of its breaker |
| D8 | Give each state its own symbol, and always show words as well when a circuit is off, forced or at fault |
| D9 | Draw the last hour of power as a graph, for each circuit and for all of them |
| D10 | Use the whole home screen in a box with one or two circuits, because most boxes will have no more. One circuit must fill it, with its power in large digits. Two must share it, with their total in large digits |
| D11 | Offer to take turns between the circuits, the total in large digits, and the graph. A fault or a press must bring the circuits back, and that press must not switch anything |
| D12 | Show nothing in place of a reading on a circuit without sensors. `--` is for a reading that is missing. A total must only show when every circuit in the box has both sensors |
| D13 | With more than four circuits, show three on each page and use the bottom button to turn the page. When nobody touches the buttons, the pages must turn by themselves. While a circuit has a fault, only the pages with faults may take turns |

## Firmware requirements

One firmware must serve every remote unit, and one the base unit. These rules add to [Required behaviours](#required-behaviours). The exact screens, messages and storage are in the [design document](Remote%20unit%20design.md).

### Structure

| ID | The firmware must |
| --- | --- |
| F1 | Decide every output in one short loop, once a millisecond, that never waits for the display, the meters, the network or flash |
| F2 | Keep the switching rules separate from the hardware, so that the same code can be tested on a computer against simulated faults |
| F3 | Build with an established open-source framework, and use its drivers for the display, I2C, network and updates wherever they exist |
| F4 | Restart itself if it hangs, and report why it restarted |
| F5 | Be updated over USB. A remote unit must contain no radio software. The base unit may also be updated over the home network, with a password |
| F6 | Keep settings, names and numbers through a power cut at any moment, a cut during saving included, and lose at most an hour of energy counting |
| F7 | Never erase flash while a circuit is on |

### Home screen

The display must show one line per circuit, beside its button, and redraw within half a second of a change. With more than four circuits it must show them in pages of three, with the page number and the word “More” on the bottom line. A press that stops the pages from turning must not switch anything.

| Part of the line | Must show |
| --- | --- |
| Symbol | What the circuit is doing: on, shed, forced, resting, no permit, not set up, or at fault |
| Name | The first 8 letters. A longer name must scroll, unless that is turned off |
| Status | A bar of the load while it is on in automatic, or a word from the list below |
| Reading | Watts, amps, volts, or watts and amps in turn, as set. `--` when it is missing, and nothing when the circuit has no sensors |

| Status | Means |
| --- | --- |
| Bar | On, in automatic. Full means the rating of the breaker |
| `ON` | On, in automatic, on a circuit without a current sensor |
| `F-ON`, `F-OFF` | Forced on, forced off |
| `SHED` | Off because of the shed signal, or waiting for its turn to come back |
| `WAIT` | Resting after it opened. The reading must count down the seconds |
| `BASE?` | Off because no permit arrives |
| `NEW` | Off because nobody has accepted this box at the base unit |
| `SETUP` | Off until the modules are right and the wiring check has passed |
| `SHORT` | Its relay wire is shorted, and will be tried again |

A fault of a circuit must alternate with its line. A fault of the whole box must take turns with the bottom line. For 5 seconds after a start, the display must show the box's name and number, first on a start screen and then on the bottom line.

![The main screens, drawn by the firmware itself](images/lcd-screens.png)

### Buttons

| Press | On the home screen | In a menu |
| --- | --- | --- |
| Tap | Automatic or forced off. Next page, on the bottom button of a box with more than four circuits | Choose the words beside the button |
| Hold | After 3 seconds, forced on | Bottom button: go back. `+` and `-`: run on, faster after 2 seconds |
| Top and bottom together for 2 seconds | Open the menu | Nothing |

- A tap must count when the button is let go, so that a hold is never also a tap.
- Two buttons pressed together must never switch a circuit.
- The first press while the display is dark must only turn on its light.
- A button that is stuck, or held down during a start, must do nothing until it is let go.
- A menu must close by itself when nobody presses anything, after 60 seconds unless set otherwise.
- Restarting, testing, checking wiring, clearing, forgetting and erasing must ask first.

### Menus

| Menu | Must offer |
| --- | --- |
| Live readings | For each circuit: volts, amps, watts, power factor, hertz, energy used and sent back, why it is on or off, and whether the contactor is closed. For the box: 24 V level, temperature, running time, shed signal, age of the last permit, CAN, number, modules, last master switch test, serial number, firmware version and the last restart |
| Faults | Every active fault with its meaning, what to do and how long it has lasted, the last 24 changes, and clearing |
| Circuits | For each: mode, name, all its settings, wiring check, meter calibration, and setting its energy to zero |
| Settings | Every setting of the box, in groups |
| Set up the box | Number of circuits, wiring check, box name, master switch test, forget the number, restart, factory reset |
| Help | What the buttons and the status words mean |

### Settings

Every setting must be changeable at the remote unit and from the base unit, except that only the remote unit may force a circuit on, and each must keep to its limits wherever it is changed. A setting that affects safety must only go in the safe direction.

| Setting | Range | At first | Notes |
| --- | --- | --- | --- |
| Circuits | 0 to 16 | 0 | A change calls for a new wiring check of every circuit |
| Permit limit | 1 to 3 s | 3 s | Never longer |
| Rest time | 30 to 600 s | 30 s | Never shorter. Set 300 s for a compressor that has no delay of its own |
| Contactor | 200 to 2000 ms | 500 ms | How long a contactor may take before a mismatch is a fault |
| Test every | 7 to 35 days | 35 days | When a missing master switch test is reported |
| Hold to force | 3 to 10 s | 3 s | |
| Forced for | none, or up to 24 h | none | Ends a forced-on circuit by itself |
| Menu code | none, or 4 digits | none | |
| Home shows | watts, amps, volts, both | watts | |
| Also show | nothing, total, graph, both | nothing | What the home screen takes turns with |
| Turns of | 5 to 60 s | 10 s | How long each stays |
| Light off | never, or 1 to 60 min | 5 min | |
| Home after | 15 to 300 s | 60 s | |
| Scroll names | yes, no | yes | |
| Status light | 10 to 100 % | 100 % | |
| Low 24 V | 18.5 to 23.0 V | 19.0 V | Warning |
| Too cold, too hot | -25 to 10 C, 30 to 55 C | -25 C, 55 C | Warnings |
| Temp. adjust | -30 to +10 C | 0 C | Measured once on the bench |
| Report every | 1 to 5 s | 1 s | Readings on CAN. Never under 2 s with more than 8 circuits |

| Setting of each circuit | Range | At first | Notes |
| --- | --- | --- | --- |
| Mode | automatic, forced off, forced on | automatic | Forced on is never saved, and can only be chosen at the box |
| Name | up to 20 characters | Circuit 0 to 15 | Kept by the base unit too |
| Voltage | 120 or 240 V | 240 V | A change calls for a new wiring check |
| Sensor rating | 5 to 200 A | 50 A | The same |
| Breaker | 15 to 60 A | 40 A | Warns above 80 percent of it for a minute |
| May force on | yes, no | yes | |
| May send back | yes, no | no | Whether reverse power is normal, as with solar or a battery |

| Setting of the base unit | Range | At first |
| --- | --- | --- |
| Wait after the shed signal | 60 to 600 s | 60 s |
| Time between circuits | 5 to 60 s | 5 s |
| Hour of the monthly test | 0 to 23 | 10 |
| For each circuit: follows the shed signal | yes, no | yes |
| For each circuit: priority | 1 to 64, 1 is first | In order of number |
| For each circuit: size | none, or up to 25 kW | none |
| For each circuit: size while its motor starts | none, or up to 60 kW | none: no motor |
| For each circuit: leg | L1, L2, both, or not set | not set: counts in full on both |
| Outage limit | none, or up to 50 kW | none: every circuit stays off |
| Outage limit on each leg | half, or up to 50 kW | half of the outage limit |
| Outage limit while a motor starts | no more, or up to 100 kW | no more than the outage limit |

### Faults

| Fault | Raised when | Circuits |
| --- | --- | --- |
| Master switch stuck | The 24 V is there without proof of life, at start or in the test | All stay off until a restart |
| Module link failed | A module stops answering, or an answer does not match its command | All stay off until a restart |
| Output stuck on | An output has 24 V without a command | All stay off until a restart |
| On, should be off | The contactor does not follow the command | Keep following commands. Stays listed until cleared |
| Off, should be on | The contactor does not close | Off, tried again after a minute. After three tries, every 5 minutes |
| Contactor let go | A contactor opens by itself while commanded on | Off, then back on after its rest time. Clears itself |
| Relay wire shorted | An output has no 24 V for a second while commanded on | Off, tried again each minute |
| Wrong module count | Modules are missing or extra at start | All stay off |
| No word from base | No valid permit | All off |
| CAN bus fault | The CAN controller has left the bus | All off after the permit limit |
| Number used twice | Another box sends with this number | This box stops sending, so the base unit turns them off. Stays listed until cleared |
| 24 V is too low | Below the limit for 2 seconds | No change |
| Too hot or too cold | Outside the limits | No change |
| Master test overdue | No passed test within the set time | No change |
| Meter not answering | No reading for 5 seconds from a module that meters | No change |
| Over 80% of breaker | For a minute | No change |
| Power flows backward | More than 50 W, on a circuit where it is not expected | No change |
| Wiring check failed | Any step of the check fails | That circuit stays off |
| Settings were lost | The saved copy cannot be read | All start forced off |
| Display is missing | The display does not answer | No change |
| Cannot save now | No erased flash is left while circuits are on | No change |

### Verification

Every rule above must have an automatic test that runs the firmware against a simulated box: button presses, cut cables, welded contactors, dead meters, lost modules, wrong wiring and power cuts. All must pass before a version is loaded onto a board. The bench tests of the other requirements then repeat the important ones on real parts.

## Line-voltage requirements

| ID | Requirement |
| --- | --- |
| L1 | Each circuit must have its own contactor, rated for its breaker and for -25 to +55 C, that opens when its coil loses power. For a motor, its full-load and locked-rotor ratings must also cover the motor's nameplate |
| L2 | The contactor's coil must be fed from the circuit it switches, through a fuse in each hot wire and none in the neutral |
| L3 | An interface relay with at least 4 kV between coil and contact must separate the 24 V from the contactor's coil |
| L4 | Each contactor must have a separate, normally closed feedback contact |
| L5 | Each circuit must have an override switch that turns the contactor on by hand if the electronics fail. Its use must show as a fault |
| L6 | Voltage and current sensors are optional for each circuit. Where fitted, they must give an isolated low-voltage signal. The voltage sensor must read while the circuit is shed |
| L7 | No wire may branch along its length. Wires may meet only at terminals |
| L8 | Neutrals of different circuits must never be joined |
| L9 | The circuit wires must be copper, sized for the breaker at the temperature rating of the terminals, or at 60 C where none is marked. Every screw must be tightened to the torque marked on the part |
| L10 | The thin wires from the contactor to the coil fuses must be sized so that the circuit's breaker protects them |
| L11 | A load that runs for three hours or more must draw no more than 80 percent of its breaker, unless the breaker and box are marked for 100 percent |
| L12 | The voltage sensors, current sensors and feedback contacts must be insulated from the 24 V side for at least 300 V, and withstand a test of 1500 V for one minute. A maker's figure or a test must show it |
| L13 | The parts connected to the line must be rated for overvoltage category III, or sit behind a surge protector in the panel |

## Box requirements

| ID | The box must |
| --- | --- |
| X1 | Be no larger than its circuits need, in versions for one, two and four circuits. Larger ones, for up to 16, must follow the same rules |
| X2 | Work indoors, and outdoors out of direct sun. Keep out rain, splashed and hosed water and windblown dust, and not corrode, with every gland, button and opening fitted. The air inside must stay from -25 to +55 C at full load |
| X3 | Keep line voltage and low voltage apart with one straight, flame-rated partition. Low-voltage wires that start on the line side must run in a grounded steel duct |
| X4 | Cover live terminals against touch with the door open |
| X5 | Carry a label, in English and French, that names every breaker feeding it and says that it is not a disconnect |
| X6 | Pass a field evaluation as a finished box, and the electrical inspection where it is installed |
| X7 | Carry each circuit's ground wire through without a break, on a terminal bonded to the steel plate and the steel duct. No more than 0.1 ohm may lie between the incoming ground wire and any metal part |
| X8 | Have a heat calculation for every size, confirmed by measuring a loaded box |
| X9 | Have a short-circuit rating at least as high as the current available at its panel, marked on the nameplate |
| X10 | Carry the wiring diagram of each of its circuits inside the door, with every word in English and French |
| X11 | Come with an [installation guide](Installation%20guide.md) and an [owner's guide](Owner%20guide.md), in English and French |

## Safety and certification requirements

- **Class 2:** every net on our boards must be fed from a Class 2 output of the base unit. Our boards must never carry, switch or sense line voltage.
- **Where the two sides meet:** only at the interface relays, the feedback contacts and the voltage and current sensors.
- **Feedback wires** must have line-rated insulation, and must keep 5 mm from other circuits on our boards, except at the optocoupler that isolates them.
- **Boards** must be marked with name, revision, “24 V DC Class 2”, maximum current, fuse type and the name of every terminal. The board material must stop burning within 10 seconds once a flame is taken away, without burning drips, and carry its maker's mark.

## Required behaviours

1. **Start:** every output must stay off until the self-test has passed, the right number of modules has answered, the modules have been seen to obey ALL OFF, and a valid permit has arrived.
2. **Permit:** after 3 seconds without a permit whose counter has moved, every output must drop, forced-on circuits included. A circuit that has opened must wait at least 30 seconds before it closes, and circuits in automatic must close 5 seconds apart. The wait also applies when the contactor let go by itself in a power dip.
3. **Proof of life:** the signal that keeps the outputs on must come from the main control loop, only while its own checks pass, and never from a timer that could outlive a crash.
4. **Feedback:** each circuit's feedback must be compared with its command. A circuit that is on when it should be off, or off when it should be on, must be reported on CAN and the display.
5. **Buttons:** a tap must switch between automatic and forced off, and holding for 3 seconds must force the circuit on. Forced on overrides a shed, but never a missing permit or a fault, and must end at a restart. Forced off must survive a restart.
6. **New boxes:** a new box must announce its serial number until the base unit gives it a number. A person must confirm it once before it may switch anything. A replacement must take over the old number and names after a person confirms the swap.
7. **Number of circuits:** a person must confirm how many circuits a box has. If any module is missing, or one too many answers, every output must stay off and the box must say why.
8. **Wiring check:** a person must be able to start a check of one circuit at a time. It must prove that the command and feedback of that circuit belong together, and the voltage and current where there are sensors. It must ask the person to confirm that the right load went off, and say which sensors it found. A circuit that fails must not be used.
9. **Master switch test:** with all circuits off, the firmware must stop its proof of life and see the master switch open within 100 ms. If it does not, every output must stay off and the fault must be reported. After 35 days without a passed test, the box must report it.
10. **Shorted output:** an output shorted for 1 second must be switched off and reported, and tried again once a minute.
11. **Lost metering or display:** switching must carry on, and the loss must be reported. Missing readings must show as missing, never as zero.
    - **Sensors left out:** a sensor counts as plugged in once it has read at least 20 V, or 0.3 A with the contactor closed. The box remembers this, and each wiring check starts it over. If a voltage sensor that was there reads nothing while the contactor is closed, the reading is missing.
    - **What it cannot tell:** a sensor that never worked looks the same as one left out. The person at the wiring check has to notice.
12. **Status light:** purple while starting or restarting, flashing red for a fault, blue for no permit, yellow for a forced circuit, and white when all is well, so that its three colours wear evenly. Blue, yellow and white must breathe slowly. The breathing must stop when the firmware does, so a colour that stands still, purple that lasts, or no light means a stopped box. A restart must not show an old fault, on the light or on the display.
13. **Temperature:** the box must warn when its estimated temperature leaves -25 to +55 C.
14. **Restarts:** the reason for every restart must be reported.

## Acceptance

1. Every requirement above verified on the bench, including the tests that insert faults.
2. One remote unit run on a real circuit indoors for 30 days without a missed or wrong switching.
3. The whole system run with every cable at its real length, including a cut trunk cable, a cut signal wire, the network cable unplugged until the battery is empty, and real grid outages. The inverter must not trip.
4. Field evaluation passed before a box is left in permanent service.

## Open questions

Decisions that change the requirements:

1. **One shed signal for the whole system, or several?** One is assumed. A SolarEdge site can have up to ten load controllers, so circuits could be shed in groups.
2. **Base unit:** its controller is chosen, a Waveshare ESP32-S3-POE-ETH-8DI-8DO, with a web page. Still open: a PoE splitter with an approval for Canada, and whether it also needs a screen.
3. **One CAN bus or one port for each remote unit?** Separate ports keep a damaged cable from stopping every box.
4. **Province:** it decides who may install this and how the box is approved.
5. **Turning loads off by what is measured?** With sensors, the base unit could also make room by itself when a load such as the range starts to draw power. It would react only after the inverter has been over the limit for a second or two. I3 does part of this with the inverter's own readings, which are slower.
6. **Highest outdoor temperature.** The air inside must stay under +55 C at full load (X2). By calculation it gets 14 to 32 C warmer than outside, so the box may be too warm on a hot day. A measurement decides between a larger box, a lower load and shade.
7. **Short-circuit current at the panel (X9).** The electrician or the utility gives it. ABB's contactors are rated 5 kA as standard, and 100 kA with fuses or breakers that it does not name.
8. **Each motor's nameplate:** full-load and locked-rotor amps, and whether it has a restart delay of its own. They set the contactor, the size while starting and the rest time.
9. **Coil fuse ratings, wire sizes and the surge protector:** for the electrician.
10. **Values to confirm:** the surge, static and radio figures (R26, R27), the insulation test (L12), the 0.1 ohm (X7), the base unit's 0 to 30 C (B15), the 1 A for each trunk (B7), the 60 second wait (G4), the 5 seconds between circuits (B4), one year of history (B13), the 54 W supply (P2), the 30 minutes on battery (P7), the 30 day trial, R2's currents, and the CAN message list.
