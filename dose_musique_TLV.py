from microbit import *
import radio


radio.on()
radio.config(group=15)

TYPE_TOTAL = 1
TYPE_DOSES = 2
TYPE_RESET = 3
TYPE_ETAT = 4
TYPE_BRUIT = 5


# Encodage TLV : Type + Length + Value
def envoyer_tlv(type_info, valeur):
    valeur = str(valeur)

    message = ("0" + str(type_info))[-2:]
    message += ("0" + str(len(valeur)))[-2:]
    message += valeur

    radio.send(message)


# Envoi du bilan aux parents vers le bebe
def envoyer_bilan():
    envoyer_tlv(TYPE_TOTAL, total)
    envoyer_tlv(TYPE_DOSES, nb_doses)


# Reception et decodage TLV
def recevoir_tlv():
    message = radio.receive()

    if message and len(message) >= 4:
        try:
            type_info = int(message[0:2])
            longueur = int(message[2:4])
            valeur = message[4:]

            if len(valeur) == longueur:
                return (type_info, valeur)

        except:
            return None

    return None


# Reception des informations du bebe
def traiter_message():
    recu = recevoir_tlv()

    if recu:
        type_info, valeur = recu

        if type_info == TYPE_ETAT:
            if valeur == "T":
                display.show("T")
                sleep(1000)

            elif valeur == "E" or valeur == "A":
                display.show(valeur)
                sleep(1000)

        elif type_info == TYPE_BRUIT:
            if valeur in ("C", "M", "F"):
                display.show(valeur)
                sleep(1000)

        display.clear()

total = 0
nb_doses = 0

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


while True:

    a = button_a.was_pressed()
    b = button_b.was_pressed()

    if a or b:
        sleep(150)
        a = a or button_a.was_pressed()
        b = b or button_b.was_pressed()

    if a and b:
        confirmer_reset()

    elif a:
        if total < 150:
            total += 30
            nb_doses += 1
            display.show(Image.YES)
            sleep(500)
            display.scroll(str(total)+"ml")
        else:
            display.show(Image.NO)
            sleep(500)

    elif b:
        display.scroll("x"+str(nb_doses))

    sleep(50)

    envoyer_bilan()
    
    while True:
    
        # Reception des informations du bebe
        traiter_message()
    
        a = button_a.was_pressed()
        b = button_b.was_pressed()
    
        # Detection de deux boutons presses ensemble
        if a or b:
            sleep(150)
            a = a or button_a.was_pressed()
            b = b or button_b.was_pressed()
    
        if a and b:
            confirmer_reset()
            envoyer_bilan()
    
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
    
        elif b:
            display.scroll("x" + str(nb_doses))
    
        sleep(50)
