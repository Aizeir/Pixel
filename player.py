import math
import pygame as pg
from sprites import Character
from util.support import *


class Player(Character):
    def __init__(self, pos, groups, world, new):
        super().__init__(pos, "player", groups, world)
        # Inventory
        self.shift_press = False

        # Stats
        self.pixels = 0
        self.shiny_pixels = [0]*3

        # pixit list
        self.pixits = []

        # Is dead
        self.dead = False

        # Interact
        self.interact_hover = None
        self.timers['interact'] = Timer(500)

        # Combat
        self.timers['combat'] = Timer(COMBAT_COOLDOWN)
        
        # Footstep
        self.timers['footstep'] = Timer(200)

    def input(self, keys, mouse, dt):
        # Some input data
        self.direction = vec2()
        self.shift_press = keys[K_TOGGLE_DROP]

        if self.health == 0: return

        # Movement
        if iskeys(keys,K_UP):
            self.direction.y -= 1
            self.status = self.status.split("_")[0]
        elif iskeys(keys,K_DOWN):
            self.direction.y += 1
            self.status = self.status.split("_")[0]

        if iskeys(keys,K_LEFT):
            self.direction.x -= 1
            self.status = "left"
        elif iskeys(keys,K_RIGHT):
            self.direction.x += 1
            self.status = "right"

        # Footstep
        if self.direction and not self.timers['footstep'].active:
            sounds.footstep.play()
            self.timers['footstep'].activate()

    def event(self, e):
        if e.type == pg.KEYDOWN:
            # Drop item
            if e.key == K_DROP:
                self.drop_item(self.rect.midbottom+vec2(0,TILESIZE/2), self.shift_press)
            # Use item
            elif e.key == K_USE_ITEM:
                self.use_item()

        elif e.type == pg.MOUSEBUTTONDOWN and e.button in (1,2) and not self.world.overlay.is_item_hover():
            # INTERACT
            if self.interact_hover:
                self.open_interact(self.interact_hover)
            
            # USE ITEM
            elif not (self.world.overlay.dialog_rect and (self.world.overlay.dialog_rect.collidepoint(self.world.mouse_pos))):
                # Rotate player
                vec = self.world.mouse_pos - vec2(W/2,H/2)
                status_x = abs(vec.x)>=abs(vec.y)
                if status_x and vec.x<0: self.status = 'left'
                elif status_x and vec.x>0: self.status = 'right'
                elif not status_x and vec.y<0: self.status = 'up'
                elif not status_x and vec.y>0: self.status = 'down'
                # Use item
                self.use_item()
   
    def update_item(self):
        self.world.placement = None
        super().update_item()

    def die(self):
        if self.dead: return
        
        super().die()
        self.dead = True
        self.pixels -= int(math.sqrt(self.pixels))
        if self.world.overlay.panel:
            self.world.overlay.panel.quit()

    def respawn(self):
        """ Respawn player """
        self.dead = False
        self.health = self.data["health"]

        self.set_position(self.spawn_pos)

        self.status = "right_idle"
        self.frame_idx = 0   

        self.inventory.selected_idx = 0

        self.reset_timers()
  
    def check_interact(self):
        self.interact_hover = None

        for obj in self.world.interacts:
            if obj.rect.collidepoint(self.world.mouse_world_pos) and (not self.interact_hover or obj.rect.y > self.interact_hover.rect.y):
                self.interact_hover = obj
    
    def open_interact(self, interact):
        if not self.timers['interact'].active:
            self.timers['interact'].activate()
            
            res = interact.interact(self)
            
            if res:
                sounds.machine.play()

    def damage(self, sprite, damage):
        res = super().damage(sprite, damage)
        if res == DMG_HURT:
            # Combat mode (pixits)
            self.timers['combat'].activate()
            self.timers['combat'].sprite = sprite
            # Pixits target enemy 
            for pxt in self.pixits:
                pxt.target = sprite
            
            # Rotate player
            delta_x = sprite.pos.x - self.pos.x
            if delta_x<0:   self.status = 'left'
            elif delta_x>0: self.status = 'right'
        return res
    
    def save(self):
        return super().save() | {
            "pixels": self.pixels,
            "shiny_pixels": self.shiny_pixels,
        }

    def load(self, data):
        super().load(data)
        self.pixels = data['pixels']
        self.shiny_pixels = data['shiny_pixels']
        self.dead = self.health == 0

    def update(self, dt):
        super().update(dt)
        if self.health == 0: return
        self.check_interact()