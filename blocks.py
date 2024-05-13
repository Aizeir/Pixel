from json import JSONEncoder
from random import randint

import items
import json
from panel.chest import CHEST_PANEL
from panel.craft import CRAFT_PANEL
from panel.painting import PAINTING_PANEL
from panel.password import PASSWORD_PANEL
from util.support import *

# data save encoder
class DataEncoder(JSONEncoder):
    def default(self, obj):
        if isinstance(obj, items.Item):
            return obj.__repr__()
        else:
            return super().default(obj)
def loaddata(_, data):
    try: return json.loads(data)
    except: return data


blocks = []
tiled_idx = [0]
class Block:
    def __init__(self, hb=None, type=None, shiny=False, pixels=True, w=1,h=1, drops=[], shadow=True, floored=False):
        blocks.append(self)
        self.idx = len(blocks)-1
        self.w, self.h = w*TILESIZE, h*TILESIZE
        self.type = type
        self.hitbox = hitbox_8(hb) or pg.Rect(0,0,self.w,self.h)
        self.shiny = shiny
        self.pixels = pixels
        self.floored = floored
        self.shadow = shadow and not floored
        self.get_drops = (lambda b:drops) if isinstance(drops, list) else drops
        self.load = loaddata
        self.save = lambda data: json.dumps(data, cls=DataEncoder)

        tiled_idx.append(tiled_idx[-1]+2*h)

    def set_load(self, func): self.load = func

    def set_save(self, func): self.save = func

    def drops(self, func):
        self.get_drops = lambda b: func(self)

# Trees
def tree_drop(*_):
    drops = [(items.BRANCH,4),(items.LEAVES,randint(4,8))]
    if randint(1,10)==1:
        drops.append((items.APPLE, 1))
    return drops

def sap_drop(*_):
    drops = [(items.BRANCH,2),(items.LEAVES,randint(2,4))]
    return drops
        
OAK_TREE = Block((5,12,6,4),'tree', shiny=1, w=2,h=2, drops=tree_drop)
PINE_TREE =Block((6,12,4,4),'tree', shiny=1, w=2,h=2, drops=tree_drop)
OAK_SAPLING = Block((5,12,6,4),'tree', shiny=1, w=2,h=2, drops=sap_drop)
PINE_SAPLING =Block((6,12,4,4),'tree', shiny=1, w=2,h=2, drops=sap_drop)

# Nature blocks
SILEX =    Block((0,3,8,5),'stone', shiny=1, drops=lambda*_:[(items.SILEX, randint(2,3))])
SANDSTONE =Block((0,3,8,5),'stone', shiny=1, drops=lambda*_:[(items.SANDSTONE, randint(2,3))])
SLATE =    Block((0,3,8,5),'stone', shiny=1, drops=lambda*_:[(items.SLATE, randint(2,3))])
SAND =     Block((0,3,8,5),'sand' , shiny=1, drops=lambda*_:[(items.SAND, 4)], floored=True)
GRAVEL =   Block((0,3,8,5),'sand' , shiny=1, drops=lambda*_:[(items.GRAVEL, 4)], floored=True)
BUSH =     Block((0,3,8,5),'bush' , shiny=1, drops=sap_drop)
MUSHROOM = Block((0,3,8,5),'bush' , shiny=1, drops=lambda*_:[(items.MUSHROOM, 1)])

# Interact blocks
class Interact(Block):
    def __init__(self, text="Interact", hitbox=None, type='block', w=1,h=1, drops=[]):
        super().__init__(hitbox, type=type, pixels=False, w=w, h=h, drops=drops,shadow=False)
        self.text = text
        self.on_interact = lambda w:None

    def interact(self, func):
        self.on_interact = func

WORKBENCH =Interact("Craft" ,(0,3,8,5),'block', drops=[(items.WORKBENCH,1)])
LAPTOP =   Interact("Laptop",(0,2,8,6))
CHEST =    Interact("Open"  ,(0,5,8,3),'block', drops=lambda b: [(items.CHEST,1), *list(filter(lambda x:x!=None, b.data))])
WALL =     Block((0,6,8,2),'block', drops=[(items.WALL,1)], pixels=False, shadow=False)
SIDEWALL = Block((3,6,2,8),'block', drops=[(items.SIDEWALL,1)], pixels=False, shadow=False)
PAINTING = Interact("Edit" ,(1,12,6,2),'block', h=2, drops=[(items.PAINTING,1)])


@WORKBENCH.interact
def interact(b, w): w.overlay.set_panel(CRAFT_PANEL, b)
@LAPTOP.interact
def interact(b, w): w.overlay.set_panel(PASSWORD_PANEL, b)
@LAPTOP.set_load
def load(b, data):
    if data:
        d = data.split(",")
        return tuple(d if len(d)>1 else d+[None])
    else: return (None,None)
@CHEST.interact
def interact(b, w): w.overlay.set_panel(CHEST_PANEL, b)
@CHEST.set_load
def load(b, data):
    if data: return [(x[0],items.items[x[1]],(x[2],items.items[x[1]].dura)[x[2]==None]) if x else None for x in loaddata(b,data)]
    else: return [None]*8**2
@PAINTING.interact
def interact(b, w): w.overlay.set_panel(PAINTING_PANEL, b)
@PAINTING.set_load
def load(b, data):
    s = pg.Surface((8,10))
    if data:
        for y in range(s.get_height()):
            for x in range(s.get_width()):
                s.set_at((x,y),list(COLORS.values())[int(data[y*s.get_width()+x])])
    else: s.fill(COLORS['green'])
    b.image = b.image.copy()
    b.image.blit(pg.transform.scale(s, vec2(s.get_size())*8), (0,0))
    b.update_damages()
    return s
@PAINTING.set_save
def save(surf):
    data = ''
    c = list(COLORS.values())
    for y in range(surf.get_height()):
        for x in range(surf.get_width()):
            i = c.index(surf.get_at((x,y))[:3])
            data += str(i)
    return data

block_names = {
    "oaktree":   OAK_TREE,
    "pinetree":  PINE_TREE,
    "oaksap":  OAK_SAPLING,
    "pinesap":  PINE_SAPLING,
    "silex":     SILEX,
    "sandstone": SANDSTONE,
    "slate":     SLATE,
    "sand":      SAND,
    "gravel":    GRAVEL,
    "bush":      BUSH,
    "mushroom":  MUSHROOM,
}