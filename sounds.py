import pygame as pg

sound_dict = {}
def sound(path, vol=.4):
    s = pg.mixer.Sound("assets/sounds/"+path)
    s.set_volume(vol)
    sound_dict[path.split('.')[0]] = s
    return s

def setup():
    global shiny, machine,pickup,pixel,pixel_dmg,entity_death,entity_dmg,food,item
    pixel = sound("pixel.wav",.3)
    pixel_dmg = sound("pixel_dmg.wav")
    entity_death = sound("death.wav")
    entity_dmg = sound("damage.wav")
    food = sound("food.wav")
    shiny = sound("shiny.wav")
    item = sound("item.wav")
    pickup = sound("pickup.wav")
    machine = sound("machine.wav")

pixel = None
food = None
machine = None
item = None
entity_dmg = None
entity_death = None
pickup = None
pixel_dmg = None
shiny = None