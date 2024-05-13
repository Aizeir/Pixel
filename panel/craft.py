import pygame as pg, json

from util.support import *
import items
from panel.panel import Panel

class Craft:
    def __init__(self, filename):
        # File
        file = open(res("assets/crafts/"+filename))
        data = json.load(file)
        file.close()

        # Grid
        self.items = tuple(items.items[x] for x in data['items'])
        self.amounts = [0 for _ in range(len(self.items))]
        for row in data['recipe']:
            for i in range(8):
                row[i] = items.items[data['items'][row[i]-1]] if row[i]>0 else None
                if row[i]:
                    self.amounts[self.items.index(row[i])] += 1
        
        self.grid = data['recipe']

        # Result
        self.result = items.items[data['result']]
        self.cost = 5
    
    def __repr__(self): return repr(self.result)+repr(self.items)+"\n"

CRAFTS = []
CRAFTS_ITEMS = {}
for filename in os.listdir(res("assets/crafts")):
    c = Craft(filename)
    CRAFTS.append(c)
    CRAFTS_ITEMS[tuple(zip(c.items, c.amounts))] = c.result

# CRAFT PANEL
CRAFT_PANEL = Panel("Workbench")
SIZE = 32

@CRAFT_PANEL.on_load
def load(self):
    # Crafting grid
    self.grid = [[None] * 8 for _ in range(8)]

    # Preload items images
    self.items_icons = self.world.graphics['items_icons']
    self.items_result = []
    for image in self.world.graphics['items']:
        self.items_result.append(pg.transform.scale(image, self.rect.size))

    # Item drag
    self.item_hover = None
    self.item_drag = None

    # panel crafts
    self.craft = None

    # craft button
    self.craft_text = self.font.render("CRAFT", False, UI['gray'])
    self.craft_rect = self.craft_text.get_rect(midtop=self.rect.midbottom + vec2(0, 4))
    self.craft_bg = self.craft_rect.inflate(8, 8)
    # suggestions
    self.scroll_bg = pg.Rect(self.rect.topright, (12, self.rect.h))
    self.scroll_rect = self.scroll_bg.copy()
    self.scroll_int = self.scroll_bg.h / len(CRAFTS)
    self.scroll_rect.h = 5 * self.scroll_int

    self.crafts_sort = CRAFTS
    self.sugg_idx = 0
    self.sugg_rect = pg.Rect(self.scroll_bg.right, self.rect.top + 8 + 4, 2 * 8 + 32, 48)
    self.suggestion_bg = pg.Rect(self.rect.topright, (self.sugg_rect.w + self.scroll_bg.w, self.sugg_rect.h * 5))
    self.rects.append(self.craft_bg)
    self.rects.append(self.suggestion_bg)

    self.preview = (None, None)


def item_xy(vec):
    return int(vec.x), int(vec.y)


def item_table(self, vec):
    x, y = int(vec.x), int(vec.y)
    return self.grid[y][x]


@CRAFT_PANEL.on_input
def input(self, k, m, dt):
    if m[0] and self.scroll_bg.collidepoint(self.mouse_pos):
        pos = self.mouse_pos - vec2(self.scroll_bg.topleft)
        y = (pos[1] - self.scroll_rect.h / 2) // self.scroll_int
        self.sugg_idx = max(0,min(len(CRAFTS) - 5, int(y)))


@CRAFT_PANEL.on_event
def event(self, e):
    inv = self.player.inventory
    if e.type == pg.MOUSEBUTTONUP:
        # Drop item   inventory    >  table
        if self.overlay.item_drag and self.item_hover != None:
            # Drop
            self.overlay.item_drag = False
            self.overlay.mouse_item = None
            x, y = item_xy(self.item_hover)

            # Verify if full dura
            item = inv.item(True)
            if item[2] == item[1].dura or item[0] > 1:
                # Swap items
                item_in = self.grid[y][x]
                self.grid[y][x] = inv.remove_slot(keep_dura=True)
                if item_in: inv.add(item_in)

        # Drop item from table...
        elif self.item_drag != None:
            x, y = item_xy(self.item_drag)

            # to table
            if self.item_hover != None:
                # Swap item_drag and item_hover
                item = self.grid[y][x]
                self.grid[y][x] = item_table(self, self.item_hover)

                x2, y2 = item_xy(self.item_hover)
                self.grid[y2][x2] = item
            # to inventory
            else:
                # Swap items
                item_in = self.grid[y][x]
                self.grid[y][x] = None
                if item_in: inv.add(item_in, idx=self.overlay.item_hover)

            self.item_drag = None
            self.overlay.mouse_item = None

    elif e.type == pg.MOUSEBUTTONDOWN and e.button == 1:
        # Drag item
        if self.item_hover != None:
            item = item_table(self, self.item_hover)
            if item:
                # drag
                self.item_drag = self.item_hover
                self.overlay.mouse_item = item
        # Craft
        elif self.craft and self.craft_rect.collidepoint(self.world.mouse_pos):
            self.grid = [[None] * 8 for _ in range(8)]
            inv.add(self.craft.result)

        # Preview
        elif self.suggestion_bg.collidepoint(self.world.mouse_pos):
            y = int((self.world.mouse_pos[1] - self.sugg_rect.y) // self.sugg_rect.h)
            craft = self.crafts_sort[self.sugg_idx + y]
            if self.preview[0] != craft:
                # Load preview image
                img = pg.Surface(self.rect.size, pg.SRCALPHA, 32)
                for y, row in enumerate(craft.grid):
                    for x, item in enumerate(row):
                        if item != None:
                            img.blit(self.items_icons[item.idx], (x * SIZE, y * SIZE))

                img.set_alpha(100)
                self.preview = (craft, img)
            else:
                self.preview = (None, None)

    elif e.type == pg.MOUSEWHEEL:
        self.sugg_idx = max(0, min(len(CRAFTS) - 5, self.sugg_idx - e.y))


def sort_crafts(self):
    counts = {c: 0 for c in CRAFTS}
    for a, item, d in self.player.inventory.items:
        for craft in CRAFTS:
            if item in craft.items and d == item.dura:
                counts[craft] += 1
    return list(sorted(CRAFTS, key=lambda c: (counts[c], len(c.items)), reverse=True))


@CRAFT_PANEL.on_draw
def draw(self):
    # Check craft
    for craft in CRAFTS:
        if self.grid == craft.grid:
            self.craft = craft
            break
    else:
        self.craft = None

    draw_res = self.craft and self.item_drag == None
    if draw_res:
        self.surface.blit(self.items_result[self.craft.result.idx], (0, 0))

    # Preview
    if self.preview[1]:
        self.surface.blit(self.preview[1], (0, 0))

    # Grid
    for x in range(9):
        posx = min(255, x * SIZE)
        pg.draw.line(self.surface, UI['dark1'], (posx, 0), (posx, 8 * SIZE))
    for y in range(9):
        posy = min(255, y * SIZE)
        pg.draw.line(self.surface, UI['dark1'], (0, posy), (8 * SIZE, posy))

    # Images
    for y, row in enumerate(self.grid):
        for x, item in enumerate(row):
            if not item: continue
            item_pos = (x * SIZE, y * SIZE)
            if not draw_res:
                self.surface.blit(self.items_icons[item.idx], item_pos)
            pg.draw.rect(self.surface, item.color, (item_pos, (SIZE, SIZE)), 4)

    # Craft button
    pg.draw.rect(self.display, UI['light2' if self.craft else 'light3'], self.craft_bg)
    self.display.blit(self.craft_text, self.craft_rect)

    # Item hover
    self.item_hover = None
    if self.mouse_rel:
        self.item_hover = self.mouse_rel // SIZE

    self.crafts_sort = sort_crafts(self)
    for i, craft in enumerate(self.crafts_sort[self.sugg_idx:self.sugg_idx + 5]):
        rect = self.sugg_rect.move((0, i * self.sugg_rect.h))
        img_pos = rect.topleft + vec2(8, 8)
        #txt = self.font.render(craft.result.name, False, UI['dark1' if self.grid == craft.grid else 'dark2'])
        #txt_pos = txt.get_rect(midleft=rect.midleft + vec2(2 * 8 + 32, 0))
        # rect
        if rect.collidepoint(self.world.mouse_pos):
            pg.draw.rect(self.display, UI["light2"], rect)
        elif craft == self.preview[0]:
            pg.draw.rect(self.display, UI["light3"], rect)
        else:
            pg.draw.rect(self.display, UI["gray"], rect)
        #self.display.blit(txt, txt_pos)
        self.display.blit(self.items_icons[craft.result.idx], img_pos)
        # scroll
        pg.draw.rect(self.display, UI["light2"], self.scroll_bg)
        pg.draw.rect(self.display, UI["light3"], self.scroll_rect.move((0, self.sugg_idx * self.scroll_int)))

    #pg.mouse.set_visible(bool(self.item_drag))

@CRAFT_PANEL.on_quit
def quit(self):
    pos = self.block.rect.midbottom + vec2(0, TILESIZE)
    for row in self.grid:
        for item in filter(lambda x: x != None, row):
            self.world.spawn_item(pos, item)

    self.grid = [[None] * 8 for _ in range(8)]
    self.item_hover = None
    self.item_drag = None