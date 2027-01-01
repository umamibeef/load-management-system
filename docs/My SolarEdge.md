# My SolarEdge

An add-on for one house. It gives the LMS base unit the readings of a SolarEdge inverter over Modbus TCP. The LMS works without it, and no other installation needs it.

The shed signal is still the dry contact of the SolarEdge load shedder. It starts and ends every shed, with or without a network.

## What it does

**All the time:** the base unit's page and Home Assistant show what the inverter supplies and whether the grid is on. They also show the battery's charge, once there is a charge to keep.

**In an outage,** two rules can turn circuits off. Each is off until its number is entered on the page.

| Number on the page | Rule |
| --- | --- |
| Inverter limit in an outage | After two readings in a row over the limit, the circuit with the lowest priority goes off, then the next one after at least 6 seconds, until the readings are under it. One that its sensors show to be idle goes last. No circuit comes back until 15 minutes after the last reading over the limit |
| House battery to keep in an outage | Below this charge, every circuit that follows the shed signal goes off. They may come back when the charge is 10 points higher |

- The readings can only turn circuits off or delay their return. They never allow a circuit that the LMS would keep off without them.
- A circuit must also fit under the inverter limit, with its size added to the last reading, before it comes back.
- A circuit that a person has forced on stays on.
- After 10 seconds without a reading, the LMS works as it does without the inverter. A circuit that is already off for one of these rules stays off until the 15 minutes are over, or until the outage ends or a reading shows enough charge.
- The base unit only reads. It never changes a setting in the inverter.

The LMS needs at least 2 seconds to notice an overload, and the inverter may trip sooner. The outage limit stays the main protection.

## Setting it up

1. Connect the inverter to the network by cable. SolarEdge does not offer Modbus TCP over Wi-Fi.
2. In the inverter, under Site Communication, turn on Modbus TCP.
3. Give the inverter a fixed address in the router, and enter it in `secrets.yaml` as `inverter_address`.
4. Run `esphome run my-base-unit.yaml` in place of `base-unit.yaml`.
5. On the base unit's page, enter the two numbers, or leave them at 0.

The inverter takes one connection at a time, so nothing else may read it by Modbus TCP. Home Assistant can take the readings from the base unit.

## What it reads

One question at a time, every 2 seconds, always with function 3.

| Registers, counted from 0 | Reading | Source |
| --- | --- | --- |
| 40069 to 40108 | Power | SolarEdge's [technical note](https://knowledge-center.solaredge.com/sites/kc/files/sunspec-implementation-technical-note.pdf) |
| 40113 | Grid on or out. Only shown, never used for a rule | [An open-source project](https://github.com/WillCodeForCats/solaredge-modbus-multi). Not in SolarEdge's note |
| 57732 | Battery charge, asked for only when there is a charge to keep | The same project. Some inverters refuse it |

- If the inverter refuses the grid's state or the charge, the page shows it as not known. The base unit asks again at the next connection.
- After a wrong answer, or none for 5 seconds, it closes the connection and tries again 10 seconds later.

## To check on the inverter

The add-on has not been compiled with ESPHome or tried on an inverter. `firmware/test/solaredge/test.sh` tests the connection against a pretend one, and `firmware/test/test.sh` tests the rules.

- How often the readings change. SolarEdge's note does not say.
- Whether register 40113 changes in an outage.
- Whether the inverter gives the battery's charge.
- Whether its power in an outage is the load of the whole house. With a second inverter it would not be.
