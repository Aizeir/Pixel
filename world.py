import pygame as pg, time
from pytmx.util_pygame import load_pygame
from blocks import Interact
from sprites import *
from group import CameraGroup
from overlay import Overlay
from sprites import *
from player import Player
from util.support import *
import blocks, items
from terrain import generate, load_spawn, get_biome_data
from graphics import load_graphics, load_shiny



class World:
    def __init__(self, game, name, data, color):
        self.name = name
        self.game = game
        self.color = color
        self.scale = 8//(data['stages'][0][0]+1)
        self.display = pg.Surface((W,H))
        self.music = lambda idx: (idx+1)%3
        self.mouse_world_pos = vec2()
        
        self.transition = Timer(2000, self.transition_end).activate()
        self.transition_open = True
        self.paused = False
        self.active = lambda: not(self.paused or self.transition.active) 
        
        self.save_timer = Timer(1000*60, self.save)

        # Stage
        self.stages = data['stages']
        self.stage = self.stages[-1]
        self.escaped = data['escaped']

        # Sprites
        self.sprites = CameraGroup(self)
        self.collides = pg.sprite.Group()
        self.all_collide = (self.sprites, self.collides)
        self.entities = pg.sprite.Group()
        self.ace = (self.all_collide,self.entities)
        self.monsters = pg.sprite.Group()
        self.blocks = pg.sprite.Group()
        self.interacts = pg.sprite.Group()
        self.items = pg.sprite.Group()
        self.pixels = pg.sprite.Group()
        self.shiny = pg.sprite.Group()
        self.slashes = pg.sprite.Group()
        self.chars = pg.sprite.Group()
        self.pixits = pg.sprite.Group()
        self.bosses = pg.sprite.Group()

        # Place block
        self.placement = None
        self.placement_data = (None, None)

        # Autres
        self.mouse_pos = pg.mouse.get_pos()
        self.graphics = load_graphics(self.stage)
        self.chunks = {}
        self.floor = self.display.copy()
        self.generating = []
        self.pixel_size = int(2**(3-self.stage[0]))

        # Shiny
        self.upgrade_axis = tuple(i for i in range(3) if self.stage[i]<(1,3,3)[i])
        self.shiny_blocks = (
            load_shiny((self.stage[0]+1,self.stage[1],self.stage[2])),
            load_shiny((self.stage[0],self.stage[1]+1,self.stage[2])),
            load_shiny((self.stage[0],self.stage[1],self.stage[2]+1)),
        )
        
        self.characters = {}

        # setup
        self.biome_data = get_biome_data()
        self.setup(data)

        # rgb
        self.rgb = [1,1,1, False]

        # Overlay
        self.overlay = Overlay(self)

        # tuto
        self.pause_timer = Timer(1000*60*45, self.pause_message).activate()
        if data['seed'] == None:
            with open(res("assets/spawn/tuto.json"),'r') as file:
                self.overlay.set_dialog(*json.load(file))

    def open(self):
        pass

    def setup(self, data):
        self.structures_map = load_pygame(res("assets/spawn/structures.tmx"))
        # New world
        if data['seed'] == None:
            self.seed = randint(0, 100)
            self.player = Player((0,0), self.ace, self, True)
            self.spawn_pixit((0,100))
            load_spawn(self)

            for x in range(-GEN_START, GEN_START):
                for y in range(-GEN_START, GEN_START):
                    generate(x,y, self, True)

            # characters
            for d in range(2,MAPSIZE//2//CHUNK+1):
                chunks = [(x,-d) for x in range(-d,d)]+\
                        [(x, d) for x in range(-d,d)]+\
                        [(-d,y) for y in range(-d+1,d-1)]+\
                        [( d,y) for y in range(-d+1,d-1)]
                chars = MAIN_CHARS[d-2]if d-2<len(MAIN_CHARS) else []

                for _ in range(d):
                    c = chunks.pop(randint(0,len(chunks)-1))
                    self.characters[c] = (CHAR_COLORS,chars)[bool(chars)].pop()
            
        # Existing world
        else:
            self.seed = data['seed']
            self.escaped = data['escaped']
            self.rgb = data['rgb']
            # player
            self.player = Player(data['player']['pos'], self.ace, self, False)
            self.player.load(data['player'])

            # characters
            for chunk_num, char in data["characters"]:
                self.characters[(chunk_num//MAPSIZE,chunk_num%MAPSIZE)] = self.spawn_character(char['pos'], char['name'], char) if not isinstance(char, str) else char
            
            # pixits
            if data["pixits"]:
                for obj in data['pixits'].split(";"):
                    obj = Pixit.load_data(obj)
                    self.spawn_pixit(
                        pos=nl_pos(*obj[:2]),
                        data=obj
                    )
            
            # entities
            if data["monsters"]:
                for obj in data['monsters'].split(";"):
                    x, y, health, name, var = Monster.load(*obj.split(" "))
                    self.spawn_monster(
                        pos=nl_pos(x,y),
                        name=name,
                        variant=var,
                        health=health
                    )

            # bosses
            if data["boss"]:
                for obj in data['boss']:
                    x, y, trail, health = Boss.load(obj)
                    self.spawn_boss(
                        pos=nl_pos(x,y),
                        trail=trail,
                        health=health
                    )

            # props
            if data["blocks"]:
                for obj in data["blocks"].split(";"):
                    x, y, health, idx, objdata = Block.load(*obj.split(" "))
                    self.place_block(
                        pos=nl_pos(x,y),
                        block=blocks.blocks[idx],
                        health=health,
                        data=" ".join(objdata),
                    )

            # terrain
            for x,y in data["chunks"]:
                generate(x,y, self, False)

        del data

        if False: self.player.inventory.adds(*items.items_vals)
        # boss
        self.spawn_boss((0, 300))
        
    def upgrade(self, i):
        stage = list(self.stage); stage[i] += 1
        self.stages.append(stage)
        self.transition.activate()
    
    def pause_message(self):
        self.overlay.set_dialog({"text": "You should have a break before playing again","exit":1})
        self.pause_timer.activate()

    def transition_end(self):
        if self.transition_open:
            self.transition_open = False
        else:
            self.game.toggle('mainmenu')
            self.game.mainmenu.open_world(self.name, True)

    def event(self, e):
        if self.active() and not self.overlay.panel:
            self.player.event(e)
        if not self.transition.active:
            self.overlay.event(e)

    def input(self, dt):
        k = pg.key.get_pressed()
        m = pg.mouse.get_pressed()
        self.mouse_pos = vec2(pg.mouse.get_pos())
        self.mouse_pos.x *= W/self.W
        self.mouse_pos.y *= H/self.H
        self.mouse_world_pos = self.mouse_pos + self.sprites.offset

        self.overlay.input(k, m, dt)
        if not self.overlay.panel:
            self.player.input(k, m, dt)

    def quit(self, escape=False):
        if self.overlay.panel:
            self.overlay.panel.quit()
        self.paused = False

        if not escape:
            self.game.toggle("mainmenu")
        else:
            def callback():
                self.transition.callback = self.transition_end
                self.game.toggle('mainmenu')
                self.game.mainmenu.escape()
            self.transition.callback = callback
            self.transition.activate()

    def place_block(self, pos, block, health=None, data="", drops=(), unbreakable=False, check=False):
        # Groups
        groups = [self.blocks, self.all_collide if not block.floored else self.sprites]
        if isinstance(block, Interact): groups.append(self.interacts)
        
        # Create block
        health = health*(not unbreakable) if health else (None,0)[unbreakable]
        block = Block(self, block, pos, groups, health=health, data=data, drops=drops)
        
        # Collisions
        if check:
            for obj in self.collides:
                if obj != block and block.hitbox.colliderect(obj.hitbox):
                    block.kill()
                    return False
        return block

    def break_sprite(self, sprite):
        self.spawn_pixels(sprite.rect, sprite.pixel_list)
        sprite.drop_loot()
        if sprite != self.player:
            sprite.kill()
            
    def spawn_pixels(self, rect, pixels):
        return Pixels(rect, pixels, self.pixel_size, (self.sprites, self.pixels))

    def spawn_monster(self, pos, name, variant="default", health=None):
        return Monster(self, name, pos, variant, (self.ace,self.monsters), health)
    
    def spawn_boss(self, pos, trail=None, health=None):
        return Boss(self, pos, trail, (self.sprites,self.entities, self.bosses), health)
    
    def spawn_pixit(self, pos, health=None, data=None):
        health = health or (data[2] if data else None) 
        pixit = Pixit(pos, health, (self.ace, self.pixits, self.interacts), self)
        if data: pixit.load(data)
        return pixit

    def spawn_character(self, pos, name=None, data=None):
        char = Character(pos, name, (self.ace, self.chars, self.interacts), self)
        if data: char.load(data)
        else: char.inventory.add(items.SWORD, 1)
        return char
            
    def spawn_item(self, pos, item, amount=1, dura=None):
        if dura == item.dura: dura = None
        return EntityItem(self, pos, item, amount, dura, self.graphics['items'][item.idx], (self.sprites, self.items))

    def spawn_item_pixels(self, pos, item):
        self.spawn_item(pos-vec2(ITEM_SIZE/2,ITEM_SIZE/2), item).damage(None,-1)

    def launch_ball(self, type, char, target):
        if isinstance(target, pg.sprite.Sprite): target = target.pos
        return Ball(self, type, char, target, self.sprites)

    def create_slash(self, char, damage, groups):
        s = Slash(self, char, damage, groups, self.graphics['slash'], (self.sprites, self.slashes))
        return s.attack()
    
    def draw_floor(self):
        self.floor.fill('black')
        self.display.fill('black')

        cx, cy = self.player.pos // (CHUNK*TILESIZE)
        cx, cy = int(cx), int(cy)
        for x in range(cx-GEN_LOAD, cx+GEN_LOAD+1):
            for y in range(cy-GEN_LOAD, cy+GEN_LOAD+1):
                if (x,y) in self.generating: continue
                
                if (x,y) not in self.chunks:
                    generate(x,y, self)
                else:
                    self.floor.blit(self.chunks[x,y][1], posdraw(self,(x*CHUNK*TILESIZE,y*CHUNK*TILESIZE)))
                    self.update_chunk(x, y, self.chunks[x,y][0])

    def update_chunk(self, x, y, biome):
        if not self.active(): return
        
        # Spawn entities
        for entity in self.biome_data[biome]["monsters"]:
            if randint(1, MONSTER_SPAWN) == 1:
                pos = (
                    (x*CHUNK+randint(0,CHUNK-1))*TILESIZE,
                    (y*CHUNK+randint(0,CHUNK-1))*TILESIZE
                )
                self.spawn_monster(pos, *entity)
    
    def save(self):
        self.game.mainmenu.save_world(self.name, {
            "name": self.name,
            "color": self.color,
            "stages": self.stages,
            "escaped": self.escaped,
            "seed": self.seed,
            "rgb": self.rgb,
            "player": self.player.save(),
            "chunks": list(self.chunks.keys()),
            "characters": [[ch[1]*MAPSIZE+ch[0], char if isinstance(char,str) else char.save()] for ch, char in self.characters.items()],
            "pixits":    ";".join([s.save() for s in self.pixits]),
            "monsters":  ";".join([s.save() for s in self.monsters]),
            "blocks":    ";".join([s.save() for s in self.blocks]),
            "boss":      [s.save() for s in self.bosses],
        })

    def run(self, dt):
        self.input(dt)
        self.save_timer.update()
        self.pause_timer.update()

        # Update
        if self.active():
            print_time(self.sprites.update, dt)
        self.sprites.compute_offset()

        # Draw
        # - floor
        print_time(self.draw_floor)
        # - sprites
        print_time(self.sprites.draw)
        # - placement
        self.overlay.draw_placement()

        # Overlay
        print_time(self.overlay.update)
        """debug(f"Password: {self.player.password}", surf=self.overlay.display, font=self.game.fontpx)
        for i,c in enumerate(self.chars.sprites()):
            debug(f"{c.name}: {c.password}", y=16*(i+2), surf=self.overlay.display, font=self.game.fontpx)
        debug(self.overlay.item_drag, surf=self.overlay.display)
        debug(self.overlay.is_item_hover(), y=30, surf=self.overlay.display)
        """
        # Render
        self.transition.update()
        debug(f"boss health {self.bosses.sprites()[0].hp()}",surf=self.overlay.display, font=self.game.fontpx)
        
        # Render
        render(pg.transform.scale(self.display, (W,H)), self.game.world_render,
            overlay=self.overlay.display,
            floor_surf=self.floor,
            res=vec2(W,H),
            time=pg.time.get_ticks(),
            offset=self.sprites.offset,
            s=self.stage[2],
            mapsize=MS/2,

            rgb = self.rgb,

            shiny_shader_surf=self.sprites.shiny_shader_surf,
            
            lights_num=len(self.sprites.lights),
            lights=self.sprites.lights,
            
            transition = self.transition.percent(0),
            trans_open = self.transition_open,
            pixel_size = self.pixel_size,

            shades_num=len(self.sprites.shades),
            shades = self.sprites.shades,
            shades_x = self.sprites.shades_x,
            shades_w = self.sprites.shade_img.get_width(),
            shades_img = self.sprites.shade_img,
        )