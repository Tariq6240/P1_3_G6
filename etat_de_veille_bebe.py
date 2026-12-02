radio.config(group=6)
radio.on()

fenetre = []
prev = accelerometer.get_values()
etat_envoye = -1
dernier_envoi = 0

def mouvement():
    global prev
    x, y, z = accelerometer.get_values()
    m = abs(x - prev[0]) + abs(y - prev[1]) + abs(z - prev[2])
    prev = (x, y, z)
    return m

def calculer_etat():
    fenetre.append(mouvement())
    if len(fenetre) > 30:
        fenetre.pop(0)
    actifs = sum(1 for v in fenetre if v > 200)
    if max(fenetre) > 2500 or accelerometer.was_gesture("freefall"):
        return 2          # tres agite (ou chute)
    if actifs > 15:
        return 2
    if actifs > 5:
        return 1          # agite
    return 0              # endormi

def envoyer_etat(e):
    contenu = vigenaire(message, K)      
    radio.send("S|" + str(len(contenu)) + "|" + contenu)

def rassurer(e):
    if e == 1:
        music.play(["e4:4", "c4:4", "e4:4", "c4:8"], wait=False)
    elif e == 2:
        music.play(["g4:4", "e4:4", "c4:8"], wait=False)

display.show(Image.HEART)     # image du bebe
sleep(1000)

while True:
    etat = calculer_etat()
    display.show([Image.ASLEEP, Image.CONFUSED, Image.ANGRY][etat])

    if etat != etat_envoye or running_time() - dernier_envoi > 5000:
        envoyer_etat(etat)
        dernier_envoi = running_time()
        if etat != etat_envoye:
            rassurer(etat)
        etat_envoye = etat

    sleep(100)