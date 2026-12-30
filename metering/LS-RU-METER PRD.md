# Load Shedder remote unit, metering board: PRD

![Metering board](../images/metering-top.png)

The metering board (LS-RU-METER) measures volts, amps, watts and energy on one circuit. Use one board per channel, up to four. Each board sits in its own 17.8 mm wide case on a DIN rail. The cases clip on side by side and connect to each other through the rail, and one cable runs from J6 on the control board to any one of them. Metering is optional.

![The board in 3D, before its terminals are fitted](../images/metering-3d.png)

## Requirements

| # | Requirement | How it is met |
| --- | --- | --- |
| 1 | One channel per board, linked, up to four | A connector in the rail joins the cases, and a numbered dial sets the channel |
| 2 | Current and voltage for each circuit, on any line | Each board has its own CT input and its own voltage input |
| 3 | The board never touches line voltage, so it stays on the Class 2 side | Every input comes from the isolated side of a voltage transformer or a CT. See Isolation |
| 4 | Connects to the remote unit as it is | Uses the I2C bus on J6 |
| 5 | A fault on this board cannot turn an output on or hold one on | It connects by 3.3 V, GND and the two data wires it shares with the display |
| 6 | Based on proven circuits | See Circuit |
| 7 | Repairable | Every solder joint is visible, 0805 parts, through-hole terminals. A case clips off the rail and opens without tools. The two chips have 0.65 mm pin spacing, finer than the control board's 0.95 mm rule |
| 8 | Works from -25 to +55 C in the box | Both chips and the crystal are rated -40 to +85 C. No temperature rating was found for the case, which is polycarbonate, UL 94 V-0 |
| 9 | A wiring or setup mistake does no damage, and shows | See Wiring and setup mistakes. The exception is 24 V on the LINK terminals |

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
| J1 | Phoenix MKDSO 2,5/3-R, 2854092, upper step at the bottom end | VOLTAGE: + (white) and − (black) from the voltage sensor |
| J2 | The same, lower step at the bottom end | CURRENT: + and − from the CT |
| J3 | Phoenix MKDSO 2,5/3-L, 2854102, upper step at the top end | LINK power: 3V3 and GND |
| J4 | The same, lower step at the top end | LINK data: SDA and SCL |
| J5 | 2 x 9 pin header, 2.54 mm, right angle | Goes into the connector in the rail. Carries 3V3, GND, SDA and SCL to the cases on either side |
| SW1 | Grayhill 94HAB10RAT, rotary switch marked 0 to 9 | CHANNEL. Lift the clear lid and turn it to 1, 2, 3 or 4 with a small screwdriver, with the power off |

The middle position of every terminal block is left empty, so a stray strand cannot join the two wires. Each terminal takes one wire, stripped 8 mm.

**Joining the cases**

- A Phoenix HBUS connector lies in the rail behind each pair of cases, and each case plugs onto it as it clips on. One 2-case connector is enough for two circuits. Three cases need the 3-case one, and four need two 2-case ones.
- Its contacts are arranged so that a case clipped on upside down still gets correct power. It just does not answer.

**Link cable**

- One 300 or 400 mm Qwiic / STEMMA QT cable. One end plugs into J6. Cut the other plug off and fit ferrules: black to GND, red to 3V3, blue to SDA, yellow to SCL.
- The four-circuit box needs the 400 mm one. The others can use 300 mm.
- It goes to any one case. The others get everything through the rail.
- **3.3 V only:** never connect 24 V or 5 V to the LINK terminals.

Two boards must not have the same number. If two circuits are on the same line, one voltage sensor could feed both boards, but this has not been checked.

## Circuit

- **Metering chip, U2:** Microchip ATM90E26. It follows Microchip application note 46102, and was compared with the open-source ATM90E26 breakout board by whatnick. The CT uses the chip's second current input, the one the note uses for CTs.
- **Converter, U1:** NXP SC18IS602B. The metering chip speaks SPI and the remote unit's plug is I2C. The dial sets its address, 0x28 plus the channel number, so 0x29 to 0x2C. The converter reads the dial only at power-up. The display board is at 0x21, so they do not clash.
- **Voltage input:** each wire goes through 10 k to a 100 k resistor and a 3.3 nF filter. A 240 V circuit gives the chip about 0.31 V and a 120 V circuit about 0.15 V. The chip’s limit is 0.6 V. Neither wire is joined to GND.
- **Current input:** the same parts as the voltage input, except for 10 k from each wire to GND in place of the 100 k. The two inputs therefore have the same delay, and either one survives the other's wires. 0.333 V CTs read correctly up to 1.8 times their rating. Do not use CTs with a current output, because there is no load resistor for them.
- **Surge clamps:** one SMF4L43CA on each of the four sensor wires. They stay off at 24 V, so with the 10 k resistors the board survives trunk power on any sensor terminal.
- **Link power:** D5, an SMF5.0A clamp, conducts if 3.3 V and GND are swapped, until the resettable fuse F4 on the control board opens. A green ON light shows that the link power is the right way round.
- **Supply:** about 14 mA per board, including the light.

### Differences from the reference circuits

| Change | Why |
| --- | --- |
| 10 k in each voltage wire instead of a 840 k chain from the mains | The input is 0.333 V from a voltage sensor |
| Both voltage wires have the same resistors | Either wire can be grounded, or neither |
| 10 k from each CT wire to GND, no load resistor | 0.333 V CTs have their own load resistor and are not grounded |
| Surge clamps added | The sensor wires leave the board |

## Simulation

`sim/metering_input.py` runs both inputs in ngspice. Every judged case passes: normal use, a grounded sensor, a 6 kV surge on the mains, 8 kV static, 28 V DC trunk power on any or all of the sensor terminals, sensor wires swapped, and each part failing one at a time. With 5 % capacitors the two inputs match in timing to 0.13 degrees, which is 0.4 % in watts at a power factor of 0.5, before calibration.

- **Not covered:** line voltage reaching the output wires, through a failed sensor or a wiring mistake. That would destroy the board.
- **Assumed:** the data sheet gives no safe current into a pin. The script assumes 10 mA for a short event and 1 mA continuously. The voltage sensor's output resistance (10 ohm) and the capacitance between its sides (100 pF) are also assumed.

## Accuracy

The voltage sensor is specified at 1 %, from about 23 to 299 V, with a timing shift under 1 degree. The shift causes an error in watts on motor loads: 1 degree is about 3 % at a power factor of 0.5. The metering chip has a setting that corrects it, and one calibration per circuit against a known meter sets it along with the volts and amps.

## Firmware

- Run the bus at 100 kHz. Look for boards at 0x29 to 0x2C at start-up, for channels 1 to 4, and report which ones answer.
- A board that answers at 0x28, 0x2D, 0x2E or 0x2F has its dial in a wrong position. Report it. Position 9 answers as channel 1. The dial's "8" contact is also wired to a spare pin on the converter, so read that pin to tell 9 from 1, and report it.
- Two boards set to the same channel share an address. Report a fault if the number of boards found is lower than at commissioning.
- Set the converter to SPI mode 3 and 115 kHz. The chip's limit is 160 kHz, so the default of 1843 kHz does not work.
- Each read or write is 3 bytes: a 7-bit register address with a read or write bit, then 16 bits of data.
- Set LNSel in the MMode register to the N line, with a gain of 1. That selects the CT input.
- Negative watts mean that the CT or the voltage sensor is connected backwards. Report it, and do not hide the sign.
- Take part in the control board's wiring check: when channel N turns on, amps must rise on board N and on no other.
- If a board stops answering, report a metering fault and mark its readings as missing. Shedding carries on.

## Mechanical

- **Case:** Phoenix Contact BC 17,8, a stepped rail housing 17.8 mm wide, 89.7 mm tall and 62.2 mm deep from the rail. It stands on the rail below the control board, with the sensor terminals at the bottom and LINK at the top. An end bracket on the free side stops the row from sliding.
- **Board:** 84.3 x 51 mm in the outline Phoenix gives for this case, 2 layers, black solder mask, 44 parts. No screws.
- **Fit:** checked in 3D in all nine box versions, with the case shape taken from the data sheet and its details approximate.

Parts for one case:

| Part | Phoenix number | Notes |
| --- | --- | --- |
| Lower part, BC 17,8 UT HBUS BK | 2896241 | With the opening for the rail connector |
| Upper part, BC 17,8 OTU MKDSO KMGY | 2279732 | For terminals at both ends |
| Clear hinged lid, BC 17,8 DKL S TRANS | 2896102 | About US$3.50, sold in packs of 10 |
| Rail connector, HBUS 35,6-16P-2S BK | 2896319 | One for every two cases. HBUS 53,6-16P-3S, 2896322, joins three. A single case needs none |

## Wiring and setup mistakes

| Mistake | What happens | How it is found |
| --- | --- | --- |
| + and − swapped on either sensor | No damage. Watts read negative | The firmware reports it |
| Voltage and current sensors swapped | No damage. Readings are wrong | Volts read near zero with the load off |
| 24 V on any or all of the sensor terminals | No damage | No sensible volts or amps |
| Current sensor on another circuit's wire | Amps follow the wrong circuit | The wiring check |
| 3V3 and GND swapped at LINK | D5 conducts and fuse F4 on the control board opens. The display and metering stop, and shedding carries on | The ON light stays off |
| SDA and SCL swapped at LINK | No damage. No board answers, and the display may stop too | ON light is lit, but every board is reported missing |
| **24 V on a LINK terminal** | **Destroys the chips on every metering board, and maybe the display board** | Prevented by the marking "3.3 V ONLY", the colours of the cable, and LINK being at the other end from the sensors |
| Dial at 0, 5, 6, 7, 8 or 9 | The board answers in a place no channel uses, or with its "8" contact on | The firmware reports a wrong dial |
| Two dials at the same number | Two boards answer together, and the readings are not reliable | Fewer boards found than at commissioning. When first set up, compare the count with the number of cases |
| Dial does not match the circuit | Readings go to the wrong channel | The wiring check |
| Case clipped on upside down | No damage. It does not answer | Reported missing, and the terminals are at the wrong ends |

The sensor rows were simulated. The others were worked out from the circuit, not tested.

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

1. **Space:** the voltage sensor and one metering case fit in the single-circuit box, the Bud NBF-32422. See the box drawing in the control board PRD. Two of each fit in the two-circuit box, the Bud NBF-32428. Four of each fit in the four-circuit box, the Bud NBF-32440.
2. **Supply at the far end:** four boards and the display draw about 80 mA through fuse F4 on the control board. At F4's highest resistance, 4.4 ohm, that leaves about 2.95 V. The chip runs down to 2.8 V, but its accuracy is only guaranteed from 3.0 V. Measure it with four boards.
3. **Chip select timing:** the metering chip needs its select line held for about 3.7 microseconds after the last clock. The converter's data sheet does not give this figure. If it is too short, firmware can hold the line itself by using that pin as a general output.
4. **Shared bus:** the display and metering boards share the two data wires, so a shorted link also stops the display. Use one link cable of 400 mm or less until longer ones are tested.
5. **Parts:** stock changes, and the sources for the SC18IS602B disagreed. Check it before ordering. Confirm the crystal's pads against its drawing.
6. **Fuse and approval:** the electrician or inspector confirms the voltage sensor's fuse and the installation.
7. **Voltage sensor:** ask Magnelab for its operating temperature (this box needs -25 to +55 C), and whether its output counts as Class 2.
8. **Two CTs in parallel:** calculated, not tested. Check it on the bench with a load on L1 only, on L2 only, and on both.
9. **Current sensor temperature:** the CTML-0350 is rated -20 to +55 C, but this box needs -25 C. Ask Continental about -25 C, or choose another CT. The box must also stay under +55 C at full load.
10. **Terminal pins:** the board's holes for the Phoenix terminals are 1.3 mm. That size is assumed, because the drawing found does not give it. Try one terminal and one case on a bare board, and check which way round the three poles come out, before ordering a batch.
11. **Link cable:** the wires of a Qwiic cable are thin, 28 AWG. Fold each one double in a 0.25 mm² ferrule, and pull-test it. No ready-made cable of the right length with bare ends was found.
12. **Case:** ask Phoenix for its temperature rating. The terminals and lids are sold in packs, so check the smallest quantity first.
13. Nothing has been built or measured. The figures above are calculated or simulated.

## Files

- `LS-RU-METER.kicad_pro`: the KiCad project. `LS-RU-METER.pdf` is the schematic printout.
- `make_schematic.py` and `make_board.py` write the schematic and the board, and overwrite any edits made by hand.
- `parts.csv`: the parts on the board.

## Sources

- [ATM90E26 data sheet, Microchip](https://ww1.microchip.com/downloads/en/DeviceDoc/Atmel-46002-SE-M90E26-Datasheet.pdf)
- [Application note 46102, Microchip](https://www.microchip.com/en-us/application-notes/an46102)
- [ATM90E26 breakout, whatnick](https://github.com/whatnick/ATM90E26_Breakout)
- [SC18IS602B data sheet, NXP](https://www.nxp.com/docs/en/data-sheet/SC18IS602B.pdf)
- [94H rotary switch data sheet, Grayhill](https://grayhill.com/wp-content/uploads/media/94h-datasheet.pdf)
- [BC series case data sheet, Phoenix Contact](https://media.digikey.com/pdf/data%20sheets/phoenix%20contact%20pdfs/bc_series_installation_component_housing.pdf)
- [MKDSO 2,5/3-L terminal, Phoenix Contact](https://www.phoenixcontact.com/en-us/products/printed-circuit-board-terminal-mkdso-25-3-l-kmgy-2854102)
- Qwiic cables from Adafruit: [300 mm](https://www.adafruit.com/products/5384) and [400 mm](https://www.adafruit.com/products/5385)
- [SPT-0375 data sheet, Magnelab](https://www.powermeterstore.com/pdfs/cache/www.powermeterstore.com/magnelab/potential_transformer/spt_0375_600/datasheet/magnelab_spt_0375_600_potential_transformer_datasheet.pdf)
- [TR40VA040 data sheet, Functional Devices](https://hosted.functionaldevices.com/downloads/datasheets/TR40VA040.pdf)
- [Non-contact voltage measurement errors, IEEE TIM 2018](https://doi.org/10.1109/TIM.2018.2809079) and [2026 comparison](https://www.sciencedirect.com/science/article/abs/pii/S0263224126009358), read as search results
