from microbit import *

menu = [
    "LAIT",
    "DOSES",
    "ETAT",
    "MUSIQUE",
    "RESET"
]

position = 0

def afficher_menu():
    display.scroll(menu[position])

afficher_menu()

while True:

    if button_a.was_pressed():
        position = (position + 1) % len(menu)
        afficher_menu()

    if button_b.was_pressed():
        display.clear()

        if position == 0:
            display.scroll("150 ML")

        elif position == 1:
            display.scroll("5 DOSES")

        elif position == 2:
            display.show(Image.HEART)

        elif position == 3:
            display.scroll("PLAY")

        elif position == 4:
            display.scroll("RESET")

        sleep(500)
        afficher_menu()

    sleep(100)
