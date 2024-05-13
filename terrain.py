from perlin_noise import PerlinNoise
import pygame as pg, math
from pytmx.util_pygame import load_pygame
from util.support import *
from random import choice, randint
import blocks, items


# Get noise value
def biome_formula(noise, bx,by):
    return min(1,max(0, noise(((MAPSIZE/2+bx+0.5)/MAPSIZE,(MAPSIZE/2+by+.5)/MAPSIZE))+0.5))

# Get biome from noise value
def get_biome(w, b):
    return sorted(w.biome_data.items(), key=lambda nd: abs(b-nd[1]['proba']))[0]

# Get spawn coeff
def spawn_coeff(x, y):
    coeff = math.sqrt(x**2+y**2)/CHUNK
    return 1 if coeff<=1 else 1/coeff

# Load maps
def load_map(world, layer, chunk):
    pos = vec2(chunk)*CHUNK*TILESIZE
    char, laptop = None, None
    for obj in layer:
        # Character
        if "id" not in obj.properties:
            char = world.spawn_character((obj.x*8+pos[0],obj.y*8+pos[1]), world.characters[chunk])
            world.characters[chunk] = char
            continue
        
        # Get block idx (type)
        idx = blocks.tiled_idx.index(obj.properties['id'])
        
        # Data blocks (chest)
        data = obj.properties['data']
        if data:
            # Data path (chest...)
            if ".json" in data:
                with open(res(data), "r") as file:
                    data = file.read()
            # Random chest
            elif data == "random":
                data = [[1,choice(items.items_vals).name,None] for _ in range(randint(3,8))]

        # Place block
        b = world.place_block(
            (obj.x*8+pos[0],obj.y*8+pos[1]),
            blocks.blocks[idx], 
            data=data,
            unbreakable=obj.properties.get('unbreakable') or 0
        )

        # Is laptop ?
        if blocks.blocks[idx] == blocks.LAPTOP:
            laptop = b

    # Bind laptop to character
    if char and laptop:
        laptop.data = char.name

def load_structure(world, cx, cy, biome):
    for l in world.structures_map.layers:
        if 'char'not in l.name and (biome in l.properties['biome'] or l.properties['biome']=="*"):
            if randint(1,l.properties['proba']) == 1:
                load_map(world, l, (cx, cy))
                return True
    return False

def load_spawn(world):
    map = load_pygame(res("assets/spawn/spawn.tmx"))
    load_map(world, map.get_layer_by_name("props"), ((-SPAWN_RAD/2/CHUNK,-SPAWN_RAD/2/CHUNK)))

def load_character_map(world, char, cx,cy):
    if char in world.structures_map.layernames:
        l = world.structures_map.layernames[char]
    else:
        l = choice(list(filter(lambda l:'char'in l.name, world.structures_map.layers)))
    load_map(world, l, (cx, cy))


# GENRATE TERRAIN (1 chunk)
def generate(cx,cy, world, new=True):
    """ Si update : Ne pas oublier generate_preview (preview.py) """
    # check if chunk in map
    if not -MAPSIZE/2<=cx*CHUNK<MAPSIZE/2 or not -MAPSIZE/2<=cy*CHUNK<MAPSIZE/2: return
    world.generating.append((cx,cy))
    
    # Variables
    biomes = []  # (list of all biomes in chunk)
    noise = PerlinNoise(octaves=4, seed=world.seed)
    floor = pg.Surface((CHUNK*TILESIZE,CHUNK*TILESIZE))

    # Structures
    do_structure = False
    # Structure (Character)
    char = world.characters.get((cx,cy))
    if new and char and isinstance(char, str):
        load_character_map(world, char, cx,cy)
        do_structure = True
    # Structure (with a certain chance)
    elif new and (abs(cx*CHUNK) > SPAWN_RAD and abs(cy*CHUNK) > SPAWN_RAD):
        biome_name, data = get_biome(world, biome_formula(noise, (cx+.5)*CHUNK, (cy+.5)*CHUNK))
        do_structure = load_structure(world, cx, cy, biome_name)
        
    # Generate
    for x in range(CHUNK):
        for y in range(CHUNK):
            # Block position
            pos = vec2(cx*CHUNK+x, cy*CHUNK+y)

            # Spawn
            is_spawn = pos.distance_to((0,0)) <= SPAWN_RAD
            spawn = spawn_coeff(*pos)
            
            # Biome
            biome_val = biome_formula(noise, *pos)
            biome_val = biome_val*(1-spawn) + world.biome_data[PLAINS]['proba']*spawn

            # Get biome data
            biome_name, data = get_biome(world, biome_val)
            biomes.append(biome_name)

            # Floor
            # get useful data
            biome_idx = list(world.biome_data.keys()).index(biome_name)
            data2 = list(world.biome_data.values())[max(0, biome_idx+(biome_val<data['proba'])*2-1)]
            # compute a and b (value of 2 biomes)
            a,b = min(data['proba'],data2['proba']),max(data['proba'],data2['proba'])
            # compute c (progress 0-1)
            c = (biome_val-a)/(b-a)
            c = c**2
            # get colors list (a not lowest maybe)
            clrs = [vec3(data['color']),vec3(data2['color'])]
            if a==data2['proba']: clrs.reverse()
            # set floor color
            color = clrs[1]*c + clrs[0]*(1-c)
            pg.draw.rect(floor, color, ((x*TILESIZE,y*TILESIZE), TILE))

            # Details
            if randint(1, DETAIL_PROBA) == 1:
                idx = choice(data['details'])
                detail = world.graphics['details'][idx]
                rota = choice((0,90,180,-90)) if DETAIL_ROTATE[idx] else 0
                floor.blit(pg.transform.rotate(detail, rota), (x*TILESIZE,y*TILESIZE))
            
            # Blocks
            if not(new and not do_structure and not is_spawn): continue 
            
            # Props
            for block_name, proba in reversed(data['props'].items()):
                if randint(1, 1000) <= proba*10:
                    block = blocks.block_names[block_name]
                    hb = block.hitbox
                    
                    # place
                    world.place_block(
                        pos=pos*TILESIZE + TILE/2 - vec2(hb.size)/2 + vec2(randint(-hb.x,TILESIZE-hb.w),randint(-hb.y,TILESIZE-hb.h)),
                        block=block,
                        data=None
                    )
                    break
            # Wild chest
            else:
                if randint(1, WILD_CHEST) <= 1:
                    # Chest Data
                    chest = []
                    for _ in range(CHESTSIZE**2):
                        if randint(1,8)==1:
                            item = choice(items.NATURAL)
                            chest.append([1, item.name, item.dura])
                        else:
                            chest.append(None)

                    # Block
                    hb = blocks.CHEST.hitbox
                    world.place_block(
                        pos=pos*TILESIZE + TILE/2 - vec2(hb.size)/2 + vec2(randint(-hb.x,TILESIZE-hb.w),randint(-hb.y,TILESIZE-hb.h)),
                        block=blocks.CHEST,
                        data=chest
                    )

    # Register chunk
    biome = max(set(biomes), key=biomes.count)
    world.chunks[cx,cy] = [biome, floor]
    world.generating.remove((cx,cy))