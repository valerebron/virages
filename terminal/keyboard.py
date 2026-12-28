#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys, time, os, signal
import RPi.GPIO as GPIO
from evdev import UInput, ecodes as e

PAD = "          "

# ===========================================================================
# 1. MAPPING PHYSIQUE COHERENT (nom touche Minitel -> code evdev position QWERTY)
#    Chaque touche est associee au code evdev de sa position sur un clavier US.
#    Aucun fichier externe : tout est integre ici.
# ===========================================================================
PHYSICAL = {
    # Lettres (positions QWERTY)
    "A": e.KEY_A, "Z": e.KEY_Z, "E": e.KEY_E, "R": e.KEY_R, "T": e.KEY_T,
    "Y": e.KEY_Y, "U": e.KEY_U, "I": e.KEY_I, "O": e.KEY_O, "P": e.KEY_P,
    "Q": e.KEY_Q, "S": e.KEY_S, "D": e.KEY_D, "F": e.KEY_F, "G": e.KEY_G,
    "H": e.KEY_H, "J": e.KEY_J, "K": e.KEY_K, "L": e.KEY_L,
    "W": e.KEY_W, "X": e.KEY_X, "C": e.KEY_C, "V": e.KEY_V, "B": e.KEY_B,
    "N": e.KEY_N,
    # Chiffres (positions QWERTY)
    "1": e.KEY_1, "2": e.KEY_2, "3": e.KEY_3, "4": e.KEY_4, "5": e.KEY_5,
    "6": e.KEY_6, "7": e.KEY_7, "8": e.KEY_8, "9": e.KEY_9, "0": e.KEY_0,
    "*": e.KEY_KPASTERISK,
    # Ponctuation (positions QWERTY)
    ";": e.KEY_SEMICOLON, "-": e.KEY_MINUS, ":": e.KEY_SEMICOLON,
    "?": e.KEY_SLASH, ".": e.KEY_DOT, ",": e.KEY_COMMA, "'": e.KEY_APOSTROPHE,
    # Touches speciales
    "Espace": e.KEY_SPACE, "Tab": e.KEY_TAB, "Esc": e.KEY_ESC,
    "Fnct": e.KEY_RIGHTMETA, "Ctrl": e.KEY_LEFTCTRL,
    "Shift": e.KEY_LEFTSHIFT, "Entree": e.KEY_ENTER,
    "Haut": e.KEY_UP, "Gauche": e.KEY_LEFT, "Droite": e.KEY_RIGHT, "Bas": e.KEY_DOWN,
    # Touches FX Minitel dans l'ordre
    "Sommaire": e.KEY_F1, "Annulation": e.KEY_F2, "Retour": e.KEY_F3,
    "Repetition": e.KEY_F4, "Guide": e.KEY_F5, "Suite": e.KEY_F6,
    "Correction": e.KEY_F7, "Envoi": e.KEY_F8, "Connexion/Fin": e.KEY_POWER,
}

# ---------------------------------------------------------------------------
# 2. FONCTION AZERTY : compensation dediee
#    Prend un code evdev physique (QWERTY) et retourne le code a envoyer
#    pour obtenir le bon caractere sur un clavier AZERTY (keymap FR).
# ---------------------------------------------------------------------------
def azerty(code):
    """Compense la disposition AZERTY.

    Sur un clavier AZERTY, certaines touches physiques produisent un autre
    caractere que sur QWERTY. Cette fonction remappe le code evdev pour
    compenser ce decalage.

    Exemples :
      - Touche physique Q (KEY_Q) affiche "A" en AZERTY
      - Touche physique A (KEY_A) affiche "Q" en AZERTY
      - Touche physique Z (KEY_Z) affiche "W" en AZERTY
      - Touche physique W (KEY_W) affiche "Z" en AZERTY
    """
    AZERTY_COMP = {
        # Q <-> A
        e.KEY_Q: e.KEY_A,
        e.KEY_A: e.KEY_Q,
        # Z <-> W
        e.KEY_Z: e.KEY_W,
        e.KEY_W: e.KEY_Z,
    }
    return AZERTY_COMP.get(code, code)

# ===========================================================================
# 3. MAPPING GPIO INTEGRE (plus de fichier externe)
#    (GPIO_OUT, GPIO_IN) -> nom de la touche Minitel 1B
# ===========================================================================
GPIO_MAPPING = {
    (24, 12): "A", (24, 6): "Z", (17, 6): "E", (12, 17): "R",
    (5, 17): "T", (13, 17): "Y", (16, 24): "U", (19, 24): "I",
    (20, 24): "O", (24, 21): "P", (25, 12): "Q", (6, 25): "S",
    (6, 18): "D", (18, 12): "F", (5, 18): "G", (13, 18): "H",
    (25, 16): "J", (19, 25): "K", (20, 25): "L", (21, 25): "M",
    (12, 27): "W", (6, 27): "X", (23, 6): "C", (12, 23): "V",
    (23, 5): "B", (23, 13): "N", (13, 27): "Espace", (22, 6): "Esc",
    (5, 25): "Fnct", (13, 25): "Ctrl", (4, 16): "Shift", (4, 21): "Entree",
    (4, 5): "Haut", (19, 4): "Gauche", (4, 20): "Droite", (4, 13): "Bas",
    (16, 17): ";", (17, 19): "-", (17, 20): ":", (17, 21): "?",
    (5, 22): ".", (22, 12): ",", (13, 22): "'", (18, 21): "1",
    (23, 21): "2", (21, 27): "3", (18, 20): "4", (20, 23): "5",
    (27, 20): "6", (18, 19): "7", (19, 23): "8", (19, 27): "9",
    (16, 18): "*", (16, 23): "0", (16, 27): "#", (13, 24): "Sommaire",
    (5, 24): "Guide", (4, 12): "Annulation", (4, 6): "Correction",
    (19, 22): "Retour", (16, 22): "Suite", (21, 22): "Repetition",
    (20, 22): "Envoi", (5, 27): "Connexion/Fin",
}

running = True
def signal_handler(s, f):
    global running
    running = False

def scan_all():
    """Scanne toute la matrice et retourne le jeu des paires (out, in) pressees."""
    actives = set()
    for (out, inp) in GPIO_MAPPING.keys():
        GPIO.setup(out, GPIO.OUT, initial=GPIO.HIGH)
        GPIO.output(out, GPIO.LOW)
        time.sleep(0.0001)
        GPIO.setup(inp, GPIO.IN, pull_up_down=GPIO.PUD_UP)
        v = GPIO.input(inp) == GPIO.LOW
        GPIO.output(out, GPIO.HIGH)
        if v:
            actives.add((out, inp))
    return actives

def main():
    global running
    signal.signal(signal.SIGINT, signal_handler)
    GPIO.setmode(GPIO.BCM)
    GPIO.setwarnings(False)

    # Construire la table evdev finale : GPIO -> code evdev compense AZERTY
    codes = set()
    gpio_to_evdev = {}
    for (out, inp), nom in GPIO_MAPPING.items():
        code_phys = PHYSICAL.get(nom)
        if code_phys is None:
            print(PAD + "ATTENTION: " + nom + " sans code physique")
            continue
        code_azerty = azerty(code_phys)
        gpio_to_evdev[(out, inp)] = code_azerty
        codes.add(code_azerty)

    ui = UInput({e.EV_KEY: sorted(codes)}, name="minitel-kbd",
                vendor=0x1234, product=0x5678, version=1)

    prev = {}
    print("Pilote clavier Minitel 1B actif.")
    print(str(len(GPIO_MAPPING)) + " touches configurees.")
    print("Mapping physique + compensation AZERTY integres.")
    print("Ctrl+C pour arreter.")
    sys.stdout.flush()

    while running:
        presses = scan_all()
        actuels = set()
        for out, inp in presses:
            actuels.add((out, inp))
            was = prev.get((out, inp), False)
            if not was:
                code = gpio_to_evdev.get((out, inp))
                if code is not None:
                    ui.write(e.EV_KEY, code, 1)
                prev[(out, inp)] = True
        if presses:
            ui.syn()

        for key in list(prev.keys()):
            if key not in actuels:
                code = gpio_to_evdev.get(key)
                if code is not None:
                    ui.write(e.EV_KEY, code, 0)
                prev[key] = False
        released = [k for k in list(prev.keys()) if k not in actuels]
        if released:
            ui.syn()

        time.sleep(0.02)

    try:
        ui.close()
    except Exception:
        pass
    GPIO.cleanup()
    print("Arret.")

if __name__ == "__main__":
    main()