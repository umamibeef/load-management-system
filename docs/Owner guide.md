# Owner guide

[Français](Owner%20guide%20FR.md)

> **Draft.** No box has been built yet.

## What it does

In a power outage, your house runs from its battery and solar panels, which can only supply so much at once. The LMS turns off large loads such as the heat pump, water heater or car charger, and turns them back on when the grid returns. It does this by itself.

If you gave it an outage limit, the loads you ranked first can come back during the outage, as long as they fit.

> **⚠ WARNING.** Turning a load off at the box does not make it safe to work on. Turn off its breaker. Do not open the box: there is house voltage inside.

## The four buttons

Each button works on the circuit written beside it.

| You want to | Do this |
| --- | --- |
| Turn a circuit off and keep it off | Tap its button. The display shows **F-OFF** |
| Give it back to the LMS | Tap again |
| Run it now, even in an outage | Hold its button for 3 seconds. The display shows **F-ON** |
| Open the menu | Hold the top and bottom buttons together for 2 seconds |

- The first press on a dark display only lights it.
- A circuit waits at least 30 seconds after it stops before it starts again.
- A circuit you turned off stays off, even after a power cut. One you forced on goes back to automatic when the box restarts.
- In a box with more than four circuits, the bottom button turns the page.

## In an outage

1. The circuits turn off at once.
2. After a minute, those that fit under your limit come back one at a time, first priority first.
3. To cook, hold the range's button for 3 seconds. Other loads turn off to make room.
4. When you finish, tap the button. The others come back.
5. When the grid has been back for a minute, the rest come back one at a time.

## What the display says

The display can also be in French. Open the menu, then choose **Settings**, **Display** and **Language**.

| Display | Meaning |
| --- | --- |
| **SHED** | Off because of the outage |
| **WAIT** | Resting before it starts again |
| **BASE?** | No word from the base unit, so it stays off |
| **SETUP** | Not set up yet |
| **NEW** | The box has not been accepted at the base unit yet |
| **SHORT** | A wire inside the box is shorted. It tries again each minute. Call the electrician |
| **F-ON**, **F-OFF** | Someone forced it on or off |
| **--** | A reading is missing |

The light on the controller is white when all is well, yellow when a circuit is forced, blue without the base unit, and flashing red for a fault.

## If something is wrong

Open the menu and choose **Faults**. It names the fault and says what to do.

| Fault | What you can do |
| --- | --- |
| **On, should be off** | The load cannot be turned off by the LMS. In an outage, turn off its breaker. Call the electrician |
| **Off, should be on** | See whether its breaker has tripped. If not, call the electrician |
| **Contactor let go** | Usually a short power dip. It comes back by itself |
| **Over 80% of breaker** | Run less on that circuit |
| **No word from base** | See whether the base unit has power, and whether the cable under the box is plugged in |
| **24 V is too low** | Call the electrician |
| **Too hot or too cold** | Shade the box and keep air around it. If it stays, call the electrician |
| **Power flows backward**, **Meter not answering**, **Display is missing** | The circuits still switch. Have it looked at |
| Any other | Call the electrician |

If a breaker trips again after you reset it, leave it off and call the electrician.

## The base unit's page

The base unit has a page on your home network, `http://lms-base-unit.local`. Your installer gives you the name and password. It shows every circuit, and lets you change names, priorities, sizes, the outage limit and the time of the monthly test. It can keep a circuit off, but you can only force one on at the box. Switching does not need the network: if the network is down, only the page stops.

The base unit gets its power through its network cable. Leave the cable and the network switch on: without them, the LMS runs on a small battery for a while, then turns every circuit off. The battery also keeps the displays on if the whole house goes dark. It does not run your appliances.

## Once a month

The LMS tests itself once a month, at 10 in the morning unless you change it. The circuits of one box turn off for about 30 seconds. If **Master test overdue** appears, open the menu, choose **Set up the box**, then **Test master switch**.
