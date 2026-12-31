# Installation guide / Guide d'installation

**[English](#before-you-start)** · **[Français](#avant-de-commencer)**

> **Draft / Ébauche.** No box has been built yet, so none of these steps has been tried. The base unit's own mounting and wiring will be added once it is designed. / Aucun boîtier n'a encore été construit : ces étapes n'ont pas été essayées. Le montage et le câblage de l'unité de base seront ajoutés quand elle sera conçue.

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
- Within reach of a 24 V cable from the base unit. Each box has its own cable.

| Circuits in the box | 22 AWG | 20 AWG | 18 AWG or thicker |
| --- | --- | --- | --- |
| Up to 4 | 95 m | 100 m | 100 m |
| 5 to 8 | 75 m | 100 m | 100 m |
| 9 to 12 | 60 m | 100 m | 100 m |
| 13 to 16 | 50 m | 85 m | 100 m |

Use cable with two twisted pairs and a shield: one pair for 24 V and GND, and a 120 ohm pair for CAN. It must be rated for where it runs.

## Mount the box

1. Turn off and lock the breaker. Test for voltage.
2. Cut the cable once, where the box will go.
3. Mount the box over the cut, on a flat surface, with the door's hinges at the bottom.
4. Bring each cable in through a gland that has the same weather rating as the box. Tighten the glands.

## Connect each circuit

Follow the wiring diagram inside the door for that type of load. They are also in the [remote unit design](Remote%20unit%20design.md#wiring-diagrams-for-the-inside-of-the-box).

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

1. Turn off the 24 V supply at the base unit.
2. At the base unit, connect the shield to earth. At the box, leave it off.
3. Plug the M12 connector into the bottom of the box.
4. Connect the shed signal to input DI1 of the base unit: a dry contact, closed when the circuits may be on and open to shed. Use line-rated wire wherever it shares a box with line voltage.
5. Do not use powered Ethernet (PoE) on the base unit. The LMS must have only one source of 24 V.

## First start

Leave the breakers off for steps 1 to 5.

1. Turn on the 24 V supply. The display lights up and shows the box's name and number.
2. Hold the top and bottom buttons together for 2 seconds to open the menu. Under **Set up the box**, choose **Circuits** and set the number of circuits.
3. Under **Circuits**, open each circuit and set its voltage, its breaker and, with sensors, its sensor rating. For a compressor with no restart delay of its own, set the rest time to 300 s in **Settings**.
4. On a phone or computer on the same network, open the base unit's page, `http://lms-base-unit.local`. Turn on **Box 1 accept**, and name the box and its circuits.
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

## Hand over

- Leave this guide and the [owner guide](Owner%20guide.md) with the owner.
- Fill in the blanks on the wiring diagram inside the door: breaker, channel, fuse, sizes and priority.
- Show the owner the breakers, the buttons, and what the box does in an outage.

---

## Avant de commencer

> **⚠ AVERTISSEMENT.** Le travail dans le boîtier est réservé à un électricien qualifié. Coupez tous les disjoncteurs nommés sur l'étiquette du boîtier, cadenassez-les et vérifiez l'absence de tension avant de toucher à quoi que ce soit. Le LMS n'est pas un dispositif de sectionnement. Le côté disjoncteur de chaque contacteur reste sous tension quand sa charge est coupée.

- Obtenez le permis exigé par votre province ou votre ville. En Ontario, consultez d'abord l'inspecteur avant de placer un appareil de commande dans le circuit d'une cuisinière ou d'une sécheuse.
- Vérifiez que la tenue aux courts-circuits indiquée sur la plaque signalétique est au moins égale au courant disponible au panneau.
- Comparez la plaque signalétique de chaque charge avec le schéma de câblage dans la porte. Pour un moteur, vérifiez le courant en marche et le courant au démarrage.
- Examinez le câble déjà en place. Le NMD90 ne convient pas aux endroits mouillés. Si c'est votre cas, installez le boîtier à l'intérieur, ou utilisez à l'extérieur un câble prévu pour les endroits mouillés.

## Choisir l'emplacement

- Sur le câble à couper, le côté disjoncteur entrant par le haut et le côté charge sortant par le bas.
- À l'abri du soleil direct, avec de l'air libre autour du boîtier.
- Là où une personne peut lire l'afficheur et atteindre les boutons.
- À portée d'un câble de 24 V venant de l'unité de base. Chaque boîtier a son propre câble.

| Circuits dans le boîtier | 22 AWG | 20 AWG | 18 AWG ou plus gros |
| --- | --- | --- | --- |
| Jusqu'à 4 | 95 m | 100 m | 100 m |
| 5 à 8 | 75 m | 100 m | 100 m |
| 9 à 12 | 60 m | 100 m | 100 m |
| 13 à 16 | 50 m | 85 m | 100 m |

Utilisez un câble blindé à deux paires torsadées : une pour le 24 V et le GND, et une de 120 ohms pour le CAN. Il doit convenir à l'endroit où il passe.

## Monter le boîtier

1. Coupez et cadenassez le disjoncteur. Vérifiez l'absence de tension.
2. Coupez le câble une seule fois, à l'endroit du boîtier.
3. Fixez le boîtier par-dessus la coupure, sur une surface plane, les charnières de la porte en bas.
4. Faites entrer chaque câble par un presse-étoupe offrant la même protection contre les intempéries que le boîtier. Serrez les presse-étoupes.

## Raccorder chaque circuit

Suivez le schéma de câblage dans la porte pour ce type de charge. Ces schémas se trouvent aussi dans le [document de conception](Remote%20unit%20design.md#wiring-diagrams-for-the-inside-of-the-box), en anglais.

1. Utilisez des fils de cuivre d'un calibre adapté au disjoncteur, à 60 °C sauf si les bornes indiquent plus.
2. **Mise à la terre :** côté disjoncteur en haut de la borne de terre, côté charge en bas.
3. **Neutre, s'il y en a un :** côté disjoncteur en haut de la borne du neutre, côté charge en bas. Il n'est jamais coupé. Ne reliez jamais les neutres de deux circuits.
4. **Fils sous tension :** côté disjoncteur en haut du contacteur K1, côté charge en bas. À 240 V, les deux fils passent par K1.
5. **Transformateur de courant, s'il y en a un :** passez le fil sous tension dans l'anneau avant de le raccorder, l'étiquette du côté du disjoncteur. Un deuxième, sur L2 d'une cuisinière ou d'une sécheuse, est placé dans l'autre sens.
6. Serrez chaque vis au couple indiqué sur la pièce.
7. Mesurez entre le fil de terre entrant et la plaque d'acier, puis la goulotte. Chaque mesure doit être de 0,1 ohm ou moins.
8. Remettez le couvercle transparent sur les pièces sous tension.
9. Sur l'étiquette près de la porte, inscrivez le numéro du disjoncteur de chaque circuit.

## Raccorder le câble de 24 V

1. Coupez l'alimentation de 24 V à l'unité de base.
2. À l'unité de base, reliez le blindage à la terre. Au boîtier, ne le raccordez pas.
3. Branchez le connecteur M12 sous le boîtier.
4. Raccordez le signal de délestage à l'entrée DI1 de l'unité de base : un contact sec, fermé quand les circuits peuvent fonctionner et ouvert pour délester. Utilisez des fils isolés pour la tension du secteur partout où ils partagent un boîtier avec celle-ci.
5. N'utilisez pas l'alimentation par Ethernet (PoE) sur l'unité de base. Le LMS ne doit avoir qu'une seule source de 24 V.

## Première mise en marche

Laissez les disjoncteurs coupés pour les étapes 1 à 5. Les menus sont en anglais.

1. Mettez l'alimentation de 24 V en marche. L'afficheur s'allume et montre le nom et le numéro du boîtier.
2. Tenez les boutons du haut et du bas ensemble pendant 2 secondes pour ouvrir le menu. Sous **Set up the box**, choisissez **Circuits** et réglez le nombre de circuits.
3. Sous **Circuits**, ouvrez chaque circuit et réglez sa tension, son disjoncteur et, avec des transformateurs de mesure, leur courant nominal. Pour un compresseur sans temporisation, réglez le temps de repos à 300 s dans **Settings**.
4. Sur un téléphone ou un ordinateur du même réseau, ouvrez la page de l'unité de base, `http://lms-base-unit.local`. Activez **Box 1 accept**, puis nommez le boîtier et ses circuits.
5. Sur la même page, indiquez pour chaque circuit s'il suit le signal de délestage, sa priorité, sa puissance et sa phase. Pour un moteur, indiquez aussi la puissance au démarrage. Entrez ensuite la limite en cas de panne. À 0, tout ce qui suit le signal reste coupé pendant une panne.
6. Fermez le boîtier et remettez les disjoncteurs en marche.

## Vérifier chaque circuit

1. Fermez le contact de délestage et attendez 60 secondes.
2. Dans le menu, choisissez **Set up the box**, puis **Check wiring**, puis le circuit. Les autres circuits s'éteignent.
3. Le circuit se met en marche. À la question **Is it running now?** (fonctionne-t-il?), regardez la charge et répondez.
4. Il s'arrête. Répondez de la même façon à **Did it stop?** (s'est-il arrêté?).
5. Lisez quels transformateurs de mesure ont été trouvés. S'il en manque un, cherchez pourquoi.
6. Répétez pour chaque circuit. Un circuit reste coupé tant qu'il n'a pas réussi.

Vérifiez ensuite l'ensemble :

1. Sous **Set up the box**, choisissez **Test master switch**. Tous les circuits s'éteignent pendant environ 30 secondes. Le test doit réussir.
2. Ouvrez le contact de délestage. Tous les circuits qui le suivent doivent s'éteindre aussitôt.
3. Attendez deux minutes. Seuls les circuits qui respectent la limite peuvent revenir, un à la fois.
4. Fermez le contact. Après 60 secondes, les autres doivent revenir un à la fois.
5. Débranchez le câble de 24 V au boîtier. Tous ses circuits doivent s'éteindre en 3 secondes ou moins. Rebranchez-le.

## Remettre au propriétaire

- Laissez ce guide et le [guide du propriétaire](Owner%20guide.md) sur place.
- Remplissez les espaces du schéma dans la porte : disjoncteur, canal, fusible, puissances et priorité.
- Montrez les disjoncteurs, les boutons et ce que fait le boîtier pendant une panne.
