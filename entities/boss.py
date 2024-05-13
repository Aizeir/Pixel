from random import choice
import pygame as pg
from sprites import Entity
from util.support import *
import items

LEFT,RIGHT,UP,DOWN = vec2(-1,0),vec2(1,0),vec2(0,-1),vec2(0,1)
DIRS = [LEFT,RIGHT,UP,DOWN]


class BossColl(pg.sprite.Sprite):
    def __init__(self, pos, boss, groups) -> None:
        super().__init__(groups)
        self.rect = pg.Rect(pos, TILE*2)
        self.hitbox = self.rect
        self.damage = boss.damage
        self.pos = vec2(self.rect.center)


class Boss(Entity):
    def __init__(self, world, pos, trail, groups, health=None):
        
        # Boss images
        self.images = self.import_graphics(world.graphics['boss'][0])
        
        # Data
        data = world.graphics['boss'][1]
        self.notice = data['notice'] * TILESIZE
        self.attack = data['damage']

        # Trail
        self.trail = trail or [UP*i for i in range(1,data['size']+1)]
        self.positions = []
        self.collisions = pg.sprite.Group()

        self.compute_positions()

        # Init
        image = pg.Surface((TILESIZE, TILESIZE*len(self.positions)))
        image.fill(self.images['b'].get_at((0,0)))
        super().__init__(world, pos, image, groups, pg.Rect(0,0,0,0), health)

        # Collisions (apres init)
        self.compute_collisions()

        # Timers
        self.timers['damage'] = Timer(data['cooldown'])
        self.timers['move'] = Timer(data['speed'], self.move).activate()


    def import_graphics(self, anim):
        images = {}

        # Corner
        images |= {
            "tl": anim[1],
            "tr": pg.transform.flip(anim[1], 1,0),
            "bl": pg.transform.flip(anim[1], 0,1),
            "br": pg.transform.flip(anim[1], 1,1),
        }
        # Side
        images |= {
            "t": anim[2],
            "b": pg.transform.flip(anim[2], 0,1),
            "l": pg.transform.rotate(anim[2],90),
            "r": pg.transform.rotate(anim[2],-90),
        }
        # Body
        images["x"] = anim[0]
        # Head
        images |= {
            "htl": anim[3],
            "htr": pg.transform.flip(anim[3], 1,0),
            "hbl": pg.transform.flip(anim[3], 0,1),
            "hbr": pg.transform.flip(anim[3], 1,1),
        }
        
        return images
    

    def compute_positions(self):
        self.positions.clear()

        # Recreate positions list
        for t in self.trail:
            # Do all 4 tiles
            for p in ((-1,-1),(-1,0),(0,-1),(0,0)):
                # Compute draw ralative position
                pos = t + p
                # Add in positions list
                if pos not in self.positions:
                    self.positions.append(pos)
        
    def compute_collisions(self):
        # Clear collisions group
        for s in self.collisions.sprites():
            s.kill()

        # Recreate collisions list
        for t in self.trail:
            pos = self.pos + t*TILESIZE
            BossColl(pos-TILE, self, (self.collisions, self.world.collides, self.world.entities))
    
    """
    def compute_health(self):
        # Compute health (dependeng of old health and positions num)
        max_health = len(self.positions) * TS_2
        self.health = max_health * self.health // self.max_health
        self.max_health = self.health

        self.compute_damage()
    def compute_damage(self):
        # Recompute damages surf
        self.damages = pg.Surface(self.rect.size, pg.SRCALPHA, 32)
        
        amount = self.health * TS_2 // self.max_health
        all_nums = list(range(TS_2))
        for _ in range(amount):
            a = choice(all_nums)
            all_nums.remove(a)

            self.damages.set_at((a%TILESIZE,a//TILESIZE),'black')
    """

    def compute_direction(self, dirs):
        vec = self.world.player.pos - self.pos
        return min(dirs, key=lambda dir: dir.angle_to(vec))
        if vec.magnitude() <= self.notice:
            pass
        else:
            return choice(dirs) 

    def compute_neighbors(self, pos):
        neighbors = 'tblr'
        for c,v in (('l',vec2(-1,0)),('r',vec2(1,0)),('t',vec2(0,-1)),('b',vec2(0,1))):
            if pos+v in self.positions:
                neighbors = neighbors.replace(c, '')

        return neighbors
        

    def move(self):
        self.timers['move'].activate()

        # Find direction
        dirs = DIRS.copy()

        # - remove back direction
        dirs.remove(self.trail[0])

        # - remove direcions that overlaps trail
        for d in dirs.copy():
            # 3 blocking situations: check all
            for b in (2*d, 2*d+d.rotate(90),2*d-d.rotate(90)):
                if b in self.trail:
                    # remove impossible direction
                    dirs.remove(d)
                    break
        
        # - choose among remaining ones 
        if not dirs: return
        dir = self.compute_direction(dirs)

        # Move pos
        self.pos += dir * TILESIZE

        # Update trail
        self.trail.insert(0, vec2())
        self.trail.pop()
        self.trail = [t - dir for t in self.trail]

        # Recompute everything
        self.compute_positions()
        self.compute_collisions()

    def destroy(self):
        for sprite in (*self.world.entities,*self.world.blocks):
            if isinstance(sprite,Boss): continue
            for coll in self.collisions:
                if coll.hitbox.colliderect(sprite.hitbox) and sprite not in self.collisions:
                    sprite.damage(self, self.attack)
                    self.damage()
                    break


    def damage(self, sprite=None, amount=1):
        if self.timers['damage'].active: return DMG_NONE
        self.timers['damage'].activate()
        
        # Instant death
        if amount == -1:
            amount = self.hp()
        
        # Play entity damage sound
        sounds.entity_dmg.play()
        
        # Drop pixels
        dropped_pixels = self.drop_pixels(amount)
        self.world.spawn_pixels(self.rect, dropped_pixels)

        # Died ?
        if self.hp() <= 0:
            sounds.entity_death.play()
        
            self.drops = [items.SLIME] * len(self.trail) * 4
            self.world.break_sprite(self)

            return DMG_DEAD
        else:
            sounds.pixel_dmg.play()
        
        return DMG_HURT
    

    def save(self):
        return {
            "pos":tuple(self.pos),
            "trail":[tuple(t) for t in self.trail],
            "health":self.hp()
        }
    
    @staticmethod
    def load(data):
        trail = [vec2(t) for t in data['trail']]
        return *data['pos'],trail,data['health']

    def draw(self, display, offset):
        for i, pos in enumerate(self.positions):
            # Compute each image and position
            neighbors = self.compute_neighbors(pos)
            image = self.images.get(neighbors,self.images['x'])
            rect = posdraw(self.world, self.pos+pos*TILESIZE)
            
            # Head
            if i <= 3 and len(neighbors) == 2:
                image = self.images['h'+neighbors]

            # Draw
            display.blit(image, rect) 

            # Damaged pixels
            if self.damages and (i+1)*TILESIZE<=self.damages.get_height():
                dmgs = self.damages.subsurface((0,i*TILESIZE,TILESIZE,TILESIZE))
                display.blit(dmgs, rect)

    def update(self, dt):
        self.destroy()
        self.animate(dt)
        self.update_timers()