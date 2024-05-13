import pygame as pg
import util.support as support

sound_dict = {}
def sound(path, vol=.4):
    s = pg.mixer.Sound(support.res("assets/sounds/"+path))
    s.set_volume(vol)
    sound_dict[path.split('.')[0]] = s
    return s

def setup():
    global shiny, machine,pickup,pixel,pixel_dmg,entity_death,entity_dmg,food,item,talk,footstep
    pixel = sound("pixel.wav",.2)
    pixel_dmg = sound("pixel_dmg.wav")
    entity_death = sound("death.wav")
    entity_dmg = sound("damage.wav")
    food = sound("food.wav")
    shiny = sound("shiny.wav")
    item = sound("item.wav")
    pickup = sound("pickup.wav")
    machine = sound("machine.wav")
    talk = sound("talk.wav")
    footstep = sound("footstep.wav", .5)
pixel = None
food = None
machine = None
item = None
entity_dmg = None
entity_death = None
pickup = None
pixel_dmg = None
shiny = None
talk = None
footstep = None