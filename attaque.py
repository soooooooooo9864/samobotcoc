import time
import random
from ppadb.client import Client as AdbClient

client = AdbClient(host="127.0.0.1", port=5037)
device = client.devices()[0]

# --- FONCTIONS DE BASE ---
def human_action(x, y, variation=15):
    rand_x = x + random.randint(-variation, variation)
    rand_y = y + random.randint(-variation, variation)
    duration = random.randint(80, 150)
    device.shell(f'input swipe {rand_x} {rand_y} {rand_x} {rand_y} {duration}')
    time.sleep(random.uniform(0.6, 1.5))

def human_action_fast(x, y, variation=15):
    rand_x = x + random.randint(-variation, variation)
    rand_y = y + random.randint(-variation, variation)
    duration = random.randint(80, 150)
    device.shell(f'input swipe {rand_x} {rand_y} {rand_x} {rand_y} {duration}')
    time.sleep(random.uniform(0.1, 0.3))

def human_long_press(x, y, duration_ms, variation=10):
    rand_x = x + random.randint(-variation, variation)
    rand_y = y + random.randint(-variation, variation)
    marge = int(duration_ms * 0.1)
    rand_duration = duration_ms + random.randint(-marge, marge)
    device.shell(f'input swipe {rand_x} {rand_y} {rand_x} {rand_y} {rand_duration}')
    time.sleep(random.uniform(0.2, 0.5))

# --- FONCTION HERO_DEPLOY ---
def hero_deploy_func(h1, h1_2, h2, h2_2, h3, h3_2, h4, h4_2, r, w, hero_count):
    
    if hero_count >= 1:
        if random.randint(1, 2) == 1: human_action(*h1, variation=5)
        human_action(*h1_2, variation=3)
        human_action_fast(r, w, variation=3)
        if hero_count >= 2:
            if random.randint(1, 2) == 1: human_action(*h2, variation=5)
            human_action(*h2_2, variation=3)
            human_action_fast(r, w, variation=3)
            if hero_count >= 3:
                if random.randint(1, 2) == 1: human_action(*h3, variation=5)
                human_action(*h3_2, variation=3)
                human_action_fast(r, w, variation=3)
                if hero_count >= 4:
                    if random.randint(1, 2) == 1: human_action(*h4, variation=5)
                    human_action(*h4_2, variation=3)
                    human_action_fast(r, w, variation=3)

def executer_attaque_strategique(device, slot, troupe, hero, sort, max_sort, engin):
    S = [(290, 826), (400, 831), (467, 823), (574, 826), (655, 826), (809, 820), (900, 820)]
    S2 = [(320, 826), (420, 831), (485, 823), (595, 826), (680, 826), (810, 820), (920, 824)]
    
    def safe_S(index):
        idx = min(max(0, index), len(S) - 1)
        return S[idx], S2[idx]

    # Calcul des positions
    idx_engin = slot 
    engin_slot, engin_slot2 = safe_S(idx_engin)
    engin_offset = 1 if engin else 0
    idx_start_hero = slot + engin_offset
    idx_sort = slot + engin_offset + hero
    last_slot_num, last_slot_num2 = safe_S(idx_sort)

    # Coordonnées Héros
    h_coords = [safe_S(idx_start_hero + i) for i in range(4)]
    h1, h1_2 = h_coords[0]
    h2, h2_2 = h_coords[1]
    h3, h3_2 = h_coords[2]
    h4, h4_2 = h_coords[3]

    points_attaque1 = [(543, 135), (545, 720), (311, 563), (1299, 542), (1080, 736), (385, 636), (478, 700), (641, 56)]
    points_depart1 = [(986, 739), (1287, 361), (156, 425), (641, 56), (1086, 739), (382, 634), (475, 706), (545, 720), (543, 135), (1289, 542),]
    random.shuffle(points_attaque1)
    random.shuffle(points_depart1)
    r, w = random.choice(points_attaque1)
    
    event = False

    # --- 1. SÉQUENCE SORTS ---
    if sort:
        time.sleep(random.uniform(0.5, 1.0))
        human_action(*last_slot_num2, variation=5)
        for _ in range(max_sort):
            human_action_fast(786, 386, variation=200)

    # --- 2. SÉQUENCE ENGIN ---
    if engin:
        human_action(*engin_slot2, variation=5)
        human_action_fast(r, w, variation=3)

    # --- 3. SÉQUENCE HÉROS (Sortis des boucles pour être posés à 100%) ---
    if hero > 0:
        hero_deploy_func(h1, h1_2, h2, h2_2, h3, h3_2, h4, h4_2, r, w, hero)

    # --- 4. SÉQUENCE TROUPES ---
    if troupe == 1:
        human_action(*S2[0])
        if slot == 1:
            for x, y in points_depart1: human_long_press(x, y, random.randint(3000, 4500))
            for a, b in points_attaque1: human_long_press(a, b, random.randint(3000, 4000))
        else:
            event = True
            for x, y in points_depart1: human_long_press(x, y, random.randint(50, 100))
            for a, b in points_attaque1: human_long_press(a, b, random.randint(50, 100))

    if troupe == 2:
        human_action(*S2[0])
        if slot == 1:
            for x, y in points_depart1: human_long_press(x, y, random.randint(50, 100))
            for a, b in points_attaque1: human_long_press(a, b, random.randint(50, 100))
        else:
            event = True
            for x, y in points_depart1: human_long_press(x, y, random.randint(50, 100))
            for a, b in points_attaque1: human_long_press(a, b, random.randint(50, 100))

    if troupe == 4:
        human_action(*S2[0])
        if slot == 1:
            for x, y in points_depart1: human_long_press(x, y, random.randint(1500, 3500))
            for a, b in points_attaque1: human_long_press(a, b, random.randint(1500, 3500))
        else:
            event = True
            for x, y in points_depart1: human_long_press(x, y, random.randint(50, 100))
            for a, b in points_attaque1: human_long_press(a, b, random.randint(50, 100))

    if slot == 2:
        human_action(*S2[1])
        if event:
            if troupe == 1:
                for x, y in points_depart1: human_long_press(x, y, random.randint(3200, 4000))
                for a, b in points_attaque1: human_long_press(a, b, random.randint(3200, 4000))
            elif troupe == 2:
                for x, y in points_depart1: human_long_press(x, y, random.randint(50, 100))
                for a, b in points_attaque1: human_long_press(a, b, random.randint(50, 100))
            elif troupe == 4:
                for x, y in points_depart1: human_long_press(x, y, random.randint(1500, 3500))
                for a, b in points_attaque1: human_long_press(a, b, random.randint(1500, 3500))
        else:
            for x, y in points_depart1: human_long_press(x, y, random.randint(2500, 3500))
            for a, b in points_attaque1: human_long_press(a, b, random.randint(1500, 2500))


# def test():
#     human_action(900, 820)

# executer_attaque_strategique(device, 1, 2, 4, True, 11, True)
