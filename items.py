import blocks
import pygame as pg
from panel.book import BOOK_PANEL

from util.support import *

items = {}
image_idx = 0

class Item:
    def __init__(self, name, color, dura=1, sound="item", pixel=False):
        items[name] = self
        self.name = name
        self.dura = dura
        self.color = COLORS[color]
        self.sound = sound
        self.pixel = pixel

        global image_idx
        self.idx = image_idx
        image_idx += 1

        self.on_equip = lambda*_:None
        self.on_use = lambda*_:None

    def equip(self, func): self.on_equip = func
    def use(self, func): self.on_use = func

    def __repr__(self): return self.name


SWORD = Item("Sword", 'orange', 20, pixel=1)
AXE = Item("Axe", 'orange', 30, pixel=1)
PICKAXE = Item("Pickaxe", 'orange', 30, pixel=1)
SHOVEL = Item("Shovel", 'orange', 10, pixel=1)
TORCH = Item("Torch", 'red', pixel=1)

BRANCH = Item("Branch", 'orange')
LEAVES = Item("Leaves", 'green')
SILEX = Item("Silex", 'blue')
SANDSTONE = Item("Sandstone", 'yellow')
SLATE = Item("Slate", 'gray')
SAND = Item("Sand", 'yellow')
GRAVEL = Item("Gravel", 'gray')

SLIME = Item("Slime", 'lime')
SNOW =  Item("Snow", 'lime')

PAPER = Item("Paper", 'lime')
BOOK = Item("Book", 'orange', dura=[""])
DYNAMITE = Item("Dynamite", 'orange')

APPLE =   Item("Apple",   'red', sound='food', pixel=1)
MUSHROOM =Item("Mushroom",'red', sound='food', pixel=1)
BERRIES = Item("Berries", 'red', sound='food', pixel=1)

WORKBENCH = Item("Workbench", 'purple')
CHEST = Item("Chest", 'purple')
WALL = Item("Wall", 'purple')
SIDEWALL = Item("Sidewall", 'purple')
PAINTING = Item("Painting", 'purple')
OAK = Item("Oak", 'purple')
PINE = Item("Pine", 'purple')

def block_equip(world, block):
    world.placement = placement_pos(world.mouse_world_pos,block.hitbox.center,world.sprites.offset)
    
    if world.placement_data[0] != block:
        image = world.graphics['blocks'][block.idx]
        img = pg.mask.from_surface(image).to_surface(setcolor=UI['light1'])
        world.placement_data = (block, img)

def block_place(world, block):
    if not world.overlay.is_item_hover():
        res = world.place_block(world.placement+world.sprites.offset, block, check=True)
        return 1000 if res else None

WORKBENCH.equip(lambda w,c:block_equip(w, blocks.WORKBENCH))
WORKBENCH.use  (lambda w,c:block_place(w, blocks.WORKBENCH))
CHEST.equip    (lambda w,c:block_equip(w, blocks.CHEST))
CHEST.use      (lambda w,c:block_place(w, blocks.CHEST))
PAINTING.equip (lambda w,c:block_equip(w, blocks.PAINTING))
PAINTING.use   (lambda w,c:block_place(w, blocks.PAINTING))
WALL.equip (lambda w,c:block_equip(w, blocks.WALL))
WALL.use   (lambda w,c:block_place(w, blocks.WALL))
SIDEWALL.equip (lambda w,c:block_equip(w, blocks.SIDEWALL))
SIDEWALL.use   (lambda w,c:block_place(w, blocks.SIDEWALL))
OAK.equip (lambda w,c:block_equip(w, blocks.OAK_SAPLING))
OAK.use   (lambda w,c:block_place(w, blocks.OAK_SAPLING))
PINE.equip (lambda w,c:block_equip(w, blocks.PINE_SAPLING))
PINE.use   (lambda w,c:block_place(w, blocks.PINE_SAPLING))


def slash(world, char, damage, *groups):
    d = world.create_slash(char, damage, groups)
    return SLASH_COOLDOWN if d else None
SWORD.  use(lambda w,c:slash(w,c, 10, w.entities, 'bush'))
AXE.    use(lambda w,c:slash(w,c, 10, 'tree','wood','bush','block'))
PICKAXE.use(lambda w,c:slash(w,c, 10, 'stone'))
SHOVEL. use(lambda w,c:slash(w,c, 10, 'sand'))

# Food
def feed(char, item, amount):
    char.heal(amount)
    return 1000

APPLE.   use(lambda w,c:feed(c,APPLE,40))
BERRIES. use(lambda w,c:feed(c,BERRIES,10))
MUSHROOM.use(lambda w,c:feed(c,MUSHROOM,20))


@BOOK.use
def bookuse(w,c):
    item = w.player.inventory.item(1)
    w.overlay.set_panel(BOOK_PANEL, item)
    return None

@DYNAMITE.use
def explode(w,c):
    item = w.player.inventory.item(1)
    sounds.entity_death.play()
    for s in (*w.entities.sprites(),*w.blocks.sprites()):
        if s.pos.distance_to(w.mouse_world_pos) < 4*TILESIZE:
            s.damage(c, 20)
    return 1000

def launch(t,w,c):
    w.launch_ball(t, c,w.mouse_world_pos)
    return 1000

BALL_SLIME = 0
BALL_SNOW = 1
SLIME.use(lambda w,c:launch(BALL_SLIME,w,c))
SNOW .use(lambda w,c:launch(BALL_SNOW ,w,c))

items_vals = list(items.values())
NATURAL = (
    LEAVES,
    BRANCH,
    SILEX,
    SANDSTONE,
    SLATE,
    SAND,
    GRAVEL,
    SLIME,
    SNOW,
    APPLE,
    MUSHROOM,
    BERRIES
)