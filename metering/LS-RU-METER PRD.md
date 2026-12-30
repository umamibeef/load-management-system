# Load Shedder remote unit, metering board: PRD

![Metering board](../images/metering-top.png)

The metering board (LS-RU-METER) measures volts, amps, watts and energy on one circuit. Use one board per channel and link up to four. The first board plugs into J6 on the control board, and each board plugs into the next. Metering is optional.

## Requirements

| # | Requirement | How it is met |
| --- | --- | --- |
| 1 | One channel per board, linked, up to four | Two identical LINK sockets, and a numbered dial that sets the channel |
| 2 | Current and voltage for each circuit, on any line | Each board has its own CT input and its own voltage input |
| 3 | The board never touches line voltage, so it stays on the Class 2 side | Every input comes from the isolated side of a Class 2 transformer or a CT. See Isolation |
| 4 | Connects to the remote unit as it is | Uses the I2C bus on J6, which has the same socket |
| 5 | A fault on this board cannot turn an output on or hold one on | It connects by 3.3 V, GND and the two data wires it shares with the display |
| 6 | Based on proven circuits | See Circuit |
| 7 | Repairable | Every solder joint is visible, 0805 parts, plug-in connectors. The LINK sockets are surface mount, an exception to the through-hole connector rule, so that ready-made cables fit. The two chips have 0.65 mm pin spacing, finer than the control board's 0.95 mm rule |
| 8 | Works from -25 to +55 C in the box | Both chips and the crystal are rated -40 to +85 C. The LINK sockets are believed to be rated -25 to +85 C; confirm on the JST data sheet |

## Isolation

- **Voltage:** each circuit has its own certified Class 2 transformer in the line-voltage compartment, 24 V AC out. Its input side connects to that circuit through a fuse. Only the 24 V AC wires come to the board. This 24 V AC is separate from the 24 V DC on the CAN cable. The certification covers both the isolation and the power available at the output, including during a fault.
- **Fuse:** use the fused tap that already feeds the circuit's contactor coil if the fuse suits the transformer's instructions. Otherwise give the transformer its own fuse.
- **Unused input wires:** the transformer has separate wires for 120, 208 and 240 V. The ones not used are live when it is powered. Cap each one separately.
- **Current:** a CT goes around each circuit's insulated wire. Only its 0.333 V output comes to the board.
- **Wiring:** keep the sensor outputs apart from line-voltage wiring, or use line-rated insulation where they share a compartment.
- **Not used:** clamp-on sensors that read voltage through the wire's insulation. They need calibration in place, and published designs report errors from about 1 % to 7 %.

## Connectors

| Ref | Part | Connections |
| --- | --- | --- |
| J1, J2 | JST SM04B-SRSS-TB, 4-way 1 mm, the Qwiic / STEMMA QT socket | LINK. 1: GND, 2: 3.3 V, 3: SDA, 4: SCL. The two are joined pin to pin, so either can be the way in |
| J3 | Phoenix 1803442, 4-way 3.81 mm | VOLTAGE + and - from the transformer, CURRENT + and - from the CT |
| SW1 | Nidec SH-7010MC, rotary switch marked 0 to 9 | CHANNEL. Turn it to 1, 2, 3 or 4 with a small screwdriver, with the power off |

**Cables**

- **All links:** any ready-made Qwiic or STEMMA QT cable, sold from 50 to 400 mm, from J6 to the first board and from each board to the next.
- **Only 3.3 V boards:** the connector is common, and some boards that use it run on 5 V. Connect nothing else to it.

The last board's second socket stays empty. Two boards must not have the same number. The other positions are not used. If two circuits are on the same line, one transformer can feed both boards.

## Circuit

- **Metering chip, U2:** Microchip ATM90E26. It follows Microchip application note 46102, and was compared with the open-source ATM90E26 breakout board by whatnick. The CT uses the chip's second current input, the one the note uses for CTs.
- **Converter, U1:** NXP SC18IS602B. The metering chip speaks SPI and the remote unit's plug is I2C. The dial sets its address, 0x28 plus the channel number, so 0x29 to 0x2C. The converter reads the dial only at power-up. The display board is at 0x21, so they do not clash.
- **Voltage input:** each wire goes through 100 k to a 1 k resistor and a 33 nF filter. 24 V AC gives the chip 0.24 V. Its limit is 0.6 V, so the chip has plenty of room. The surge clamps set the real maximum, 30 V AC, which covers a 24 V transformer with a light load and high mains. Neither wire is joined to GND, so a transformer with one side grounded also works.
- **Current input:** each wire goes through 1 k to a 33 nF filter. 0.333 V CTs read correctly up to 1.8 times their rating. Do not use CTs with a current output, because there is no load resistor for them.
- **Surge clamps:** one on each sensor wire, SMF4L43CA on the voltage side and SMF4L5.0CA on the CT side.
- **Supply:** about 13 mA per board.

### Differences from the reference circuits

| Change | Why |
| --- | --- |
| 100 k in each voltage wire instead of a 840 k chain from the mains | The input is 24 V AC from a transformer |
| Both voltage wires have the same resistors | Either wire can be grounded, or neither |
| 10 k from each CT wire to GND, no load resistor | 0.333 V CTs have their own load resistor and are not grounded |
| Surge clamps added | The sensor wires leave the board |

## Simulation

`sim/metering_input.py` runs both inputs in ngspice. Every judged case passes: normal use, a grounded transformer, a 6 kV surge on the mains, 8 kV static, 28 V DC trunk power on the voltage input, sensor wires swapped, and each part failing one at a time.

- **Not survivable:** a 100 k resistor failing short destroys the chip. Resistors of this type normally fail open.
- **Swapped sensor wires:** the chip survives, but the two CT-side clamps would overheat and need replacing.
- **Assumed:** the data sheet gives no safe current into a pin. The script assumes 10 mA for a short event and 1 mA continuously. The transformer's internal values are also assumed.

## Accuracy

The transformer is not made for measuring. It shifts the timing of the voltage slightly, which causes an error in watts on motor loads. The metering chip has a setting that corrects this, and one calibration per circuit against a known meter sets it along with the volts and amps. The size of the shift, and how much it moves with load and temperature, has to be measured on the bench.

## Firmware

- Run the bus at 100 kHz. Look for boards at 0x29 to 0x2C at start-up, for channels 1 to 4, and report which ones answer.
- A board that answers at 0x28, 0x2D, 0x2E or 0x2F has its dial in a wrong position. Report it. Position 9 reads as channel 1 and cannot be told apart.
- Two boards set to the same channel share an address. Report a fault if the number of boards found is lower than at commissioning.
- Set the converter to SPI mode 3 and 115 kHz. The chip's limit is 160 kHz, so the default of 1843 kHz does not work.
- Each read or write is 3 bytes: a 7-bit register address with a read or write bit, then 16 bits of data.
- Set LNSel in the MMode register to the N line, with a gain of 1. That selects the CT input.
- Negative watts mean that the CT or the transformer is connected backwards.
- If a board stops answering, report a metering fault and mark its readings as missing. Shedding carries on.

## Mechanical

32 x 52 mm, 2 layers, black solder mask, 38 parts. Four 3.2 mm holes for M3 screws, 3 mm in from each corner.

## Sensors

| Sensor | Part | Notes |
| --- | --- | --- |
| Current, one per circuit | Continental Control Systems CTML-0350 | 0.333 V, UL Listed to UL 2808, about US$45. Pick a rating at or above the breaker's |
| Current, alternative | Magnelab SCT-0750-050 | 50 A, UL Recognized, about US$41. Too small for a 60 A breaker |
| Voltage, one per circuit | Functional Devices TR40VA040 | 120, 208 or 240 V in, 24 V AC out, so one part suits every circuit. UL5085-3 Listed Class 2, C-UL, -34 to +60 C, 69 x 55 x 73 mm, foot or hub mount |

## Open points

1. **Space:** four transformers at 69 x 55 x 73 mm have to fit in the line-voltage compartment, and four of these boards on the low-voltage side. Not checked against the box.
2. **Supply at the far end:** four boards and the display draw about 76 mA through fuse F4 on the control board. At F4's highest resistance, 4.4 ohm, that leaves about 2.97 V. The chip runs down to 2.8 V, but its accuracy is only guaranteed from 3.0 V. Measure it with four boards.
3. **Chip select timing:** the metering chip needs its select line held for about 3.7 microseconds after the last clock. The converter's data sheet does not give this figure. If it is too short, firmware can hold the line itself by using that pin as a general output.
4. **Shared bus:** the display and metering boards share the two data wires, so a shorted link cable also stops the display. Keep the total cable length under about 1 m until it is tested.
5. **Parts:** stock changes, and the sources for the SC18IS602B disagreed. Check it before ordering. Confirm the crystal's pads against its drawing.
6. **Fuse and approval:** the electrician or inspector confirms the transformer's fuse and the installation.
7. Nothing has been built or measured. The figures above are calculated or simulated.

## Files

- `LS-RU-METER.kicad_pro`: the KiCad project. `LS-RU-METER.pdf` is the schematic printout.
- `make_schematic.py` and `make_board.py` write the schematic and the board, and overwrite any edits made by hand.

## Sources

- [ATM90E26 data sheet, Microchip](https://ww1.microchip.com/downloads/en/DeviceDoc/Atmel-46002-SE-M90E26-Datasheet.pdf)
- [Application note 46102, Microchip](https://www.microchip.com/en-us/application-notes/an46102)
- [ATM90E26 breakout, whatnick](https://github.com/whatnick/ATM90E26_Breakout)
- [SC18IS602B data sheet, NXP](https://www.nxp.com/docs/en/data-sheet/SC18IS602B.pdf)
- [SH-7000 rotary switch data sheet, Nidec](https://docs.rs-online.com/daf7/A700000009076952.pdf)
- [TR40VA040 data sheet, Functional Devices](https://hosted.functionaldevices.com/downloads/datasheets/TR40VA040.pdf)
- [Non-contact voltage measurement errors, IEEE TIM 2018](https://doi.org/10.1109/TIM.2018.2809079) and [2026 comparison](https://www.sciencedirect.com/science/article/abs/pii/S0263224126009358), read as search results
