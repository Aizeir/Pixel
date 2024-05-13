from random import choice
import pygame as pg, json
from preview import Preview

from util.support import *


class Mainmenu:
    def __init__(self, game):
        self.game = game
        self.display = game.screen
        self.font, self.fontbig, self.fontpx = game.fonts
        self.W, self.H, self.size = W, H, vec2(W,H)
        self.mouse_pos = pg.mouse.get_pos()
        self.music = lambda idx: 0

        self.menu = "title"
        self.transition = Timer(2000, self.fadeoff).activate()
        self.fade_color = None

        # TITLE SCREEN
        self.pixelate_img  = scaleimg(load("assets/pixelate.png"),2)
        self.pixelate_logo = (self.pixelate_img, self.pixelate_img.get_rect(
            center=(W/2,H*.3)))
        self.title_play = textr("click to continue", self.fontbig, UI['light1'],
            center=(W/2,H*.6))
        self.title_quit = textr("ESC to quit", self.fontbig, UI['light1'],
            center=(W/2,H*.7))
        
        self.title_preview = Preview(self)
     
        # WORLD SCREEN
        self.world_text = self.fontbig.render("All worlds", False, UI['white'])
        self.world_rect = self.world_text.get_rect(center=(W/2,H/5))
        
        self.world_info_text = self.fontbig.render("(LMB to play | RMB to delete)", False, UI['light1'])
        self.world_confirm_text = textr("[delete] RMB to confirm", self.fontbig, UI['light1'],
            center=(W/2,H*.8))
        self.world_info_rect = self.world_info_text.get_rect(center=(W/2,H*.8))

        self.world_button_new = self.fontbig.render("NEW WORLD", False, UI['white'])
        self.world_button_new_rect = self.world_button_new.get_rect(center=(W/2,H*.9))
        self.world_button_new_bg = self.world_button_new_rect.inflate((16,16))
        
        self.world_confirm = False
        
        # NEW WORLD SCREEN
        self.new_text = self.fontbig.render("New world", False, UI['white'])
        self.new_rect = self.new_text.get_rect(center=(W/2,H*.2))
        
        self.new_input_active = False
        self.new_input_text = ""
        self.new_input = self.fontbig.render(self.new_input_text, False, UI['white'])
        self.new_input_rect = pg.Rect(W*.3, H*.4, W*.4, 24)
        self.new_input_bg = self.new_input_rect.inflate((16,16))

        self.new_quit_text = self.fontbig.render("(esc to quit)", False, UI['light1'])
        self.new_quit_rect = self.new_quit_text.get_rect(center=(W/2,H*.8))
      
        self.new_button = self.fontbig.render("CREATE", False, UI['white'])
        self.new_button_rect = self.new_button.get_rect(center=(W/2,H*.9))
        self.new_button_bg = self.new_button_rect.inflate((16,16))
        
        # LOADING
        self.load_text = self.fontbig.render("Loading...", False, UI['white'])
        self.load_rect = self.load_text.get_rect(center=(W//2, H//2))

        # ESCAPE
        self.escape_text = textr("- End your journey now ? -", self.fontbig, UI['light2'],
            center=(W/2, H*.5))
        self.escape_play = textr("ESC to continue", self.fontbig, UI['light3'],
            center=(W/2, H*.6))
        self.escape_quit = textr("click to quit", self.fontbig, UI['light3'],
            center=(W/2, H*.7))
        self.escape_timer = Timer(5000)

        # END
        texts = """
All that energy was used to form a
breach to the system through a new node.

You escaped.

You are now resting in your formal game.
You can always go back to Pixelate
and see back your little world


Congratuations

click to continue
"""
        texts = texts.split('\n')
        colors = tuple(s+str(n)for n in (1,2,3)for s in ('light','dark'))
        self.end_tale = [textr(t,self.fontpx,(UI[colors[i%6]]if i!=-1 else []),
            center=(W/2,i*(FONT*4))) for i,t in enumerate(texts)]
        
        self.end_timer = Timer(len(texts)*2000)

        # WORLD DATA
        self.worlds = {}
        self.worlds_draw = {}
        self.load_worlds()
        self.update_worlds_draw()
        pg.mouse.set_cursor(pg.cursors.arrow)

    def open(self):
        self.load_worlds()
        self.menu = "world"
        pg.mouse.set_cursor(pg.cursors.arrow)
        
    def load_worlds(self):
        with open("assets/data.json") as file:
            for data in json.load(file):
                name = data['name']
                self.worlds[name] = data

    def new_world(self):
        self.save_world(self.new_input_text, {
            "name": self.new_input_text,
            "color": choice(tuple(COLORS.values())),
            "stages": [[0, 0, 0]],
            "seed": None,
            "escaped": False,
        })
        self.update_worlds_draw()

    def open_world(self, name, upgrade=False):
        self.menu = "loading"
        self.game.load_world(name, self.worlds[name], self.worlds_draw[name][2], upgrade)

    def save_world(self, name=None, data=None):
        if name: self.worlds[name] = data
        with open("assets/data.json", 'w', encoding="utf-8") as file:
            json.dump(list(self.worlds.values()), file)
    
    def delete_world(self, name):
        del self.worlds[name]
        self.save_world()
        self.update_worlds_draw()
        self.game.world = None

    def escape(self):
        self.escape_timer.activate()
        self.menu = "escape"
    
    def fade(self, c): self.fade_color = c
    def fadeoff(self): self.fade_color = None

    def input(self, dt):
        self.mouse_pos = vec2(pg.mouse.get_pos())
        self.mouse_pos.x *= W/self.W
        self.mouse_pos.y *= H/self.H

    def event(self, e):
        if self.transition.active: return
        E_QUIT = (e.type == pg.KEYDOWN and e.key == K_QUIT)
        E_MBD = (e.type == pg.MOUSEBUTTONDOWN and e.button==1)
        E_CLICK = E_MBD or (e.type == pg.KEYDOWN and e.key == K_CONTINUE)

        if self.menu == "title":
            if E_CLICK:
                self.menu = "world"

        elif self.menu == 'world':
            if e.type == pg.MOUSEBUTTONDOWN:
                if e.button==1 and self.new_button_bg.collidepoint(self.mouse_pos):
                    # Create world
                    self.menu = "new"
                    self.world_confirm = False
                else:
                    # Open/Delete world
                    for name, data in self.worlds_draw.items():
                        if data[1].collidepoint(self.mouse_pos):
                            if e.button == 1 and not self.world_confirm:
                                self.open_world(name)
                                self.world_confirm = False
                            elif e.button == 3:
                                if self.world_confirm:
                                    self.delete_world(name)
                                self.world_confirm = not self.world_confirm
                            break
                    else:
                        self.world_confirm = False

        elif self.menu == 'new':
            # Create world
            if E_MBD and self.new_button_bg.collidepoint(self.mouse_pos) and self.new_input_text:
                while self.new_input_text in self.worlds:
                    self.new_input_text += "1"
                self.new_world()
                self.new_input_text = ""
                self.new_input = self.fontbig.render(self.new_input_text, False, UI['white'])
                self.menu = 'world'
            # Cancel menu (+deselect input)
            elif E_QUIT:
                if self.new_input_active:
                    self.new_input_active = False
                else:
                    self.new_input_text = ""
                    self.new_input = self.fontbig.render(self.new_input_text, False, UI['white'])
                    self.menu = 'world'
            # Input select
            if (E_MBD and self.new_input_rect.collidepoint(self.mouse_pos))\
            or (e.type == pg.KEYDOWN and e.key == pg.K_RETURN):
                self.new_input_active = not self.new_input_active
            # Input write
            elif self.new_input_active:
                if e.type == pg.TEXTINPUT:
                    input = self.fontbig.render(self.new_input_text+e.text, False, UI['white'])
                    if input.get_width() <= self.new_input_rect.w:
                        self.new_input_text += e.text
                        self.new_input = input
                    
                if e.type == pg.KEYDOWN and e.key == pg.K_BACKSPACE and self.new_input_text:
                    self.new_input_text = self.new_input_text[:-1]
                    self.new_input = self.fontbig.render(self.new_input_text, False, UI['white'])
        
        elif self.menu == "escape":
            if E_QUIT:
                self.escape_timer.deactivate()
                self.game.toggle("world")
            elif E_CLICK:
                self.menu = "end"
                self.end_timer.activate()

        elif self.menu == "end":
            if E_QUIT or E_CLICK:
                self.game.world.escaped = True
                self.game.world.quit()

    def draw_title_screen(self):
        self.title_preview.update()
        self.display.blit(*self.pixelate_logo)
        self.display.blit(*self.title_play)
        self.display.blit(*self.title_quit)

    def draw_world_screen(self):
        # text
        self.display.blit(self.world_text, self.world_rect)

        # worlds
        col_size = 32
        for text, rect, color in self.worlds_draw.values():
            col_rect = (W/3-col_size*1.5, rect.centery-col_size/2, col_size, col_size)
            pg.draw.rect(self.display, color, col_rect, 8)
            self.display.blit(text, rect)

        # text
        if self.world_confirm:
            self.display.blit(*self.world_confirm_text)
        else:
            self.display.blit(self.world_info_text, self.world_info_rect)

        # button
        pg.draw.rect(self.display, UI['light3'], self.world_button_new_bg)
        self.display.blit(self.world_button_new, self.world_button_new_rect)
    
    def update_worlds_draw(self):
        self.worlds_draw.clear()
        for name, data in self.worlds.items():
            text = self.fontbig.render(name, False, UI['light1'])
            rect = text.get_rect(topleft=(W/3, H/3+len(self.worlds_draw)*32))
            self.worlds_draw[name] = (text, rect, data['color'])

    def draw_new_screen(self):
        # text
        self.display.blit(self.new_text, self.new_rect)
        
        # input
        pg.draw.rect(self.display, UI['dark1' if self.new_input_active else 'gray'], self.new_input_bg)
        pg.draw.rect(self.display, UI['light3'], self.new_input_bg, 8)
        self.display.blit(self.new_input, self.new_input_rect)

        # quit
        self.display.blit(self.new_quit_text, self.new_quit_rect)

        # button
        pg.draw.rect(self.display, UI['light3'], self.new_button_bg)
        self.display.blit(self.new_button, self.new_button_rect)

    def draw_loading_screen(self):
        self.display.blit(self.load_text, self.load_rect)

    def draw_escape_screen(self):
        percent = self.escape_timer.percent()
        self.escape_play[0].set_alpha(percent*255)
        self.escape_quit[0].set_alpha(percent*255)
        self.display.blit(*self.pixelate_logo)
        self.display.blit(*self.escape_text)
        self.display.blit(*self.escape_play)
        self.display.blit(*self.escape_quit)

    def draw_end_screen(self):
        bottom = self.end_tale[-1][1].bottom
        x = self.end_timer.percent()
        
        for text, rect in self.end_tale:
            rect = rect.move(0,H-x*bottom-H*.25)
            alpha = 1-abs(rect.y-H/2)/(H/2)
            text.set_alpha(alpha*255)
            self.display.blit(text, rect)

    def run(self, dt):
        self.input(dt)

        self.escape_timer.update()
        self.transition.update()
        self.display.fill(UI['gray'])

        match self.menu:
            case 'title': self.draw_title_screen()
            case 'world': self.draw_world_screen()
            case 'loading': self.draw_loading_screen()
            case 'new': self.draw_new_screen()
            case 'escape': self.draw_escape_screen()
            case 'end': self.draw_end_screen()

        render(self.display, self.game.mainmenu_render,
            transition = self.transition.percent(),
            res=self.display.get_size(),
            title=self.menu=="title"
        )
