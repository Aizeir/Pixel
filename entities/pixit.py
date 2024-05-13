from math import sin
from random import choice, randint
import pygame as pg
from sprites import Entity
from util.support import *
import items

class Pixit(Entity):
    def __init__(self, pos, health, groups, world):
        anim = self.import_graphics(world.graphics['pixit'][0])
        self.data = world.graphics['pixit'][1]
        self.lost_pixels = []
        
        super().__init__(world, pos, anim, groups, hitbox_8(self.data['hitbox']), health)

        self.player = world.player

        self.speed = self.data['speed']
        self.attack = self.data['damage']
        self.max_health = self.data['health']
        
        self.fruit = choice((items.APPLE,items.BERRIES,items.MUSHROOM))
        self.tamed = False

        self.target = None
        self.following = None

        self.slimeballs = 0

        self.timers['move'] = Timer(0, self.wander).activate()
        self.timers['attack'] = Timer(self.data['cooldown'])
        self.timers['damage'] = Timer(DAMAGE_COOLDOWN)

    def import_graphics(self, img):
        size = (64, 64)

        def s(y,*X):
            ls = []
            for x in X:
                try: ls.append(img.subsurface((x*size[0], y*size[1], *size)))
                except: ls.append(pg.Surface(size))
            return ls

        anim = {
            "right_idle": s(0, 0,1),
            "right": s(1, 0,1,2,3),
            "right_pickup": s(2, 2),
            "right_damage": s(2, 0),
            "right_attack": s(2, 1),
            "right_launch": s(2, 1),
        }; return anim | {
            s.replace('right','left'): flip_frames(a, 1,0) for s,a in anim.items()
        }
    
    def drop_pixels(self, amount):
        pixels = super().drop_pixels(amount)
        self.lost_pixels.extend(pixels)
        return pixels
    
    def heal(self, amount):
        # Transfer pixels
        pixels = self.lost_pixels[:amount]
        self.pixel_list.extend(pixels)
        self.lost_pixels = self.lost_pixels[amount:]
        # Update damages
        for px in pixels:
            pg.draw.rect(self.damages, (0,0,0,0),(px[0:2],(self.world.pixel_size,self.world.pixel_size)))
    
    def interact(self, plr):
        item = plr.inventory.item()
        if item == self.fruit:
            # Remove fruit from inventory
            plr.inventory.remove_slot()

            # Tame pixit
            if not self.tamed:
                self.tamed = True
                self.target = None
                self.player.pixits.append(self)
                return True
            
            # Make pixit eat fruit
            item.on_use(self.world, self)

            # Eat sound
            sounds.food.play()

        # Add slimeball to pixit
        elif item == items.SLIME and self.slimeballs<MAX_SLIMEBALLS:
            plr.inventory.remove_slot()
            self.slimeballs += 1
            sounds.item.play()
            
        # Show "pixit is ..."
        self.world.overlay.set_dialog({"text":f"Your pixit{f' ({self.slimeballs} slimeballs)'if self.slimeballs else''} is {choice(('fine','bored','happy'))}","exit":True})
        
    def wander(self):
        if self.following or self.timers['attack'].active: return
        self.timers['move'].duration = randint(1,5)*1000
        self.timers['move'].activate()

        # Direction
        if randint(0,1000)==0:
            self.direction = vec2()
        else:
            self.direction.x = choice((-1,1))*randint(0,1)
            self.direction.y = choice((-1,1))*(not self.direction.x)

        # Break object
        if randint(0,1):
            for obj in self.world.blocks:
                if self.pos.distance_to(obj.pos) <= self.data['range']:
                    obj.damage(self, 1)
                    break

    def get_distance(self, entity):
        return (entity.pos-self.pos).magnitude()
    def get_direction(self, entity):
        vec = entity.pos-self.pos
        return vec.normalize() if vec.magnitude() > 0 else vec2()

    def get_status(self):
        # Player in danger
        if self.tamed and self.player.timers['combat'].active:
            self.target = self.player.timers['combat'].sprite

        # Move
        if self.direction.x:
            self.status = ("left","right")[self.direction.x>0]
        
        # variables
        target_dist = self.get_distance(self.target) if self.target else None
        can_attack = self.target and not self.timers['attack'].active
        self.following = None
        
        # Launch slimeball
        if can_attack and self.slimeballs and target_dist <= SLIMEBALL_RANGE:
            self.timers['attack'].activate()
            self.set_status('launch')

        # Attack target
        elif can_attack and target_dist <= self.data['range']*TILESIZE:
            self.timers['attack'].activate()
            self.set_status('attack')

        # Move (target)
        elif self.target and self.data['range']*TILESIZE < target_dist <= self.data['notice']*TILESIZE:
            self.following = self.target

        # Move (follow)
        elif self.tamed:
            self.following = self.player

        # Idle
        else:
            self.set_status('idle')

    def actions(self):
        if 'launch' in self.status:
            self.slimeballs -= 1
            self.world.launch_ball(0, self, self.target)
        elif 'attack' in self.status:
            self.target.damage(self, self.attack)
        elif self.following:
            self.direction = self.get_direction(self.following)
    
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
        
        sounds.entity_dmg.play()
        res = super().damage(sprite, damage)
        
        self.target = sprite
        if self.tamed and sprite == self.player:
            self.tamed = False
            self.player.pixits.remove(self)

        if res == DMG_DEAD:
            sounds.entity_death.play()

        return res
    
    def hit_reaction(self, dt):
        if self.timers['damage'].active:
            self.hitbox.center -= self.direction * 300 * dt
            self.rect.center = self.hitbox.center - self.hitbox_offset
            self.pos = vec2(self.hitbox.center)
            
    def set_status(self, status):
        if status not in self.status:
            self.frame_idx = 0
        self.status = self.status.split("_")[0]+"_"+status

    def clear_target(self):
        if not self.target: return
        if not self.target.alive() or (self.target==self.player and self.player.dead):
            self.target = None

    def save(self):
        x = max(0, min(self.rect.x+MS/2, MS-self.rect.w))
        y = max(0, min(self.rect.y+MS/2, MS-self.rect.h))
        c = nl_to_chars(
            (x,MS),(y,MS),
            (self.hp(),L_HP),
            (self.fruit.idx, L_IDX),
            (self.tamed, 2),
            (self.slimeballs, MAX_SLIMEBALLS)
        )
        return f"{c}"

    @staticmethod
    def load_data(c):
        nl = chars_to_nums(c,
            MS,MS,
            L_HP,
            L_IDX,
            2,
            MAX_SLIMEBALLS
        )
        return nl
    
    def load(self, data):
        self.fruit = items.items_vals[data[3]]
        self.tamed = data[4]
        self.slimeballs = data[5]

        if self.tamed:
            self.player.pixits.append(self)

    def draw_item(self, display, offset):
        item = None
        if not self.tamed and self.pos.distance_to(self.world.player.pos) <= self.data['notice']*TILESIZE:
            item = self.fruit
        elif self.tamed and self.slimeballs==0 and self.player.inventory.has(items.SLIME):
            item = items.SLIME
        if not item: return

        image = self.world.graphics['items_icons'][item.idx]
        rect = image.get_rect(midbottom=self.rect.midtop)
        bg = rect.inflate(4,4)
        pg.draw.rect(display, UI['white'], rectdraw(self.world,bg), 0, 4)
        display.blit(image, posdraw(self.world,rect))

    def draw(self, display, offset):
        super().draw(display,offset)
        self.draw_item(display, offset)

    def update(self, dt):
        super().update(dt)
        self.actions()
        self.hit_reaction(dt)
        self.clear_target()