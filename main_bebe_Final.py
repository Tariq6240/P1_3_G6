#babylink_bébé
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
total = "0 ml x0 doses"

# Modes de fonctionnement
mode = "MENU"

# Position dans le menu
position = 0

# Connexion
connecte = False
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

# Surveillance mouvement et bruit
surveillance_active = False
etat_bebe = "NORMAL"
#------mouvement------#
prev = accelerometer.get_values()
fenetre=[]
etat_envoye = -1
dernier_envoi = 0
#--------bruit--------#
fenetre_bruit=[]
etat_bruit_envoye = -1
dernier_envoi_bruit = 0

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

logo_connexion = Image("09990:"
                       "00009:"
                       "08809:"
                       "00809:"
                       "70000")


logos = [
    logo_lait,
    logo_connexion
]


def afficher_menu():

    display.show(logos[position])


def gerer_boutons():

    global position, mode

    if button_a.was_pressed():

        if mode == "MENU":
            position = (position + 1) % len(logos)
            afficher_menu()

    if button_b.was_pressed():

        if mode == "MENU":

            if position == 0:
                mode = "LAIT"
                afficher_dose()
                sleep(300)
                mode = "MENU"
                afficher_menu()
                

            elif position == 1:
                mode = "CONNEXION"
                send_challenge()
                sleep(300)
                mode = "MENU"
                afficher_menu()
                

# ==================================================
# 4. GESTION DU LAIT
# ==================================================

def afficher_dose():
    global total
    display.scroll(total)


def gerer_lait():

    global mode

    # Affichage du volume et du nombre de doses
    # Ajouter ici les commandes necessaires

    # Retour au menu avec un bouton
    if button_a.was_pressed() or button_b.was_pressed():

        mode = "MENU"
        afficher_menu()


# ==================================================
# 5. GESTION DE LA CONNEXION
# ==================================================

# fonction principale executant les echanges entre les deux micro:bits
def send_challenge():
        global connecte, K, P, mode
        # 1-génere un nonce "N1" et un challenge "A"
        N1 = nouveau_nonce()
        A = str(random.randint(1000, 9999))
        
        # 2-construit un message au format TLV
        contenu = N1 + ":" + A
        message = tlv("0x01", contenu)
        
        # 3-chiffre le message et l'envoie au parent
        if connecte:
            message_chiffre = vigenere(message, K)
        else:
            message_chiffre = vigenere(message, P)
        radio.send(message_chiffre)
        display.show(Image('09999:'
                           '00999:'
                           '09909:'
                           '99000:'
                           '90000'))
        sleep(500)
        
        
        # 4-attend de recevoir une reponse au message
        reponse_chiffree = None
        while reponse_chiffree is None:
            if pin_logo.is_touched():
                mode="MENU"
                afficher_menu()
                gerer_boutons()
                return
            reponse_chiffree = radio.receive()
            
    
        # 5-dechiffre le message et recupere son contenu
        if connecte:
            reponse = vigenere(reponse_chiffree, K, True)
        else:
            reponse = vigenere(reponse_chiffree, P, True)
        contenu_reponse = lire_tlv(reponse)
        
        if contenu_reponse is None:
            display.show(Image.NO)
        
        else:
            parties = contenu_reponse.split(":", 1)
        
            if len(parties) != 2:
                display.show(Image.NO)
        
            else:
                N2 = parties[0]
                H_parent = parties[1]
        
                # 6-vérifie si le nonce reçu n'a pas deja été utilisé
                if not N2.isdigit() or len(N2) != 4:
                    display.show(Image.NO)
        
                elif N2 in nonces_recus:
                    display.show(Image.NO)
        
                else:
                    nonces_recus.add(N2)
                    
                    # 7-calcule la réponse au challenge
                    R = calculer_reponse(A)
                    H_bebe = str(hashage(R))
        
                    # 8-compare si le parent à le meme résultat
                    if H_bebe == H_parent:
                        radio.send("ok")
                        connecte=True
                        # 9-défini la nouvelle clé de session
                        K = P + R
                        #affichage conffirmant la connexion
                        display.show(Image.YES)
                        sleep(5000)
                        display.clear()
                        radio.reset()
        
                    else:
                        display.show(Image.NO)


# ==================================================
# 6. GESTION DE LA SURVEILLANCE
# ==================================================

def mouvement():
    global prev
    x, y, z = accelerometer.get_values()
    m = abs(x - prev[0]) + abs(y - prev[1]) + abs(z - prev[2])
    prev = (x, y, z)
    return m

def lancer_surveillance():
    fenetre.append(mouvement())
    if len(fenetre) > 30:
        fenetre.pop(0)
    actifs = sum(1 for v in fenetre if v > 2000)
    if max(fenetre) > 5000:
        return 2          # tres agite (ou chute)
    if actifs > 15:
        return 2
    if actifs > 5:
        return 1          # agite
    return 0              # endormi    

def envoyer_etat(e):
    message=tlv("0x03",str(e))
    contenu = vigenere(message, K)
    radio.send(contenu)

def rassurer(e):
    if e == 1:
        music.play([# Première partie
        "C4:4", "E4:4", "G4:2",
        "E4:4", "D4:4", "C4:2",
        # Deuxième partie
        "F4:4", "A4:4", "G4:2",
        "E4:4", "D4:4", "C4:2"], wait=False) #, "c4:4", "e4:4", "c4:8"
    elif e == 2:
        musique_apaisante() 

def musique_apaisante():
    music.play([
        # Première partie
        "C4:4", "E4:4", "G4:2",
        "E4:4", "D4:4", "C4:2",
        # Deuxième partie
        "F4:4", "A4:4", "G4:2",
        "E4:4", "D4:4", "C4:2",
        # Troisième partie
        "C4:4", "G4:4", "A4:4",
        "G4:4", "E4:2",
        # Quatrième partie
        "F4:4", "E4:4", "D4:4",
        "C4:2",
        # Conclusion douce
        "E4:4", "G4:4", "E4:4",
        "D4:4", "C4:2",
        # Dernières notes
        "G3:4", "C4:1"
    ], wait=False)

def gerer_etat():
    global etat_envoye, dernier_envoi, surveillance_active, mode
    if surveillance_active:
        while surveillance_active:
            message_recu = radio.receive()
            if message_recu is not None:
                traiter_message(message_recu)
            etat = lancer_surveillance()
            mode="MENU"
            afficher_menu()
            gerer_boutons()
    
            if etat != etat_envoye or running_time() - dernier_envoi > 3000:
                envoyer_etat(etat)
                dernier_envoi = running_time()
                if etat != etat_envoye:
                    rassurer(etat)
                etat_envoye = etat
            sleep(200)
    else:
        pass

# ==================================================
# 6. GESTION DE LA SURVEILLANCE DU BRUIT
# ==================================================

def bruit():
    niveau = microphone.sound_level()
    return niveau


def lancer_surveillance_bruit():
    global fenetre_bruit
    moyenne=0
    fenetre_bruit.append(bruit())

    if len(fenetre_bruit) > 10:
        fenetre_bruit.pop(0)
    print(fenetre_bruit)
    moyenne = sum(fenetre_bruit) / len(fenetre_bruit)
    if max(fenetre_bruit) > 250:
        return 2          # Bruit tres important

    if moyenne > 75:
        return 2          # Bruit important et persistant

    if moyenne > 25:
        return 1          # Bruit modere

    return 0              # Environnement calme


def envoyer_etat_bruit(e):

    message = tlv("0x04", str(e))
    contenu = vigenere(message, K)
    radio.send(contenu)


def gerer_etat_bruit():

    global etat_bruit_envoye, dernier_envoi_bruit, surveillance_active, mode

    if surveillance_active:

        while surveillance_active:

            message_recu = radio.receive()

            if message_recu is not None:
                traiter_message(message_recu)

            etat = lancer_surveillance_bruit()

            mode = "MENU"
            afficher_menu()
            gerer_boutons()

            if etat != etat_bruit_envoye or running_time() - dernier_envoi_bruit > 3000:

                envoyer_etat_bruit(etat)

                dernier_envoi_bruit = running_time()
                etat_bruit_envoye = etat

            sleep(200)


# ==================================================
# 7. GESTION DES MESSAGES RADIO
# ==================================================

def traiter_message(message):

    global mode, connecte, N2, K, total, nb_doses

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
        pass

    # Type 0x02 : demande de volume
    elif type_message == "0x02":
        total=valeur


    # Type 0x03 : commande de surveillance
    elif type_message == "0x03":

        if valeur == "ON":
            global surveillance_active
            surveillance_active = True
            display.scroll("veille on")
            gerer_etat()
            mode="MENU"
            afficher_menu()

        elif valeur == "OFF":
            global surveillance_active
            surveillance_active = False
            display.scroll("veille off")
            gerer_etat()

    elif type_message == "0x04":

        if valeur == "ON":
            global surveillance_active
            surveillance_active = True
            display.scroll("veille on")
            gerer_etat_bruit()
            mode="MENU"
            afficher_menu()

        elif valeur == "OFF":
            global surveillance_active
            surveillance_active = False
            display.scroll("veille off")
            gerer_etat_bruit()

    else:
        print("type inconnu")
        pass


# ==================================================
# 8. BOUCLE PRINCIPALE
# ==================================================
display.show(Image.HAPPY)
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