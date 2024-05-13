import pygame as pg, math
from util.support import *
from panel.panel import Panel
import items

# CHEST PANEL
CHEST_PANEL = Panel("Chest")
SIZE = 32

def item_xy(vec):
    return int(vec.x), int(vec.y)


def item_table(self, vec):
    x,y = int(vec.x),int(vec.y)
    return self.block.data[y*CHESTSIZE+x]


@CHEST_PANEL.on_load
def load(self):
    # Item drag
    self.item_hover = None
    self.item_drag = None

    # Items images
    self.items_icons = self.world.graphics['items_icons']

@CHEST_PANEL.on_event
def event(self, e):
    inv = self.player.inventory
    if e.type == pg.MOUSEBUTTONUP and e.button in (1,2):
        # Drop inventory table
        if self.overlay.item_drag and self.item_hover!=None:
            # Drop
            self.overlay.item_drag = False
            self.overlay.mouse_item = None
            x, y = item_xy(self.item_hover)
            its = inv.item(True)
            its_in = self.block.data[y*CHESTSIZE+x]
            amount = (1, its[0])[e.button==2]
            inv.remove_slot(amount=amount, keep_dura=True)
            
            # Fuse
            if its_in and its_in[1] == its[1] and isinstance(its[1].dura,int)\
                and (its[2] == its[1].dura or its_in[2] == its[1].dura):
                    self.block.data[y*CHESTSIZE+x] = [amount+its_in[0],its[1],min(its[2],its_in[2])]
            # Swap itemstacks
            else:
                self.block.data[y*CHESTSIZE+x] = [amount, *its[1:]]
                if its_in: inv.add(its_in[1], its_in[0], its_in[2])

        # Drop inventory void
        elif self.overlay.item_drag:
            self.overlay.item_drag = False
            self.overlay.mouse_item = None

        # Drop table...
        elif self.item_drag!=None:
            x,y = item_xy(self.item_drag)

            # ... table
            if self.item_hover!=None:
                # item_drag and item_hover                
                its_drag = self.block.data[y*CHESTSIZE+x]
                its_hover = item_table(self,self.item_hover)
                xh,yh = item_xy(self.item_hover)

                # Fuse
                if (x!=xh or y!=yh)and its_hover and its_hover[1] == its_drag[1] and isinstance(its_drag[1].dura,int)\
                    and (its_drag[2] == its_drag[1].dura or its_hover[2] == its_drag[1].dura):
                        self.block.data[y*CHESTSIZE+x] = None
                        self.block.data[yh*CHESTSIZE+xh] = [its_drag[0]+its_hover[0],its_drag[1],min(its_drag[2],its_hover[2])]
                # Swap
                else:
                    self.block.data[y*CHESTSIZE+x] = its_hover
                    self.block.data[yh*CHESTSIZE+xh] = its_drag
            
            # ... inventory (or void)
            else:
                # Move items
                its_in = self.block.data[y*CHESTSIZE+x]
                self.block.data[y*CHESTSIZE+x] = None
                if its_in:
                    inv.add(its_in[1], its_in[0], its_in[2], idx=self.overlay.item_hover)

            self.item_drag = None
            self.overlay.mouse_item = None

    elif e.type == pg.MOUSEBUTTONDOWN and e.button in (1,2):
        # Drag item
        if self.item_hover!=None:
            its = item_table(self, self.item_hover)
            if its:
                # drag
                self.item_drag = self.item_hover
                self.overlay.mouse_item = its[1]


@CHEST_PANEL.on_draw
def draw(self):
    # Grid
    for x in range(CHESTSIZE):
        posx = min(255,x*SIZE)
        pg.draw.line(self.surface, UI['dark1'], (posx,0), (posx,8*SIZE))
    for y in range(CHESTSIZE):
        posy = min(255,y*SIZE)
        pg.draw.line(self.surface, UI['dark1'], (0,posy), (8*SIZE,posy))
    
    # Images
    for i, its in enumerate(self.block.data):
        if not its: continue
        item_pos = (i%CHESTSIZE*SIZE,i//CHESTSIZE*SIZE)

        # item image
        self.surface.blit(self.items_icons[its[1].idx], item_pos)
        
        # Item color
        rect = pg.Rect(item_pos, (SIZE,SIZE))
        #pg.draw.rect(self.surface, its[1].color, rect, 4)

        # amount
        amount_text = self.font.render(str(its[0]), False, UI['dark1'])
        amount_rect = amount_text.get_rect(center=rect.midbottom)
        self.surface.blit(amount_text, amount_rect)
            
    # Item hover
    self.item_hover = None
    if self.mouse_rel:
        self.item_hover = self.mouse_rel // SIZE

    #pg.mouse.set_visible(bool(self.item_drag))

@CHEST_PANEL.on_quit
def quit(self):
    self.item_hover = None
    self.item_drag = None