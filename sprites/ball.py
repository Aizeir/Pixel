from util.support import *
from sprites.sprite import Sprite


class Ball(Sprite):
    def __init__(self, world, type, char, target, groups):
        """ Slimeball class """
        pos = (char.rect.midleft,char.rect.midright)['right'in char.status]
        super().__init__(world, pos, world.graphics['balls'][type], groups)
        self.hitbox = self.rect

        self.type = type
        self.char = char
        self.target = target
        self.spawn_pos = vec2(pos)
        self.direction = (target-self.hitbox.center).normalize()
    
    def update(self,dt):
        # Damage entities
        damaged = False
        
        for sprite in (*self.world.entities,*self.world.blocks):
            if sprite == self.char: continue
            if sprite.rect.collidepoint(self.hitbox.center):
                sprite.damage(self.char, self.hp())
                damaged = True

        # Damage slimeball
        if damaged:
            if self.type==0: self.damage(-1)
            else: self.damage(1)
            return
        # Too far: destroy
        elif self.spawn_pos.distance_to(self.hitbox.center) > SLIMEBALL_RANGE:
            self.damage(-1); return

        # Move
        self.rect.move_ip(self.direction*SLIMEBALL_SPEED*dt)
     