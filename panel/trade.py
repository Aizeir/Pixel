import pygame as pg, math
from panel.craft import CRAFTS_ITEMS
from util.support import *
from panel.panel import Panel
from items import *

# PANEL
TRADE = Panel("Trade")

# Valeurs
VALUES = {
    LEAVES: 1,

    SAND:   2,
    GRAVEL: 2,
    SLIME: 2,

    BRANCH: 4,
    MUSHROOM: 4,
    BERRIES: 4,

    APPLE: 8,

    SILEX: 20,
    SANDSTONE: 20,
    SLATE: 20,
}

# Secondary items values
crafts_items = CRAFTS_ITEMS.copy()
while crafts_items:
    to_delete = []
    for items, r in crafts_items.items():
        if all(its[0] in VALUES for its in items):
            VALUES[r] = sum(VALUES[its[0]]*its[1] for its in items) 
            to_delete.append(items)
    
    for items in to_delete:
        crafts_items.pop(items)

TRADES = [(2,4),(4,8),(8,20),(20,max(list(VALUES.values())))]

def can_trade(plr, trade):
    return plr.inventory.has(*trade[:2])


@TRADE.on_load
def load(self):
    self.items_icons = self.world.graphics['items_icons']

@TRADE.on_input
def input(self, k, m, dt):
    pass

@TRADE.on_event
def event(self, e):
    if e.type == pg.MOUSEBUTTONDOWN and self.mouse_rel and e.button == 1:
        trade = self.block.trades[int(self.mouse_rel.y/64)]
        if not trade[4] and can_trade(self.player, trade):
            self.player.inventory.remove_item(*trade[:2])
            self.player.inventory.add(*trade[2:4])

@TRADE.on_draw
def draw(self):
    for i, ls in enumerate(self.block.trades):
        i1,a1,i2,a2,locked = ls

        if locked:
            pg.draw.rect(self.surface, UI['gray'], (0,i*64,256,64))
            self.surface.blit(*textr("X",self.font,UI['dark1'],
                center=(128,i*64+32)))
        else:
            if not can_trade(self.player, (i1,a1)):
                pg.draw.rect(self.surface, UI['light3'], (0,i*64,256,64))
            self.surface.blit(*textr("->",self.font,UI['dark1'],
                center=(128,i*64+32)))
            
            # Items
            draw_item(self.surface, self.font, self.items_icons[i1.idx], a1, (256*1/4-16,i*64+16))
            draw_item(self.surface, self.font, self.items_icons[i2.idx], a2, (256*3/4-16,i*64+16))


@TRADE.on_quit
def quit(self):
    pass