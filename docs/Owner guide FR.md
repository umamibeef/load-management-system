# Guide du propriétaire

[English](Owner%20guide.md)

> **Version préliminaire.** Aucun boîtier n'a encore été construit.

## À quoi sert le LMS

Pendant une panne de courant, votre maison est alimentée par sa batterie et ses panneaux solaires, qui ne peuvent pas tout faire fonctionner en même temps. Le LMS coupe alors les appareils les plus gourmands, comme la thermopompe, le chauffe-eau ou la borne de recharge, puis les remet en marche quand le courant revient. Tout se fait automatiquement.

Si vous avez fixé une limite de puissance pour les pannes, les appareils que vous avez classés en premier peuvent redémarrer pendant la panne, tant que cette limite n'est pas dépassée.

> **⚠ AVERTISSEMENT.** Couper un appareil au boîtier ne suffit pas pour y travailler en toute sécurité : coupez aussi son disjoncteur. N'ouvrez pas le boîtier : les pièces à l'intérieur sont à la tension de la maison.

## Les quatre boutons

Chaque bouton commande le circuit affiché à côté de lui.

| Pour | Faites ceci |
| --- | --- |
| Couper un circuit et le garder coupé | Appuyez sur son bouton. L'afficheur indique **F-ARR** |
| Le remettre en mode automatique | Appuyez de nouveau |
| Le faire fonctionner tout de suite, même pendant une panne | Maintenez son bouton enfoncé 3 secondes. L'afficheur indique **F-MAR** |
| Ouvrir le menu | Maintenez les boutons du haut et du bas enfoncés ensemble 2 secondes |

- Quand l'afficheur est éteint, le premier appui ne fait que l'allumer.
- Après un arrêt, un circuit attend au moins 30 secondes avant de redémarrer.
- Un circuit que vous avez coupé le reste, même après une panne. Un circuit en marche forcée revient en mode automatique quand le boîtier redémarre.
- Si le boîtier compte plus de quatre circuits, le bouton du bas sert à changer de page.

## Pendant une panne

1. Les circuits sont coupés immédiatement.
2. Après une minute, ceux qui respectent votre limite redémarrent un à la fois, par ordre de priorité.
3. Pour cuisiner, maintenez le bouton de la cuisinière enfoncé 3 secondes. D'autres appareils s'arrêtent pour lui laisser la puissance nécessaire.
4. Quand vous avez terminé, appuyez sur le bouton. Les autres appareils redémarrent.
5. Une minute après le retour du courant, les derniers circuits redémarrent un à la fois.

## Ce que montre l'afficheur

Si l'afficheur est en anglais, ouvrez le menu, puis choisissez **Settings**, **Display** et **Language**.

| Message | Signification |
| --- | --- |
| **COUPÉ** | Circuit coupé à cause de la panne |
| **PAUSE** | Pause avant le redémarrage |
| **BASE?** | Aucune communication avec l'unité de base : le circuit reste coupé |
| **CONF.** | Circuit pas encore configuré |
| **NOUV.** | Boîtier pas encore accepté par l'unité de base |
| **COURT** | Court-circuit dans le câblage du boîtier. Le LMS réessaie chaque minute. Appelez l'électricien |
| **F-MAR**, **F-ARR** | Marche forcée ou arrêt forcé |
| **--** | Mesure manquante |

Le voyant du contrôleur est blanc quand tout va bien, jaune quand un circuit est en marche forcée ou en arrêt forcé, bleu quand la communication avec l'unité de base est perdue, et rouge clignotant en cas d'anomalie.

## En cas de problème

Ouvrez le menu et choisissez **Anomalies**. L'afficheur nomme le problème et indique quoi faire.

| Message | Que faire |
| --- | --- |
| **Devrait être coupé** | Le LMS n'arrive pas à couper l'appareil. Pendant une panne, coupez son disjoncteur. Appelez l'électricien |
| **Devrait fonctionner** | Vérifiez si le disjoncteur s'est déclenché. Sinon, appelez l'électricien |
| **Contacteur retombé** | Souvent une brève baisse de tension. Le circuit redémarre de lui-même |
| **Plus de 80% du disj.** | Faites fonctionner moins d'appareils sur ce circuit |
| **Base ne répond pas** | Vérifiez que l'unité de base est alimentée et que le câble sous le boîtier est bien branché |
| **24 V trop faible** | Appelez l'électricien |
| **Trop chaud ou froid** | Mettez le boîtier à l'ombre et laissez l'air circuler autour. Si le message persiste, appelez l'électricien |
| **Puissance inversée**, **Mesure ne répond pas**, **Afficheur absent** | La commande des circuits fonctionne toujours. Faites vérifier le boîtier |
| Tout autre message | Appelez l'électricien |

Si un disjoncteur se déclenche de nouveau après avoir été réenclenché, laissez-le coupé et appelez l'électricien.

## La page Web de l'unité de base

L'unité de base a sa propre page Web, accessible depuis votre réseau domestique à l'adresse `http://lms-base-unit.local`. Votre installateur vous remet le nom d'utilisateur et le mot de passe. La page montre tous les circuits et permet de modifier les noms, les priorités, les puissances, la limite pour les pannes et l'heure du test mensuel. Elle permet aussi de garder un circuit coupé, mais la marche forcée ne se commande qu'au boîtier. Les circuits n'ont pas besoin de ce réseau : s'il tombe en panne, seule la page cesse de fonctionner.

L'unité de base est alimentée par son câble réseau. Laissez ce câble branché et le commutateur réseau allumé : sans eux, le LMS fonctionne un certain temps sur une petite batterie, puis coupe tous les circuits. Cette batterie garde aussi les afficheurs allumés si toute la maison est privée de courant. Elle n'alimente pas vos appareils.

## Une fois par mois

Le LMS fait un test automatique une fois par mois, à 10 h, à moins que vous ne changiez l'heure. Les circuits d'un boîtier sont alors coupés pendant environ 30 secondes. Si le message **Test en retard** apparaît, ouvrez le menu, choisissez **Configuration**, puis **Tester int. princ.**
