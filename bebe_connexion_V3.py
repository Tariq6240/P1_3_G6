#bébé_link
from microbit import *
import radio
import random
# --------------------------------

#---------bloc-suivant-----------#

# --------------------------------
# set des variable nécessaire

# Mot de passe partage
P = "BabyLinkSecret"

radio.config(group=23, length=64)
radio.on()

# Gestion des nonces
nonces_emis = set()
nonces_recus = set()
# --------------------------------

#---------bloc-suivant-----------#

# --------------------------------
# fonction principal pour le fonctionnement du challenge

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

    if type_message != "0x01":
        return None

    if not longueur.isdigit():
        return None

    if int(longueur) != len(valeur):
        return None

    return valeur

# Création d'un nouveau nonce
def nouveau_nonce():
    while True:
        N = random.randint(1000, 9999)

        if N not in nonces_emis:
            nonces_emis.add(N)
            return str(N)
# --------------------------------

#---------bloc-suivant-----------#

# --------------------------------            
# fonction principale executant les echanges entre les deux micro:bits
def send_challenge():
        # 1-génere un nonce "N1" et un challenge "A"
        N1 = nouveau_nonce()
        A = str(random.randint(1000, 9999))
        
        # 2-construit un message au format TLV
        contenu = N1 + ":" + A
        message = tlv("0x01", contenu)
        
        # 3-chiffre le message et l'envoie au parent
        message_chiffre = vigenere(message, P)
        radio.send(message_chiffre)
        print("Demande envoyee :", message_chiffre)
        display.show(Image('09999:'
                           '00999:'
                           '09909:'
                           '99000:'
                           '90000'))
        sleep(500)
        
        
        # 4-attend de recevoir une reponse au message
        print("Attente de la reponse...")
        reponse_chiffree = None
        while reponse_chiffree is None:
            reponse_chiffree = radio.receive()
        print("reponse reçu :"+ reponse_chiffree) 
    
        # 5-dechiffre le message et recupere son contenu
        reponse = vigenere(reponse_chiffree, P, True)
        contenu_reponse = lire_tlv(reponse)
        
        if contenu_reponse is None:
            print("Erreur : message TLV invalide :"+ str(contenu_reponse))
            display.show(Image.NO)
        
        else:
            parties = contenu_reponse.split(":", 1)
        
            if len(parties) != 2:
                print("Erreur : contenu invalide :"+ str(parties))
                display.show(Image.NO)
        
            else:
                N2 = parties[0]
                H_parent = parties[1]
        
                # 6-vérifie si le nonce reçu n'a pas deja été utilisé
                if not N2.isdigit() or len(N2) != 4:
                    print("Erreur : nonce invalide :"+ N2)
                    display.show(Image.NO)
        
                elif N2 in nonces_recus:
                    print("Erreur : nonce deja utilise :"+ N2)
                    display.show(Image.NO)
        
                else:
                    nonces_recus.add(N2)
                    print("nonce emis :"+ str(nonces_emis))
                    print("nonce reçu :"+ str(nonces_recus))
                    
                    # 7-calcule la réponse au challenge
                    R = calculer_reponse(A)
                    H_bebe = str(hashage(R))
        
                    # 8-compare si le parent à le meme résultat
                    if H_bebe == H_parent:
                        radio.send("ok")
                        print("Authentification reussie")
        
                        # 9-défini la nouvelle clé de session
                        K = P + R
                        print("Cle de session adoptee :"+K)
                        display.scroll("connexion reussi")
                        print("connexion reussi")
                        display.show(Image.YES)
                        sleep(5000)
                        display.clear()
                        radio.reset()
        
                    else:
                        print("Erreur : reponse incorrecte :"+ H_bebe +"!="+ H_parent)
                        display.show(Image.NO)
# --------------------------------

#---------bloc-suivant-----------#

# --------------------------------
# boucle principal permettant le lancement de l'échange
while True:
    if button_a.is_pressed():
        send_challenge()
# --------------------------------