# Guide d'installation

[English](Installation%20guide.md)

> **Version préliminaire.** Aucun boîtier n'a encore été construit : ces étapes n'ont donc jamais été mises à l'essai.

## Avant de commencer

> **⚠ AVERTISSEMENT.** Tout travail à l'intérieur du boîtier est réservé à un électricien qualifié. Coupez et cadenassez tous les disjoncteurs indiqués sur l'étiquette du boîtier, puis vérifiez l'absence de tension avant de toucher à quoi que ce soit. Le LMS n'est pas un dispositif de sectionnement. Le côté disjoncteur de chaque contacteur reste sous tension même quand la charge est coupée.

- Obtenez le permis exigé par votre province ou votre ville. En Ontario, consultez l'inspecteur avant d'installer un appareil de commande sur le circuit d'une cuisinière ou d'une sécheuse.
- Vérifiez que le courant nominal de court-circuit inscrit sur la plaque signalétique est au moins égal au courant de court-circuit disponible au panneau.
- Comparez la plaque signalétique de chaque charge avec le schéma de câblage fixé à l'intérieur de la porte. Pour un moteur, vérifiez le courant de marche et le courant de démarrage.
- Examinez le câble déjà en place. Le câble NMD90 n'est pas homologué pour les emplacements mouillés. Si c'est celui que vous avez, installez le boîtier à l'intérieur ou utilisez, pour la partie extérieure, un câble homologué pour les emplacements mouillés.

## Choisir l'emplacement

- Au-dessus du câble à couper : le côté disjoncteur entre par le haut et le côté charge sort par le bas.
- À l'abri du soleil direct, avec un espace libre autour du boîtier pour que l'air circule.
- À un endroit où l'on peut lire l'afficheur et atteindre les boutons.
- À portée d'un câble de 24 V venant de l'unité de base ou d'un autre boîtier.

### Planifier les câbles de 24 V

![Trois façons de disposer les câbles : en étoile, en chaîne ou une combinaison des deux, et les deux connecteurs de chaque boîtier](images/cable-layouts.svg)

Vous pouvez poser un câble distinct pour chaque boîtier, relier les boîtiers l'un à la suite de l'autre ou combiner les deux. Chaque boîtier a deux connecteurs : un pour le câble d'arrivée et un pour le câble de départ. Si un câble partagé est coupé, tous les boîtiers situés en aval s'arrêtent. Ne formez jamais de boucle avec les câbles.

Longueur maximale du câble avec un seul boîtier :

| Circuits dans le boîtier | 22 AWG | 20 AWG | 18 AWG ou plus gros |
| --- | --- | --- | --- |
| Jusqu'à 4 | 95 m | 100 m | 100 m |
| 5 à 8 | 75 m | 100 m | 100 m |
| 9 à 12 | 60 m | 100 m | 100 m |
| 13 à 16 | 50 m | 85 m | 100 m |

Si plusieurs boîtiers partagent un câble, additionnez leurs puissances : 4,8 W pour un boîtier de 4 circuits ou moins, 6,0 W pour 5 à 8 circuits, 7,3 W pour 9 à 12 et 8,5 W pour 13 à 16. Mesurez la longueur du câble entre l'unité de base et le boîtier le plus éloigné. Chaque prise de l'unité de base peut fournir jusqu'à 20 W.

| Puissance totale des boîtiers | 22 AWG | 20 AWG | 18 AWG |
| --- | --- | --- | --- |
| Jusqu'à 10 W | 45 m | 70 m | 100 m |
| Jusqu'à 12 W | 35 m | 60 m | 95 m |
| Jusqu'à 15 W | 30 m | 45 m | 75 m |
| Jusqu'à 17 W | 25 m | 40 m | 65 m |
| Jusqu'à 20 W | 20 m | 35 m | 55 m |

Utilisez un câble blindé à deux paires torsadées : une paire pour le 24 V et le GND, et une paire de 120 ohms pour le bus CAN. Le câble doit être homologué pour l'endroit où il passe.

## Installer l'unité de base

Suivez le [schéma de câblage de l'unité de base](#unité-de-base). Aucune tension à l'intérieur ne dépasse 60 V.

1. Choisissez un endroit sec, à l'intérieur, où la température reste entre 0 et 30 °C et où se rend un câble réseau venant d'un port PoE de 90 W. Le commutateur réseau et le routeur doivent rester alimentés pendant une panne.
2. Fixez le boîtier au mur. Faites passer un fil de terre par le presse-étoupe du milieu, entre le goujon situé au bas de la plaque d'acier et la mise à la terre de la maison.
3. Réglez le sélecteur de la batterie de secours G1 à ∞. Laissez en place le cavalier entre R1 et R2.
4. Sur F1, réglez chacune des quatre sorties à 1 A.
5. Raccordez le signal de délestage entre la borne + et l'entrée DI1. Il s'agit d'un contact sec : fermé, il permet aux circuits de fonctionner; ouvert, il commande le délestage. Partout où ces fils partagent un boîtier avec la tension du secteur, leur isolant doit être prévu pour cette tension.
6. Sur le séparateur PoE T1, mettez l'interrupteur DIP 1 en bas et l'interrupteur DIP 2 en haut pour obtenir 24 V. Mesurez la tension à sa sortie avant de la raccorder : elle doit être de 24 V.
7. Passez le câble réseau dans son presse-étoupe avant d'y poser la fiche. Pour les deux câbles réseau, utilisez des fiches sans manchon : avec un manchon, la fiche touche la porte. Branchez le câble au port PoE du séparateur, puis reliez le port DATA du séparateur au contrôleur à l'aide d'un câble court. Ne branchez jamais le câble PoE directement au contrôleur.

> **⚠ AVERTISSEMENT.** La batterie maintient l'alimentation de 24 V même quand le câble réseau est débranché. Pour tout mettre hors tension, réglez le sélecteur de G1 à Service, puis débranchez le câble réseau de T1.

## Installer le boîtier

1. Coupez et cadenassez le disjoncteur. Vérifiez l'absence de tension.
2. Coupez le câble une seule fois, à l'endroit prévu pour le boîtier.
3. Fixez le boîtier par-dessus la coupure, sur une surface plane, les charnières de la porte vers le bas.
4. Faites entrer chaque câble par un presse-étoupe dont l'indice de protection est le même que celui du boîtier. Serrez les presse-étoupes.

## Raccorder chaque circuit

Suivez le schéma de câblage fixé à l'intérieur de la porte qui correspond au type de charge. Ces schémas se trouvent aussi dans la section [Schémas](#schémas).

1. Utilisez des fils de cuivre dont le calibre convient au disjoncteur, selon la colonne 60 °C, sauf si les bornes sont marquées pour une température plus élevée.
2. **Mise à la terre :** raccordez le côté disjoncteur en haut de la borne de terre et le côté charge en bas.
3. **Neutre, s'il y en a un :** raccordez le côté disjoncteur en haut de la borne de neutre et le côté charge en bas. Le neutre n'est jamais coupé. Ne reliez jamais ensemble les neutres de deux circuits.
4. **Conducteurs sous tension :** raccordez le côté disjoncteur en haut du contacteur K1 et le côté charge en bas. À 240 V, les deux conducteurs passent par K1.
5. **Transformateur de courant, s'il y en a un :** passez le conducteur sous tension dans l'anneau avant de le raccorder, l'étiquette orientée vers le disjoncteur. S'il y en a un deuxième, sur le conducteur L2 d'une cuisinière ou d'une sécheuse, orientez-le dans l'autre sens.
6. Serrez chaque vis au couple indiqué sur la pièce.
7. Mesurez la résistance entre le fil de terre d'arrivée et la plaque d'acier, puis entre ce fil et la goulotte. Elle doit être de 0,1 ohm ou moins dans les deux cas.
8. Remettez en place le couvercle transparent qui protège les pièces sous tension.
9. Inscrivez le numéro du disjoncteur de chaque circuit sur l'étiquette près de la porte.

## Raccorder le câble de 24 V

1. Dans l'unité de base, réglez le sélecteur de G1 à Service et débranchez le câble réseau de T1.
2. Câblez les deux extrémités selon le [schéma du câble](#câble-de-24-v) : +24 V et GND sur une paire torsadée, CANH et CANL sur l'autre. Raccordez le blindage à la broche 1 aux deux extrémités. Chaque câble a un connecteur mâle du côté de l'unité de base et un connecteur femelle du côté du boîtier.
3. Branchez une extrémité à l'une des prises XS1 à XS4 de l'unité de base et l'autre sous le boîtier.
4. Pour relier un autre boîtier, branchez le câble suivant au connecteur de départ du premier boîtier, puis au connecteur d'arrivée du deuxième. Le câble d'arrivée se branche au connecteur à broches : il n'entre pas dans l'autre.
5. Fermez toutes les prises inutilisées avec un capuchon M12, sur l'unité de base et sur le dernier boîtier de chaque câble.

## Première mise en marche

Laissez les disjoncteurs coupés pendant les étapes 1 à 5. Si l'afficheur est en anglais, choisissez **Settings**, **Display**, puis **Language** dans le menu.

1. Rebranchez le câble réseau à T1 et remettez le sélecteur de G1 à ∞. L'afficheur s'allume et montre l'écran de démarrage.
2. Maintenez les boutons du haut et du bas enfoncés ensemble 2 secondes pour ouvrir le menu. Dans **Configuration**, choisissez **Circuits** et réglez le nombre de circuits.
3. Dans **Circuits**, ouvrez chaque circuit et réglez sa tension, le calibre de son disjoncteur et, s'il a des transformateurs de mesure, leur courant nominal. Pour un compresseur qui n'a pas sa propre temporisation au redémarrage, réglez le temps de repos à 300 s dans **Réglages**, **Commutation**, **Temps repos**.
4. Sur un téléphone ou un ordinateur branché au même réseau, ouvrez la page de l'unité de base, `http://lms-base-unit.local`. Appuyez sur **Boîtier 1 : accepter**, puis donnez un nom au boîtier et à ses circuits.
5. Sur la même page, indiquez pour chaque circuit s'il obéit au signal de délestage, sa priorité, sa puissance et sa phase. Pour un moteur, indiquez aussi la puissance au démarrage. Entrez ensuite la limite de puissance pour les pannes. Si elle est de 0, tous les circuits qui obéissent au signal restent coupés pendant une panne.
6. Fermez le boîtier et enclenchez les disjoncteurs.

## Vérifier chaque circuit

1. Fermez le contact de délestage et attendez 60 secondes.
2. Dans le menu, choisissez **Configuration**, puis **Vérif. du câblage**, puis le circuit. Les autres circuits sont coupés.
3. Le circuit se met en marche. Quand l'afficheur demande **Fonctionne-t-il?**, regardez la charge et répondez.
4. Le circuit s'arrête. Répondez de la même façon à la question **S'est-il arrêté?**
5. Lisez la liste des transformateurs de mesure détectés. Si l'un de ceux que vous avez installés n'y est pas, trouvez pourquoi.
6. Répétez ces étapes pour chaque circuit. Un circuit reste coupé tant que sa vérification n'est pas réussie.

Vérifiez ensuite l'ensemble du système :

1. Dans **Configuration**, choisissez **Tester int. princ.** Tous les circuits sont coupés pendant environ 30 secondes. Le test doit réussir.
2. Ouvrez le contact de délestage. Tous les circuits qui obéissent au signal doivent être coupés immédiatement.
3. Attendez deux minutes. Seuls les circuits qui respectent la limite pour les pannes peuvent redémarrer, un à la fois.
4. Fermez le contact. Après 60 secondes, les autres circuits doivent redémarrer un à la fois.
5. Débranchez le câble de 24 V du boîtier. Tous les circuits du boîtier doivent être coupés en 3 secondes ou moins. Rebranchez le câble.
6. Débranchez le câble réseau de T1. Tous les afficheurs doivent rester allumés. Rebranchez le câble.

## Remettre l'installation au propriétaire

- Remettez au propriétaire ce guide et le [guide du propriétaire](Owner%20guide%20FR.md).
- Remplissez les espaces vides du schéma de câblage à l'intérieur de la porte : disjoncteur, canal, fusible, puissances et priorité.
- Montrez au propriétaire les disjoncteurs et les boutons, et expliquez-lui ce que fait le boîtier pendant une panne.

## Schémas

### Unité de base

![Unité de base](images/diagram-base.svg)

### Câble de 24 V

![Câble de 24 V](images/diagram-trunk.svg)

### Charge de 120 V

![Charge de 120 V](images/diagram-120v.svg)

### Charge de chauffage de 240 V

![Charge de chauffage de 240 V](images/diagram-heating.svg)

### Moteur de 240 V

![Moteur de 240 V](images/diagram-motor.svg)

### Borne de recharge

![Borne de recharge](images/diagram-ev.svg)

### Cuisinière ou sécheuse

![Cuisinière ou sécheuse](images/diagram-range.svg)
