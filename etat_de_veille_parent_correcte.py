from microbit import *
import radio
import music

radio.on()
radio.config(group=6)

etat = 0
silence = False
dernier_message = running_time()
derniere_sirene = 0

def afficher_etat(e):
    if e == 0:
        display.show(Image.ASLEEP)
    elif e == 1:
        display.show(Image.CONFUSED)
    else:
        display.show(Image.ANGRY)

display.show(Image.HEART)

while True:
    msg = radio.receive()
    if msg in ("0", "1", "2"):
        dernier_message = running_time()
        nouvel = int(msg)
        if nouvel != etat:
            etat = nouvel
            silence = False          # nouvelle alarme possible après un changement d'état
            afficher_etat(etat)

    # Bouton A : couper la sirène
    if button_a.was_pressed():
        silence = True

    # Perte de liaison avec le be:bi' enfant
    if running_time() - dernier_message > 10000:
        display.show("?")
    elif etat == 2 and not silence:
        # Alarme : clignotement + sirène toutes les 600 ms
        if running_time() - derniere_sirene > 600:
            derniere_sirene = running_time()
            music.play(["a5:2", "e5:2"], wait=False)
            display.show(Image.SKULL)
    else:
        afficher_etat(etat)

    sleep(50)