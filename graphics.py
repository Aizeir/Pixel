from util.support import *
from blocks import blocks
import os, json


# Entities data (all)
entity_data = {}
for path, _, files in os.walk(res("assets/entities/")):
    for filename in files:
        name = filename.split(".")[0]
        type = path.split("/")[-1]
        if "png" in filename: continue

        if type:
            if type not in entity_data: entity_data[type] = {}
            with open(res(f"assets/entities/{type}/{filename}"), "r") as file:
                print(type,name)
                entity_data[type][name] = json.load(file)
        else:
            with open(res(f"assets/entities/{filename}"), "r") as file:
                print(name)
                entity_data[name] = json.load(file)

# IMPORT
def import_blocks(r,c):
    scale = 8//(r+1)
    image = scaleimg(load_color(load(f"assets/r{r}/Props.png"),c),scale)
    y = 0
    tilemap = []
    for block in blocks:
        tilemap.append(image.subsurface((0, y, block.w, block.h)))
        y += block.h
    return tilemap

def load_shiny(config):
    if config[0]>1 or config[1]>3 or config[2]>3: return None
    return import_blocks(config[0], config[1])

# GRAPHICS
def load_graphics(config):
    r = 'r'+str(config[0])
    c = config[1]
    scale = 8//(config[0]+1)
    size = TILESIZE//scale

    slash = import_tileset(load_color(load(f"assets/{r}/Slash.png"), c, scale))
    items = import_tileset(load_color(load(f"assets/{r}/Items.png"), c, scale))

    details = load(f"assets/{r}/details.png")
    details.set_alpha(50)

    return {
        # Entities
        "monsters": {
            entity: {
                "data": entity_data['monster'][entity],
                "tileset": import_tileset(load_color(load(f"assets/{r}/{entity}.png"), c, scale), entity_data['monster'][entity].get('size', TILEINT))
            } for entity in entity_data['monster']
        },
        "characters": {
            char: {
                "data": entity_data['character'][char],
                "tileset": scaleimg(load(f"assets/characters/{char}.png"),4)
            } for char in entity_data['character']
        },
        "pixit": [
            scaleimg(load("assets/pixit/pixit.png"),4),
            entity_data['pixit']
        ],
        "boss": [
            import_tileset(load_color(load(f"assets/{r}/boss.png"), c, scale)),
            entity_data['boss']
        ],

        # Blocks
        "blocks": import_blocks(config[0], c),
        
        "details": import_tileset(scaleimg(details, scale)),
        
        # Attacks
        "slash": {
            'left': [pg.transform.flip(i,1,0)for i in slash],
            'right': slash,
            'up': [pg.transform.rotate(i,90)for i in slash],
            'down': [pg.transform.rotate(i,-90)for i in slash],
        },

        "balls": import_tileset(load_color(load(f"assets/{r}/balls.png"),c,scale),(32,32)),
        
        # Items
        "items": items,
        "items_icons": [pg.transform.scale(img, (32,32)) for img in items],
        "items_px": [pg.transform.scale(img, (size,size)) for img in items],
        
        # UI
        "ui": {
            "heart": import_image("ui/heart", 56,48),
        },
    }