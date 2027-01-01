# Installation guide / Guide d'installation

**[English](#before-you-start)** · **[Français](#avant-de-commencer)**

> **Draft / Ébauche.** No box has been built yet, so none of these steps has been tried. / Aucun boîtier n'a encore été construit : ces étapes n'ont pas été essayées.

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

Follow the [base unit's wiring diagram](Remote%20unit%20design.md#base-unit-controller). Nothing inside is above 60 V.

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

1. At the base unit, turn the dial of G1 to Service and unplug the network cable from T1.
2. Wire both ends as in the [drawing of the cable](Remote%20unit%20design.md#can-and-trunk-wiring): +24 V and GND on one twisted pair, CANH and CANL on the other. Connect the shield to pin 1 at both ends. Each cable has a plug at the base unit's end and a socket at the box's end.
3. Plug one end into the base unit, in any of XS1 to XS4, and the other into the bottom of the box.
4. To carry the cable on, plug the next cable into the cable-out connector of the box, and its other end into the cable-in connector of the next box. The cable in goes to the connector with pins, and only fits that one.
5. Close every unused socket with an M12 cap, on the base unit and on the last box of each cable.

## First start

Leave the breakers off for steps 1 to 5.

1. Plug the network cable back into T1 and turn the dial of G1 back to ∞. The display lights up and shows its start screen.
2. Hold the top and bottom buttons together for 2 seconds to open the menu. Under **Set up the box**, choose **Circuits** and set the number of circuits.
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
- À portée d'un câble de 24 V, venant de l'unité de base ou d'un autre boîtier.

### Prévoir les câbles de 24 V

![Trois façons de poser les câbles : en étoile, en chaîne ou les deux, et les deux connecteurs de chaque boîtier](images/cable-layouts.svg)

Donnez à chaque boîtier son propre câble, ou prolongez le câble d'un boîtier à l'autre, ou combinez les deux. Chaque boîtier a deux connecteurs : un pour le câble d'entrée et un pour le câble de sortie. Une coupure dans un câble partagé éteint tous les boîtiers qui suivent. Ne formez jamais une boucle avec les câbles.

Longueur maximale avec un seul boîtier sur le câble :

| Circuits dans le boîtier | 22 AWG | 20 AWG | 18 AWG ou plus gros |
| --- | --- | --- | --- |
| Jusqu'à 4 | 95 m | 100 m | 100 m |
| 5 à 8 | 75 m | 100 m | 100 m |
| 9 à 12 | 60 m | 100 m | 100 m |
| 13 à 16 | 50 m | 85 m | 100 m |

Avec plusieurs boîtiers sur un câble, additionnez leur puissance : 4,8 W pour un boîtier de 4 circuits ou moins, 6,0 W pour 5 à 8, 7,3 W pour 9 à 12 et 8,5 W pour 13 à 16. Mesurez la longueur de l'unité de base au boîtier le plus éloigné, le long du câble. Une prise de l'unité de base peut alimenter jusqu'à 20 W.

| Puissance de tous les boîtiers | 22 AWG | 20 AWG | 18 AWG |
| --- | --- | --- | --- |
| Jusqu'à 10 W | 45 m | 70 m | 100 m |
| Jusqu'à 12 W | 35 m | 60 m | 95 m |
| Jusqu'à 15 W | 30 m | 45 m | 75 m |
| Jusqu'à 17 W | 25 m | 40 m | 65 m |
| Jusqu'à 20 W | 20 m | 35 m | 55 m |

Utilisez un câble blindé à deux paires torsadées : une pour le 24 V et le GND, et une de 120 ohms pour le CAN. Il doit convenir à l'endroit où il passe.

## Installer l'unité de base

Suivez le [schéma de câblage de l'unité de base](Remote%20unit%20design.md#base-unit-controller). Rien à l'intérieur ne dépasse 60 V.

1. Choisissez un endroit intérieur et sec, entre 0 et 30 °C, avec un câble réseau venant d'un port PoE de 90 W. Le commutateur et le routeur doivent rester alimentés pendant une panne.
2. Fixez le boîtier au mur. Reliez le goujon au bas de sa plaque d'acier à la terre de la maison, par le presse-étoupe du milieu.
3. Tournez le sélecteur de la batterie de secours G1 à ∞. Laissez en place le pont entre R1 et R2.
4. Sur F1, réglez chacune des quatre sorties à 1 A.
5. Raccordez le signal de délestage entre la borne + et l'entrée DI1 : un contact sec, fermé quand les circuits peuvent fonctionner et ouvert pour délester. Utilisez des fils isolés pour la tension du secteur partout où ils partagent un boîtier avec celle-ci.
6. Sur le séparateur T1, placez DIP 1 en bas et DIP 2 en haut, pour 24 V. Mesurez 24 V à sa sortie avant de la raccorder.
7. Passez le câble réseau dans son presse-étoupe avant de poser sa fiche. Utilisez des fiches sans manchon aux deux câbles réseau : avec un manchon, la fiche touche la porte. Branchez le câble au port PoE du séparateur. Reliez son port DATA au contrôleur avec un câble court. Ne branchez jamais le câble PoE au contrôleur lui-même.

> **⚠ AVERTISSEMENT.** La batterie maintient le 24 V quand le câble réseau est débranché. Pour tout couper, tournez le sélecteur de G1 à Service, puis débranchez le câble réseau de T1.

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

1. À l'unité de base, tournez le sélecteur de G1 à Service et débranchez le câble réseau de T1.
2. Câblez les deux bouts selon le [schéma du câble](Remote%20unit%20design.md#can-and-trunk-wiring) : +24 V et GND sur une paire torsadée, CANH et CANL sur l'autre. Raccordez le blindage à la broche 1 aux deux bouts. Chaque câble a une fiche du côté de l'unité de base et une prise du côté du boîtier.
3. Branchez un bout à l'unité de base, à l'une des prises XS1 à XS4, et l'autre sous le boîtier.
4. Pour prolonger le câble, branchez le câble suivant au connecteur de sortie du boîtier, et son autre bout au connecteur d'entrée du boîtier suivant. Le câble d'entrée va au connecteur à broches, le seul où il entre.
5. Fermez chaque prise inutilisée avec un capuchon M12, à l'unité de base et au dernier boîtier de chaque câble.

## Première mise en marche

Laissez les disjoncteurs coupés pour les étapes 1 à 5. Les menus sont en anglais.

1. Rebranchez le câble réseau à T1 et remettez le sélecteur de G1 à ∞. L'afficheur s'allume et montre son écran de démarrage.
2. Tenez les boutons du haut et du bas ensemble pendant 2 secondes pour ouvrir le menu. Sous **Set up the box**, choisissez **Circuits** et réglez le nombre de circuits.
3. Sous **Circuits**, ouvrez chaque circuit et réglez sa tension, son disjoncteur et, avec des transformateurs de mesure, leur courant nominal. Pour un compresseur sans temporisation, réglez le temps de repos à 300 s dans **Settings**.
4. Sur un téléphone ou un ordinateur du même réseau, ouvrez la page de l'unité de base, `http://lms-base-unit.local`. Appuyez sur **Box 1 accept**, puis nommez le boîtier et ses circuits.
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
6. Débranchez le câble réseau de T1. Tous les afficheurs doivent rester allumés. Rebranchez-le.

## Remettre au propriétaire

- Laissez ce guide et le [guide du propriétaire](Owner%20guide.md) sur place.
- Remplissez les espaces du schéma dans la porte : disjoncteur, canal, fusible, puissances et priorité.
- Montrez les disjoncteurs, les boutons et ce que fait le boîtier pendant une panne.
