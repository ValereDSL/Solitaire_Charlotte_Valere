import tkinter as tk
from tkinter import messagebox

from Solitaire import Solitaire, COULEURS, NOMS

CW, CH = 80, 110
GAP = 20
MARGIN = 20
TOP_Y = 20
TAB_Y = 170
DECALAGE_CACHEE = 18
DECALAGE_VISIBLE = 30
LARGEUR = 2 * MARGIN + 7 * CW + 6 * GAP
HAUTEUR = 720

COULEUR_TAPIS = "#0b6b3a"
COULEUR_DOS = "#2b4a9b"


def col_x(i):
    return MARGIN + i * (CW + GAP)


class SolitaireGUI:
    def __init__(self, root):
        self.root = root
        root.title("Solitaire")
        root.resizable(False, False)

        barre = tk.Frame(root, bg="#084d29")
        barre.pack(fill="x")
        tk.Button(barre, text="Nouvelle partie", command=self.nouvelle_partie).pack(
            side="left", padx=8, pady=6)
        self.btn_annuler = tk.Button(barre, text="↶ Annuler", command=self.annuler)
        self.btn_annuler.pack(side="left", padx=4, pady=6)
        self.btn_refaire = tk.Button(barre, text="↷ Rétablir", command=self.refaire)
        self.btn_refaire.pack(side="left", padx=4, pady=6)

        self.canvas = tk.Canvas(root, width=LARGEUR, height=HAUTEUR,
                                bg=COULEUR_TAPIS, highlightthickness=0)
        self.canvas.pack()

        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_motion)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        self.canvas.bind("<Double-Button-1>", self.on_double)

        # Raccourcis clavier (Ctrl sur Windows/Linux, Cmd sur Mac)
        for mod in ("Control", "Command"):
            try:
                root.bind(f"<{mod}-z>", lambda e: self.annuler())
                root.bind(f"<{mod}-y>", lambda e: self.refaire())
                root.bind(f"<{mod}-Shift-Z>", lambda e: self.refaire())
            except tk.TclError:
                pass

        self.jeu = None
        self.drag = None
        self.nouvelle_partie()

    def nouvelle_partie(self):
        self.jeu = Solitaire()
        self.drag = None
        self.dessiner()

    # ---------------------------------------------------------- annuler / refaire

    def annuler(self):
        if self.drag:
            return
        self.jeu.annuler()
        self.dessiner()

    def refaire(self):
        if self.drag:
            return
        self.jeu.refaire()
        self.dessiner()

    def maj_boutons(self):
        self.btn_annuler.config(
            state="normal" if self.jeu.peut_annuler() else "disabled")
        self.btn_refaire.config(
            state="normal" if self.jeu.peut_refaire() else "disabled")

    # ---------------------------------------------------------------- dessin

    def dessiner_carte(self, x, y, carte):
        c = self.canvas
        if not carte.visible:
            c.create_rectangle(x, y, x + CW, y + CH, fill=COULEUR_DOS,
                               outline="white", width=2)
            c.create_rectangle(x + 7, y + 7, x + CW - 7, y + CH - 7,
                               outline="#9db4f0", width=1)
            return
        couleur = "red" if carte.est_rouge() else "black"
        nom = NOMS.get(carte.valeur, str(carte.valeur))
        c.create_rectangle(x, y, x + CW, y + CH, fill="white",
                           outline="black", width=1)
        c.create_text(x + 6, y + 5, text=f"{nom}{carte.couleur}", anchor="nw",
                      fill=couleur, font=("Arial", 14, "bold"))
        c.create_text(x + CW / 2, y + CH / 2 + 10, text=carte.couleur,
                      fill=couleur, font=("Arial", 32))

    def dessiner_vide(self, x, y, texte=""):
        self.canvas.create_rectangle(x, y, x + CW, y + CH, outline="#4fb87f",
                                     width=2, dash=(5, 4))
        if texte:
            self.canvas.create_text(x + CW / 2, y + CH / 2, text=texte,
                                    fill="#4fb87f", font=("Arial", 28))

    @staticmethod
    def ys_colonne(cartes):
        ys, y = [], TAB_Y
        for carte in cartes:
            ys.append(y)
            y += DECALAGE_VISIBLE if carte.visible else DECALAGE_CACHEE
        return ys

    def dessiner(self):
        c = self.canvas
        c.delete("all")
        jeu, drag = self.jeu, self.drag
        source = drag["source"] if drag else None

        if jeu.pioche.taille() > 0:
            c.create_rectangle(col_x(0), TOP_Y, col_x(0) + CW, TOP_Y + CH,
                               fill=COULEUR_DOS, outline="white", width=2)
            c.create_rectangle(col_x(0) + 7, TOP_Y + 7, col_x(0) + CW - 7,
                               TOP_Y + CH - 7, outline="#9db4f0")
        else:
            self.dessiner_vide(col_x(0), TOP_Y, "↻")
        c.create_text(col_x(0) + CW / 2, TOP_Y + CH + 12,
                      text=f"{jeu.pioche.taille()} carte(s)", fill="white",
                      font=("Arial", 10))

        cartes = list(jeu.defausse)
        if source and source[0] == "defausse":
            cartes = cartes[:-1]
        if cartes:
            self.dessiner_carte(col_x(1), TOP_Y, cartes[-1])
        else:
            self.dessiner_vide(col_x(1), TOP_Y)

        for i, fondation in enumerate(jeu.fondations):
            cartes = list(fondation)
            if cartes:
                self.dessiner_carte(col_x(3 + i), TOP_Y, cartes[-1])
            else:
                self.dessiner_vide(col_x(3 + i), TOP_Y, COULEURS[i])

        for i, colonne in enumerate(jeu.colonnes):
            cartes = list(colonne)
            if source and source[0] == "colonne" and source[1] == i:
                cartes = cartes[:len(cartes) - source[2]]
            if not cartes:
                self.dessiner_vide(col_x(i), TAB_Y)
                continue
            for carte, y in zip(cartes, self.ys_colonne(cartes)):
                self.dessiner_carte(col_x(i), y, carte)

        if drag:
            for k, carte in enumerate(drag["cartes"]):
                self.dessiner_carte(drag["x"] - drag["dx"],
                                    drag["y"] - drag["dy"] + k * DECALAGE_VISIBLE,
                                    carte)

        self.maj_boutons()

    # ---------------------------------------------------------------- souris

    @staticmethod
    def colonne_a(x):
        i = (x - MARGIN) // (CW + GAP)
        if 0 <= i <= 6 and col_x(i) <= x <= col_x(i) + CW:
            return int(i)
        return None

    def trouver(self, x, y):
        i = self.colonne_a(x)
        if i is None:
            return None
        if TOP_Y <= y <= TOP_Y + CH:
            if i == 0:
                return ("pioche",)
            if i == 1:
                return ("defausse",)
            return None
        if y >= TAB_Y:
            cartes = list(self.jeu.colonnes[i])
            ys = self.ys_colonne(cartes)
            for idx in range(len(cartes) - 1, -1, -1):
                if ys[idx] <= y <= ys[idx] + CH:
                    return ("colonne", i, idx)
        return None

    def on_press(self, e):
        cible = self.trouver(e.x, e.y)
        if cible is None:
            return

        if cible[0] == "pioche":
            self.jeu.piocher()
            self.dessiner()

        elif cible[0] == "defausse":
            carte = self.jeu.defausse.sommet()
            if carte:
                self.drag = {"source": ("defausse",), "cartes": [carte],
                             "dx": e.x - col_x(1), "dy": e.y - TOP_Y,
                             "x": e.x, "y": e.y}
                self.dessiner()

        elif cible[0] == "colonne":
            _, i, idx = cible
            cartes = list(self.jeu.colonnes[i])
            if not cartes[idx].visible:
                return
            ys = self.ys_colonne(cartes)
            self.drag = {"source": ("colonne", i, len(cartes) - idx),
                         "cartes": cartes[idx:],
                         "dx": e.x - col_x(i), "dy": e.y - ys[idx],
                         "x": e.x, "y": e.y}
            self.dessiner()

    def on_motion(self, e):
        if self.drag:
            self.drag["x"], self.drag["y"] = e.x, e.y
            self.dessiner()

    def on_release(self, e):
        if not self.drag:
            return
        d = self.drag
        self.drag = None
        source = d["source"]

        centre = e.x - d["dx"] + CW / 2
        i = round((centre - MARGIN - CW / 2) / (CW + GAP))

        if 0 <= i <= 6:
            if e.y < TAB_Y - 10:
                if i >= 3:
                    if source[0] == "defausse":
                        self.jeu.defausse_vers_fondation()
                    elif source[2] == 1:
                        self.jeu.colonne_vers_fondation(source[1])
            else:
                if source[0] == "defausse":
                    self.jeu.defausse_vers_colonne(i)
                else:
                    self.jeu.colonne_vers_colonne(source[1], i, source[2])

        self.dessiner()
        self.verifier_victoire()

    def on_double(self, e):
        cible = self.trouver(e.x, e.y)
        if cible is None:
            return
        if cible[0] == "pioche":
            self.jeu.piocher()
        elif cible[0] == "defausse":
            self.jeu.defausse_vers_fondation()
        elif cible[0] == "colonne":
            _, i, idx = cible
            if idx == self.jeu.colonnes[i].taille() - 1:
                self.jeu.colonne_vers_fondation(i)
        self.dessiner()
        self.verifier_victoire()

    def verifier_victoire(self):
        if self.jeu.a_gagne():
            if messagebox.askyesno("Bravo !", "Tu as gagné ! 🎉\nRejouer ?"):
                self.nouvelle_partie()


if __name__ == "__main__":
    racine = tk.Tk()
    SolitaireGUI(racine)
    racine.mainloop()
