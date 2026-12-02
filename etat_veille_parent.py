rom microbit import *
import radio, music

radio.config(group=6)
radio.on()

etat_bebe = 0
alarme_active = False
dernier_clignote = 0
visible = True

def traiter_sommeil(contenu):
    global etat_bebe, alarme_active
    e = vigenaire(message, K)      
    if e == etat_bebe:
        return
    etat_bebe = e
    music.stop()
    alarme_active = False
    if e == 0:
        display.show(Image.ASLEEP)
    elif e == 1:
        display.scroll("BEBE AGITE")
    else:
        display.scroll("BEBE TRES AGITE")
        musicplay(["c5:2", "g5:2"], wait=False, loop=True)
        alarme_active = True

def traiter(msg):
    parts = msg.split("|")
    if len(parts) == 3 and int(parts[1]) == len(parts[2]):
        if parts[0] == "S":
            traiter_sommeil(parts[2])

def gerer_alertes():
    global dernier_clignote, visible, alarme_active
    if button_a.was_pressed() and alarme_active:    # A coupe l'alarme
        music.stop()
        alarme_active = False
    if etat_bebe == 0:
        return
    if running_time() - dernier_clignote > 400:     # clignotement
        dernier_clignote = running_time()
        visible = not visible
        if visible:
            display.show(Image.CONFUSED if etat_bebe == 1 else Image.ANGRY)
        else:
            display.clear()

display.show(Image.HAPPY)     # image du parent
sleep(1000)

while True:
    msg = radio.receive()
    if msg:
        traiter(msg)
    gerer_alertes()
    sleep(50)