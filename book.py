from support import *
from settings import *
from panel import Panel

# PANEL
BOOK_PANEL = Panel("Book")
SIZE = 16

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

@BOOK_PANEL.on_quit
def quit(self):
    if not self.mutable: return
    # save pages
    self.block[2].clear()

    for surf in self.pages:
        page = ""
        for i in range(SIZE**2):
            page += '01'[surf.get_at((i%SIZE,i//SIZE))!=(0,0,0,0)]
        self.block[2].append(page)
    
@BOOK_PANEL.on_draw
def draw(self):
    self.surface.blit(pg.transform.scale(self.pages[self.page], self.rect.size), (0,0))

@BOOK_PANEL.on_event
def event(self, e):
    # select page
    if e.type == pg.MOUSEWHEEL and self.mouse_rel:
        self.page = max(0,min(len(self.pages)-1, self.page+e.y))
    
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
        elif m[1]:
            pg.draw.rect(self.pages[self.page], UI['white'], (*pos,1,1))


def default_book_data():
    pages = ["*"]
    for file in os.listdir("assets/book"):
        img = load("assets/book/"+file)
        page = ""
        for i in range(SIZE**2):
            page += '01'[img.get_at((i%SIZE,i//SIZE))!=(0,0,0,0)]
        pages.append(page)
    return pages