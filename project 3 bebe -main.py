from microbit import *
import radio

radio.on()
radio.config(group=6)

def decrypter(message):
    resultat = ""
    for caractere in message:
        resultat += chr(ord(caractere) - 1)
    return resultat

display.show(Image.HOUSE)

while True:
    message = radio.receive()

    if message:
        champs = message.split("|")

        if len(champs) == 3:
            type_message = champs[0]
            longueur = champs[1]
            contenu = champs[2]

            if len(contenu) == int(longueur):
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


total = 0

def tlv(type_msg, contenu):
    contenu = str(contenu)
    return type_msg + "|" + str(len(contenu)) + "|" + contenu

def parse(msg):
    if msg is None:
        return None
    parties = msg.split("|", 2)
    if len(parties) != 3:
        return None
    t, l, c = parties
    if not l.isdigit() or int(l) != len(c):
        return None
    return (t, c)

while True:
    m = parse(radio.receive())
    if m is not None:
        t, c = m
        if t == "H":
            radio.send(tlv("H", "ok"))
        elif t == "L":
            total = int(c)
            radio.send(tlv("A", "L"))
            display.show(Image.HEART)
            sleep(300)
            display.clear()
        elif t == "R":
            total = 0
            radio.send(tlv("A", "R"))
    sleep(20)