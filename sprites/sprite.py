import json
from math import sin
from perlin_noise import PerlinNoise
from random import choice, randint, shuffle
import pygame as pg
from util.support import *
import items, blocks

# HEALTH: None(full health), 0(unbreakable), +(health), NO NEGATIVE

class Sprite(pg.sprite.Sprite):
    def __init__(self, world, pos, anim, groups, hitbox=None, status=None, health=None, drops=()):
        super().__init__(groups)
        self.world = world

        # Animation
        self.status = status
        self.animation = anim
        self.animated = isinstance(anim, dict)
        self.frame_idx = 0 if self.animated else -1
        self.image = anim[status][0] if self.animated else anim
        
        # Rect
        self.rect = self.image.get_rect(topleft=pos)
        self.hitbox = hitbox.move(self.rect.topleft) if hitbox else pg.Rect(self.rect.midleft, (self.rect.w, self.rect.h/2))

        # Stats
        self.drops = drops
        self.unbreakable = health == 0

        # Pixels
        self.pixel_list = get_pixels(self.world, self.image)
        self.damages = pg.Surface(self.rect.size,pg.SRCALPHA,32)
        
        # delete normally used pixels
        if health: self.drop_pixels(self.hp()-health)
        
    def hp(self):
        return len(self.pixel_list) * (not self.unbreakable)

    def damage(self, sprite=None, amount=1):
        """ Damage sprite. """
        # Check if not unbreakable (health==0 is unbreakable)
        if self.hp() == 0: return DMG_NONE
        
        # Instant death
        if amount == -1:
            amount = self.hp()
        
        # Drop pixels
        dropped_pixels = self.drop_pixels(amount)
        self.world.spawn_pixels(self.rect, dropped_pixels)

        # Died ?
        if self.hp() == 0:
            self.world.break_sprite(self)
            return DMG_DEAD
        
        return DMG_HURT
        
    def drop_pixels(self, amount):
        """ Drop and return pixels from the sprite. """
        # remove dropped pixels
        dropped_pixels = self.pixel_list[:amount]
        self.pixel_list = self.pixel_list[amount:]

        # Damaged (black) pixels
        for px in dropped_pixels:
            rect = (*px[0:2], self.world.pixel_size, self.world.pixel_size)
            pg.draw.rect(self.damages, (0,0,0), rect)
        
        return dropped_pixels
    
    def drop_loot(self):
        """ Drop loot. """
        for item, amount in self.drops:
            self.world.spawn_item(self.hitbox.center, item, amount)

    def animate(self, dt):
        if not self.animated: return
        if self.status not in self.animation: return
        
        self.frame_idx += ANIM_SPEED * dt
        self.frame_idx %= len(self.animation[self.status])
        self.image = self.animation[self.status][int(self.frame_idx)]
        
    def update_damages(self):
        return
        self.damages.fill('white',           special_flags=pg.BLEND_RGB_ADD)
        self.damages.blit(self.image, (0,0), special_flags=pg.BLEND_RGBA_MULT)

    def draw(self, display, offset):
        off_rect = posdraw(self.world,self.rect)
        display.blit(self.image, off_rect)
        
        if self.damages:
            display.blit(self.damages, off_rect)

    def update(self, dt):
        self.animate(dt)
