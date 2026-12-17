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

# ---------------------------------------------------------------------------
# Jeu
# ---------------------------------------------------------------------------

class Solitaire:
    def __init__(self):
        self.pioche = File()                                  # File
        self.defausse = Pile()                                # Pile
        self.fondations = [Pile() for _ in range(4)]          # 4 Piles
        self.colonnes = [Pile() for _ in range(7)]            # 7 Piles
        self._distribuer()

    # ----- Mise en place -----------------------------------------------------

    def _distribuer(self):
        paquet = [Carte(v, c) for c in COULEURS for v in range(1, 14)]
        random.shuffle(paquet)

        # Colonne i reçoit i+1 cartes, seule la dernière est visible
        for i, colonne in enumerate(self.colonnes):
            for j in range(i + 1):
                carte = paquet.pop()
                carte.visible = (j == i)
                colonne.empiler(carte)

        # Le reste forme la pioche (une File)
        for carte in paquet:
            self.pioche.enfiler(carte)

    # ----- Règles ------------------------------------------------------------

    @staticmethod
    def peut_aller_sur_colonne(carte, destination):
        sommet = destination.sommet()
        if sommet is None:
            return carte.valeur == 13  # seul un Roi sur colonne vide
        return (sommet.visible
                and sommet.est_rouge() != carte.est_rouge()
                and sommet.valeur == carte.valeur + 1)

    def peut_aller_sur_fondation(self, carte):
        fondation = self.fondations[COULEURS.index(carte.couleur)]
        sommet = fondation.sommet()
        if sommet is None:
            return carte.valeur == 1
        return carte.valeur == sommet.valeur + 1

    def a_gagne(self):
        return all(f.taille() == 13 for f in self.fondations)

    @staticmethod
    def _retourner_sommet(colonne):
        sommet = colonne.sommet()
        if sommet is not None and not sommet.visible:
            sommet.visible = True

    # ----- Actions -----------------------------------------------------------

    def piocher(self):
        """Défile une carte de la pioche vers la défausse.
        Si la pioche est vide, on recycle la défausse dans la pioche."""
        if self.pioche.est_vide():
            if self.defausse.est_vide():
                return False
            cartes = []
            while not self.defausse.est_vide():
                carte = self.defausse.depiler()
                carte.visible = False
                cartes.append(carte)
            cartes.reverse()  # on retrouve l'ordre initial de la pioche
            for carte in cartes:
                self.pioche.enfiler(carte)
            return True

        carte = self.pioche.defiler()
        carte.visible = True
        self.defausse.empiler(carte)
        return True

    def defausse_vers_colonne(self, n):
        carte = self.defausse.sommet()
        if carte is None:
            return False
        destination = self.colonnes[n]
        if not self.peut_aller_sur_colonne(carte, destination):
            return False
        destination.empiler(self.defausse.depiler())
        return True

    def defausse_vers_fondation(self):
        carte = self.defausse.sommet()
        if carte is None or not self.peut_aller_sur_fondation(carte):
            return False
        self.fondations[COULEURS.index(carte.couleur)].empiler(self.defausse.depiler())
        return True

    def colonne_vers_fondation(self, n):
        source = self.colonnes[n]
        carte = source.sommet()
        if carte is None or not self.peut_aller_sur_fondation(carte):
            return False
        self.fondations[COULEURS.index(carte.couleur)].empiler(source.depiler())
        self._retourner_sommet(source)
        return True

    def colonne_vers_colonne(self, src, dst, nb=1):
        """Déplace nb cartes de la colonne src vers dst, en passant par une
        pile temporaire pour respecter la logique LIFO."""
        source, destination = self.colonnes[src], self.colonnes[dst]
        if src == dst or nb < 1 or nb > source.taille():
            return False

        temp = Pile()
        for _ in range(nb):
            temp.empiler(source.depiler())

        carte_du_bas = temp.sommet()  # la plus profonde du paquet déplacé
        valide = carte_du_bas.visible and self.peut_aller_sur_colonne(carte_du_bas, destination)

        if valide:
            while not temp.est_vide():
                destination.empiler(temp.depiler())
            self._retourner_sommet(source)
        else:
            while not temp.est_vide():  # on remet tout comme avant
                source.empiler(temp.depiler())
        return valide

    # ----- Affichage ---------------------------------------------------------

    def afficher(self):
        print("\n" + "=" * 50)
        sommet_def = self.defausse.sommet()
        print(f"Pioche : {self.pioche.taille():2} carte(s)    "
              f"Défausse : {sommet_def if sommet_def else '---'}")

        fond = []
        for couleur, f in zip(COULEURS, self.fondations):
            fond.append(str(f.sommet()) if not f.est_vide() else f"--{couleur}")
        print("Fondations : " + "  ".join(fond))
        print("-" * 50)

        hauteur = max(c.taille() for c in self.colonnes)
        cols = [list(c) for c in self.colonnes]
        print("  " + "".join(f"  C{i + 1}  " for i in range(7)))
        for ligne in range(hauteur):
            texte = "  "
            for c in cols:
                texte += f"{str(c[ligne]) if ligne < len(c) else '':^6}"
            print(texte)
        print("=" * 50)


# ---------------------------------------------------------------------------
# Boucle principale
# ---------------------------------------------------------------------------

AIDE = """Commandes :
  p              piocher
  dc N           défausse -> colonne N
  df             défausse -> fondation
  cf N           colonne N -> fondation
  cc A B [nb]    colonne A -> colonne B (nb cartes, 1 par défaut)
  q              quitter"""


def main():
    jeu = Solitaire()
    print(AIDE)

    while not jeu.a_gagne():
        jeu.afficher()
        saisie = input("> ").strip().lower().split()
        if not saisie:
            continue

        cmd, args = saisie[0], saisie[1:]
        try:
            if cmd == "q":
                break
            elif cmd == "p":
                ok = jeu.piocher()
            elif cmd == "dc":
                ok = jeu.defausse_vers_colonne(int(args[0]) - 1)
            elif cmd == "df":
                ok = jeu.defausse_vers_fondation()
            elif cmd == "cf":
                ok = jeu.colonne_vers_fondation(int(args[0]) - 1)
            elif cmd == "cc":
                nb = int(args[2]) if len(args) > 2 else 1
                ok = jeu.colonne_vers_colonne(int(args[0]) - 1, int(args[1]) - 1, nb)
            else:
                print("Commande inconnue.\n" + AIDE)
                continue
        except (IndexError, ValueError):
            print("Arguments invalides.")
            continue

        if not ok:
            print("Coup impossible !")

    if jeu.a_gagne():
        print("Bravo, tu as gagné ! ")


if __name__ == "__main__":
    main()

    
