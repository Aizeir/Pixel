from util.support import *
from blocks import blocks
import os, json


# DATA
entity_data = {}
for filename in os.listdir(res("assets/entities")):
    with open(res("assets/entities/"+filename), "r") as file:
        entity_data[filename.split(".")[0]] = json.load(file)

character_data = {}
for filename in os.listdir(res("assets/characters")):
    if '.json' not in filename: continue
    with open(res("assets/characters/"+filename), "r") as file:
        character_data[filename.split(".")[0]] = json.load(file)

with open(res("assets/pixit/pixit.json"), "r") as file:
    pixit_data = json.load(file)

# IMPORT
def tempcolor(img, c, ts=TILESIZE, scale=1):
    print(ts, scale, img.get_width())
    print("8 1(car size 8) 8(ou 32)")
    return scaleimg(load_color(img.subsurface(ts//scale*3,0,ts//scale,img.get_height()), c), scale)

def import_blocks(r,c):
    scale = 8//(r+1)
    image = load_color(load(f"assets/r{r}/Props.png"),c)
    y = 0
    tilemap = []
    for block in blocks:
        tilemap.append(image.subsurface((0, y, block.w//scale, block.h//scale)))
        y += block.h//scale
    return tilemap

def load_shiny(config):
    if config[0]>1 or config[1]>3 or config[2]>3: return None
    return import_blocks(config[0], config[1])

# GRAPHICS
def load_graphics(config):
    r = 'r'+str(config[0])
    c = config[1]
    ts = TILESIZE * (config[0]+1) // 8
    scale = 2**config[0]

    slash = import_tileset(tempcolor(load(f"assets/{r}/Slash.png"), c, ts, scale=scale),ts)
    items = import_tileset(load_color(load(f"assets/{r}/Items.png"), c),ts)

    slimeball = pg.Surface((8,8),pg.SRCALPHA,32);pg.draw.circle(slimeball,COLORS['red'],(4,4),4)
    slimeball = scaleimg(slimeball,scale//2)
    
    return {
        "monsters": {
            entity: {
                "data": entity_data[entity],
                "tileset": import_tileset(load_color(load(f"assets/{r}/{entity}.png"), c),ts)
            } for entity in entity_data
        },
        "characters": {
            char: {
                "data": character_data[char],
                "tileset": scaleimg(load(f"assets/characters/{char}.png"),scale//2)
            } for char in character_data
        },
        "tilesets": {
            "props": import_blocks(config[0], c),
            "tools": {
                'left': [pg.transform.flip(i,1,0)for i in slash],
                'right': slash,
                'up': [pg.transform.rotate(i,90)for i in slash],
                'down': [pg.transform.rotate(i,-90)for i in slash],
            },
        },
        "items": items,
        "items_icons": [pg.transform.scale(img, (32,32)) for img in items],
        "ui": {
            "heart": import_image("ui/heart", 56,48),
        },
        #"boss": import_tileset(r+"/boss", c, scale=scale),
        "pixit": [
            scaleimg(load("assets/pixit/pixit.png"),scale//2),
            pixit_data
        ],
        "slimeball": slimeball,
        "boss": import_tileset(load_color(load(f"assets/{r}/boss.png"), c),ts)
    }