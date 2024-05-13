from random import choice, randint
import pygame as pg
from inventory import Inventory
from sprites import Entity
from util.support import *
from panel.trade import *
from util.colors import CHAR_COLORS


def get_trade(x, locked=1):
    v, V = TRADES[x-1]
    big = choice([item for item,val in VALUES.items() if v<=val<=V])
    big_amt = randint(1,4)
    small = choice([item for item,val in VALUES.items() if val<=VALUES[big] and item!=big])
    small_amt = int(VALUES[big]*big_amt/VALUES[small])

    return (choice((
        [big,big_amt,small,small_amt,locked],
        [small,small_amt,big,big_amt,locked]
    )))


class Character(Entity):
    def __init__(self, pos, name, groups, world):
        self.world = world
        self.default = name in CHAR_COLORS
        # default char
        if name not in world.graphics['characters']:
            data = world.graphics['characters']['default']
            img = data['tileset'].copy()
            pg.transform.threshold(img, data['tileset'],(255,255,255),(0,0,0),pg.Color(name if self.default else choice(CHAR_COLORS)), 1,None,1)
            anim = self.import_graphics(img)
        # custom char
        else:
            data = world.graphics['characters'][name]
            anim = self.import_graphics(data['tileset'])
        
        hitbox = hitbox_8(data['data']['hitbox'])
        super().__init__(world, pos, anim, groups, hitbox)

        # General
        self.name = name
        self.spawn_pos = pos
        
        # Inventory
        self.inventory = Inventory(6, 2, lambda *a: self.world.spawn_item(self.rect.midbottom+vec2(-ITEM_SIZE/2,TILESIZE-ITEM_SIZE/2), *a))
        self.timers['item'] = Timer(0)

        # Password
        self.password = randint(1000,9999)

        # Trades
        self.trades = [get_trade(x,x>2)for x in range(1,5)]
        self.quest = (choice(NATURAL), randint(3,10))

        # Stats
        self.data = data['data']
        self.speed = self.data['speed']
        self.dialog = self.data.get("dialog")
        self.friend = 1
        
        # Health
        self.max_health = self.data['health']
        self.health = self.max_health
        self.timers['damage'] = Timer(DAMAGE_COOLDOWN)

    def import_graphics(self, image):
        size = vec2(24, 24) * 4

        def s(y,*X):
            ls = []
            for x in X:
                try: ls.append(image.subsurface((x*size.x, y*size.y, *size)))
                except: ls.append(pg.Surface(size))
            return ls

        anim = {
            "right_idle": s(0, 0,1),
            "right": s(1, 0,1,2,3),
            "right_pickup": s(3, 0,1,2,3),
            "right_damage": s(2, 0,1),
            "right_dead": s(2, 2,3,4,5),
        }; return anim | {
            "left_idle": flip_frames(anim['right_idle'], 1,0),
            "left": flip_frames(anim['right'], 1,0),
            "left_pickup": flip_frames(anim['right_pickup'], 1,0),
            "left_damage": flip_frames(anim['right_damage'], 1,0),
            "left_dead": flip_frames(anim['right_dead'], 1,0),
        }

    def get_status(self):
        super().get_status()
        
        if self.timers['damage'].active:
            self.status = self.status.split("_")[0]+"_damage"
        if self.health == 0:
            self.status = self.status.split("_")[0]+"_dead"
 
    def animate(self, dt):
        if not self.animated: return
        if self.status not in self.animation: return
        
        # Increase frame index
        self.frame_idx += ANIM_SPEED * dt

        # End of dead anim
        if self.health == 0 and self.frame_idx >= len(self.animation[self.status]):
            self.die()
            return
        
        # Loop frame idx
        self.frame_idx %= len(self.animation[self.status])
        
        # Update rect
        self.image = self.animation[self.status][int(self.frame_idx)]
        self.rect = self.image.get_rect(center=self.pos-self.hitbox_offset)

    def interact(self, plr):
        match self.friend:
            case 0: self.world.overlay.set_dialog(
                {'char':self.name,'text':"Go out.", "exit":1, "trigger":self.use_item()}
            )
            case 1: self.world.overlay.set_dialog(
                {'char':self.name,'text':"Hello, fellow.",'exit':1},
                {'char':self.name,'text':"LMB to trade\nRMB to talk", 'trigger':[self.trade,None],'exit':1},
                {'char':"You"    ,'text':"Who are you ?"},
            *({'char':self.name}|d for d in self.dialog[0]),
                {'char':self.name,'text':"And you ?"},
                {'char':"You"    ,'text':"I'm a lost wanderer searching for peace and rest.",'trigger':self.upfriend},
            )
            case 2: self.world.overlay.set_dialog(
                {'char':self.name,'text':"Hi friend !",'exit':1},
                {'char':self.name,'text':"LMB to trade\nRMB to talk", 'trigger':[self.trade,None],'exit':1},
              *({'char':self.name,'text':d}for d in self.dialog[1][:-2]),
                {'char':self.name,'text':self.dialog[1][-2]\
                    .replace("x",   str(self.quest[1]))\
                    .replace("item",self.quest[0].name.lower()
                )},
                {'char':self.name,'text':self.dialog[1][-1], 'trigger':self.check_quest},
            )
            case 3: self.world.overlay.set_dialog(
                {'char':self.name,'text':"LMB to trade\nRMB to talk", 'trigger':[self.trade,None],'exit':1},
              *({'char':self.name,'text':d}for d in self.dialog[2][0]),
                {'text':"LMB to continue talking\nRMB to stop",'trigger':[None,[
                    {'char':"You",'text':"Uh, I'm pretty busy right now, I have to go..."},
                    {'char':self.name,'text':"...",'trigger':False}
                ]]},
                *({'char':self.name,'text':d}for d in self.dialog[2][1]),
            )
            case 4: self.world.overlay.set_dialog(
                {'char':self.name,'text':"LMB to trade\nRMB to talk", 'trigger':[self.trade,None],'exit':1},
                {'char':self.name,'text':"Need help ?\nLMB to talk\nRMB to ask for password", 'trigger':[
                    [
                        {'text':"(having a random discussion...)"},
                    ],
                    [
                        {'char':'You','text':"Please, I need to use the laptop but my home is far away."},
                        {'char':'You','text':"Can I use yours ?"},
                        {'char':self.name,'text':f"Sure ! Password is {self.password}"},
                        {'char':'You','text':"Thank you !"},
                    ]
                ]},
            )
        return True
        
    def trade(self):
        self.world.overlay.set_panel(TRADE, self)
        return 0

    def upfriend(self):
        self.friend += 1
        if self.friend == 3:
            self.trades[2][4] = 0
        elif self.friend == 4 and self.default:
            self.trades[3][4] = 0

    def check_quest(self):
        if self.world.player.inventory.has(*self.quest):
            return [{'text':f"Give your {self.quest[1]} {self.quest[0].name.lower()} ?\n(yes) LMB / RMB (no)",
                    'trigger':[self.complete_quest,None]}]
    
    def complete_quest(self):
        self.world.player.inventory.remove_item(*self.quest)
        self.upfriend()
        return [{'text':"Thank you very much !", 'trigger':False}]

    def grab_pixels(self):
        for sprite in self.world.pixels:
            for px in sprite.pixels:
                if self.rect.collidepoint(px[:2]):
                    res = sprite.collect(self, px, self==self.world.player)

                    # Sound
                    if self.world.player == self and res:
                        if px[5]:sounds.shiny.play()
                        else    :sounds.pixel.play()

    def drop_item(self, pos, stack=False):
        if not self.inventory.empty():
            pos -= vec2(ITEM_SIZE/2,ITEM_SIZE/2)
            amount = self.inventory.item(True)[0] if stack else 1
            dura = self.inventory.item(True)[2]
            self.world.spawn_item(pos, self.inventory.remove_slot(amount=amount, keep_dura=False), amount, dura)

    def pick_item(self):
        for item in self.world.items:
            if item.rect.colliderect(self.hitbox):
                if self.inventory.add(item.item, item.amount, item.dura, drop=False):
                    item.kill()

                    # Sound
                    if self.world.player == self:
                        sounds.pickup.play()

    def use_item(self):
        # Rotate player
        vec = self.world.mouse_pos - vec2(W/2,H/2)
        if vec.x<0: self.status = 'left'
        elif vec.x>0: self.status = 'right'

        # Use item
        if not(self.timers['item'].active or self.inventory.empty()):
            # Use function
            item = self.inventory.item()
            res = item.on_use(self.world, self)

            # Sound (no matter what)
            if self.world.player == self:
                sound_dict[item.sound].play()

            # If actually did something
            if res == None: return
            # Consume
            removed = self.inventory.use()
            # Timer
            if res and res > 0:
                self.timers['item'].duration = res
                self.timers['item'].activate()
            # Pixels
            if removed and item.pixel:
                self.world.spawn_item_pixels(self.pos, item)
            
    def update_item(self):
        if not self.inventory.empty():
            res = self.inventory.item().on_equip(self.world, self)
            if res != None:
                self.inventory.remove_slot()

    def hp(self): return self.health 

    def heal(self, amount):
        self.health = min(self.max_health, self.health+amount)

    def damage(self, sprite, damage):
        # Not when dead
        if self.health == 0: return DMG_NONE

        # Damage timer
        if self.timers['damage'].active: return DMG_NONE
        self.timers['damage'].activate()

        # Instant death
        if damage == -1:
            damage = self.hp()

        # Damage character
        self.health -= damage
        sounds.entity_dmg.play()

        # Dead ?
        if self.health <= 0:
            self.health = 0
            self.frame_idx = 0
            return DMG_DEAD
        return DMG_HURT
        
    def die(self):
        """ Kill character finally """
        sounds.entity_death.play()
        self.world.break_sprite(self)
        self.inventory.items.clear()

    def drop_loot(self):
        for amount, item, dura in self.inventory.items:
            self.world.spawn_item(self.pos, item, amount, dura)     

    def save(self):
        return {
            "name": self.name,
            "pos": self.rect.topleft,
            "spawn_pos": self.spawn_pos,
            
            "health": self.health,
            "status": self.status,
            "password": self.password,
            "friend": self.friend,
            "trades": [(i.idx,ia,j.idx,*x)for i,ia,j,*x in self.trades],

            "inventory": self.inventory.save(),
            "selected_idx": self.inventory.selected_idx
        }

    def load(self, data):
        self.spawn_pos = data['spawn_pos']
        self.health = data['health']
        self.status = data['status']
        self.password = data['password']
        self.friend = data['friend']

        self.trades=[]
        for i, ia, j, *x in data['trades']:
            self.trades.append([items_vals[i],ia,items_vals[j],*x])
        
        self.inventory.load(data['inventory'])
        
        self.inventory.select(data['selected_idx'])
    
    def update(self, dt):
        self.get_status()
        self.animate(dt)
        if self.health == 0: return
        self.move(dt)
        self.update_timers()
        self.update_item()
        self.pick_item()
        self.grab_pixels()