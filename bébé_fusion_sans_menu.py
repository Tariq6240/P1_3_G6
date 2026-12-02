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

# --- Variables d'etat ---
total = 0
nb_doses = 0
K = None
connecte = False
challenge_en_cours = None

nonces_emis = []
nonces_recus = []

fenetre = []
precedent = accelerometer.get_values()
etat_bebe = -1
dernier_etat_envoye = -1
alerte_chute = 0
dernier_envoi = 0
derniere_musique = 0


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


def initier_connexion():
    global challenge_en_cours, connecte, K
    connecte = False
    K = None
    challenge_en_cours = str(random.randint(1000, 9999))
    empreinte = hashage(P + ":" + challenge_en_cours)
    payload = challenge_en_cours + ":" + empreinte
    radio.send(tlv(TYPE_CONNEXION, payload))
    display.show("C")


def traiter_connexion(message):
    global challenge_en_cours, connecte, K
    recu = lire_tlv(message)
    if recu is None:
        return
    type_info, valeur = recu

    if type_info == TYPE_CONNEXION and challenge_en_cours is not None:
        # Reponse du parent : reponse:empreinte_session
        parties = valeur.split(":", 1)
        if len(parties) != 2:
            return
        reponse_recue, empreinte_recue = parties
        reponse_attendue = calculer_reponse(challenge_en_cours)
        empreinte_attendue = hashage(P + ":" + challenge_en_cours + ":" + reponse_attendue)
        if reponse_recue == reponse_attendue and empreinte_recue == empreinte_attendue:
            K = P + reponse_attendue
            connecte = True
            challenge_en_cours = None
            nonces_emis[:] = []
            nonces_recus[:] = []
            radio.send(tlv(TYPE_CONFIRMATION, vigenere("OK", K)))
            display.show(Image.YES)
            sleep(600)
            display.clear()

    elif type_info == TYPE_CONFIRMATION and K is not None:
        clair = vigenere(valeur, K, True)
        if clair == "OK":
            connecte = True
            challenge_en_cours = None
            display.show(Image.YES)
            sleep(600)
            display.clear()


def mesurer_mouvement():
    global precedent, fenetre, alerte_chute
    x, y, z = accelerometer.get_values()
    px, py, pz = precedent
    precedent = (x, y, z)

    delta = ((x - px) ** 2 + (y - py) ** 2 + (z - pz) ** 2) ** 0.5
    norme = (x ** 2 + y ** 2 + z ** 2) ** 0.5

    if norme < 350 or delta > 1800:
        alerte_chute = running_time()

    fenetre.append(delta)
    if len(fenetre) > 10:
        fenetre.pop(0)

    moyenne = sum(fenetre) / len(fenetre)
    if running_time() - alerte_chute < 1500:
        return 3
    if moyenne < 180:
        return 0
    elif moyenne < 650:
        return 1
    else:
        return 2


def jouer_musique_reassurance(niveau):
    global derniere_musique
    maintenant = running_time()
    if maintenant - derniere_musique < 8000:
        return
    if niveau == 2:
        music.play(["C4:2", "E4:2", "G4:4"], wait=False)
        derniere_musique = maintenant
    elif niveau == 3:
        music.play(["G4:2", "E4:2", "C4:2", "G3:4"], wait=False)
        derniere_musique = maintenant


display.show("B")
sleep(500)
display.clear()

while True:
    # Bouton A : lancer la connexion securisee
    if button_a.was_pressed():
        initier_connexion()

    # Bouton B : consulter le lait recu
    if button_b.was_pressed():
        display.scroll(str(total) + "ml (" + str(nb_doses) + ")")

    # Reception radio
    msg = radio.receive()
    if msg is not None:
        if not connecte:
            traiter_connexion(msg)
        else:
            decode = recevoir_securise(msg)
            if decode is not None:
                type_info, val = decode
                try:
                    if type_info == TYPE_TOTAL:
                        total = int(val)
                        display.show("L")
                        sleep(300)
                        display.clear()
                    elif type_info == TYPE_DOSES:
                        nb_doses = int(val)
                    elif type_info == TYPE_RESET and int(val) == 1:
                        total = 0
                        nb_doses = 0
                        display.show("R")
                        sleep(400)
                        display.clear()
                except ValueError:
                    pass

    # Detection mouvement et envoi d'etat
    nouvel_etat = mesurer_mouvement()
    etat_bebe = nouvel_etat
    jouer_musique_reassurance(nouvel_etat)

    if connecte:
        if (nouvel_etat != dernier_etat_envoye
                or running_time() - dernier_envoi > 5000):
            envoyer_securise(TYPE_ETAT, nouvel_etat)
            dernier_envoi = running_time()
            dernier_etat_envoye = nouvel_etat

    sleep(100)