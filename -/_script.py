import tkinter as tk

def interpoler_couleur(biome_value, biomes):
    for biome, details in biomes.items():
        proba = details["proba"]
        if biome_value >= proba:
            couleur_min = details["color"]
            prochaine_biome = next(iter(biomes.values()))
            couleur_max = prochaine_biome["color"]

            couleur_interpolee = [
                int(couleur_min[i] + (couleur_max[i] - couleur_min[i]) * (biome_value - proba))
                for i in range(3)
            ]

            return couleur_interpolee

def rgb_to_hex(rgb):
    return "#{:02x}{:02x}{:02x}".format(*rgb)

def afficher_gradient():
    largeur = 400
    hauteur = 50
    divisions = 100

    fenetre = tk.Tk()
    fenetre.title("Gradient de Couleurs")

    canevas = tk.Canvas(fenetre, width=largeur, height=hauteur)
    canevas.pack()

    for i in range(largeur):
        biome_value = i / (largeur - 1)
        couleur = interpoler_couleur(biome_value, biomes)

        for j in range(divisions):
            t = j / (divisions - 1)
            interpolee = [
                int(couleur[i] * (1 - t) + couleur_interpolee[i] * t)
                for i in range(3)
            ]

            x = i + (largeur / (divisions - 1)) * j
            couleur_hex = rgb_to_hex(interpolee)
            canevas.create_line(x, 0, x, hauteur, fill=couleur_hex)

    fenetre.mainloop()

# Exemple d'utilisation
biomes = {
    "desert": {"color": [200, 200, 0], "proba": 1, "floor": 0, "entities": [["slime", "desert"]], "props": {"sand": 10, "sandstone": 0.8}},
    "savana": {"color": [200, 100, 0], "proba": 0.8, "floor": 0, "entities": [["slime", "desert"]], "props": {"sand": 5, "bush": 5, "oaktree": 2, "oaksap": 2, "sandstone": 0.8}},
    "plains": {"color": [0, 200, 0], "proba": 0.6, "floor": 1, "entities": [["slime", "default"]], "props": {"oaktree": 5, "bush": 5, "oaksap": 2, "gravel": 1, "silex": 0.8}},
    "forest": {"color": [0, 100, 50], "proba": 0.4, "floor": 2, "entities": [["slime", "default"], ["mushroom", "default"]], "props": {"pinetree": 20, "bush": 10, "pinesap": 5, "oaksap": 5, "mushroom": 2, "silex": 0.8}},
    "taiiga": {"color": [100, 100, 0], "proba": 0.2, "floor": 3, "entities": [["slime", "ice"], ["mushroom", "default"]], "props": {"pinetree": 20, "pinesap": 10, "bush": 5, "slate": 0.8}},
    "tundra": {"color": [200, 200, 200], "proba": 0, "floor": 4, "entities": [["slime", "ice"]], "props": {"slate": 0.5, "gravel": 5}}
}

afficher_gradient()
