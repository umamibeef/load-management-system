# Load Shedder remote unit, metering board: PRD

![Metering board](../images/metering-top.png)

The metering board (LS-RU-METER) measures volts, amps, watts and energy on each of the remote unit's four circuits. It is optional. The controller reads it over one 4-wire plug.

## Requirements

| # | Requirement | How it is met |
| --- | --- | --- |
| 1 | Four circuits, each with its own current and voltage measurement | One metering chip per circuit, with its own CT input and its own voltage input. Circuits on different lines, and any mix of 120 V and 240 V, each use their own voltage |
| 2 | The board never touches line voltage, so it stays on the Class 2 side | Every input is the isolated 0.333 V output of a sensor. See Isolation |
| 3 | A fault on this board cannot turn an output on or hold one on | It connects to the controller by 3.3 V, GND and two data wires only |
| 4 | Repairable | Every solder joint is visible, 0805 parts, plug-in connectors. The chips have 0.65 mm pin spacing, finer than the control board's 0.95 mm rule. The same chip in its 10-pin package has no chip-number pins, so four of those could not share one pair of data wires |
| 5 | Works from -25 to +55 C in the box | Metering chip is rated -40 to +85 C. The controller plug is rated to +80 C |

## Isolation

- **Voltage:** a small isolating transformer for each circuit sits in the line-voltage compartment. Its input side connects to that circuit through a fuse. Only its 0.333 V output comes to the board.
- **Current:** a CT goes around each circuit's insulated wire. Only its 0.333 V output comes to the board.
- **Wiring:** keep the sensor outputs apart from line-voltage wiring, or use line-rated insulation where they share a compartment.
- **Not used:** clamp-on sensors that read voltage through the wire's insulation. They need calibration in place, and published designs report errors from about 1 % to 7 %.

## Connectors

| Ref | Part | Connections |
| --- | --- | --- |
| J1 | Molex 22-23-2041, 4-way | 1: 3.3 V, 2: GND, 3: OUT (data to the controller), 4: IN (data from the controller) |
| J2 | Phoenix 1803484, 8-way 3.81 mm | CT 1 to CT 4, + and - each |
| J3 | Phoenix 1803484, 8-way 3.81 mm | VOLTS 1 to VOLTS 4, + and - each |

If two circuits really are on the same line, one voltage sensor can feed both inputs. J2 and J3 are the same part. Swapping them does no damage but gives wrong readings, so fit coding pins.

## Circuit

- **Metering chip, U11 to U14:** Shanghai Belling BL0942 in TSSOP-14. Each measures one voltage and one current, and reports RMS volts and amps, signed watts, an energy count and frequency.
- **Data:** the four chips share one serial pair at 9600 baud. Two pins on each chip set its number, 0 to 3.
- **Current input:** 10 k and 750 ohm divide 0.333 V to 23 mV. The chip's limit is 30 mV, so readings hold up to 1.29 times the CT's rating.
- **Voltage input:** 12 k and 2.2 k divide 0.333 V to 51 mV. The limit is 70 mV, or 1.36 times the sensor's rating.
- **Filters:** 39 nF and 15 nF, chosen so that both inputs are delayed equally. With 10 % capacitors the calculated error is at most about 0.4 % at a power factor of 0.5. This excludes the sensors' own errors.
- **Wiring mistakes:** 24 V on a sensor input puts at most 3.7 V on the chip, inside its 4 V limit.
- **Supply:** 3.0 to 3.6 V, about 15 mA.

## Firmware

- Send 0x58 plus the chip number, then 0xAA. The chip answers with 23 bytes.
- Wait more than 20 ms before asking a different chip. All four take about 0.2 s, so once a second is comfortable.
- Power factor is watts divided by (volts x amps).
- Negative watts mean that a CT or a voltage sensor is connected backwards.
- If a chip does not answer, report a metering fault and mark its readings as missing. Shedding carries on.
- Calibrate each circuit once against a known meter and store the factors in the controller.

## Mechanical

46 x 49.4 mm, 2 layers, black solder mask. Four 3.2 mm holes for M3 screws, 3 mm in from each corner.

## Sensors

| Sensor | Part | Notes |
| --- | --- | --- |
| Current, one per circuit | Continental Control Systems CTML-0350 | 0.333 V, UL Listed to UL 2808, about US$45. Pick a rating at or above the breaker's |
| Current, alternative | Magnelab SCT-0750-050 | 50 A, UL Recognized, about US$41. Too small for a 60 A breaker |
| Voltage, one per circuit | Magnelab SPT-0375 | 115 V version for 120 V circuits, 230 V version for 240 V. UL Recognized, 2,500 V isolation, about US$75 |

## Open points

1. **Class 2:** nothing found states that the SPT-0375's output is Class 2, or what fuse its input needs. Ask Magnelab before buying. Any isolating transformer with a 0.333 V output works without changing the board.
2. **Controller pins:** J1 needs a serial port, so two free ESP32-S3 pins. J6 on the control board drawing in `hardware/` is I2C shared with the display and does not suit this board as drawn.
3. **Stock:** BL0942 in TSSOP-14 looked out of stock at LCSC. Find a source before ordering boards. Stock of the connectors is not checked.
4. **Where it mounts:** the box needs four M3 standoffs on the low-voltage side.
5. Nothing has been built or measured. The figures above are calculated.

## Files

- `LS-RU-METER.kicad_pro`: the KiCad project. `LS-RU-METER.pdf` is the schematic printout.
- `make_schematic.py` and `make_board.py` write the schematic and the board, and overwrite any edits made by hand.

## Sources

- [BL0942 data sheet V1.06, Shanghai Belling](https://www.belling.com.cn/media/file_object/bel_product/BL0942/datasheet/BL0942_V1.06_en.pdf)
- [SPT-0375, Magnelab](https://magnelab.com/product/potential-transformer-output-proportional-input-spt-0375/), read as search results
- [Non-contact voltage measurement errors, IEEE TIM 2018](https://doi.org/10.1109/TIM.2018.2809079) and [2026 comparison](https://www.sciencedirect.com/science/article/abs/pii/S0263224126009358), read as search results
