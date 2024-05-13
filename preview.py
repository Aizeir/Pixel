from random import choice, randint
from perlin_noise import PerlinNoise
import pygame as pg
from graphics import import_blocks

from util.support import *
from pytmx.util_pygame import load_pygame
import blocks
from terrain import *


def generate_preview(biome_name, size, graphics, details, biome_data, structs):
    # Variable
    floor = pg.Surface((size, size))
    objects = pg.Surface((size, size),pg.SRCALPHA,32)
    data = biome_data[biome_name]

    for cx,cy in ((0,0),(0,1),(1,0),(1,1)):
        # Structures
        do_structure = False
        for l in structs.layers:
            # Conditions (structure biome and random)
            if not (biome_name in l.properties['biome'] or l.properties['biome']=="*"): continue
            if randint(0,2) != 0: continue

            # Place structure
            for obj in l:
                # Character
                if "id" not in obj.properties: continue
                
                # Get block idx (type)
                idx = blocks.tiled_idx.index(obj.properties['id'])

                # Place block
                objects.blit(graphics[idx], (cx*CHUNK*TILESIZE+obj.x*8,cy*CHUNK*TILESIZE+obj.y*8))
             
            # Disable placement of other things
            do_structure = True
            break

        # Generate
        for x in range(size//TILESIZE):
            for y in range(size//TILESIZE):
                # Block position
                pos = vec2(cx*CHUNK+x,cy*CHUNK+y)*TILESIZE

                # Floor
                pg.draw.rect(floor, data['color'], (pos, TILE))
                
                # Details
                if randint(1, DETAIL_PROBA) == 1:
                    idx = choice(data['details'])
                    detail = details[idx]
                    rota = choice((0,90,180,-90)) if DETAIL_ROTATE[idx] else 0
                    floor.blit(pg.transform.rotate(detail, rota), pos)

                # Props
                if do_structure: continue
                for block_name, proba in reversed(data['props'].items()):
                    if randint(1, 1000) <= proba*10:
                        block = blocks.block_names[block_name]
                        hb = block.hitbox
                        objects.blit(graphics[block.idx],
                            pos + TILE/2 - vec2(hb.size)/2 + vec2(randint(-hb.x,TILESIZE-hb.w),randint(-hb.y,TILESIZE-hb.h)),
                        )
                        break
                # Wild chest
                else:
                    if randint(1, WILD_CHEST) <= 1:
                        # Block
                        hb = blocks.CHEST.hitbox
                        objects.blit(graphics[blocks.CHEST.idx],
                            pos + TILE/2 - vec2(hb.size)/2 + vec2(randint(-hb.x,TILESIZE-hb.w),randint(-hb.y,TILESIZE-hb.h)),
                        )
            
    floor.blit(objects, (0,0))
    return floor

class Preview:
    def __init__(self, mm):
        self.mainmenu = mm
        self.display = mm.display

        # biome size
        self.size = CHUNK*2*TILESIZE
        # biome data
        self.biome_data = get_biome_data()
        # floor
        self.surface = self.load()

        # Position and direction
        self.offset = vec2()
        self.idx = randint(0, len(BIOMES)-1)
        self.direction = vec2(0,0)
        self.get_direction()

    def load(self):
        graphics = import_blocks(0,0) # stage 000
        
        details = scaleimg(load(f"assets/r0/details.png"),8)
        details.set_alpha(50)
        details = import_tileset(details)

        structs = load_pygame(res("assets/spawn/structures.tmx"))

        surf = pg.Surface((len(BIOMES)*self.size,self.size))
        for i,biome in enumerate(BIOMES):
            surf.blit(
                generate_preview(biome, self.size, graphics, details, self.biome_data,structs),
                (i*self.size,0)
            )
        return surf
    
    def get_direction(self):
        self.idx = (self.idx+1)%len(BIOMES)
        x, y = randint(0,1), randint(0,1) # direction x and y
        self.offset = vec2(self.idx*self.size+x*(self.size-W), y*(self.size-H))
        r = randint(0,2) # 0=no y, 1=xy, 2=no x
        self.direction = vec2((r!=2)*(1,-1)[x]*self.size,(r!=0)*(1,-1)[y]*self.size).normalize()*4
    
    def update(self):
        # blit image
        self.display.blit(self.surface, -self.offset)
        # update offset
        self.offset += self.direction
        # if we reached limit (x or y) change biome and direction
        if not (self.idx*self.size
                    <=self.offset.x<=
                        (self.idx+1)*self.size-W
                and 0 <= self.offset.y <= self.size-H):
            self.get_direction()