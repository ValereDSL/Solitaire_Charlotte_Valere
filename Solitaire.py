import random
from collections import deque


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

    def enfiler_devant(self, element):
        """Remet un élément en tête de file (sert à annuler un 'défiler')."""
        self._elements.appendleft(element)

    def defiler(self):
        if self.est_vide():
            raise IndexError("File vide")
        return self._elements.popleft()

    def est_vide(self):
        return len(self._elements) == 0

    def taille(self):
        return len(self._elements)


COULEURS = ["♠", "♥", "♦", "♣"]
ROUGES = {"♥", "♦"}
NOMS = {1: "A", 11: "J", 12: "Q", 13: "K"}


class Carte:
    def __init__(self, valeur, couleur):
        self.valeur = valeur
        self.couleur = couleur
        self.visible = False

    def est_rouge(self):
        return self.couleur in ROUGES

    def __str__(self):
        if not self.visible:
            return "[??]"
        return f"{NOMS.get(self.valeur, self.valeur)}{self.couleur}"


class Solitaire:
    """
    Chaque coup réussi est enregistré sous forme de tuple dans une Pile
    (self.historique). Formats :

      ("piocher",)                      une carte pioche -> défausse
      ("recycler",)                     défausse recyclée dans la pioche
      ("dc", n)                         défausse -> colonne n
      ("df", f)                         défausse -> fondation f
      ("cf", n, f, retourne)            colonne n -> fondation f
      ("cc", src, dst, nb, retourne)    colonne src -> colonne dst

    'retourne' vaut True si le coup a fait retourner une carte cachée dans la
    colonne source : il faudra la recacher en cas d'annulation.
    """

    def __init__(self):
        self.pioche = File()
        self.defausse = Pile()
        self.fondations = [Pile() for _ in range(4)]
        self.colonnes = [Pile() for _ in range(7)]
        self.historique = Pile()  
        self.annules = Pile()      
        self._distribuer()

    def _distribuer(self):
        paquet = [Carte(v, c) for c in COULEURS for v in range(1, 14)]
        random.shuffle(paquet)
        for i, colonne in enumerate(self.colonnes):
            for j in range(i + 1):
                carte = paquet.pop()
                carte.visible = (j == i)
                colonne.empiler(carte)

        for carte in paquet:
            self.pioche.enfiler(carte)

    @staticmethod
    def peut_aller_sur_colonne(carte, destination):
        sommet = destination.sommet()
        if sommet is None:
            return carte.valeur == 13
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
        """Retourne la carte du dessus si elle est cachée.
        Renvoie True si une carte a effectivement été retournée."""
        sommet = colonne.sommet()
        if sommet is not None and not sommet.visible:
            sommet.visible = True
            return True
        return False

    def _executer(self, action):
        nom = action[0]
        if nom == "piocher" or nom == "recycler":
            return self._exec_piocher()
        if nom == "dc":
            return self._exec_dc(action[1])
        if nom == "df":
            return self._exec_df()
        if nom == "cf":
            return self._exec_cf(action[1])
        if nom == "cc":
            return self._exec_cc(action[1], action[2], action[3])
        return None

    def _exec_piocher(self):
        if self.pioche.est_vide():
            if self.defausse.est_vide():
                return None
            cartes = []
            while not self.defausse.est_vide():
                carte = self.defausse.depiler()
                carte.visible = False
                cartes.append(carte)
            cartes.reverse()
            for carte in cartes:
                self.pioche.enfiler(carte)
            return ("recycler",)
        carte = self.pioche.defiler()
        carte.visible = True
        self.defausse.empiler(carte)
        return ("piocher",)

    def _exec_dc(self, n):
        carte = self.defausse.sommet()
        if carte is None:
            return None
        destination = self.colonnes[n]
        if not self.peut_aller_sur_colonne(carte, destination):
            return None
        destination.empiler(self.defausse.depiler())
        return ("dc", n)

    def _exec_df(self):
        carte = self.defausse.sommet()
        if carte is None or not self.peut_aller_sur_fondation(carte):
            return None
        f = COULEURS.index(carte.couleur)
        self.fondations[f].empiler(self.defausse.depiler())
        return ("df", f)

    def _exec_cf(self, n):
        source = self.colonnes[n]
        carte = source.sommet()
        if carte is None or not self.peut_aller_sur_fondation(carte):
            return None
        f = COULEURS.index(carte.couleur)
        self.fondations[f].empiler(source.depiler())
        retourne = self._retourner_sommet(source)
        return ("cf", n, f, retourne)

    def _exec_cc(self, src, dst, nb):
        source, destination = self.colonnes[src], self.colonnes[dst]
        if src == dst or nb < 1 or nb > source.taille():
            return None
        temp = Pile()
        for _ in range(nb):
            temp.empiler(source.depiler())
        carte_du_bas = temp.sommet()
        valide = (carte_du_bas.visible
                  and self.peut_aller_sur_colonne(carte_du_bas, destination))
        if valide:
            while not temp.est_vide():
                destination.empiler(temp.depiler())
            retourne = self._retourner_sommet(source)
            return ("cc", src, dst, nb, retourne)
        while not temp.est_vide():
            source.empiler(temp.depiler())
        return None

    def _inverser(self, action):
        nom = action[0]

        if nom == "piocher":
            carte = self.defausse.depiler()
            carte.visible = False
            self.pioche.enfiler_devant(carte)
        elif nom == "recycler":
            while not self.pioche.est_vide():
                carte = self.pioche.defiler()
                carte.visible = True
                self.defausse.empiler(carte)
        elif nom == "dc":
            carte = self.colonnes[action[1]].depiler()
            self.defausse.empiler(carte)
        elif nom == "df":
            carte = self.fondations[action[1]].depiler()
            self.defausse.empiler(carte)
        elif nom == "cf":
            _, n, f, retourne = action
            source = self.colonnes[n]
            if retourne:
                source.sommet().visible = False
            source.empiler(self.fondations[f].depiler())
        elif nom == "cc":
            _, src, dst, nb, retourne = action
            source, destination = self.colonnes[src], self.colonnes[dst]
            if retourne:
                source.sommet().visible = False
            temp = Pile()
            for _ in range(nb):
                temp.empiler(destination.depiler())
            while not temp.est_vide():
                source.empiler(temp.depiler())


    def _jouer(self, action):
        realise = self._executer(action)
        if realise is None:
            return False
        self.historique.empiler(realise)
        self.annules = Pile()      
        return True

    def piocher(self):
        """Défile une carte de la pioche vers la défausse.
        Si la pioche est vide, on recycle la défausse dans la pioche."""
        return self._jouer(("piocher",))

    def defausse_vers_colonne(self, n):
        return self._jouer(("dc", n))

    def defausse_vers_fondation(self):
        return self._jouer(("df",))

    def colonne_vers_fondation(self, n):
        return self._jouer(("cf", n))

    def colonne_vers_colonne(self, src, dst, nb=1):
        return self._jouer(("cc", src, dst, nb))

    def peut_annuler(self):
        return not self.historique.est_vide()

    def peut_refaire(self):
        return not self.annules.est_vide()

    def annuler(self):
        """Annule le dernier coup. Renvoie False s'il n'y a rien à annuler."""
        if not self.peut_annuler():
            return False
        action = self.historique.depiler()
        self._inverser(action)
        self.annules.empiler(action)
        return True

    def refaire(self):
        """Rejoue le dernier coup annulé. Renvoie False s'il n'y en a pas."""
        if not self.peut_refaire():
            return False
        action = self.annules.depiler()
        realise = self._executer(action)
        self.historique.empiler(realise)
        return True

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


AIDE = """Commandes :
  p              piocher
  dc N           défausse -> colonne N
  df             défausse -> fondation
  cf N           colonne N -> fondation
  cc A B [nb]    colonne A -> colonne B (nb cartes, 1 par défaut)
  u              annuler le dernier coup
  r              rétablir le coup annulé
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
            elif cmd == "u":
                ok = jeu.annuler()
                if not ok:
                    print("Rien à annuler.")
                    continue
            elif cmd == "r":
                ok = jeu.refaire()
                if not ok:
                    print("Rien à rétablir.")
                    continue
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
