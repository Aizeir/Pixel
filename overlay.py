import pygame as pg, math
from panel.panel import panels
from util.support import *
from items import items


class Overlay:
    def __init__(self, world):
        self.font, self.fontbig, self.fontpx = world.game.fonts

        # Elements
        self.world = world
        self.player = world.player
        self.display = pg.Surface((W,H),pg.SRCALPHA, 32)

        # Inventory
        self.show_inventory = True
        self.item_tileset = world.graphics['items_icons']
        self.item_hover = None
        self.item_drag = False

        # Dialog {text, char=None, exit=True, trigger=(func/liste msg/None, func/liste msg/None)}
        self.dialog = None
        self.dialog_rect = None
        self.dialog_time = None
        self.dialog_last = None

        # Panel (load)
        for panel in panels:
            panel.load(self)
        self.panel = None

        # Menus
        self.menu_bg = self.display.copy()
        self.menu_bg.fill(UI['dark1'])
        # dead
        self.dead_text = self.fontbig.render("DEAD", False, UI['white'])
        self.respawn_text = self.font.render("click to respawn", False, UI['light3'])
        self.quit_text = self.font.render("ESC to quit", False, UI['light3'])
        self.dead_rect = self.dead_text.get_rect(center=(W/2,H/3))
        self.respawn_rect = self.respawn_text.get_rect(center=(W/2,H*.6))
        self.quit_rect = self.quit_text.get_rect(center=(W/2,H*.7))
        # pause
        self.pause_text = self.fontbig.render("Paused", False, UI['white'])
        self.resume_text = self.font.render("click to continue", False, UI['light3'])
        self.pause_rect = self.pause_text.get_rect(center=(W/2,H/3))
        self.resume_rect = self.resume_text.get_rect(center=(W/2,H*.6))

        # mouse item
        self.mouse_item = None

    def is_item_hover(self): return self.item_hover!=None

    def get_item_hover(self):
        inv = self.player.inventory
        for i in range(len(inv.items)):
            if i == inv.width and not self.show_inventory:
                break
           
            rect = pg.Rect(self.get_item_pos(i), (ITEM_SIZE,ITEM_SIZE))
            if rect.collidepoint(self.world.mouse_pos):
                self.item_hover = i
                return True
            
        self.item_hover = None

    def get_item_pos(self, i):
        return (ITEM_SIZE*(i%self.player.inventory.width+1), H-ITEM_SIZE*(i//self.player.inventory.width+1.5))

    def input(self, k, m, dt):
        if self.panel: self.panel.input(k,m,dt)

    def event(self, e):
        # MENUS
        if self.player.dead or self.world.paused:
            self.event_menu(e)
            return
        
        # PAUSE GAME
        if e.type == pg.KEYDOWN and e.key == K_QUIT and not self.panel:
            self.world.paused = True
            pg.mixer.music.pause()
        
        # PANEL UPDATE
        if self.panel: self.panel.event(e)

        # INVENTORY
        if e.type == pg.KEYDOWN:
            # Select item
            if pg.K_1 <= e.key <= pg.K_1+9:
                self.player.inventory.select(e.key-pg.K_1)
            # Show inventory
            if e.key == K_TOGGLE_INV:
                self.show_inventory = not self.show_inventory

        elif e.type == pg.MOUSEBUTTONDOWN and e.button in (1,2):
            # Select item
            self.click()

        elif e.type == pg.MOUSEBUTTONUP and e.button in (1,2): 
            if self.item_drag:
                # Swap inventory
                if self.is_item_hover():
                    self.click(True)
                # Drag and drop
                else: 
                    self.world.player.drop_item(self.world.mouse_world_pos, e.button-1)
                
                self.item_drag = False
                self.mouse_item = None

        # Scroll w/ mouse
        elif e.type == pg.MOUSEWHEEL and not self.panel and not self.player.inventory.empty():
            # Get inventory length (for modulo)
            length = len(self.player.inventory.items)
            if not self.show_inventory:
                length = min(length, self.player.inventory.width)
            # Current selected idx
            idx = self.player.inventory.selected_idx
            # Select new idx
            self.player.inventory.select((length+idx+e.y)%length)
    
        # DIALOG
        if self.dialog_rect:
            if e.type == pg.MOUSEBUTTONDOWN and e.button in (1,3):
                playsound = False
                # Click sur le dialogue (enclencher trigger)
                if self.dialog_rect.collidepoint(self.world.mouse_pos):
                    playsound = True
                    trigger = self.dialog.get("trigger",(False,False))[e.button==3]
                   
                    # Fonction
                    if callable(trigger):
                        trigger = trigger()

                    # Rien (quitter)
                    if not trigger or (isinstance(trigger, list) and not trigger):
                        self.dialog = None
                        self.dialog_rect = None
                    elif isinstance(trigger, list) and trigger:
                        self.set_dialog(*trigger)
                    else: playsound = False

                # Click ailleurs (dépend de 'exit')
                elif self.dialog.get("exit"):
                    self.dialog = None
                    self.dialog_rect = None
                    playsound = True

                # Jouer le son
                if playsound: sounds.item.play()
    
    def event_menu(self, e):
        if (e.type == pg.MOUSEBUTTONDOWN and e.button==1) or (e.type == pg.KEYDOWN and e.key == K_CONTINUE):
            if self.player.dead:
                self.player.respawn()
            else:
                self.world.paused = False
                pg.mixer.music.unpause()
        elif e.type == pg.KEYDOWN and e.key == K_QUIT:
            self.world.quit()
        
    def set_panel(self, panel, block=None):
        self.panel = panel
        panel.open(block)

        # Prevent player from constantly moving
        self.player.direction = vec2()

    def set_dialog(self, *dialogs):
        """FALSE(tt quitter) NONE(passser au suivant) True(rien faire)
        """
        if not dialogs: return
        if self.dialog and not self.dialog.get("exit"): return

        # Set dialog
        self.dialog, dialogs = dialogs[0], list(dialogs[1:])
        
        # Stats
        self.dialog_time = pg.time.get_ticks()
        self.dialog_last = -1

        # Trigger
        # - Left and right trigger (True=Rien faire)
        trigger = self.dialog.get('trigger')
        if not isinstance(trigger, list):
            trigger = [trigger, True]

        # Format trigger data
        for i in range(2):
            if trigger[i] == None:
                trigger[i] = dialogs
            elif isinstance(trigger[i], dict):
                trigger[i] = [trigger[i]] + dialogs
            elif isinstance(trigger[i], list):
                trigger[i] = trigger[i] + dialogs
            elif callable(trigger[i]):
                func = trigger[i]
                def t():
                    res = func()
                    return dialogs if res == None else res
                trigger[i] = t

        self.dialog['trigger'] = trigger

    def click(self, release=False):
        inv = self.player.inventory
        if not self.is_item_hover(): return
        # Swap items
        if self.item_drag and release:
            inv.swap(inv.selected_idx, self.item_hover)
        
        # Item hover / drag
        self.item_drag = not release
        inv.select(self.item_hover)

        # Mouse item
        self.mouse_item = None
        if self.item_drag:
            self.mouse_item = self.player.inventory.item()

    def mouse_cursor(self):
        #pg.mouse.set_visible(False)
        try:
            if self.mouse_item and not self.is_item_hover():
                img = self.item_tileset[self.mouse_item.idx]
                self.display.blit(img, img.get_rect(center=self.world.mouse_pos))
                #pg.mouse.set_visible(False)
            elif self.panel:
                pg.mouse.set_cursor(pg.cursors.arrow)
            elif self.is_item_hover():
                pg.mouse.set_cursor(pg.cursors.arrow)
            elif self.player.interact_hover:
                pg.mouse.set_cursor(pg.cursors.arrow)
            else:
                pg.mouse.set_cursor(pg.cursors.broken_x)
        except:pass

    def draw_pixels(self):
        text = self.font.render(f"{self.player.pixels} PX", False, UI['light1'])
        rect = text.get_rect(bottomright=(W-32,H-64))
        pg.draw.rect(self.display, UI['gray'], rect.inflate(16,16))
        self.display.blit(text, rect)

        # Shiny
        bottom = rect.y-12
        for i,px in enumerate(self.player.shiny_pixels):
            if px:
                text = self.font.render(f"{px} PX-{AXIS[i][0]}", False, UI['light2'])
                rect = text.get_rect(bottomright=(W-24,bottom))
                pg.draw.rect(self.display, UI['dark1'], rect.inflate(8,8))
                self.display.blit(text, rect)
                bottom = rect.y-8

    def draw_inventory(self):
        inv = self.player.inventory
        if inv.empty(): return
        for i, its in enumerate(inv.items):
            # Show/Hide
            if i == inv.width and not self.show_inventory:
                break

            amount, item, dura = its
            pos = self.get_item_pos(i)
            rect = pg.Rect(pos, (ITEM_SIZE,ITEM_SIZE))

            # Background
            pg.draw.rect(self.display, UI['light2'], rect)
            # Border
            pg.draw.rect(self.display, UI['light3'], rect, 4)
            if i == inv.selected_idx:
                pg.draw.rect(self.display, UI['light1'], rect, 4)

            # Item
            graphics = self.world.graphics['items']
            image = graphics[min(item.idx, len(graphics)-1)]
            if image:
                self.display.blit(image, pos)

            # Amount
            amount_text = self.font.render(str(amount), False, UI['dark1'])
            amount_rect = amount_text.get_rect(midbottom=rect.midbottom)
            self.display.blit(amount_text, amount_rect)

            # Dura
            if item.dura != 1 and isinstance(item.dura, int):
                dura_text = self.font.render(f"{dura}", False, UI['gray'])
                dura_rect = dura_text.get_rect(midtop=rect.midtop)
                self.display.blit(dura_text,dura_rect)

    def draw_interact(self):
        if self.player.interact_hover:
            inter = self.player.interact_hover
            text = self.font.render(inter.block.text, False, UI['gray'])
            rect = text.get_rect(bottomright=(W-32,H-32))
            
            pg.draw.rect(self.display, UI['light1'], rect.inflate(8,8))
            self.display.blit(text, rect)

    def draw_health(self):
        #self.display.blit(*textr(f"Pxelate (BÊTA) - {math.floor(self.world.game.clock.get_fps())} FPS", self.fontbig, UI['white'],
        #    center=(W/2,H*.05)))

        size, space = 56, 16
        heart_num = math.ceil(self.player.max_health//10/4)
        pos = vec2((W - size*heart_num - space*(heart_num-1))/2, H*.05)
        heart_imgs = self.world.graphics['ui']['heart']

        for i in range(heart_num):
            idx = max(0,min(4, (i+1)*4 - self.player.health//10))
            self.display.blit(heart_imgs[idx], pos+vec2(i*(size+space),0))

    def draw_dialog(self):
        """{text, char=None, exit=True, trigger=(func/msg/None, func/msg/None)}"""
        if not self.dialog: return

        isopen = self.show_inventory and len(self.player.inventory.items)>self.player.inventory.width
        bottom = (ITEM_SIZE*1.5,H*.8 - 64*isopen)
        x, y = bottom
        w = 256
        
        n = min(len(self.dialog['text']), (pg.time.get_ticks()-self.dialog_time)//TYPE_TIME)
        
        if self.dialog_last != n:
            self.dialog_last = n
            sounds.talk.play()

        dialogs = []
        for text in reversed(self.dialog['text'][:n].split("\n")):
            is_choice = 'LMB' in self.dialog['text']
            dialog = textr(text, self.font, UI["light2"if is_choice else"white"],
                bottomleft=(x, y))
            dialogs.append(dialog)

            y -= dialog[1].h + 6
            if dialog[1].w > w: w=dialog[1].w
        
        self.dialog_rect = pg.Rect(x, dialog[1].y, max(256,w), bottom[1]-dialog[1].y)
        
        char = None
        if self.dialog.get("char"):
            char = textr(self.dialog['char'], self.font, UI["light1"],
                bottomleft=dialog[1].topleft+vec2(32,-6))
            self.dialog_rect.y -= char[1].h/2
            self.dialog_rect.h += char[1].h/2
            
        pg.draw.rect(self.display, UI['black'], self.dialog_rect.inflate((12,12)), 0, 4)
        for d in dialogs: self.display.blit(*d)
        if char: self.display.blit(*char)

    def draw_placement(self):
        if self.world.placement!=None and not self.is_item_hover() and not self.item_drag and not self.player.interact_hover and not self.panel:
            self.world.display.blit(self.world.placement_data[1], self.world.placement)

    def draw_died_menu(self):
        self.display.blit(self.menu_bg, (0,0))
        self.display.blit(self.dead_text, self.dead_rect)
        self.display.blit(self.respawn_text, self.respawn_rect)
        self.display.blit(self.quit_text, self.quit_rect)

    def draw_pause_menu(self):
        self.display.blit(self.menu_bg, (0,0))
        self.display.blit(self.pause_text, self.pause_rect)
        self.display.blit(self.resume_text, self.resume_rect)
        self.display.blit(self.quit_text, self.quit_rect)

    def update(self):
        self.display = pg.Surface((W,H),pg.SRCALPHA, 32)
        if self.player.dead:
            self.draw_died_menu()
            return
        elif self.world.paused:
            self.draw_pause_menu()
        else:
            self.get_item_hover()
            self.draw_inventory()
            self.draw_pixels()
            self.draw_health()
            self.draw_dialog()
            if self.panel:
                self.panel.update()
            self.mouse_cursor()