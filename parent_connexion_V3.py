#Parent_link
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


# met un message au format TLV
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
def do_challenge():
    # 1-attend de recevoir un challenge du micro:bits bebe
    print("Attente de la demande...")
    demande_chiffree = None 
    while demande_chiffree is None:
        demande_chiffree = radio.receive()
    print("demande reçu :"+ str(demande_chiffree))
    
    # 2-dechiffre le message reçu et extrait son contenu
    demande = vigenere(demande_chiffree, P, True)
    contenu = lire_tlv(demande)
    
    if contenu is None:
        print("Erreur : message TLV invalide :"+ str(contenu))
        display.show(Image.NO)
        
    else:
        parties = contenu.split(":", 1)
    
        if len(parties) != 2:
            print("Erreur : contenu invalide :"+ str(parties))
            display.show(Image.NO)
    
        else:
            N1 = parties[0]
            A = parties[1]
    
            # 3-vérifie si le nonce reçu n'a pas deja été utilisé
            if not N1.isdigit() or len(N1) != 4:
                print("Erreur : nonce invalide :"+ N1)
                display.show(Image.NO)
    
            elif N1 in nonces_recus:
                print("Erreur : nonce deja utilise :"+ N1)
                display.show(Image.NO)
    
            elif not A.isdigit() or len(A) != 4:
                print("Erreur : challenge invalide :"+ A)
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
                reponse_chiffree = vigenere(message_reponse, P)
                radio.send(reponse_chiffree)
                print("Confirmation envoyee :"+ reponse_chiffree)
    
                # 8-défini la nouvelle clé de session
                K = P + R
                print("Cle de session adoptee :"+ K)
                confirmation = None
                
                while confirmation is None:
                    confirmation = radio.receive()
                    
                if confirmation=="ok":
                    display.scroll("connexion reussi")
                    print("connexion réussi")
                    display.show(Image.YES)
                    sleep(5000)
                    display.clear()
                    radio.reset()
                else:
                    display.show(Image.NO)
                    sleep(5000)
                    display.scroll("connexion rate")
                    print("connexion raté")
                    display.clear()
                    radio.reset()
# --------------------------------

#---------bloc-suivant-----------#

# --------------------------------
# boucle principal permettant le lancement de l'échange
while True:
    if button_a.is_pressed():
        do_challenge()
# --------------------------------