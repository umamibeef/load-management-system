# Installation guide

[Français](Installation%20guide%20FR.md)

> **Draft.** No box has been built yet, so none of these steps has been tried.

## Before you start

> **⚠ WARNING.** Work inside the box is for a qualified electrician. Turn off every breaker named on the box's label, lock them, and test for voltage before you touch anything. The LMS is not a disconnect. The breaker side of each contactor stays live when its load is off.

- Get the permit your province or city asks for. In Ontario, ask the inspector first about a controller in a range or dryer circuit.
- Check that the short-circuit rating on the nameplate is at least the current available at the panel.
- Compare each load's nameplate with the wiring diagram inside the door. For a motor, check both running and starting current.
- Look at the cable already in the wall. NMD90 is not for wet places. If that is what you have, put the box indoors, or use a wet-rated cable for the outdoor part.

## Choose the place

- Over the cable you will cut, with the breaker side coming in at the top and the load side leaving at the bottom.
- Out of direct sun, with free air around the box.
- Where a person can read the display and reach the buttons.
- Within reach of a 24 V cable, from the base unit or from another box.

### Plan the 24 V cables

![Three ways to run the trunk cables: a star, a chain and a mix, and the two connectors on each box](images/cable-layouts.svg)

Give each box its own cable, or carry the cable on from box to box, or do both. Each box has two connectors: one for the cable in and one for the cable out. A break in a shared cable turns off every box after it. Never join the cables into a loop.

Longest cable with one box on it:

| Circuits in the box | 22 AWG | 20 AWG | 18 AWG or thicker |
| --- | --- | --- | --- |
| Up to 4 | 95 m | 100 m | 100 m |
| 5 to 8 | 75 m | 100 m | 100 m |
| 9 to 12 | 60 m | 100 m | 100 m |
| 13 to 16 | 50 m | 85 m | 100 m |

With several boxes on one cable, add up their power: 4.8 W for a box with up to 4 circuits, 6.0 W for 5 to 8, 7.3 W for 9 to 12 and 8.5 W for 13 to 16. Measure the length from the base unit to the farthest box, along the cable. One socket of the base unit can feed up to 20 W.

| Power of all the boxes | 22 AWG | 20 AWG | 18 AWG |
| --- | --- | --- | --- |
| Up to 10 W | 45 m | 70 m | 100 m |
| Up to 12 W | 35 m | 60 m | 95 m |
| Up to 15 W | 30 m | 45 m | 75 m |
| Up to 17 W | 25 m | 40 m | 65 m |
| Up to 20 W | 20 m | 35 m | 55 m |

Use cable with two twisted pairs and a shield: one pair for 24 V and GND, and a 120 ohm pair for CAN. It must be rated for where it runs.

## Install the base unit

Follow the [base unit's wiring diagram](#base-unit). Nothing inside is above 60 V.

1. Choose a place indoors, dry and between 0 and 30 C, with a network cable from a 90 W PoE switch port. The switch and the router must stay powered in an outage.
2. Mount the box on the wall. Run a ground wire from the stud at the bottom of its steel plate, through the middle gland, to the house ground.
3. Turn the dial of the backup battery G1 to ∞. Leave the link between R1 and R2 in.
4. On F1, set each of the four outputs to 1 A.
5. Connect the shed signal between the + terminal and input DI1: a dry contact, closed when the circuits may be on and open to shed. Use line-rated wire wherever it shares a box with line voltage.
6. On the splitter T1, set DIP 1 down and DIP 2 up, for 24 V. Measure 24 V on its output before you connect it.
7. Pass the network cable through its gland before you put its plug on. Use plugs without boots on both network cables: with a boot, the plug touches the door. Plug the cable into the splitter's PoE port. Run a short cable from its DATA port to the controller. Never plug the PoE cable into the controller itself.

> **⚠ WARNING.** The battery keeps the 24 V on when the network cable is unplugged. To turn everything off, turn the dial of G1 to Service, then unplug the network cable from T1.

## Mount the box

1. Turn off and lock the breaker. Test for voltage.
2. Cut the cable once, where the box will go.
3. Mount the box over the cut, on a flat surface, with the door's hinges at the bottom.
4. Bring each cable in through a gland that has the same weather rating as the box. Tighten the glands.

## Connect each circuit

Follow the wiring diagram inside the door for that type of load. They are also in [Drawings](#drawings).

1. Use copper wire sized for the breaker, at 60 C unless the terminals are marked for more.
2. **Ground:** breaker side on top of the ground terminal, load side below.
3. **Neutral, if there is one:** breaker side on top of the neutral terminal, load side below. It is never switched. Never join the neutrals of two circuits.
4. **Hot wires:** breaker side on top of the contactor K1, load side below. At 240 V both hot wires go through K1.
5. **Current sensor, if there is one:** pass the hot wire through the ring before you connect it, with the label side towards the breaker. A second sensor, on L2 of a range or dryer, faces the other way.
6. Tighten every screw to the torque marked on the part.
7. Measure from the incoming ground wire to the steel plate and to the duct. Each must read 0.1 ohm or less.
8. Put the clear cover back over the live parts.
9. On the label by the door, write the breaker number of each circuit.

## Connect the 24 V cable

1. At the base unit, turn the dial of G1 to Service and unplug the network cable from T1.
2. Wire both ends as in the [drawing of the cable](#24-v-cable): +24 V and GND on one twisted pair, CANH and CANL on the other. Connect the shield to pin 1 at both ends. Each cable has a plug at the base unit's end and a socket at the box's end.
3. Plug one end into the base unit, in any of XS1 to XS4, and the other into the bottom of the box.
4. To carry the cable on, plug the next cable into the cable-out connector of the box, and its other end into the cable-in connector of the next box. The cable in goes to the connector with pins, and only fits that one.
5. Close every unused socket with an M12 cap, on the base unit and on the last box of each cable.

## First start

Leave the breakers off for steps 1 to 5.

1. Plug the network cable back into T1 and turn the dial of G1 back to ∞. The display lights up and shows its start screen.
2. Hold the top and bottom buttons together for 2 seconds to open the menu. For French, choose **Settings**, **Display**, then **Language**. Under **Set up the box**, choose **Circuits** and set the number of circuits.
3. Under **Circuits**, open each circuit and set its voltage, its breaker and, with sensors, its sensor rating. For a compressor with no restart delay of its own, set the rest time to 300 s in **Settings**.
4. On a phone or computer on the same network, open the base unit's page, `http://lms-base-unit.local`. Press **Box 1 accept**, and name the box and its circuits.
5. On the same page, enter for each circuit whether it follows the shed signal, its priority, its size and its leg. For a motor, also enter the size while it starts. Then enter the outage limit. At 0, everything that follows the signal stays off in an outage.
6. Close the box and turn on the breakers.

## Check each circuit

1. Close the shed contact and wait 60 seconds.
2. In the menu, choose **Set up the box**, then **Check wiring**, then the circuit. The other circuits turn off.
3. The circuit turns on. When the display asks **Is it running now?**, look at the load and answer.
4. It turns off. Answer **Did it stop?** the same way.
5. Read which sensors it found. If one is fitted but not found, find out why.
6. Repeat for every circuit. A circuit stays off until it passes.

Then check the whole system:

1. Under **Set up the box**, choose **Test master switch**. All circuits turn off for about 30 seconds. The test must pass.
2. Open the shed contact. Every circuit that follows it must turn off at once.
3. Wait two minutes. Only the circuits that fit under the outage limit may come back, one at a time.
4. Close the contact. After 60 seconds, the others must come back one at a time.
5. Unplug the 24 V cable at the box. Every circuit in that box must turn off within 3 seconds. Plug it back in.
6. Unplug the network cable from T1. Every display must stay on. Plug it back in.

## Hand over

- Leave this guide and the [owner guide](Owner%20guide.md) with the owner.
- Fill in the blanks on the wiring diagram inside the door: breaker, channel, fuse, sizes and priority.
- Show the owner the breakers, the buttons, and what the box does in an outage.

## Drawings

### Base unit

![Base unit](images/diagram-base.svg)

### 24 V cable

![24 V cable](images/diagram-trunk.svg)

### 120 V load

![120 V load](images/diagram-120v.svg)

### 240 V heating load

![240 V heating load](images/diagram-heating.svg)

### 240 V motor load

![240 V motor load](images/diagram-motor.svg)

### Car charger

![Car charger](images/diagram-ev.svg)

### Range or dryer

![Range or dryer](images/diagram-range.svg)
