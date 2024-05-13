from util.support import *

panels = []

class Panel:
    def __init__(self, name):
        panels.append(self)
        self.name = name
        self.load_func = lambda*_:None
        self.open_func = lambda*_:None
        self.event_func= lambda*_:None
        self.input_func= lambda*_:None
        self.draw_func = lambda*_:None
        self.quit_func = lambda*_:None

    def load(self, overlay):
        self.overlay = overlay
        self.world = overlay.world
        self.player = self.world.player
        self.font, self.fontpx = overlay.font, overlay.fontpx

        self.surface = pg.Surface((256,256))
        self.rect = self.surface.get_rect(center=(W/2,H/2))
        self.name_text = self.font.render(self.name, False, UI['gray'])
        self.name_rect = self.name_text.get_rect(bottomleft=self.rect.topleft+vec2(4,-4))
        self.name_bg = self.name_rect.inflate(8,8)
        self.rects = [self.rect, self.name_bg]

        self.mouse_pos = vec2()
        self.mouse_rel = None
        self.just_open = False

        self.load_func(self)

    def open(self, block):
        self.block = block
        self.just_open = True
        self.open_func(self, block)

    def input(self, k, m, dt):
        if self.just_open: m=(False,*m[1:])
        self.mouse_pos = self.world.mouse_pos
        self.mouse_rel = self.mouse_pos - self.rect.topleft if self.rect.collidepoint(self.mouse_pos) else None
        self.input_func(self, k, m, dt)

    def update(self):
        self.surface.fill(UI['light2'])
        self.display = self.overlay.display
        self.draw_func(self)

        pg.draw.rect(self.display, UI['light1'], self.name_bg)
        self.display.blit(self.name_text, self.name_rect)
        self.display.blit(self.surface, self.rect)

    def event(self, e):
        # Prevent autoclose
        if e.type == pg.MOUSEBUTTONDOWN and e.button == 1 and self.just_open:
            self.just_open = False
            return
        
        self.event_func(self, e)
        if e.type == pg.KEYUP and e.key == K_QUIT:
            self.quit()
        elif e.type == pg.MOUSEBUTTONDOWN and e.button==1:
            if not any(r.collidepoint(self.mouse_pos)for r in self.rects) and not self.overlay.is_item_hover():
                self.quit()
        
    def quit(self):
        self.world.overlay.panel = None
        self.quit_func(self)

    def on_load(self, func): self.load_func = func
    def on_open(self, func): self.open_func = func
    def on_event(self, func):self.event_func= func
    def on_input(self, func):self.input_func= func
    def on_draw(self, func): self.draw_func = func
    def on_quit(self, func): self.quit_func = func


