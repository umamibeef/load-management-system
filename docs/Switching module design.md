# LMS switching module: design

How the switching module, with its built-in metering, is built. What it must do is in the [PRD](LMS%20PRD.md).

![A switching module in its case, pulled off the rail below three others](images/rail-add.jpg)

A switching module (LMS-S) looks after one household circuit. It switches the circuit's contactor through an interface relay, reads back whether the contactor opened, and measures volts, amps, watts and energy if its sensors are plugged in. They are optional: an empty sensor terminal reads about zero, because 4.7 k resistors hold the inputs at GND. Fit one module for each circuit, one to four.

Each module sits in its own 17.8 mm case and clips onto the DIN rail below the controller. The connector in the rail gives it power, its command and its data. The only wires you connect are the eight for its own circuit. There is no address to set and no program to load.

![The board from above](images/switching-top.png)

## How it meets its requirements

| # | Requirement | How it is met |
| --- | --- | --- |
| 1 | One module per circuit, up to four | The connector in the rail joins them. Each takes its channel number, 0 to 3, from its place on the rail |
| 2 | Switches one interface relay | A 24 V output with a current limit, on its own command wire. The controller's watchdog can cut the 24 V |
| 3 | Reads the contactor's feedback contact | An isolated input on its own feedback wire |
| 4 | Current and voltage for each circuit, on any line | Each module has its own current sensor input and its own voltage input |
| 5 | The board never touches line voltage, so it stays on the Class 2 side | See Isolation |
| 6 | A metering fault cannot turn an output on or hold one on | The command does not go through the metering chips or I2C |
| 7 | Based on proven circuits | See Circuit |
| 8 | Repairable | 0805 parts, through-hole terminals. A case clips off the rail and opens without tools. The metering chip has no legs and a pad underneath, so replacing it takes hot air. The selector has 0.65 mm pin spacing |
| 9 | Works from -25 to +55 C in the box | The metering chip is rated -40 to +125 C. No temperature rating was found for the case, which is polycarbonate, UL 94 V-0 |
| 10 | A wiring or setup mistake does no damage, and shows | See Wiring and setup mistakes |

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
- One of the four command wires and one of the four feedback wires, picked by its number.
- Contacts 15 and 16, where the number comes in from above and the next number goes out below.

## How a module gets its number

Contacts 15 and 16 of the rail connector do not run straight through. Each slot's outgoing side meets the next slot's incoming side.

| Module | Number wires in (N0, N1) | Channel | I2C address |
| --- | --- | --- | --- |
| First, next to the controller | 0, 0 | 0 | 0x74 |
| Second | 1, 0 | 1 | 0x75 |
| Third | 1, 1 | 2 | 0x77 |
| Fourth | 0, 1 | 3 | 0x76 |

- One inverter, U4, makes the next number from this one.
- The same two wires set the metering chip's address and tell the selector, U3, which command and feedback wires to use.
- R11 and R12 pull both wires to GND, so a loose contact reads as 0. `sim/numbering.py` tried every gap, missing module, loose contact and short. Every gap, missing module and loose contact either changes nothing or is caught by the firmware's count. N1 must not be pulled up instead, because a loose contact could then shift all four numbers unnoticed.
- **No fifth module:** the two number wires only count to four, so a fifth would take number 0 again. It cannot connect, because the rail connectors fitted have at most four slots and the rail is cut to length. See Mechanical in the remote unit design.

## Circuit

- **Output:** the same circuit that was simulated for the controller before the channels moved here. Q1 (BCX53-16) switches the 24 V, R14 and Q2 limit the current to 15 to 23 mA, and Q3 drives it from the command wire. The relay needs about 10 mA. R18 holds the output off when no command arrives. LED2, OUT, lights when it is on.
- **Output check:** R19, R20 and R21 feed the output's voltage to a spare analog input of the metering chip, so the firmware can see an output that is on when it should not be.
- **Feedback:** the contact switches about 7 mA at 24 V through R23 and the optocoupler U2. LED3, FB, lights when the contact is closed, which means the contactor is open. The controller filters the signal.
- **Selector, U3:** a 74HC4052, an analog switch with two groups of four. One group picks the command wire and the other the feedback wire.
- **Metering chip, U1:** Microchip MCP39F521. It speaks I2C itself and has two address pins, so the number wires set its address and four modules share the bus. It is wired as in the application circuit of its data sheet, without the optional crystal. The display board is at 0x27, so they do not clash.
- **Sensor inputs:** all four sensor wires have the same circuit: 10 k in series, 4.7 k to GND and a 10 nF filter. The chip sees about a third of the sensor's voltage: 108 mV from a 240 V circuit, 54 mV from a 120 V one, and 104 mV from a current sensor at its full rating. Neither wire of a sensor is joined to GND. Because both inputs are the same, their timing matches, and either one survives the other's wires.
- **Current sensors:** 0.333 V types only. They read correctly up to 1.5 times their rating. Above that, the clamps at the chip start to add an error when hot, about 3 % at 2.5 times. Do not use current sensors with a current output, because there is no load resistor for them.
- **Clamps at the chip:** the chip's sensor pins survive 2 V at most. A BAV199 on each, one diode each way to GND, holds them to about 1 V.
- **Surge clamps:** one SMF4L43CA on each of the four sensor wires. They stay off at 24 V, so with the 10 k resistors the module survives trunk power on any sensor terminal.
- **3.3 V clamp:** D5, an SMF5.0A, with its striped end on 3.3 V. The 3.3 V comes from the controller through its resettable fuse F4. LED1, ON, shows that it is there.
- **Supply:** about 15 mA per module from the 3.3 V, including its lights.

### Differences from the reference circuit

| Change | Why |
| --- | --- |
| 10 k and 4.7 k on each sensor wire, in place of the chain from the mains and the shunt | Both inputs are 0.333 V from isolated sensors |
| Both wires of a sensor have the same parts | Either wire can be grounded, or neither |
| Surge clamps at the terminals and clamps at the chip | The sensor wires leave the board |
| No crystal | It only improves the frequency reading. The chip's own clock is within 2 % |

## Simulation

`sim/metering_input.py` runs both inputs in ngspice. Every judged case passes: normal use, a grounded sensor, a 6 kV surge on the mains, 8 kV static, 28 V DC trunk power on any or all of the sensor terminals, sensor wires swapped, and each part failing one at a time. Every pin stays within 1.1 V, and its limit is 2 V. The clamps change the reading by less than 0.5 % up to 1.5 times the current sensor's rating, with a leaky part at 85 C. With 5 % capacitors the two inputs match in timing to 0.07 degrees, which is 0.2 % in watts at a power factor of 0.5, before calibration.

The output is in `sim/transistors.py`, with the controller's master switch and four modules: the lowest and highest trunk voltage, -40 to 85 C, strong and weak transistors, shorts, and 75 single-part faults. All 19 checks pass. With the command and the watchdog both off, no single fault leaves the output on. `sim/miswired_channel.py` covers wrong orders of the four contactor wires. All results are in `sim/report.html`.

- **Not covered:** line voltage reaching the sensor wires, through a failed sensor or a wiring mistake. That would destroy the board.
- **Assumed:** how the BAV199 behaves at very small currents, the voltage sensor's output resistance (10 ohm) and the capacitance between its sides (100 pF).

## Accuracy

The voltage sensor is specified at 1 %, from about 23 to 299 V, with a timing shift under 1 degree. The shift causes an error in watts on motor loads: 1 degree is about 3 % at a power factor of 0.5. The metering chip has a setting that corrects it, and one calibration per circuit against a known meter sets it along with the volts and amps. The chip stores the result itself, so it stays with the module.

## Firmware

The controller runs all of this. A module has no program.

- Run the bus at 100 kHz. At start-up, look for modules at 0x74, 0x75, 0x77 and 0x76.
- **With n circuits set up, exactly modules 0 to n-1 must answer. If not, keep every output off and report which are missing.**
- Read the output check from the metering chip's analog input. Above 1.5 V means on. If it is on with the command off, treat it as a failed output: stop the heartbeat and report it.
- The chip can hold the I2C clock low for up to 10 ms while it works. Set the bus timeout longer than that, and never wait for it in the control loop.
- Every message has a checksum. Discard a reading whose checksum is wrong.
- Add up energy in the controller from the watts. The library for the Dr. Wattson board, which uses this chip, reports that the chip's own energy counters are wrong at any averaging setting but the default.
- Power is measured in both directions. The chip's active power has no sign of its own: read bit 4 of the status register, SIGN_PA, where 1 is power used and 0 is power sent back. Amps have no sign.
- During commissioning, negative watts mean that the current sensor or the voltage sensor is connected backwards, so report it. After that test has passed, negative watts are real reverse power: show and add them up separately.
- Take part in the controller's wiring check: when channel N turns on, amps must rise on module N and on no other.
- If a module stops answering while running, report it and mark its readings as missing. Its circuit keeps following commands, because those have their own wire.

### States of a module, as the controller sees it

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

The modules take turns, about four times a second each. The three failed tries must be in a row. A silent module only loses its readings. Its circuit keeps switching.

## Mechanical

- **Case:** Phoenix Contact BC 17,8, a stepped rail housing. It takes 17.8 mm of rail, is 89.7 mm across the rail and 62.2 mm deep. Modules sit directly below the controller, touching each other, and an end bracket below the last one stops them sliding.
- **Board:** 84.3 x 51 mm in the outline Phoenix gives for this case, 1.2 mm thick, 2 layers, black solder mask, 60 parts. The case takes boards up to 1.5 mm. No screws.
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
| A gap between modules, or one missing | The numbers are wrong or one does not answer | The firmware's count. All outputs stay off |

The sensor rows and the wire orders were simulated. The others were worked out from the circuit, not tested.

## Wiring one circuit

![Wiring of a 240 V circuit](images/wiring-240v.png)

![Wiring of a 240 V range or dryer circuit](images/wiring-240v-neutral.png)

![Wiring of a 120 V circuit](images/wiring-120v.png)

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

The drawings show the connections. Wire sizes, fuse sizes and the method are for the electrician. `drawings/make_wiring.py` draws them.

## Sensors

| Sensor | Part | Notes |
| --- | --- | --- |
| Current, one per circuit, two for a range or dryer | Continental Control Systems CTML-0350 | 0.333 V, UL Listed to UL 2808, about US$45. Sold as 5, 20, 50 and 70 A; pick a rating at or above the breaker's. Opening 8.9 mm, up to 3 AWG. 30.5 x 42.4 x 23.2 mm. Rated only -20 to +55 C, see the open points. Continental says stock is limited, so check before ordering |
| Current, alternative | Magnelab SCT-0750-050 | 50 A, UL Recognized, about US$41. Too small for a 60 A breaker |
| Voltage, one per circuit | Magnelab SPT-0375-300 | 230 V in, 0.333 V out. Covers 120, 208 and 240 V with the same two wires. UL Recognized, 57 x 46 x 37 mm, about 490 g, two #8-32 mounting holes, 8 ft leads, about US$75. Temperature rating not found |

## Open points

1. **Space:** the voltage sensor and one module fit in the single-circuit box, the Bud NBF-32422. See the box drawing in the remote unit design. Two of each fit in the two-circuit box, the Bud NBF-32428. Four of each fit in the four-circuit box, the Bud NBF-32440.
2. **Supply at the far end:** four modules and the display draw about 80 mA through fuse F4 on the controller. At F4's highest resistance, 4.4 ohm, that leaves about 2.95 V. The metering chip works to its specification from 2.7 V. Measure it with four modules.
3. **Metering chip:** Dr. Wattson is the only open project found that uses it, and its schematic was not found. Try the chip on Microchip's ADM00686 demo board or a first module before ordering a batch.
4. **Shared bus:** the display and the modules share the two data wires, so a fault there also stops the display. Shedding carries on.
5. **Parts:** stock changes. Check it before ordering.
6. **Fuse and approval:** the electrician or inspector confirms the voltage sensor's fuse and the installation.
7. **Voltage sensor:** ask Magnelab for its operating temperature (this box needs -25 to +55 C), and whether its output counts as Class 2.
8. **Two current sensors in parallel:** calculated, not tested. Check it on the bench with a load on L1 only, on L2 only, and on both.
9. **Current sensor temperature:** the CTML-0350 is rated -20 to +55 C, but this box needs -25 C. Ask Continental about -25 C, or choose another current sensor. The box must also stay under +55 C at full load.
10. **Terminal pins:** the board's holes for the Phoenix terminals are 1.3 mm. That size is assumed, because the drawing found does not give it. Try one terminal and one case on a bare board, and check which way round the three poles come out, before ordering a batch.
11. **Feedback contact at low current:** ABB does not give the smallest load for the contactor's auxiliary contact at 24 V. The module puts about 7 mA through it. Ask ABB.
12. **Case:** ask Phoenix for its temperature rating. The terminals and lids are sold in packs, so check the smallest quantity first.
13. Nothing has been built or measured. The figures above are calculated or simulated.

## Files

All in `switching/`, except where a path is given.

- `LMS-S.kicad_pro`: the KiCad project. [`LMS-S.pdf`](../switching/LMS-S.pdf) is the schematic printout: a block diagram, then a page each for the rail bus and channel number, the output and feedback, and the metering.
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
