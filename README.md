# PROJECT-G6-LSINC1001
1. Présentation
BabyLink est un projet réalisé avec deux micro:bits qui communiquent par radio.
	-	Be:Bi Parent : permet de gérer les doses de lait et de lancer les surveillances.
	-	Be:Bi Bébé : détecte les mouvements et le bruit, et affiche la quantité de lait reçue.
2. Utilisation du Be:Bi Parent
Au démarrage, trois modes sont disponibles : lait, surveillance des mouvements et surveillance du bruit.
  - Bouton A : permet de passer d'un mode à l'autre.
	-	Bouton B : permet de sélectionner le mode affiché.
Mode lait
Dans le menu du lait :
	-	Bouton A : permet de parcourir les actions.
	-	Bouton B : permet de sélectionner l'action.
Les quatre actions disponibles sont :
	1.	Ajouter une dose de 30 ml.
	2. Retirer une dose de 30 ml.
	3.	Afficher la quantité totale et le nombre de doses.
	4.	Réinitialiser les quantités.
La quantité maximale est de 150 ml.
Pour réinitialiser :
	-	Appuyer sur A pour confirmer pendant les 5 secondes.
	-	Appuyer sur B pour annuler.
Mode surveillance
	-	Sélectionner le mode avec B pour démarrer la surveillance des mouvements ou du bruit.
	-	Toucher le logo du micro:bit pour quitter la surveillance.
3. Utilisation du Be:Bi Bébé
Deux modes sont disponibles : lait et connexion.
	-	Bouton A : permet de passer d'un mode à l'autre.
	-	Bouton B : permet de sélectionner le mode.
Mode lait
La quantité de lait reçue du Be:Bi parent s'affiche sur l'écran LED.
Mode connexion
Le Be:Bi bébé lance la procédure de connexion avec le Be:Bi parent. Une fois la connexion établie, les messages peuvent être échangés de manière chiffrée.
4. Communication
Les deux micro:bits utilisent le groupe radio 23.
Les messages suivent le format TLV :
type | longueur | contenu


0x01: Connexion
0x02: Quantité de lait
0x03: Surveillance des mouvements
0x04: Surveillance du bruit
Les messages sont chiffrés à l'aide d'une fonction basée sur Vigenère.
