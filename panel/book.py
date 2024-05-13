from util.support import *

from panel.panel import Panel

# PANEL
BOOK_PANEL = Panel("Book")
SIZE = 16

@BOOK_PANEL.on_load
def loadbook(self):
    space = 4
    # button
    self.button = textr("[LEFT-CLICK] NEW PAGE", self.fontpx, UI['gray'],
        topleft=self.rect.bottomleft+vec2(4,space))
    self.button2 = textr("[RIGHT-CLICK] DELETE", self.fontpx, UI['gray'],
        topleft=self.button[1].bottomleft+vec2(4,space*2))
    self.button3 = textr("[SCROLL] PREV/NEXT", self.fontpx, UI['gray'],
        topleft=self.button2[1].bottomleft+vec2(4,space*2))
    self.button_bg = pg.Rect(self.rect.bottomleft, (self.rect.w, self.button3[1].bottom-self.rect.bottom))

@BOOK_PANEL.on_open
def open(self, item):
    self.mutable = True

    # load pages
    self.pages = []
    for page in item[2]:
        # Immutable code
        if page == "*":
            self.mutable = False
            continue
        
        # Page
        surf = pg.Surface((SIZE,SIZE), pg.SRCALPHA, 32)
        for i, x in enumerate(page):
            if x!="1": continue
            pg.draw.rect(surf, UI['black'], (i%SIZE,i//SIZE,1,1))
        self.pages.append(surf)

    self.page = 0

    # Rects
    if self.mutable and self.button_bg not in self.rects:
        self.rects.append(self.button_bg)
    elif not self.mutable and self.button_bg in self.rects:
        self.rects.remove(self.button_bg)


@BOOK_PANEL.on_quit
def quit(self):
    if not self.mutable: return
    # save pages
    self.block[2].clear()

    for surf in self.pages:
        page = ""
        for i in range(SIZE**2):
            page += '01'[surf.get_at((i%SIZE,i//SIZE))[:3]==UI['black']]
        self.block[2].append(page)
    
@BOOK_PANEL.on_draw
def draw(self):
    self.surface.blit(pg.transform.scale(self.pages[self.page], self.rect.size), (0,0))
    
    if self.mutable and False:
        pg.draw.rect(self.display, UI['light3'], self.button_bg)
        self.display.blit(*self.button)
        self.display.blit(*self.button2)
        self.display.blit(*self.button3)

    # Page
    page_tr = textr(f"{self.page+1}/{len(self.pages)}", self.font, UI['gray'],
        bottomright=self.rect.topright)
    pg.draw.rect(self.display, UI['light1'], page_tr[1].inflate(8,8).move(-4,-4))
    self.display.blit(*page_tr)

@BOOK_PANEL.on_event
def event(self, e):
    # select page
    if e.type == pg.MOUSEWHEEL and self.mouse_rel:
        self.page = max(0,min(len(self.pages)-1, self.page+e.y))
    
    # Mutable: add/delete page (laisser la structure bizarre)
    if e.type == pg.MOUSEBUTTONDOWN and self.button_bg.collidepoint(self.world.mouse_pos):
        if self.mutable and False:
            if e.button == 0:
                self.pages.insert(self.page, pg.Surface((SIZE,SIZE), pg.SRCALPHA, 32))
                self.page += 1
            elif e.button == 2 and len(self.pages)>1:
                self.pages.pop(self.page)
                self.page = max(0, self.page-1)
    
    # immutable: click to advance
    elif e.type == pg.MOUSEBUTTONDOWN and not self.mutable:
        y = (e.button==1)-(e.button==3)
        self.page = max(0, self.page+y)
        if self.page >= len(self.pages):
            self.quit()

@BOOK_PANEL.on_input
def input(self, k, m, dt):
    # draw on surface
    if self.mouse_rel and self.mutable:
        pos = self.mouse_rel//SIZE
        if   m[0]:
            pg.draw.rect(self.pages[self.page], UI['black'], (*pos,1,1))
        elif m[2]:
            pg.draw.rect(self.pages[self.page], UI['light2'], (*pos,1,1))


def default_book_data():
    pages = ["*"]
    for file in os.listdir(res("assets/spawn")):
        if 'book' not in file: continue
        img = load("assets/spawn/"+file)
        page = ""
        for i in range(SIZE**2):
            page += '01'[img.get_at((i%SIZE,i//SIZE))!=(0,0,0,0)]
        pages.append(page)
    return pages