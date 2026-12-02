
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


def decrypter(message):
    resultat = ""

    for caractere in message:
        resultat += chr(ord(caractere) - 1)

    return resultat


def traiter_message():
    global total, nb_doses

    message = radio.receive()

    if message is None:
        return

    # Messages TLV des parents
    recu = recevoir_message_tlv(message)

    if recu is not None:

        type_info, valeur = recu

        if type_info == TYPE_TOTAL:
            total = int(valeur)

        elif type_info == TYPE_DOSES:
            nb_doses = int(valeur)

        elif type_info == TYPE_RESET:
            total = 0
            nb_doses = 0
            display.show(Image.YES)
            sleep(500)
            display.clear()

        return

    # Messages LED / IMG de ton ancien programme
    champs = message.split("|")

    if len(champs) == 3:

        type_message = champs[0]
        longueur = champs[1]
        contenu = champs[2]

        if longueur.isdigit() and len(contenu) == int(longueur):

            contenu_decrypte = decrypter(contenu)

            if type_message == "LED":

                if contenu_decrypte == "ON":
                    display.set_pixel(2, 2, 9)

                elif contenu_decrypte == "OFF":
                    display.clear()

            elif type_message == "IMG":

                if contenu_decrypte == "HEART":
                    display.show(Image.HEART)

                elif contenu_decrypte == "SAD":
                    display.show(Image.SAD)


def recevoir_message_tlv(message):

    if message is None or len(message) < 4:
        return None

    try:
        type_info = int(message[0:2])
        longueur = int(message[2:4])
        valeur = message[4:]

        if len(valeur) == longueur:
            return type_info, valeur

    except:
        pass

    return None


display.show(Image.HOUSE)

while True:

    traiter_message()

    sleep(50)
