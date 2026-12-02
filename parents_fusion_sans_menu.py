from microbit import *
import radio
import music
import random

# --- Configuration radio et securite ---
P = "BabyLinkSecret"
radio.config(group=15, power=7, length=64)
radio.on()

TYPE_CONNEXION = 1
TYPE_CONFIRMATION = 2
TYPE_TOTAL = 16
TYPE_DOSES = 17
TYPE_RESET = 18
TYPE_ETAT = 32

DOSE_ML = 30
MAX_ML = 150

# --- Variables d'etat ---
total = 0
nb_doses = 0
K = None
connecte = False

demande_reset = False
etat_bebe = -1
alarme_active = False
dernier_clignotement = 0
etat_led = False

nonces_emis = []
nonces_recus = []


def tlv(type_info, valeur):
    valeur_str = str(valeur)
    return str(type_info) + "|" + str(len(valeur_str)) + "|" + valeur_str


def lire_tlv(message):
    if not message or not isinstance(message, str):
        return None
    parties = message.split("|", 2)
    if len(parties) != 3:
        return None
    try:
        type_info = int(parties[0])
        longueur = int(parties[1])
        valeur = parties[2]
    except ValueError:
        return None
    if len(valeur) != longueur:
        return None
    return type_info, valeur


def vigenere(texte, cle, decryption=False):
    if not cle:
        return texte
    cle_alpha = "".join([c.upper() for c in cle if c.isalpha()])
    if not cle_alpha:
        return texte

    resultat = ""
    idx_cle = 0
    for caractere in texte:
        k_char = cle_alpha[idx_cle % len(cle_alpha)]
        decalage = ord(k_char) - ord("A")
        if decryption:
            decalage = -decalage

        if "A" <= caractere <= "Z":
            base = ord("A")
            nouveau = chr((ord(caractere) - base + decalage) % 26 + base)
            resultat += nouveau
            idx_cle += 1
        elif "a" <= caractere <= "z":
            base = ord("a")
            nouveau = chr((ord(caractere) - base + decalage) % 26 + base)
            resultat += nouveau
            idx_cle += 1
        elif caractere.isdigit():
            d_num = decalage % 10
            chiffre_num = (int(caractere) + d_num) % 10
            resultat += str(chiffre_num)
            idx_cle += 1
        else:
            resultat += caractere
    return resultat


def hashage(message):
    h = 0
    for c in str(message):
        h = (31 * h + ord(c)) % 100000
    return str(h)


def calculer_reponse(challenge):
    return str((int(challenge) * 31 + 7) % 9000 + 1000)


def nouveau_nonce():
    while True:
        n = str(random.randint(1000, 9999))
        if n not in nonces_emis:
            nonces_emis.append(n)
            if len(nonces_emis) > 50:
                nonces_emis.pop(0)
            return n


def envoyer_securise(type_info, valeur):
    if not connecte or K is None:
        return
    contenu = nouveau_nonce() + ":" + str(valeur)
    chiffre = vigenere(contenu, K)
    radio.send(tlv(type_info, chiffre))


def recevoir_securise(message):
    if K is None:
        return None
    recu = lire_tlv(message)
    if recu is None:
        return None
    type_info, chiffre = recu
    contenu = vigenere(chiffre, K, True)
    parties = contenu.split(":", 1)
    if len(parties) != 2:
        return None
    nonce, valeur = parties
    if nonce in nonces_recus:
        return None
    nonces_recus.append(nonce)
    if len(nonces_recus) > 50:
        nonces_recus.pop(0)
    return type_info, valeur


def traiter_connexion(message):
    global connecte, K
    recu = lire_tlv(message)
    if recu is None:
        return
    type_info, valeur = recu

    if type_info == TYPE_CONNEXION:
        # Format attendu : challenge:empreinte
        parties = valeur.split(":", 1)
        if len(parties) != 2:
            return
        challenge, empreinte_recue = parties
        empreinte_attendue = hashage(P + ":" + challenge)
        if empreinte_recue == empreinte_attendue:
            reponse = calculer_reponse(challenge)
            empreinte_session = hashage(P + ":" + challenge + ":" + reponse)
            K = P + reponse
            connecte = True
            nonces_emis[:] = []
            nonces_recus[:] = []
            radio.send(tlv(TYPE_CONNEXION, reponse + ":" + empreinte_session))
            sleep(150)
            radio.send(tlv(TYPE_CONFIRMATION, vigenere("OK", K)))
            display.show(Image.YES)
            sleep(600)
            display.clear()


def synchroniser_lait():
    envoyer_securise(TYPE_TOTAL, total)
    sleep(80)
    envoyer_securise(TYPE_DOSES, nb_doses)


def gerer_alertes():
    global dernier_clignotement, etat_led, alarme_active
    maintenant = running_time()

    if etat_bebe == 3:
        if maintenant - dernier_clignotement >= 250:
            dernier_clignotement = maintenant
            etat_led = not etat_led
            if etat_led:
                display.show(Image.NO)
            else:
                display.clear()
        if alarme_active:
            music.pitch(880, 120, wait=False)
    elif etat_bebe == 2:
        if maintenant - dernier_clignotement >= 500:
            dernier_clignotement = maintenant
            etat_led = not etat_led
            if etat_led:
                display.show(Image.DIAMOND)
            else:
                display.clear()
    elif etat_bebe == 1:
        display.show(Image.HAPPY)
    elif etat_bebe == 0:
        if not alarme_active:
            display.show(Image.ASLEEP)


display.show("P")
sleep(500)
display.clear()

while True:
    # Demande de reinitialisation avec A + B
    if button_a.is_pressed() and button_b.is_pressed() and not demande_reset:
        demande_reset = True
        display.scroll("RESET? A=OK B=NON", wait=False)
        sleep(300)

    elif demande_reset:
        if button_a.was_pressed():
            total = 0
            nb_doses = 0
            demande_reset = False
            envoyer_securise(TYPE_RESET, 1)
            display.show(Image.YES)
            sleep(400)
            display.clear()
        elif button_b.was_pressed():
            demande_reset = False
            display.show(Image.NO)
            sleep(400)
            display.clear()

    else:
        # Bouton A : couper l'alarme si active, sinon ajouter 30 ml (max 150 ml)
        if button_a.was_pressed():
            if alarme_active:
                alarme_active = False
                music.stop()
                display.show("MUTE")
                sleep(300)
                display.clear()
            else:
                if total + DOSE_ML <= MAX_ML:
                    total += DOSE_ML
                    nb_doses += 1
                    synchroniser_lait()
                    display.scroll(str(total) + "ml")
                else:
                    display.show("MAX")
                    sleep(400)
                    display.clear()

        # Bouton B : afficher le nombre de doses
        if button_b.was_pressed():
            display.scroll("D:" + str(nb_doses))

        # Logo tactile : retirer 30 ml
        if pin_logo.is_touched():
            if total >= DOSE_ML:
                total -= DOSE_ML
                nb_doses = max(0, nb_doses - 1)
                synchroniser_lait()
                display.scroll(str(total) + "ml")
            else:
                display.show("0")
                sleep(300)
                display.clear()

    # Reception radio
    msg = radio.receive()
    if msg is not None:
        if not connecte:
            traiter_connexion(msg)
        else:
            decode = recevoir_securise(msg)
            if decode is not None:
                type_info, val = decode
                if type_info == TYPE_ETAT:
                    try:
                        nouvel = int(val)
                        if nouvel == 3 and etat_bebe != 3:
                            alarme_active = True
                        etat_bebe = nouvel
                    except ValueError:
                        pass

    gerer_alertes()
    sleep(80)