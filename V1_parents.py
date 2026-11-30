
from microbit import *
import radio

radio.on()
radio.config(group=15, power=7)

TYPE_TOTAL = 1
TYPE_DOSES = 2
TYPE_RESET = 3
TYPE_ETAT = 4
TYPE_BRUIT = 5

total = 0
nb_doses = 0

def envoyer_tlv(type_info, valeur):
    valeur = str(valeur)
    message = ("0" + str(type_info))[-2:]
    message += ("0" + str(len(valeur)))[-2:]
    message += valeur
    radio.send(message)


def recevoir_tlv():
    message = radio.receive()

    if message and len(message) >= 4:
        try:
            type_info = int(message[0:2])
            longueur = int(message[2:4])
            valeur = message[4:]

            if len(valeur) == longueur:
                return type_info, valeur

        except:
            pass

    return None


def envoyer_bilan():
    envoyer_tlv(TYPE_TOTAL, total)
    sleep(100)
    envoyer_tlv(TYPE_DOSES, nb_doses)


def confirmer_reset():
    global total, nb_doses

    display.show("?")
    button_a.was_pressed()
    button_b.was_pressed()

    debut = running_time()

    while running_time() - debut < 5000:

        if button_a.was_pressed():
            total = 0
            nb_doses = 0

            envoyer_tlv(TYPE_RESET, 0)
            envoyer_bilan()

            display.show(Image.YES)
            sleep(1000)
            display.clear()
            return

        if button_b.was_pressed():
            break

        sleep(50)

    display.show(Image.NO)
    sleep(800)
    display.clear()


def traiter_message():
    recu = recevoir_tlv()

    if recu is None:
        return

    type_info, valeur = recu

    if type_info == TYPE_ETAT:
        if valeur in ("T", "E", "A"):
            display.show(valeur)

    elif type_info == TYPE_BRUIT:
        if valeur in ("C", "M", "F"):
            display.show(valeur)

    sleep(1000)
    display.clear()


display.scroll("PARENTS")

while True:

    # Reception des informations du bebe
    traiter_message()

    # Lecture des boutons
    a = button_a.was_pressed()
    b = button_b.was_pressed()

    if a or b:
        sleep(150)
        a = a or button_a.was_pressed()
        b = b or button_b.was_pressed()

    # Reset
    if a and b:
        confirmer_reset()
        envoyer_bilan()

    # Ajouter 30 ml
    elif a:

        if total < 150:
            total += 30
            nb_doses += 1

            envoyer_bilan()

            display.show(Image.YES)
            sleep(500)
            display.scroll(str(total) + "ml")

        else:
            display.show(Image.NO)
            sleep(500)

    # Afficher le nombre de doses
    elif b:
        display.scroll("x" + str(nb_doses))

    # Retirer 30 ml avec le logo tactile
    if pin_logo.is_touched():

        if total >= 30:
            total -= 30
            nb_doses -= 1

            envoyer_bilan()

            display.show(Image.YES)
            sleep(500)
            display.scroll(str(total) + "ml")

        else:
            display.show(Image.NO)
            sleep(500)

    sleep(50)
