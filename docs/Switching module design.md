# LMS switching module: design

How the switching module, with its built-in metering, is built. What it must do is in the [PRD](LMS%20PRD.md).

![A switching module in its case, pulled off the rail below three others](images/rail-add.jpg)

A switching module (LMS-S) looks after one household circuit. It switches the circuit's contactor through an interface relay, reads back whether the contactor opened, and measures volts, amps, watts and energy if its sensors are plugged in. They are optional: an empty sensor terminal reads about zero, because 4.7 k resistors hold the inputs at GND. Fit one module for each circuit, up to 16.

Each module sits in its own 17.8 mm case and clips onto the DIN rail below the controller. The connector in the rail gives it power, its command and its data. The only wires you connect are the eight for its own circuit. There is no address to set and no program to load.

The metering parts can also be left off the board when it is made. Such a module switches in the same way, and the firmware finds out by itself.

![The board from above](images/switching-top.png)

## How it meets its requirements

| PRD | Requirement | How it is met |
| --- | --- | --- |
| M1 | One circuit per module, clipped on below the controller | The connector in the rail joins them |
| M2 | Its channel number comes from its place | The order of the modules in the chain. See [The chain](#the-chain) |
| M3 | Drives one interface relay, under the master switch | A 24 V output with a current limit. It needs two command bits that agree, and ALL OFF overrides them. The controller's watchdog can cut the 24 V |
| M4 | Reads the contactor's feedback contact | An isolated input, sent back with the module's state |
| M5 | Measures its circuit, isolated from line voltage | Each module has its own voltage input and current sensor input. See [Isolation](#isolation) |
| M6 | A metering fault cannot turn an output on or hold one on | The command does not go through the metering chip or I2C |
| M7 | Survives 24 V on a sensor terminal, and any order of the contactor wires | Simulated. See [Wiring and setup mistakes](#wiring-and-setup-mistakes) |
| M8 | Lights, and room for a label | ON, OUT and FB show through the clear lid. The label is not designed |
| M9 | Repairable | 0805 parts, through-hole terminals. A case clips off the rail and opens without tools. The metering chip has no legs and a pad underneath, so replacing it takes hot air. The other chips have legs 1.27 mm apart or more |
| M10 | Switches without sensors or metering parts | The firmware finds out what is there by itself |
| M11 | Stays off at the start, on ALL OFF and on a wrong command | R12 and R19 hold the command bits at off, and R18 holds the output off |

The PRD's -25 to +55 C (R13) also applies. The metering chip is rated -40 to +125 C. No temperature rating was found for the case, which is polycarbonate, UL 94 V-0.

## Isolation

- **Voltage:** each circuit has its own voltage sensor in the line-voltage compartment, a sealed transformer that gives 0.333 V for 230 V. Its input side connects to that circuit through a fuse. Only the 0.333 V output comes to the board.
- **Certification:** the sensor is a UL Recognized component, tested at 2,500 V RMS between its two sides. Nothing found says that its output counts as Class 2. Confirm this with Magnelab and with whoever approves the box. If the answer is no, a listed Class 2 transformer such as the TR40VA040 is the fallback, and R1 to R4 and C1 and C2 go back to 100 k, 1 k and 33 nF.
- **Fuse:** use the fused tap that already feeds the circuit's contactor coil if the fuse suits the sensor's 14 AWG leads. Otherwise give the sensor its own fuse.
- **Current:** a current sensor goes around each circuit's insulated wire. Only its 0.333 V output comes to the board.
- **Wiring:** keep the sensor outputs apart from line-voltage wiring, or use line-rated insulation where they share a compartment.
- **Output:** it drives the 24 V coil of a PLC-RSC-24DC/21 interface relay, which is tested at 4 kV between coil and contact.
- **Feedback:** the wires go to a separate auxiliary contact on the contactor. They pass through the line-voltage compartment, so use line-rated insulation. On the board they keep 5 mm from other circuits. The exceptions are their own 24 V supply and the far side of the optocoupler, 4.3 mm away because of the part's size.
- **Not used:** clamp-on sensors that read voltage through the wire's insulation. They need calibration in place, and published designs report errors from about 1 % to 7 %.

## Connectors

The rail stands upright, so a module lies on its side: sensors at the left end, contactor wires at the right end.

| Ref | Part | Connections |
| --- | --- | --- |
| J1 VOLTAGE | Phoenix MKDSO 2,5/3-R, 2854092, upper step, left end | + (white) and − (black) from the voltage sensor |
| J2 CURRENT | The same, lower step, left end | + and − from the current sensor |
| J3 COIL | Phoenix MKDSO 2,5/3-L, 2854102, upper step, right end | OUT to the interface relay's A1, GND to its A2 |
| J4 FEEDBACK | The same, lower step, right end | COM to one side of the contactor's normally closed auxiliary contact, FB to the other. COM is 24 V that the module supplies, so never connect a supply to it |
| J5 | 2 x 9 pin header, 2.54 mm, right angle | Goes into the connector in the rail |

The middle position of every terminal block is left empty, so a stray strand cannot join the two wires. Each terminal takes one wire, stripped 8 mm.

**The rail bus.** The full contact list is in the [remote unit design](Remote%20unit%20design.md). A module uses:

- 24 V for its output and 24 V for its feedback contact, 3.3 V and GND.
- The I2C data and clock wires, for metering.
- Clock, latch and ALL OFF, which reach every module.
- Contacts 15 and 16, where commands come in from above and go out below, and states come back up.

## The chain

Contacts 15 and 16 of the rail connector do not run straight through. Each slot's outgoing side meets the next slot's incoming side, so data passes from module to module.

- **Commands:** U3, a 74HC595, holds the last 8 bits that went by when the latch rises. Three are used: ON_A, ON_B and METER_ON. The output turns on only with ON_A high and ON_B low.
- **State:** U4, a 74HC165, reads the state of the module while the latch is low, and sends it up the rail ahead of the states from below. The table shows its 8 bits.
- **Channel number:** the first module's state arrives first, so the order on the rail is the number. The first module is channel 0.
- **End of the chain:** R20 pulls the last module's input to GND, so the controller reads zeros after the last module.

| Bit | Says |
| --- | --- |
| 1 | Always 1 |
| 2 | Always 0 |
| 3, 4 | ON_A and ON_B, as the module holds them |
| 5 | Its output is on |
| 6 | The contactor is closed. A broken feedback wire reads the same |
| 7 | Its metering chip is connected |
| 8 | Always 1 |

The fixed bits tell a module from an empty slot, from a dead wire and from a stuck one.

- **Every pass is checked.** Each module sends back the command it holds, so the controller sees a wrong one on the next pass, a millisecond later. An output takes at least 4 ms to follow, because R17 and C5 delay it.
- **ALL OFF:** when this wire is high or loose, U3 lets go of its outputs. R12 then pulls ON_A low and R19 pulls ON_B high, which is off.
- **When power arrives,** U3 may hold anything. ALL OFF is high until the controller has started and sent commands, so the output stays off.
- **A dead module cuts off those below it.** The firmware then turns the whole box off.

`sim/chain.py` breaks one thing at a time in boxes of 1 to 16 modules: every contact, clock pulse, chip pin and count. Of 7,506 cases none is missed, and no wrong command lasts long enough to switch an output.

## Circuit

- **Output:** Q1 (BCX53-16) switches the 24 V, R14 and Q2 limit the current to 15 to 23 mA, and Q3 drives it. Q3's base comes from ON_A through R17, and its emitter goes to ON_B, so it conducts only when the two bits differ in the right direction. The relay needs about 10 mA. R18 holds the output off when no command arrives. LED2, OUT, lights when it is on.
- **Output check:** R27, R28 and R29 feed the output's voltage to U4, so the firmware sees an output that is on when it should not be, or off when it should be on. It needs no metering parts.
- **Feedback:** the contact switches about 7 mA at 24 V through R23 and the optocoupler U2. LED3, FB, lights when the contact is closed, which means the contactor is open. The firmware ignores bounce of up to 15 ms.
- **Meter switch:** every metering chip has the same address, 0x74. Q4 and Q5 (BSS138) join one module's chip at a time to the I2C wires, on its METER_ON bit.
- **Metering chip, U1:** Microchip MCP39F521. It speaks I2C itself. It is wired as in the application circuit of its data sheet, without the optional crystal. The display board is at 0x27, so they do not clash.
- **Sensor inputs:** all four sensor wires have the same circuit: 10 k in series, 4.7 k to GND and a 10 nF filter. The chip sees about a third of the sensor's voltage: 108 mV from a 240 V circuit, 54 mV from a 120 V one, and 104 mV from a current sensor at its full rating. Neither wire of a sensor is joined to GND. Because both inputs are the same, their timing matches, and either one survives the other's wires.
- **Current sensors:** 0.333 V types only. They read correctly up to 1.5 times their rating. Above that, the clamps at the chip start to add an error when hot, about 3 % at 2.5 times. Do not use current sensors with a current output, because there is no load resistor for them.
- **Clamps at the chip:** the chip's sensor pins survive 2 V at most. A BAV199 on each, one diode each way to GND, holds them to about 1 V.
- **Surge clamps:** one SMF4L43CA on each of the four sensor wires. They stay off at 24 V, so with the 10 k resistors the module survives trunk power on any sensor terminal.
- **3.3 V clamp:** D5, an SMF5.0A, with its striped end on 3.3 V. The 3.3 V comes from the controller through its resettable fuse F5. LED1, ON, shows that it is there.
- **Supply:** about 15 mA per module from the 3.3 V, including its lights. That is 240 mA for 16.

### Differences from the reference circuit

| Change | Why |
| --- | --- |
| 10 k and 4.7 k on each sensor wire, in place of the chain from the mains and the shunt | Both inputs are 0.333 V from isolated sensors |
| Both wires of a sensor have the same parts | Either wire can be grounded, or neither |
| Surge clamps at the terminals and clamps at the chip | The sensor wires leave the board |
| No crystal | It only improves the frequency reading. The chip's own clock is within 2 % |

## Simulation

`sim/metering_input.py` runs both inputs in ngspice. Every judged case passes: normal use, a grounded sensor, a 6 kV surge on the mains, 8 kV static, 28 V DC trunk power on any or all of the sensor terminals, sensor wires swapped, and each part failing one at a time. Every pin stays within 1.1 V, and its limit is 2 V. The clamps change the reading by less than 0.5 % up to 1.5 times the current sensor's rating, with a leaky part at 85 C. With 5 % capacitors the two inputs match in timing to 0.07 degrees, which is 0.2 % in watts at a power factor of 0.5, before calibration.

The output is in `sim/transistors.py`, with the controller's master switch and 16 modules: the lowest and highest trunk voltage, -40 to 85 C, strong and weak transistors, shorts, and 86 single-part faults. All 17 checks pass. `sim/chain_output.py` adds every combination of the two command bits and a wrong command of 4 ms. `sim/chain.py` covers the chain. With the command and the watchdog both off, no single fault leaves the output on. `sim/miswired_channel.py` covers wrong orders of the four contactor wires. All results are in `sim/report.html`.

- **Not covered:** line voltage reaching the sensor wires, through a failed sensor or a wiring mistake. That would destroy the board.
- **Assumed:** how the BAV199 behaves at very small currents, the voltage sensor's output resistance (10 ohm) and the capacitance between its sides (100 pF).

## Accuracy

The voltage sensor is specified at 1 %, from about 23 to 299 V, with a timing shift under 1 degree. The shift causes an error in watts on motor loads: 1 degree is about 3 % at a power factor of 0.5. The metering chip has a setting that corrects it, and one calibration per circuit against a known meter sets it along with the volts and amps. The chip stores the result itself, so it stays with the module.

## Firmware

The controller runs all of this. A module has no program.

- Run the chain once a millisecond, and I2C at 100 kHz. Connect one metering chip at a time.
- **With n circuits set up, exactly n modules must answer. If not, keep every output off and report how many were found.**
- If the output check is on with the command off, treat it as a failed output: stop the heartbeat and report it.
- The chip can hold the I2C clock low for up to 10 ms while it works. Set the bus timeout longer than that, and never wait for it in the control loop.
- Every message has a checksum. Discard a reading whose checksum is wrong.
- Add up energy in the controller from the watts. The library for the Dr. Wattson board, which uses this chip, reports that the chip's own energy counters are wrong at any averaging setting but the default.
- Power is measured in both directions. The chip's active power has no sign of its own: read bit 4 of the status register, SIGN_PA, where 1 is power used and 0 is power sent back. Amps have no sign.
- During commissioning, negative watts mean that the current sensor or the voltage sensor is connected backwards, so report it. After that test has passed, negative watts are real reverse power: show and add them up separately.
- Take part in the controller's wiring check: when channel N turns on, amps must rise on module N and on no other.
- If a module stops answering on the chain, turn every output off and lock the box until a restart. If only its metering chip stops answering, mark its readings as missing and keep switching.
- If a metering chip never answered and no sensor was ever seen, take the module as one without metering parts and report nothing.

### States of a metering chip, as the controller sees it

```mermaid
stateDiagram-v2
  direction LR
  state "Setting up" as SetUp
  state "Answering" as Answering
  state "Silent: readings missing" as Silent
  [*] --> SetUp
  SetUp --> Answering: gain and ranges are right
  Answering --> Answering: good answer
  Answering --> Silent: 3 failed tries
  SetUp --> Silent: 3 failed tries
  Silent --> SetUp: next turn
```

The chips take turns: four of them about four times a second each, 16 about once a second. The three failed tries must be in a row. A silent chip only loses its readings. Its circuit keeps switching.

## Mechanical

- **Case:** Phoenix Contact BC 17,8, a stepped rail housing. It takes 17.8 mm of rail, is 89.7 mm across the rail and 62.2 mm deep. Modules sit directly below the controller, touching each other, and an end bracket below the last one stops them sliding.
- **Board:** 84.3 x 51 mm in the outline Phoenix gives for this case, 1.2 mm thick, 2 layers, black solder mask, 68 parts. The case takes boards up to 1.5 mm. No screws.
- **Lights:** ON, OUT and FB show through the clear lid.
- **Fit:** checked in 3D in all nine box versions, with the case shape taken from the data sheet and its details approximate.

Parts for one module:

| Part | Phoenix number | Notes |
| --- | --- | --- |
| Lower part, BC 17,8 UT HBUS BK | 2896241 | With the opening for the rail connector |
| Upper part, BC 17,8 OTU MKDSO KMGY | 2279732 | For terminals at both ends |
| Clear hinged lid, BC 17,8 DKL S TRANS | 2896102 | About US$3.50, sold in packs of 10 |

The rail connectors are listed in the remote unit design.

## Wiring and setup mistakes

| Mistake | What happens | How it is found |
| --- | --- | --- |
| COIL and FEEDBACK wires in the wrong order | No damage. Of the 24 possible orders, 2 work and 22 are caught. Two of the 22, with A1 on COM and A2 on GND, turn the load on at once, whatever the controller does. Several others short 24 V to GND, which fuse F3 or the output's current limit stops | The wiring check. A flickering contactor also fails it |
| Interface relay's A1 and A2 swapped | The relay should not work, and nothing should be damaged. This assumes that its coil conducts one way only | The contactor never closes, and feedback stays on |
| Feedback wired to a normally open contact | Reads the opposite of the truth | The wiring check, with the command off |
| + and − swapped on either sensor | No damage. Watts read negative | The firmware reports it |
| Voltage and current sensors swapped | No damage. Readings are wrong | Volts read near zero with the load off |
| 24 V on any or all of the sensor terminals | No damage | No sensible volts or amps |
| 24 V on OUT | The relay stays on, whatever the controller does | The output check reads high with the command off, and the wiring check fails |
| 24 V on FB | No damage | Feedback never goes off |
| Left and right ends mixed up: contactor wires on the sensor terminals | No damage. 24 V stays on the module's right end | The contactor never closes |
| Sensor wires on COIL or FEEDBACK | 24 V reaches the sensor's output winding, which could overheat | No readings. Check the marks on the board before power is applied |
| Current sensor on another circuit's wire | Amps follow the wrong circuit | The wiring check |
| Two modules' wires swapped as complete sets | The wrong circuit is shed | Only by a person confirming which load goes off |
| A gap between modules, or one missing | The modules past the gap are not found | The firmware's count. All outputs stay off |

The sensor rows and the wire orders were simulated. The others were worked out from the circuit, not tested.

## Wiring one circuit

![Wiring diagram of a 240 V circuit](images/diagram-motor.png)

![Wiring diagram of a 240 V range or dryer circuit](images/diagram-range.png)

![Wiring diagram of a 120 V circuit](images/diagram-120v.png)

- **Tap before the contactor:** the coil and the voltage sensor connect on the breaker side, so volts still read while the circuit is shed.
- **240 V:** both hot wires are live, so each tap has a fuse. On a 120 V circuit only the hot tap has one. Never fuse the neutral.
- **Current sensor:** each one goes around one hot wire only. Around both hots, or hot and neutral together, it reads close to zero.
- **Range or dryer with a neutral:** these also use 120 V inside, so L1 and L2 carry different currents. Use two current sensors of the same part number and rating: one on L1 with its "Label Toward Source" side facing the breaker, one on L2 with that side facing the load. Join white to white and black to black in two lever connectors, then run one pair to CURRENT + and −. [Continental allows this](https://ctlsys.com/support/paralleling_current_transformers/) and says the effect on accuracy is negligible.
  - Why: L1 and L2 currents flow in opposite directions, so turning one current sensor around makes both read the same way.

    ![How the two current sensors connect](images/two-current-sensors.png)
  - The board then sees the average of the two currents. Times the L1 to L2 voltage, that is the total power, including the 120 V parts. No change to the board, its scaling or its channel count.
  - The extra error is at most about half the percentage difference between the L1 and L2 voltages. If they differ by 2 %, that is about 1 %.
  - The amps shown are the average of L1 and L2, not the higher one.
  - If the current sensor never worked, or was left out, no fault is reported. The wiring check says which sensors it found.
  - If one current sensor comes loose or faces the wrong way, the reading is wrong with no fault reported. At commissioning, compare it with a clamp meter on each hot.
- **Low-voltage wires on the line side:** the sensor outputs and the feedback pair start there. They go into a lidded steel duct that passes through the partition. Voltage and current pairs share the duct but are never joined. Only the two current sensors of one 240 V circuit are joined, in their own connectors.
- **Polarity:** if the watts read negative, swap the two CURRENT wires.

The drawings show the connections. Wire sizes, fuse sizes and the method are for the electrician. `drawings/make_diagrams.py` draws them, and two more: heating loads and electric vehicle charging, in the [remote unit design](Remote%20unit%20design.md#wiring-diagrams-for-the-inside-of-the-box).

## Sensors

| Sensor | Part | Notes |
| --- | --- | --- |
| Current, one per circuit, two for a range or dryer | Continental Control Systems CTML-0350 | 0.333 V, UL Listed to UL 2808, about US$45. Sold as 5, 20, 50 and 70 A; pick a rating at or above the breaker's. Opening 8.9 mm, up to 3 AWG. 30.5 x 42.4 x 23.2 mm. Rated only -20 to +55 C, see the open points. Continental says stock is limited, so check before ordering |
| Current, alternative | Magnelab SCT-0750-050 | 50 A, UL Recognized, about US$41. Too small for a 60 A breaker |
| Voltage, one per circuit | Magnelab SPT-0375-300 | 230 V in, 0.333 V out. Covers 120, 208 and 240 V with the same two wires. UL Recognized, 57 x 46 x 37 mm, about 490 g, two #8-32 mounting holes, 8 ft leads, about US$75. Temperature rating not found |

## Open points

1. **Space:** the voltage sensor and one module fit in the single-circuit box, the Bud NBF-32422. See the box drawing in the remote unit design. Two of each fit in the two-circuit box, the Bud NBF-32428. Four of each fit in the four-circuit box, the Bud NBF-32440. No box has been drawn for more.
2. **Supply at the far end:** 16 modules draw about 240 mA through fuse F5 on the controller and one contact of each rail connector. The metering chip works to its specification from 2.7 V. Measure the 3.3 V at the last of 16 modules.
3. **Edges on a long rail:** clock and latch reach 16 modules over about 290 mm of rail. Look at them with an oscilloscope at the last module.
4. **Metering chip:** Dr. Wattson is the only open project found that uses it, and its schematic was not found. Try the chip on Microchip's ADM00686 demo board or a first module before ordering a batch.
5. **Shared bus:** the display and the modules share the two data wires, so a fault there also stops the display. Shedding carries on.
6. **Parts:** stock changes. Check it before ordering.
7. **Fuse and approval:** the electrician or inspector confirms the voltage sensor's fuse and the installation.
8. **Voltage sensor:** ask Magnelab for its operating temperature (this box needs -25 to +55 C), and whether its output counts as Class 2.
9. **Two current sensors in parallel:** calculated, not tested. Check it on the bench with a load on L1 only, on L2 only, and on both.
10. **Current sensor temperature:** the CTML-0350 is rated -20 to +55 C, but this box needs -25 C. Ask Continental about -25 C, or choose another current sensor. The box must also stay under +55 C at full load.
11. **Terminal pins:** the board's holes for the Phoenix terminals are 1.3 mm. That size is assumed, because the drawing found does not give it. Try one terminal and one case on a bare board, and check which way round the three poles come out, before ordering a batch.
12. **Feedback contact at low current:** ABB does not give the smallest load for the contactor's auxiliary contact at 24 V. The module puts about 7 mA through it. Ask ABB.
13. **Case:** ask Phoenix for its temperature rating. The terminals and lids are sold in packs, so check the smallest quantity first.
14. Nothing has been built or measured. The figures above are calculated or simulated.

## Files

All in `switching/`, except where a path is given.

- `LMS-S.kicad_pro`: the KiCad project. [`LMS-S.pdf`](../switching/LMS-S.pdf) is the schematic printout: a block diagram, then a page each for the rail bus and the chain, the output and feedback, and the metering.
- `make_schematic.py` and `make_board.py` write the schematic and the board, and overwrite any edits made by hand.
- `place_input.py` and `controller/place.cpp` find the places of the parts: the shortest connections with the fewest crossings, inside the board's outline. The result is in `placement.json`.
- `parts.csv`: the parts on the board, written by `make_parts.py`.

## Sources

- [MCP39F521 data sheet, Microchip](https://ww1.microchip.com/downloads/en/DeviceDoc/20005442A.pdf)
- [Library for the Dr. Wattson board, Upbeat Labs](https://github.com/upbeatlabs/UpbeatLabs_MCP39F521)
- [BAV199 data sheet, Nexperia](https://www.nexperia.com/product/BAV199)
- [BC series case data sheet, Phoenix Contact](https://media.digikey.com/pdf/data%20sheets/phoenix%20contact%20pdfs/bc_series_installation_component_housing.pdf)
- [MKDSO 2,5/3-L terminal, Phoenix Contact](https://www.phoenixcontact.com/en-us/products/printed-circuit-board-terminal-mkdso-25-3-l-kmgy-2854102)
- [SPT-0375 data sheet, Magnelab](https://www.powermeterstore.com/pdfs/cache/www.powermeterstore.com/magnelab/potential_transformer/spt_0375_600/datasheet/magnelab_spt_0375_600_potential_transformer_datasheet.pdf)
- [TR40VA040 data sheet, Functional Devices](https://hosted.functionaldevices.com/downloads/datasheets/TR40VA040.pdf)
- [Non-contact voltage measurement errors, IEEE TIM 2018](https://doi.org/10.1109/TIM.2018.2809079) and [2026 comparison](https://www.sciencedirect.com/science/article/abs/pii/S0263224126009358), read as search results
