import pygame as pg
from math import sin

from util.support import *
from entities.entity import Entity
from items import items


class Monster(Entity):
    def __init__(self, world, name, pos, variant, groups, health=None):
        self.player = world.player
        self.data = world.graphics['monsters'][name]['data']
        anim = self.import_graphics(world.graphics['monsters'][name]['tileset'], variant)
        super().__init__(world, pos, anim, groups, hitbox_8(self.data['hitbox']), health)

        # data
        self.name = name
        self.variant = variant
        self.speed = self.data['speed']
        self.attack = self.data['damage']
        self.drops = self.get_drops()

        # timers
        self.timers['attack'] = Timer(self.data['cooldown'])
        self.timers['damage'] = Timer(DAMAGE_COOLDOWN)
        self.timers['notice'] = Timer(600)

    def import_graphics(self, image, variant):
        y_idx = self.data["variants"].index(variant) * self.data['anim']["length"]
        right = lambda x: [image[y_idx+i] for i in self.data['anim'][x]]
        left = lambda x: [pg.transform.flip(i,1,0) for i in right(x)]
        
        return {
            "left_move":   left ('move'),
            "right_move":  right('move'),
            "left_attack": left ('attk'),
            "right_attack":right('attk'),
            "left_idle":   left ('idle'),
            "right_idle":  right('idle'),
        }

    def get_drops(self):
        drops = []
        for name, amount in self.data['drops'].items():
            drops.append((items[name], amount))
        return drops

    def get_distance(self, entity):
        return (entity.pos-self.pos).magnitude()
    def get_direction(self, entity):
        vec = entity.pos-self.pos
        return vec.normalize() if vec.magnitude() > 0 else vec2()

    def get_status(self):
        # Player dead
        if self.player.dead:
            self.set_status('idle')
            return

        distance = self.get_distance(self.player)

        # Move
        if self.direction.x < 0:
            self.status = "left_idle"
        elif self.direction.x>0:
            self.status = "right_idle"
        
        # Attack
        if distance <= self.data['range']*TILESIZE and not self.timers['attack'].active:
            self.timers['attack'].activate()
            self.set_status('attack')
        # Move
        elif self.data['range']*TILESIZE < distance <= self.data['notice']*TILESIZE:
            if 'idle' in self.status:
                self.timers['notice'].activate()
            self.set_status('move')
        # Idle
        else:
            self.set_status('idle')

    def actions(self):
        if 'attack' in self.status:
            self.player.damage(self, self.attack)
        elif 'move' in self.status and not self.timers['attack'].active:
            self.direction = self.get_direction(self.player)
        else:
            self.direction = vec2()
    
    def animate(self, dt):
        super().animate(dt)

        if self.timers['damage'].active:
            value = sin(pg.time.get_ticks())
            alpha = 255 if value>0 else 0
            self.image.set_alpha(alpha)
        else:
            self.image.set_alpha(255)

    def damage(self, sprite, damage):
        if self.timers['damage'].active: return DMG_NONE
        self.timers['damage'].activate()
        
        res = super().damage(sprite, damage)
        sounds.entity_dmg.play()
        
        if res == DMG_DEAD:
            sounds.entity_death.play()
        return res
    
    def hit_reaction(self, dt):
        if self.timers['damage'].active:
            self.hitbox.center -= self.direction * 300 * dt
            self.rect.center = self.hitbox.center - self.hitbox_offset
            self.pos = vec2(self.hitbox.center)
            
    def set_status(self, status):
        if status not in self.status: self.frame_idx = 0
        self.status = self.status.split("_")[0]+"_"+status

    def save(self):
        
        x = max(0, min(self.rect.x+MS/2, MS-self.rect.w))
        y = max(0, min(self.rect.y+MS/2, MS-self.rect.h))
        c = nl_to_chars((x,MS),(y,MS),(self.hp(),L_HP))
        return f"{c} {self.name} {self.variant}"

    @staticmethod
    def load(c, n,v):
        nl = chars_to_nums(c, MS,MS,L_HP)
        return *nl, n, v

    def update(self, dt):
        super().update(dt)
        self.actions()
        self.hit_reaction(dt)