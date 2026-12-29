# Simulation report

**18 of 18 transistor checks pass, none fail, and the watchdog timing is within its limit.** Nothing here has been built or measured.

This file is written by `python3 sim/report.py`, which runs every simulation again. Do not edit it by hand.

## What was simulated

| Circuit | How | Not covered |
| --- | --- | --- |
| Master switch and four outputs | SPICE (ngspice) with Diodes Inc's models of all three transistors | The relay is an estimate: 2.7 k, or 9 mA at 24 V. The driver on the parts list is onsemi's MMBT5551, so its model is a close stand-in. |
| CAN light | SPICE, same models | The light itself is a generic model |
| Watchdog timing | Worst-case arithmetic from TI's data for the same type of chip | The chip is not simulated, including at power-up |

**Not simulated:** the 3.3 V converter, the switchover between trunk and USB power, the inputs, CAN signals, surges, and faults in the watchdog chip or the 3.3 V supply.

## Protecting the processor pins

The processor reads each output, and the master rail, through a 100 k and 10 k divider. If a 100 k resistor shorted, about 27 V would reach the processor. A 10 k resistor in series with each of the five pins (R93 to R97) limits that. In these runs each pin clamps to 3.3 V through a generic diode, standing in for the processor's own protection.

| Fault | Highest pin current, mA |
| --- | --- |
| R19 shorted | 2.35 |
| Rtop1 shorted | 2.28 |
| R20 open | 0.21 |
| Rbot1 open | 0.21 |

Every other fault puts less than 0.05 mA into a pin. This covers one failed part at a time.

## Outputs: on, off and shorted

| Result | Check |
| --- | --- |
| Pass | Relay voltage at the lowest trunk voltage: 19.12 V (needs 18.5) |
| Pass | Shorted output is held to 15 to 23 mA (relay needs about 10) |
| Pass | Shorted transistor if never switched off: about 114 C at worst, in a 55 C box (own limit 125, part limit 150) |
| Pass | Other outputs while one is shorted: 19.11 V or more |
| Pass | Output when off: 0.0 mV or less |

![Current limit](results/current_limit.svg)

<details><summary>All 24 conditions</summary>

The voltage is after the input diode, about 0.5 V below J1. Gain 0.4 is a weak transistor, 1 is typical.

| Supply, V | Temp, C | Gain | Relay gets, V | Shorted, mA | Shorted, W | Other outputs, V |
| --- | --- | --- | --- | --- | --- | --- |
| 19.5 | -40 | 0.4 | 19.12 | 22.4 | 0.42 | 19.11 |
| 19.5 | -40 | 1 | 19.12 | 22.5 | 0.42 | 19.11 |
| 19.5 | 25 | 0.4 | 19.12 | 18.8 | 0.35 | 19.11 |
| 19.5 | 25 | 1 | 19.12 | 18.9 | 0.36 | 19.12 |
| 19.5 | 55 | 0.4 | 19.12 | 17.2 | 0.32 | 19.11 |
| 19.5 | 55 | 1 | 19.12 | 17.2 | 0.33 | 19.12 |
| 19.5 | 85 | 0.4 | 19.12 | 15.5 | 0.29 | 19.12 |
| 19.5 | 85 | 1 | 19.12 | 15.5 | 0.29 | 19.12 |
| 24 | -40 | 0.4 | 23.54 | 22.6 | 0.52 | 23.53 |
| 24 | -40 | 1 | 23.54 | 22.7 | 0.53 | 23.53 |
| 24 | 25 | 0.4 | 23.54 | 19.1 | 0.44 | 23.53 |
| 24 | 25 | 1 | 23.54 | 19.1 | 0.45 | 23.54 |
| 24 | 55 | 0.4 | 23.54 | 17.4 | 0.41 | 23.53 |
| 24 | 55 | 1 | 23.54 | 17.4 | 0.41 | 23.54 |
| 24 | 85 | 0.4 | 23.54 | 15.7 | 0.37 | 23.54 |
| 24 | 85 | 1 | 23.54 | 15.7 | 0.37 | 23.54 |
| 27.5 | -40 | 0.4 | 26.97 | 22.7 | 0.61 | 26.96 |
| 27.5 | -40 | 1 | 26.98 | 22.8 | 0.61 | 26.97 |
| 27.5 | 25 | 0.4 | 26.98 | 19.2 | 0.51 | 26.97 |
| 27.5 | 25 | 1 | 26.98 | 19.3 | 0.52 | 26.97 |
| 27.5 | 55 | 0.4 | 26.98 | 17.5 | 0.47 | 26.97 |
| 27.5 | 55 | 1 | 26.98 | 17.6 | 0.47 | 26.98 |
| 27.5 | 85 | 0.4 | 26.98 | 15.9 | 0.43 | 26.98 |
| 27.5 | 85 | 1 | 26.98 | 15.9 | 0.43 | 26.98 |

</details>

## Outputs: timing, shorts and power-up

| Result | Check |
| --- | --- |
| Pass | -40 C: on in 1 us, off in 9 us after the watchdog changes |
| Pass | -40 C: sudden short settles to 22.8 mA without oscillating (ripple 0.01 mA), peak 399 mA, above 100 mA for 0.01 us; output 2 stays at 26.8 V |
| Pass | 25 C: on in 1 us, off in 11 us after the watchdog changes |
| Pass | 25 C: sudden short settles to 19.3 mA without oscillating (ripple 0.01 mA), peak 548 mA, above 100 mA for 0.02 us; output 2 stays at 26.6 V |
| Pass | 85 C: on in 2 us, off in 14 us after the watchdog changes |
| Pass | 85 C: sudden short settles to 15.9 mA without oscillating (ripple 0.01 mA), peak 628 mA, above 100 mA for 0.03 us; output 2 stays at 26.5 V |
| Pass | 24 V arriving (fast plug-in, 10u) with the processor dead: output peaks at 14 mV |
| Pass | 24 V arriving (slow, 10m) with the processor dead: output peaks at 0 mV |

![Turning on and off](results/switching.svg)

![Sudden short](results/short.svg)

The short is at the end of about 1 m of wire.

## One failed part at a time

| Result | Check |
| --- | --- |
| Pass | Highest current into any processor pin in any fault: 2.3 mA (R19 shorted) |
| Pass | 75 faults tried; with both the command and the heartbeat removed, none leaves an output on |

Each part of the master switch and of output 1 was failed in every way listed, at the highest trunk voltage and 25 C. An output needs both its command and the heartbeat, so a fault may defeat one of them but never both. When a fault does hold a switch on, the matching sense pin reads about 2.4 V instead of 0, so the firmware can report it.

<details><summary>All 75 faults</summary>

Rsense1 to Dled1 are the parts of output 1. The last three columns should be off; "on" in one of the first two of them means the other switch has to do the job.

| Part | Fault | Commanded on | Command removed | Heartbeat stopped | Both removed |
| --- | --- | --- | --- | --- | --- |
| Q1 | C-E short | on | off | on | off |
| Q1 | C-B short | on | off | on | off |
| Q1 | B-E short | off | off | off | off |
| Q1 | all shorted | on | off | on | off |
| Q1 | collector open | off | off | off | off |
| Q1 | base open | off | off | off | off |
| Q1 | emitter open | off | off | off | off |
| R15 | shorted | off | off | off | off |
| R15 | open | on | off | off | off |
| R16 | shorted | on | off | off | off |
| R16 | open | off | off | off | off |
| Q7 | C-E short | on | off | on | off |
| Q7 | C-B short | on | off | on | off |
| Q7 | B-E short | off | off | off | off |
| Q7 | all shorted | on | off | on | off |
| Q7 | collector open | off | off | off | off |
| Q7 | base open | off | off | off | off |
| Q7 | emitter open | off | off | off | off |
| R17 | shorted | on | off | off | off |
| R17 | open | off | off | off | off |
| R18 | shorted | off | off | off | off |
| R18 | open | on | off | off | off |
| R19 | shorted | on | off | off | off |
| R19 | open | on | off | off | off |
| R20 | shorted | on | off | off | off |
| R20 | open | on | off | off | off |
| R93 | shorted | on | off | off | off |
| R93 | open | on | off | off | off |
| C16 | shorted | on | off | off | off |
| C16 | open | on | off | off | off |
| Rsense1 | shorted | on | off | off | off |
| Rsense1 | open | off | off | off | off |
| Qlimit1 | C-E short | off | off | off | off |
| Qlimit1 | C-B short | off | off | off | off |
| Qlimit1 | B-E short | on | off | off | off |
| Qlimit1 | all shorted | off | off | off | off |
| Qlimit1 | collector open | on | off | off | off |
| Qlimit1 | base open | on | off | off | off |
| Qlimit1 | emitter open | on | off | off | off |
| Qswitch1 | C-E short | on | on | off | off |
| Qswitch1 | C-B short | on | on | off | off |
| Qswitch1 | B-E short | off | off | off | off |
| Qswitch1 | all shorted | on | on | off | off |
| Qswitch1 | collector open | off | off | off | off |
| Qswitch1 | base open | off | off | off | off |
| Qswitch1 | emitter open | off | off | off | off |
| Rbe1 | shorted | off | off | off | off |
| Rbe1 | open | on | off | off | off |
| Rbase1 | shorted | on | off | off | off |
| Rbase1 | open | off | off | off | off |
| Qdriver1 | C-E short | on | on | off | off |
| Qdriver1 | C-B short | on | on | off | off |
| Qdriver1 | B-E short | off | off | off | off |
| Qdriver1 | all shorted | on | on | off | off |
| Qdriver1 | collector open | off | off | off | off |
| Qdriver1 | base open | off | off | off | off |
| Qdriver1 | emitter open | off | off | off | off |
| Rcmd1 | shorted | on | off | off | off |
| Rcmd1 | open | off | off | off | off |
| Rpull1 | shorted | off | off | off | off |
| Rpull1 | open | on | off | off | off |
| Rtop1 | shorted | on | off | off | off |
| Rtop1 | open | on | off | off | off |
| Rbot1 | shorted | on | off | off | off |
| Rbot1 | open | on | off | off | off |
| Rpin1 | shorted | on | off | off | off |
| Rpin1 | open | on | off | off | off |
| Cs1 | shorted | on | off | off | off |
| Cs1 | open | on | off | off | off |
| Rled1 | shorted | off | off | off | off |
| Rled1 | open | on | off | off | off |
| Dled1 | shorted | on | off | off | off |
| Dled1 | open | on | off | off | off |
| CMD1 | pin stuck high | on | on | off | off |
| WD_OK | stuck high | on | off | on | off |

</details>

## Watchdog timing

- Timeout 25 to 87 ms, typical 49 ms
- Outputs off within 92 ms of the last pulse (limit 100 ms)
- Rides through a stall of 23 ms

## CAN light

| Result | Check |
| --- | --- |
| Pass | -40 C: 1.9 mA on, 0.00 uA off |
| Pass | 25 C: 1.8 mA on, 0.00 uA off |
| Pass | 85 C: 1.7 mA on, 0.00 uA off |

## Still to measure on a real board

- Watchdog cut-off time, with the heartbeat stuck high and stuck low
- Outputs during power-up, reset and programming
- Shorted output: current, temperature and recovery
- The real relay's current and drop-out voltage

Raw numbers are in `results/steady.csv` and `results/faults.csv`. The models are in `models/`.
