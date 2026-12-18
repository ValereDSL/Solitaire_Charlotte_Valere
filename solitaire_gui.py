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

        self.canvas = tk.Canvas(root, width=LARGEUR, height=HAUTEUR,
                                bg=COULEUR_TAPIS, highlightthickness=0)
        self.canvas.pack()

        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_motion)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        self.canvas.bind("<Double-Button-1>", self.on_double)

        self.jeu = None
        self.drag = None
        self.nouvelle_partie()

    def nouvelle_partie(self):
        self.jeu = Solitaire()
        self.drag = None
        self.dessiner()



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

