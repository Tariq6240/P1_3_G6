
from microbit import *

fenetre = []
precedent = accelerometer.get_values()
etat_bebe = -1
alerte_chute = 0

def mesurer_mouvement():
    global precedent

    x, y, z = accelerometer.get_values()

    mouvement = (
        abs(x - precedent[0])
        + abs(y - precedent[1])
        + abs(z - precedent[2])
    )

    precedent = (x, y, z)
    return mouvement


def detecter_etat():
    global alerte_chute

    mouvement = mesurer_mouvement()
    fenetre.append(mouvement)

    if len(fenetre) > 30:
        fenetre.pop(0)

    actifs = sum(1 for m in fenetre if m > 4000)
    forts = sum(1 for m in fenetre if m > 6000)

    if accelerometer.was_gesture("freefall"):
        alerte_chute = running_time() + 3000

    if actifs >= 15 or forts >= 5:
        return 2

    if running_time() < alerte_chute:
        return 2

    if actifs >= 6:
        return 1

    return 0


def afficher_etat(etat):
    if etat == 0:
        display.show(Image.ASLEEP)
    elif etat == 1:
        display.show(Image.CONFUSED)
    else:
        display.show(Image.ANGRY)


display.show(Image.HEART)
sleep(1000)

while True:
    nouvel_etat = detecter_etat()

    if nouvel_etat != etat_bebe:
        etat_bebe = nouvel_etat
        afficher_etat(etat_bebe)

    sleep(100)
