import pygame as pg
from util.support import *
import items

class Inventory:
    def __init__(self, w, h, drop):
        self.width, self.height, self.size = w, h, w*h
        self.items = []
        self.selected_idx = 0
        self.drop = drop

    def save(self):
        return [[a,i.idx,d]for a,i,d in self.items]
        #return [(nl_to_chars((a,2),(i.idx, 100)),d) for a,i,d in self.items]

    def load(self, data):
        self.items.clear()
        """for c, d in data:
            a, i = chars_to_nums(c, 2,100)
            self.add(items.items_vals[i], a, d)"""
        for a,i,d in data:self.add(items.items_vals[i],a,d)

    def full(self): return len(self.items) == self.size

    def empty(self): return not self.items
    
    def has(self, item, amount=1, used=True):
        used_amount = 0
        for a,i,d in self.items:
            if item != i: continue
            # Used item
            if d != i.dura and isinstance(d,int):
                a -= 1
                used_amount += 1
            # amounts
            if a >= amount: return True
            else: amount -= a
        
        return (used_amount >= amount) * used

    def item(self, itemstack=False):
        if self.empty(): return
        its = self.items[self.selected_idx]
        return its if itemstack else its[1]

    def amount(self, item):
        amount = 0
        for itemstack in self.items:
            if item == itemstack[1]:
                amount += itemstack[0]
        return amount

    def slot(self, item):
        for i, its in enumerate(self.items):
            if its[1] == item:
                return i

    def select(self, i):
        if i < len(self.items):
            self.selected_idx = i

    def adds(self, *items, amount=False):
        for item in items:
            if amount:
                self.add(*item)
            else:
                self.add(item)

    def add(self, item, amount=1, dura=None, idx=None, drop=True):
        """ dura > 0: destructible """
        if amount <= 0: return
        
        # Existing itemstack
        for itemstack in self.items:
            if itemstack[1] == item and isinstance(item.dura,int):
                if dura != None and dura != item.dura:
                    if itemstack[2] == item.dura:
                        itemstack[2] = dura
                    else: continue
                itemstack[0] += amount
                return True
        # New itemstack
        if not self.full():
            if idx is None:
                self.items.append([amount, item, dura or item.dura])
            else:
                self.items.insert(min(len(self.items)-1,idx), [amount, item, dura or item.dura])
            return True
        elif drop:
            self.drop(item, amount, dura)

    def remove_item(self, item, amount=1):
        for i, itemstack in enumerate(self.items):
            if itemstack[1] == item:

                if itemstack[0] > amount:
                    itemstack[0] -= amount
                    itemstack[2] = itemstack[1].dura
                else:
                    self._pop(i)
                    if itemstack[0] < amount:
                        self.remove_item(item, amount-itemstack[0])
                break

    def remove_slot(self, slot=None, amount=1, keep_dura=False):
        slot = slot or self.selected_idx
        if amount < 0: return
        if not 0 <= slot < len(self.items): return

        # Slot entier
        if amount == None:
            return self._pop(slot)

        # Itemstack
        itemstack = self.items[slot]
        if itemstack[0] > amount:
            itemstack[0] -= amount
            if not keep_dura: itemstack[2] = itemstack[1].dura
            return itemstack[1]
        else:
            return self._pop(slot)

    def swap(self, i, i2):
        its, its2 = self.items[i], self.items[i2]
        if its[1] == its2[1] and (its[2]==its[1].dura or its2[2]==its[1].dura) and not i==i2:
            self.items[i2] = [its[0]+its2[0],its[1], min(its[2], its2[2])]
            self._pop(i)
        else:
            self.items[i] = its2
            self.items[i2] = its

    def use(self, slot=None):
        slot = slot or self.selected_idx
        self.items[slot][2] -= 1
        if self.items[slot][2] == 0:
            self.remove_slot(slot)
            return True
        
    def _pop(self, i):
        item = self.items.pop(i)
        if self.selected_idx >= len(self.items):
            self.selected_idx = len(self.items)-1
        return item[1]