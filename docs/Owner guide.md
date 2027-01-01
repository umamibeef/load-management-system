# Owner guide / Guide du propriétaire

**[English](#what-it-does)** · **[Français](#ce-quil-fait)**

> **Draft / Ébauche.** No box has been built yet. / Aucun boîtier n'a encore été construit.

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

The base unit has a page on your home network, `http://lms-base-unit.local`. Your installer gives you the name and password. It shows every circuit, and lets you change names, priorities, sizes, the outage limit and the time of the monthly test. It can keep a circuit off, but you can only force one on at the box. Switching does not need the network: if the network is down, only the page and the inverter's readings stop.

If your installer connected the base unit to your inverter, the page also shows what the inverter supplies. In an outage, the LMS then turns circuits off when the inverter is over its limit or the house battery is low. After an overload, they stay off for at least 15 minutes. One you forced on stays on.

The base unit gets its power through its network cable. Leave the cable and the network switch on: without them, the LMS runs on a small battery for a while, then turns every circuit off. The battery also keeps the displays on if the whole house goes dark. It does not run your appliances.

## Once a month

The LMS tests itself once a month, at 10 in the morning unless you change it. The circuits of one box turn off for about 30 seconds. If **Master test overdue** appears, open the menu, choose **Set up the box**, then **Test master switch**.

---

## Ce qu'il fait

Pendant une panne de courant, votre maison est alimentée par sa batterie et ses panneaux solaires, qui ne peuvent fournir qu'une puissance limitée. Le LMS éteint les grosses charges, comme la thermopompe, le chauffe-eau ou la borne de recharge, et les rallume au retour du réseau. Il le fait tout seul.

Si vous avez fixé une limite en cas de panne, les charges que vous avez placées en premier peuvent revenir pendant la panne, tant que la limite est respectée.

> **⚠ AVERTISSEMENT.** Éteindre une charge au boîtier ne permet pas d'y travailler sans danger. Coupez son disjoncteur. N'ouvrez pas le boîtier : il contient la tension du secteur.

## Les quatre boutons

Chaque bouton commande le circuit écrit à côté de lui.

| Vous voulez | Faites ceci |
| --- | --- |
| Éteindre un circuit et le garder éteint | Appuyez sur son bouton. L'afficheur montre **F-OFF** |
| Le rendre au LMS | Appuyez de nouveau |
| Le faire fonctionner maintenant, même en panne | Tenez son bouton pendant 3 secondes. L'afficheur montre **F-ON** |
| Ouvrir le menu | Tenez les boutons du haut et du bas ensemble pendant 2 secondes |

- Si l'afficheur est éteint, le premier appui ne fait que l'allumer.
- Un circuit attend au moins 30 secondes après son arrêt avant de repartir.
- Un circuit que vous avez éteint le reste, même après une coupure. Un circuit que vous avez forcé en marche redevient automatique quand le boîtier redémarre.
- Dans un boîtier de plus de quatre circuits, le bouton du bas change de page.

## Pendant une panne

1. Les circuits s'éteignent aussitôt.
2. Après une minute, ceux qui respectent votre limite reviennent un à la fois, par ordre de priorité.
3. Pour cuisiner, tenez le bouton de la cuisinière pendant 3 secondes. D'autres charges s'éteignent pour lui faire de la place.
4. Quand vous avez fini, appuyez sur le bouton. Les autres reviennent.
5. Une minute après le retour du réseau, le reste revient un circuit à la fois.

## Ce que dit l'afficheur

| Afficheur | Signification |
| --- | --- |
| **SHED** | Éteint à cause de la panne |
| **WAIT** | Au repos avant de repartir |
| **BASE?** | Aucune nouvelle de l'unité de base : il reste éteint |
| **SETUP** | Pas encore configuré |
| **NEW** | Le boîtier n'a pas encore été accepté à l'unité de base |
| **SHORT** | Un fil est en court-circuit dans le boîtier. Il réessaie chaque minute. Appelez l'électricien |
| **F-ON**, **F-OFF** | Quelqu'un l'a forcé en marche ou à l'arrêt |
| **--** | Une mesure manque |

Le voyant du contrôleur est blanc quand tout va bien, jaune quand un circuit est forcé, bleu sans l'unité de base, et rouge clignotant en cas de défaut.

## En cas de problème

Ouvrez le menu et choisissez **Faults**. L'afficheur nomme le défaut et dit quoi faire, en anglais.

| Défaut | Ce que vous pouvez faire |
| --- | --- |
| **On, should be off** | Le LMS ne peut pas éteindre la charge. En cas de panne, coupez son disjoncteur. Appelez l'électricien |
| **Off, should be on** | Voyez si son disjoncteur s'est déclenché. Sinon, appelez l'électricien |
| **Contactor let go** | Le plus souvent, une brève baisse de tension. Le circuit revient tout seul |
| **Over 80% of breaker** | Réduisez la charge sur ce circuit |
| **No word from base** | Voyez si l'unité de base est alimentée et si le câble sous le boîtier est branché |
| **24 V is too low** | Appelez l'électricien |
| **Too hot or too cold** | Mettez le boîtier à l'ombre et laissez l'air circuler. Si le message reste, appelez l'électricien |
| **Power flows backward**, **Meter not answering**, **Display is missing** | Les circuits fonctionnent encore. Faites vérifier |
| Tout autre | Appelez l'électricien |

Si un disjoncteur se déclenche encore après avoir été réarmé, laissez-le coupé et appelez l'électricien.

## La page de l'unité de base

L'unité de base a une page sur votre réseau domestique, `http://lms-base-unit.local`. Votre installateur vous donne le nom d'utilisateur et le mot de passe. Elle montre chaque circuit et permet de changer les noms, les priorités, les puissances, la limite en cas de panne et l'heure du test mensuel. Elle peut garder un circuit éteint, mais on ne peut en forcer un en marche qu'au boîtier. La commande des circuits ne dépend pas du réseau : sans réseau, seules la page et les mesures de l'onduleur s'arrêtent.

Si votre installateur a relié l'unité de base à votre onduleur, la page montre aussi la puissance qu'il fournit. Pendant une panne, le LMS éteint alors des circuits quand l'onduleur dépasse sa limite ou que la batterie de la maison est faible. Après une surcharge, ils restent éteints au moins 15 minutes. Un circuit que vous avez forcé en marche le reste.

L'unité de base est alimentée par son câble réseau. Laissez le câble branché et le commutateur réseau allumé : sans eux, le LMS fonctionne un certain temps sur une petite batterie, puis éteint tous les circuits. La batterie garde aussi les afficheurs allumés si toute la maison est privée de courant. Elle n'alimente pas vos appareils.

## Une fois par mois

Le LMS se vérifie une fois par mois, à 10 h sauf si vous changez l'heure. Les circuits d'un boîtier s'éteignent pendant environ 30 secondes. Si **Master test overdue** apparaît, ouvrez le menu, choisissez **Set up the box**, puis **Test master switch**.
