#babylink_parents
from microbit import *
import radio
import random
import music


# ==================================================
# 1. INITIALISATION
# ==================================================

# Secret partage
P = "BabyLinkSecret"

# Donnees du lait
total = 0
nb_doses = 0

# Modes de fonctionnement
mode = "MENU"

# Position dans le menu
position = 0

# Connexion
connecte = False
resultat=""
etape_connexion = "INACTIVE"

# Gestion des nonces
nonces_emis = set()
nonces_recus = set()

# Donnees du challenge
N1 = None
N2 = None
A = None
R = None
K = "provisoire"

# Surveillance
surveillance_active = False
etat_bebe = "NORMAL"
etat=-1

# Temps de la derniere mesure
dernier_controle = running_time()

# Configuration radio
radio.config(group=23, length=64)
radio.on()


# ==================================================
# 2. FONCTIONS GENERALES
# ==================================================

# Hashage simplifie
def hashage(message):
    h = 0

    for caractere in str(message):
        h = (31 * h + ord(caractere)) % 100000

    return h

# Fonction pour calculer la reponse du challenge
def calculer_reponse(challenge):
    R = (int(challenge) * 31 + 7) % 9000 + 1000
    return str(R)

# Chiffrement et dechiffrement de Vigenere
def vigenere(message, key, decryption=False):
    global K
    texte = ""
    longueur_cle = len(key)

    for i, caractere in enumerate(str(message)):
        cle = ord(key[i % longueur_cle].upper())

        if caractere.isalpha():
            decalage = cle - ord("A")

            if decryption:
                nouveau = chr((ord(caractere.upper()) - ord("A") - decalage) % 26 + ord("A"))
            else:
                nouveau = chr((ord(caractere.upper()) - ord("A") + decalage) % 26 + ord("A"))

            if caractere.islower():
                nouveau = nouveau.lower()

            texte += nouveau

        elif caractere.isdigit():
            decalage = cle % 10

            if decryption:
                nouveau = str((int(caractere) - decalage) % 10)
            else:
                nouveau = str((int(caractere) + decalage) % 10)

            texte += nouveau

        else:
            texte += caractere

    return texte


# mise au format TLV du message
def tlv(type_message, valeur):
    longueur = len(valeur)
    return type_message + "|" + str(longueur) + "|" + valeur

# lecture du message et verification du format TLV
def lire_tlv(message):
    parties = message.split("|", 2)

    if len(parties) != 3:
        return None

    type_message = parties[0]
    longueur = parties[1]
    valeur = parties[2]

    if type_message != "0x01" and type_message != "0x02" and type_message != "0x03" and type_message != "0x04":
        return None

    if not longueur.isdigit():
        return None

    if int(longueur) != len(valeur):
        return None

    return valeur

def lire_type(message):
    parties = message.split("|", 2)

    if len(parties) != 3:
        return None

    type_message = parties[0]
    longueur = parties[1]
    valeur = parties[2]

    if type_message != "0x01" and type_message != "0x02" and type_message != "0x03" and type_message != "0x04":
        return None

    if not longueur.isdigit():
        return None

    if int(longueur) != len(valeur):
        return None

    return type_message


# Création d'un nouveau nonce
def nouveau_nonce():
    while True:
        N = random.randint(1000, 9999)

        if N not in nonces_emis:
            nonces_emis.add(N)
            return str(N)


def envoyer_message(type_message, valeur):

    message = tlv(type_message, valeur)

    message_chiffre = vigenere(message,K)

    radio.send(message_chiffre)


# ==================================================
# 3. FONCTIONS DU MENU
# ==================================================

logo_lait = Image("00900:"
                  "09990:"
                  "09090:"
                  "09090:"
                  "09990")

logo_veille = Image("90009:"
                    "90009:"
                    "09090:"
                    "09090:"
                    "00900")

logo_bruit = Image("00900:"
                   "00990:"
                   "00909:"
                   "99900:"
                   "99900")



logos = [
    logo_lait,
    logo_veille,
    logo_bruit
]


def afficher_menu():

    display.show(logos[position])


def gerer_boutons():

    global position, mode, position_lait, position_veille

    if button_a.was_pressed():
        if mode == "MENU":
            position = (position + 1) % len(logos)
            afficher_menu()

    if button_b.was_pressed():

        if mode == "MENU":

            if position == 0:
                mode = "LAIT"
                gerer_boutons_lait()
                afficher_menu_lait()
                sleep(300)
                mode = "MENU"
                afficher_menu()
                position_lait=0
                

            elif position == 1:
                mode = "VEILLE"
                commencer_surveillance()
                sleep(300)
                mode = "MENU"
                afficher_menu()
                position_veille=0

            elif position == 2:
                mode = "BRUIT"
                commencer_surveillance_bruit()
                sleep(300)
                mode = "MENU"
                afficher_menu()
                position_veille=0
    

# ==================================================
# 4. GESTION DU LAIT
# ==================================================

# Modes fonction lait
mode_lait = "lait1"
# Position dans le menu_lait
position_lait = 0

lait1 = Image("07770:"
              "70907:"
              "79997:"
              "70907:"
              "07770")

lait2 = Image("07770:"
              "70007:"
              "79997:"
              "70007:"
              "07770")

lait3 = Image("00900:"
              "09090:"
              "09990:"
              "90009:"
              "90009")

lait4 = Image("99999:"
              "90009:"
              "99999:"
              "90900:"
              "90090")

logos_lait = [
    lait1,
    lait2,
    lait3,
    lait4
]


def afficher_menu_lait():
    global position_lait, logo_lait
    display.show(logos_lait[position_lait])


def gerer_boutons_lait():
    global position, position_lait, mode_lait, mode
    t0=running_time()
    afficher_menu_lait()
    while running_time()-t0<10000000:
        if button_a.was_pressed():
            mode="lait"
            if mode == "lait":
                position_lait = (position_lait + 1) % len(logos_lait)
                afficher_menu_lait()
    
        if button_b.was_pressed():
            mode="lait"
            if mode == "lait":
    
                if position_lait == 0:
                    ajout_dose()
                    sleep(300)
                    mode = "LAIT"
                    afficher_menu_lait()
                    
    
                elif position_lait == 1:
                    retrait_dose()
                    sleep(300)
                    mode = "LAIT"
                    afficher_menu_lait()
    
                elif position_lait == 2:
                    afficher_dose()
                    sleep(300)
                    mode = "LAIT"
                    afficher_menu_lait()
    
                elif position_lait == 3:
                    confirmer_reset()
                    sleep(300)
                    mode = "LAIT"
                    afficher_menu_lait()
        if pin_logo.is_touched():
            break
            
# ===============================

# ===============================

def confirmer_reset():
    global total, nb_doses, K

    display.show("?")

    button_a.was_pressed()
    button_b.was_pressed()

    debut = running_time()

    while running_time() - debut < 5000:

        if button_a.was_pressed():
            total = 0
            nb_doses = 0
            msg= str(total)+"ml"+" "+"x"+str(nb_doses)+"doses"
            dose=tlv("0x02",msg)
            msg_dose=vigenere(str(dose),K)
            radio.send(msg_dose)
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

def ajout_dose():
    global total, nb_doses, K
    if total < 150:
            total += 30
            nb_doses += 1
            msg= str(total)+"ml"+" "+"x"+str(nb_doses)+"doses"
            dose=tlv("0x02",msg)
            msg_dose=vigenere(str(dose),K)
            radio.send(msg_dose)
            display.show(Image.YES)
            sleep(500)
            display.scroll(str(total)+"ml")

    else:
        display.show(Image.NO)
        sleep(500)

def retrait_dose():
    global total, nb_doses, K
    if total<30:
            display.show(Image.NO)
            sleep(500)
            display.clear()
    else:
        total-=30
        nb_doses -=1
        msg= str(total)+"ml"+" "+"x"+str(nb_doses)+"doses"
        dose=tlv("0x02",msg)
        msg_dose=vigenere(str(dose),K)
        radio.send(msg_dose)
        display.show(Image.YES)
        sleep(500)
        display.scroll(str(total)+"ml")
        

def afficher_dose():
    global total, nb_doses
    display.scroll(str(total)+"ml"+" "+"x"+str(nb_doses)+"doses")


# ==================================================
# 5. GESTION DE LA CONNEXION
# ==================================================

# fonction principale executant les echanges entre les deux micro:bits
def do_challenge():
    global K, connecte, resultat, P
    
    contenu = resultat
    
    if contenu is None:
        display.show(Image.NO)
        
    else:
        parties = contenu.split(":", 1)
    
        if len(parties) != 2:
            display.show(Image.NO)
    
        else:
            N1 = parties[0]
            A = parties[1]
    
            # 3-vérifie si le nonce reçu n'a pas deja été utilisé
            if not N1.isdigit() or len(N1) != 4:
                display.show(Image.NO)
    
            elif N1 in nonces_recus:
                display.show(Image.NO)
    
            elif not A.isdigit() or len(A) != 4:
                display.show(Image.NO)
    
            else:
                nonces_recus.add(N1)
    
                # 4-calcule la réponse au challenge
                R = calculer_reponse(A)
                H = str(hashage(R))
    
                # 5-génere un nouveau nonce
                N2 = nouveau_nonce()
    
                # 6-construit la reponse au format TLV
                contenu_reponse = N2 + ":" + H
                message_reponse = tlv("0x01", contenu_reponse)
    
                # 7-chiffre et envoie le message
                if connecte:
                    reponse_chiffree = vigenere(message_reponse, K)
                else:
                    reponse_chiffree = vigenere(message_reponse, P)
                radio.send(reponse_chiffree)
    
                # 8-défini la nouvelle clé de session
                K = P + R
                confirmation = None
                radio.reset()
                radio.config(group=23, length=64)
                while confirmation is None:
                    confirmation = radio.receive()   
                if confirmation=="ok":
                    connecte=True
                    display.show(Image.YES)
                    sleep(5000)
                    display.clear()
                    radio.reset()
                else:
                    display.show(Image.NO)
                    sleep(5000)
                    display.scroll("connexion rate")
                    display.clear()
                    radio.reset()


# ==================================================
# 6. GESTION DE LA SURVEILLANCE
# ==================================================


def commencer_surveillance():
    global surveillance_active, K
    
    surveillance_active = True
    msg="ON"
    msg_send=tlv("0x03",msg)
    msg_crypt=vigenere(msg_send,K)
    radio.send(msg_crypt)
    display.scroll("wait...")

    while surveillance_active==True:
        recevoir_message()
        if pin_logo.is_touched():
            arreter_surveillance()
            break

def arreter_surveillance():
    global surveillance_active, K
    
    surveillance_active = False
    msg="OFF"
    msg_send=tlv("0x03",msg)
    msg_crypt=vigenere(msg_send,K)
    radio.send(msg_crypt)

    

def recevoir_message():
    global etat, mode
    msg=radio.receive()
    if msg is not None:
        etat=traiter_message(msg)
        if etat != "0" and etat != "1" and etat != "2":
            display.show(Image.NO)
            sleep(100)
            mode="MENU"
            afficher_menu()
            gerer_boutons()
        else:
            afficher_etat()

def afficher_etat():
    global etat
    if surveillance_active:
        t0=running_time()
        while running_time()-t0<200:
            display.show([Image.ASLEEP, Image.CONFUSED, Image.ANGRY][int(etat)])
            rassurer(int(etat))
            if button_a.is_pressed():
                music.stop()

def rassurer(e):
    if e == 1:
        alarme_parents()
        
    elif e == 2:
        alarme_parents2()
        


def alarme_parents():
    music.play([
        # Première séquence
        "C6:4", "R:4", "C6:4", "R:4",
        "G5:4", "R:4", "G5:4", "R:4",
        # Deuxième séquence
        "A5:4", "C6:4", "A5:4", "C6:4",
        "G5:2",
    ], wait=False)

def alarme_parents2():
    music.play([
        # Première séquence
        "C6:4", "R:4", "C6:4", "R:4",
        "G5:4", "R:4", "G5:4", "R:4",
        # Deuxième séquence
        "A5:4", "C6:4", "A5:4", "C6:4",
        "G5:2",
        # Troisième séquence
        "C6:4", "C6:4", "G5:4", "G5:4",
        "A5:4", "A5:4", "C6:2",
        # Quatrième séquence
        "G5:4", "C6:4", "G5:4", "C6:4",
        "A5:2",
        # Conclusion
        "C6:4", "G5:4", "C6:4", "G5:4",
        "C6:1"
    ], wait=False)

# ==================================================
# 6. GESTION DU BRUIT
# ==================================================

def commencer_surveillance_bruit():
    global surveillance_active, K
    
    surveillance_active = True
    msg="ON"
    msg_send=tlv("0x04",msg)
    msg_crypt=vigenere(msg_send,K)
    radio.send(msg_crypt)
    display.scroll("wait...")

    while surveillance_active==True:
        recevoir_message()
        if pin_logo.is_touched():
            arreter_surveillance()
            break

# ==================================================
# 7. GESTION DES MESSAGES RADIO
# ==================================================

def traiter_message(message):

    global mode, connecte, N2, K, resultat

    # 1. Dechiffrer
    if connecte==False:
        message_clair = vigenere(message,P,True)
    else:
        message_clair = vigenere(message,K,True)

    # 2. Lire le TLV
    resultat = lire_tlv(message_clair)
    type=lire_type(message_clair)
    if resultat is None:
        return

    type_message = type
    valeur = resultat

    # Type 0x01 : protocole de connexion
    if type_message == "0x01":
        do_challenge()
        mode="MENU"
        afficher_menu()
        pass

    # Type 0x02 : gestion du lait
    elif type_message == "0x02":
        return resultat

    # Type 0x03 : gestion de la surveillance
    elif type_message == "0x03":
        return valeur

    # Type 0x04 : gestion du bruit
    elif type_message == "0x04":
        return valeur

    else:
        # Type inconnu
        pass


# ==================================================
# 8. BOUCLE PRINCIPALE
# ==================================================
display.show(Image.HEART)
sleep(4000)
display.clear()
afficher_menu()

while True:

    # PRIORITE 1 : reception radio
    message_recu = radio.receive()

    if message_recu is not None:
        traiter_message(message_recu)

    # PRIORITE 2 : gestion des boutons
    gerer_boutons()


    sleep(20)