# Load Shedder remote unit, metering board: PRD

![Metering board](../images/metering-top.png)

The metering board (LS-RU-METER) measures volts, amps, watts and energy on one circuit. Use one board per channel and link up to four. The first board plugs into J6 on the control board, and each board plugs into the next. Metering is optional.

## Requirements

| # | Requirement | How it is met |
| --- | --- | --- |
| 1 | One channel per board, linked, up to four | Two identical LINK sockets, and a numbered dial that sets the channel |
| 2 | Current and voltage for each circuit, on any line | Each board has its own CT input and its own voltage input |
| 3 | The board never touches line voltage, so it stays on the Class 2 side | Every input comes from the isolated side of a voltage transformer or a CT. See Isolation |
| 4 | Connects to the remote unit as it is | Uses the I2C bus on J6, which has the same socket |
| 5 | A fault on this board cannot turn an output on or hold one on | It connects by 3.3 V, GND and the two data wires it shares with the display |
| 6 | Based on proven circuits | See Circuit |
| 7 | Repairable | Every solder joint is visible, 0805 parts, plug-in connectors. The LINK sockets are surface mount, an exception to the through-hole connector rule, so that ready-made cables fit. The two chips have 0.65 mm pin spacing, finer than the control board's 0.95 mm rule |
| 8 | Works from -25 to +55 C in the box | Both chips and the crystal are rated -40 to +85 C. The LINK sockets are believed to be rated -25 to +85 C; confirm on the JST data sheet |

## Isolation

- **Voltage:** each circuit has its own voltage sensor in the line-voltage compartment, a sealed transformer that gives 0.333 V for 230 V. Its input side connects to that circuit through a fuse. Only the 0.333 V output comes to the board.
- **Certification:** the sensor is a UL Recognized component, tested at 2,500 V RMS between its two sides. Nothing found says that its output counts as Class 2. Confirm this with Magnelab and with whoever approves the box. If the answer is no, a listed Class 2 transformer such as the TR40VA040 is the fallback, and R1 to R4 and C1 and C2 go back to 100 k, 1 k and 33 nF.
- **Fuse:** use the fused tap that already feeds the circuit's contactor coil if the fuse suits the sensor's 14 AWG leads. Otherwise give the sensor its own fuse.
- **Current:** a CT goes around each circuit's insulated wire. Only its 0.333 V output comes to the board.
- **Wiring:** keep the sensor outputs apart from line-voltage wiring, or use line-rated insulation where they share a compartment.
- **Not used:** clamp-on sensors that read voltage through the wire's insulation. They need calibration in place, and published designs report errors from about 1 % to 7 %.

## Connectors

| Ref | Part | Connections |
| --- | --- | --- |
| J1, J2 | JST SM04B-SRSS-TB, 4-way 1 mm, the Qwiic / STEMMA QT socket | LINK. 1: GND, 2: 3.3 V, 3: SDA, 4: SCL. The two are joined pin to pin, so either can be the way in |
| J3 | Phoenix 1803442, 4-way 3.81 mm | VOLTAGE + (white) and - (black) from the voltage sensor, CURRENT + and - from the CT |
| SW1 | Nidec SH-7010MC, rotary switch marked 0 to 9 | CHANNEL. Turn it to 1, 2, 3 or 4 with a small screwdriver, with the power off |

**Cables**

- **All links:** any ready-made Qwiic or STEMMA QT cable, sold from 50 to 400 mm, from J6 to the first board and from each board to the next.
- **Only 3.3 V boards:** the connector is common, and some boards that use it run on 5 V. Connect nothing else to it.

The last board's second socket stays empty. Two boards must not have the same number. The other positions are not used. If two circuits are on the same line, one voltage sensor could feed both boards, but this has not been checked.

## Circuit

- **Metering chip, U2:** Microchip ATM90E26. It follows Microchip application note 46102, and was compared with the open-source ATM90E26 breakout board by whatnick. The CT uses the chip's second current input, the one the note uses for CTs.
- **Converter, U1:** NXP SC18IS602B. The metering chip speaks SPI and the remote unit's plug is I2C. The dial sets its address, 0x28 plus the channel number, so 0x29 to 0x2C. The converter reads the dial only at power-up. The display board is at 0x21, so they do not clash.
- **Voltage input:** each wire goes through 10 k to a 100 k resistor and a 3.3 nF filter. A 240 V circuit gives the chip about 0.31 V and a 120 V circuit about 0.15 V. The chip’s limit is 0.6 V. The 10 k and the 43 V clamps also protect the chip if the trunk’s 24 V is connected here by mistake. Neither wire is joined to GND.
- **Current input:** each wire goes through 1 k to a 33 nF filter. 0.333 V CTs read correctly up to 1.8 times their rating. Do not use CTs with a current output, because there is no load resistor for them.
- **Surge clamps:** one on each sensor wire, SMF4L43CA on the voltage side and SMF4L5.0CA on the CT side.
- **Supply:** about 13 mA per board.

### Differences from the reference circuits

| Change | Why |
| --- | --- |
| 10 k in each voltage wire instead of a 840 k chain from the mains | The input is 0.333 V from a voltage sensor |
| Both voltage wires have the same resistors | Either wire can be grounded, or neither |
| 10 k from each CT wire to GND, no load resistor | 0.333 V CTs have their own load resistor and are not grounded |
| Surge clamps added | The sensor wires leave the board |

## Simulation

`sim/metering_input.py` runs both inputs in ngspice. Every judged case passes: normal use, a grounded sensor, a 6 kV surge on the mains, 8 kV static, 28 V DC trunk power on the voltage input, sensor wires swapped, and each part failing one at a time.

- **Not covered:** line voltage reaching the output wires, through a failed sensor or a wiring mistake. That would destroy the board.
- **Assumed:** the data sheet gives no safe current into a pin. The script assumes 10 mA for a short event and 1 mA continuously. The voltage sensor's output resistance (10 ohm) and the capacitance between its sides (100 pF) are also assumed.

## Accuracy

The voltage sensor is specified at 1 %, from about 23 to 299 V, with a timing shift under 1 degree. The shift causes an error in watts on motor loads: 1 degree is about 3 % at a power factor of 0.5. The metering chip has a setting that corrects it, and one calibration per circuit against a known meter sets it along with the volts and amps.

## Firmware

- Run the bus at 100 kHz. Look for boards at 0x29 to 0x2C at start-up, for channels 1 to 4, and report which ones answer.
- A board that answers at 0x28, 0x2D, 0x2E or 0x2F has its dial in a wrong position. Report it. Position 9 reads as channel 1 and cannot be told apart.
- Two boards set to the same channel share an address. Report a fault if the number of boards found is lower than at commissioning.
- Set the converter to SPI mode 3 and 115 kHz. The chip's limit is 160 kHz, so the default of 1843 kHz does not work.
- Each read or write is 3 bytes: a 7-bit register address with a read or write bit, then 16 bits of data.
- Set LNSel in the MMode register to the N line, with a gain of 1. That selects the CT input.
- Negative watts mean that the CT or the voltage sensor is connected backwards.
- If a board stops answering, report a metering fault and mark its readings as missing. Shedding carries on.

## Mechanical

32 x 52 mm, 2 layers, black solder mask, 38 parts. Four 3.2 mm holes for M3 screws, 3 mm in from each corner.

## Wiring one circuit

![Wiring of a 240 V circuit](../images/wiring-240v.png)

![Wiring of a 240 V range or dryer circuit](../images/wiring-240v-neutral.png)

![Wiring of a 120 V circuit](../images/wiring-120v.png)

- **Tap before the contactor:** the coil and the voltage sensor connect on the breaker side, so volts still read while the circuit is shed.
- **240 V:** both hot wires are live, so each tap has a fuse. On a 120 V circuit only the hot tap has one. Never fuse the neutral.
- **CT:** each one goes around one hot wire only. Around both hots, or hot and neutral together, it reads close to zero.
- **Range or dryer with a neutral:** these also use 120 V inside, so L1 and L2 carry different currents. Use two CTs of the same part number and rating: one on L1 with its "Label Toward Source" side facing the breaker, one on L2 with that side facing the load. Join white to white and black to black in two lever connectors, then run one pair to CURRENT + and −. [Continental allows this](https://ctlsys.com/support/paralleling_current_transformers/) and says the effect on accuracy is negligible.
  - Why: L1 and L2 currents flow in opposite directions, so turning one CT around makes both read the same way.

    ![How the two current sensors connect](../images/two-current-sensors.png)
  - The board then sees the average of the two currents. Times the L1 to L2 voltage, that is the total power, including the 120 V parts. No change to the board, its scaling or its channel count.
  - The extra error is at most about half the percentage difference between the L1 and L2 voltages. If they differ by 2 %, that is about 1 %.
  - The amps shown are the average of L1 and L2, not the higher one.
  - If one CT comes loose or faces the wrong way, the reading is wrong with no fault reported. At commissioning, compare it with a clamp meter on each hot.
- **Low-voltage wires on the line side:** the sensor outputs and the feedback pair start there. They go into a lidded steel duct that passes through the partition. Voltage and current pairs share the duct but are never joined. Only the two current sensors of one 240 V circuit are joined, in their own connectors.
- **Polarity:** if the watts read negative, swap the two CURRENT wires.

The drawings show the connections. Wire sizes, fuse sizes and the method are for the electrician. `images/make_wiring.py` draws them.

## Sensors

| Sensor | Part | Notes |
| --- | --- | --- |
| Current, one per circuit, two for a range or dryer | Continental Control Systems CTML-0350 | 0.333 V, UL Listed to UL 2808, about US$45. Sold as 5, 20, 50 and 70 A; pick a rating at or above the breaker's. Opening 8.9 mm, up to 3 AWG. 30.5 x 42.4 x 23.2 mm. Rated only -20 to +55 C, see the open points. Continental says stock is limited, so check before ordering |
| Current, alternative | Magnelab SCT-0750-050 | 50 A, UL Recognized, about US$41. Too small for a 60 A breaker |
| Voltage, one per circuit | Magnelab SPT-0375-300 | 230 V in, 0.333 V out. Covers 120, 208 and 240 V with the same two wires. UL Recognized, 57 x 46 x 37 mm, about 490 g, two #8-32 mounting holes, 8 ft leads, about US$75. Temperature rating not found |

## Open points

1. **Space:** the voltage sensor and one of these boards fit in the single-circuit box, the Bud NBF-32422, both screwed to its back plate. See the box drawing in the control board PRD. Two of each fit in the two-circuit box, the Bud NBF-32428. Four of each fit in the four-circuit box, the Bud NBF-32440.
2. **Supply at the far end:** four boards and the display draw about 76 mA through fuse F4 on the control board. At F4's highest resistance, 4.4 ohm, that leaves about 2.97 V. The chip runs down to 2.8 V, but its accuracy is only guaranteed from 3.0 V. Measure it with four boards.
3. **Chip select timing:** the metering chip needs its select line held for about 3.7 microseconds after the last clock. The converter's data sheet does not give this figure. If it is too short, firmware can hold the line itself by using that pin as a general output.
4. **Shared bus:** the display and metering boards share the two data wires, so a shorted link cable also stops the display. Keep the total cable length under about 1 m until it is tested.
5. **Parts:** stock changes, and the sources for the SC18IS602B disagreed. Check it before ordering. Confirm the crystal's pads against its drawing.
6. **Fuse and approval:** the electrician or inspector confirms the voltage sensor's fuse and the installation.
7. **Voltage sensor:** ask Magnelab for its operating temperature (this box needs -25 to +55 C), and whether its output counts as Class 2.
8. **Two CTs in parallel:** calculated, not tested. Check it on the bench with a load on L1 only, on L2 only, and on both.
9. **Current sensor temperature:** the CTML-0350 is rated -20 to +55 C, but this box needs -25 C. Ask Continental about -25 C, or choose another CT. The box must also stay under +55 C at full load.
10. Nothing has been built or measured. The figures above are calculated or simulated.

## Files

- `LS-RU-METER.kicad_pro`: the KiCad project. `LS-RU-METER.pdf` is the schematic printout.
- `make_schematic.py` and `make_board.py` write the schematic and the board, and overwrite any edits made by hand.

## Sources

- [ATM90E26 data sheet, Microchip](https://ww1.microchip.com/downloads/en/DeviceDoc/Atmel-46002-SE-M90E26-Datasheet.pdf)
- [Application note 46102, Microchip](https://www.microchip.com/en-us/application-notes/an46102)
- [ATM90E26 breakout, whatnick](https://github.com/whatnick/ATM90E26_Breakout)
- [SC18IS602B data sheet, NXP](https://www.nxp.com/docs/en/data-sheet/SC18IS602B.pdf)
- [SH-7000 rotary switch data sheet, Nidec](https://docs.rs-online.com/daf7/A700000009076952.pdf)
- [SPT-0375 data sheet, Magnelab](https://www.powermeterstore.com/pdfs/cache/www.powermeterstore.com/magnelab/potential_transformer/spt_0375_600/datasheet/magnelab_spt_0375_600_potential_transformer_datasheet.pdf)
- [TR40VA040 data sheet, Functional Devices](https://hosted.functionaldevices.com/downloads/datasheets/TR40VA040.pdf)
- [Non-contact voltage measurement errors, IEEE TIM 2018](https://doi.org/10.1109/TIM.2018.2809079) and [2026 comparison](https://www.sciencedirect.com/science/article/abs/pii/S0263224126009358), read as search results
