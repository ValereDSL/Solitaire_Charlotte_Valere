"""
Solitaire (Klondike) en console - Base du projet

Structures de données utilisées :
  - Pile (LIFO) : les 7 colonnes, les 4 fondations et la défausse
  - File (FIFO) : la pioche
"""

import random
from collections import deque


# ---------------------------------------------------------------------------
# Structures de données
# ---------------------------------------------------------------------------

class Pile:

    def __init__(self):
        self._elements = []

    def empiler(self, element):
        self._elements.append(element)

    def depiler(self):
        if self.est_vide():
            raise IndexError("Pile vide")
        return self._elements.pop()

    def sommet(self):
        """Retourne l'élément du dessus sans le retirer (None si vide)."""
        return None if self.est_vide() else self._elements[-1]

    def est_vide(self):
        return len(self._elements) == 0

    def taille(self):
        return len(self._elements)

    def __iter__(self):
        """Parcours du bas vers le haut (utilisé uniquement pour l'affichage)."""
        return iter(self._elements)


class File:

    def __init__(self):
        self._elements = deque()

    def enfiler(self, element):
        self._elements.append(element)

    def defiler(self):
        if self.est_vide():
            raise IndexError("File vide")
        return self._elements.popleft()

    def est_vide(self):
        return len(self._elements) == 0

    def taille(self):
        return len(self._elements)


# ---------------------------------------------------------------------------
# Cartes
# ---------------------------------------------------------------------------

COULEURS = ["♠", "♥", "♦", "♣"]
ROUGES = {"♥", "♦"}
NOMS = {1: "A", 11: "J", 12: "Q", 13: "K"}


class Carte:
    def __init__(self, valeur, couleur):
        self.valeur = valeur      # 1 (As) à 13 (Roi)
        self.couleur = couleur    # ♠ ♥ ♦ ♣
        self.visible = False

    def est_rouge(self):
        return self.couleur in ROUGES

    def __str__(self):
        if not self.visible:
            return "[??]"
        return f"{NOMS.get(self.valeur, self.valeur)}{self.couleur}"
    
