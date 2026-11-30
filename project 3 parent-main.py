from microbit import *
import radio

radio.on()
radio.config(group=6)
   





radio.config(group=6)
radio.on()

total = 0
nb_doses = 0

# ---------- TLV ----------
def tlv(type_msg, contenu):
    contenu = str(contenu)
    return type_msg + "|" + str(len(contenu)) + "|" + contenu

def parse(msg):
    # renvoie (type, contenu) ou None si le message est invalide
    if msg is None:
        return None
    parties = msg.split("|", 2)
    if len(parties) != 3:
        return None
    t, l, c = parties
    if not l.isdigit() or int(l) != len(c):
        return None
    return (t, c)

# ---------- envoi avec accuse de reception ----------
def envoyer_confirme(type_msg, contenu, essais=3):
    for _ in range(essais):
        radio.receive()  # vide les anciens messages
        radio.send(tlv(type_msg, contenu))
        debut = running_time()
        while running_time() - debut < 1000:
            rep = parse(radio.receive())
            if rep is not None:
                if rep[0] == "A" and rep[1] == type_msg:
                    return True
                if type_msg == "H" and rep[0] == "H" and rep[1] == "ok":
                    return True
            sleep(20)
    return False

def verifier_connexion():
    display.show("~")
    ok = envoyer_confirme("H", "ping", 5)
    display.show(Image.YES if ok else Image.NO)
    sleep(800)
    display.clear()
    return ok

# ---------- reset ----------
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
            envoyer_confirme("R", 0)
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

# ---------- programme ----------
verifier_connexion()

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
            ok = envoyer_confirme("L", total)
            display.show(Image.YES if ok else Image.SAD)
            sleep(500)
            display.scroll(str(total) + "ml")
        else:
            display.show(Image.NO)
            sleep(500)

    elif b:
        display.scroll("x" + str(nb_doses))

    sleep(50)
