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

import time
import random

# --- FONCTION HERO_DEPLOY (Syntaxe respectée) ---
def hero_deploy_func(h1, h1_2, h2, h2_2, h3, h3_2, h4, h4_2, r, w, hero_count):
    if hero_count >= 1:
        if random.randint(1, 2) == 1:
            human_action(*h1, variation=5)
        human_action(*h1_2, variation=3)
        for i in range(3)
        human_action_fast(r, w, variation=3)
        if hero_count >= 2:
            if random.randint(1, 2) == 1:
                human_action(*h2, variation=5)
            human_action(*h2_2, variation=3)
            human_action_fast(r, w, variation=3)
            if hero_count >= 3:
                if random.randint(1, 2) == 1:
                    human_action(*h3, variation=5)
                human_action(*h3_2, variation=3)
                human_action_fast(r, w, variation=3)
                if hero_count >= 4:
                    if random.randint(1, 2) == 1:
                        human_action(*h4, variation=5)
                    human_action(*h4_2, variation=3)
                    human_action_fast(r, w, variation=3)

def executer_attaque_strategique(device, slot, troupe, hero, sort, max_sort, engin):
    # Tes coordonnées de base
    S = [(310, 826), (400, 831), (467, 823), (574, 826), (685, 826), (879, 820)]
    S2 = [(340, 826), (420, 831), (485, 823), (595, 826), (700, 826), (890, 820)]
    
    # --- LOGIQUE DE DÉCALAGE DYNAMIQUE ---
    # L'engin est toujours après le nombre de types de troupes (slot)
    idx_engin = slot 
    engin_slot = S[idx_engin]
    engin_slot2 = S2[idx_engin]

    # Le décalage : si engin est False, on gagne une place vers la gauche pour les héros/sorts
    engin_offset = 1 if engin else 0
    
    # Position du premier héros
    idx_start_hero = slot + engin_offset
    
    # Position du sort (toujours après les troupes + engin + héros)
    idx_sort = slot + engin_offset + hero
    last_slot_num = S[idx_sort]
    last_slot_num2 = S2[idx_sort]

    print(f"🚀 Attaque lancée : Engin={engin}, Héros={hero}, Sort au slot {idx_sort}")

    # --- INITIALISATION DES COORDONNÉES HÉROS ---
    h1=h1_2=h2=h2_2=h3=h3_2=h4=h4_2 = (0,0)
    if hero >= 1:
        h1, h1_2 = S[idx_start_hero], S2[idx_start_hero]
    if hero >= 2:
        h2, h2_2 = S[idx_start_hero + 1], S2[idx_start_hero + 1]
    if hero >= 3:
        h3, h3_2 = S[idx_start_hero + 2], S2[idx_start_hero + 2]
    if hero >= 4:
        h4, h4_2 = S[idx_start_hero + 3], S2[idx_start_hero + 3]

    # --- PRÉPARATION DES POINTS ---
    points_depart1 = [(986, 739), (1287, 361), (156, 425), (641, 56), (1086, 739), (382, 634), (475, 706)]
    points_attaque1 = [(543, 135), (545, 720), (311, 563), (1299, 542), (1080, 736), (385, 636), (478, 700), (641, 56)]
    
    random.shuffle(points_depart1)
    random.shuffle(points_attaque1)
    
    r, w = random.choice(points_attaque1)
    random_hero_deploy = random.randint(1, 2)
    use_hero = True
    event = False

    # --- SÉQUENCE DE SORT ---
    if sort:
        time.sleep(random.uniform(1, 1.5))
        if random.randint(1, 2) == 1:
            human_action(*last_slot_num, variation=5)
        human_action(*last_slot_num2, variation=5)
        time.sleep(random.uniform(0.3, 1))
        for i in range(max_sort):
            human_action_fast(786, 386, variation=200)

    # --- BLOC TROUPE 1 ---
    if troupe == 1:
        if use_hero and random_hero_deploy == 1:
            hero_deploy_func(h1, h1_2, h2, h2_2, h3, h3_2, h4, h4_2, r, w, hero)
            use_hero = False
        if engin:
            if random.randint(1, 2) == 1:
                human_action(*engin_slot, variation=5)
            human_action(*engin_slot2, variation=5)
            human_action_fast(r, w, variation=3)
        if random.randint(1, 3) == 1:
            human_action(*S[0])
        human_action(*S2[0])
        if slot == 1:
            for x, y in points_depart1: human_long_press(x, y, random.randint(3000, 4500))
            for a, b in points_attaque1: human_long_press(a, b, random.randint(3000, 4000))
        else:
            event = True
            for x, y in points_depart1: human_long_press(x, y, random.randint(50, 100))
            for a, b in points_attaque1: human_long_press(a, b, random.randint(50, 100))


    # --- BLOC TROUPE 2 ---
    if troupe == 2:
        if use_hero and random_hero_deploy == 1:
            hero_deploy_func(h1, h1_2, h2, h2_2, h3, h3_2, h4, h4_2, r, w, hero)
            use_hero = False
        if engin:
            if random.randint(1, 2) == 1:
                human_action(*engin_slot, variation=5)
            human_action(*engin_slot2, variation=5)
            human_action_fast(r, w, variation=3)
        if random.randint(1, 2) == 1:
            human_action(*S[0])
        human_action(*S2[0])
        if slot == 1:
            for x, y in points_depart1: human_long_press(x, y, random.randint(50, 100))
            for a, b in points_attaque1: human_long_press(a, b, random.randint(50, 100))
        else:
            event = True
            for x, y in points_depart1: human_long_press(x, y, random.randint(50, 100))
            for a, b in points_attaque1: human_long_press(a, b, random.randint(50, 100))


    # --- BLOC TROUPE 4 ---
    if troupe == 4:
        if use_hero and random_hero_deploy == 1:
            hero_deploy_func(h1, h1_2, h2, h2_2, h3, h3_2, h4, h4_2, r, w, hero)
            use_hero = False
        if engin:
            if random.randint(1, 2) == 1:
                human_action(*engin_slot, variation=5)
            human_action(*engin_slot2, variation=5)
            human_action_fast(r, w, variation=3)
        if random.randint(1, 2) == 1:
            human_action(*S[0])
        human_action(*S2[0])
        if slot == 1:
            for x, y in points_depart1: human_long_press(x, y, random.randint(1500, 3500))
            for a, b in points_attaque1: human_long_press(a, b, random.randint(1500, 3500))
        else:
            event = True
            for x, y in points_depart1: human_long_press(x, y, random.randint(50, 100))
            for a, b in points_attaque1: human_long_press(a, b, random.randint(50, 100))

    # --- BLOC SLOT 2 (Unité 2) ---
    if slot == 2:
        if use_hero and random_hero_deploy == 2:
            hero_deploy_func(h1, h1_2, h2, h2_2, h3, h3_2, h4, h4_2, r, w, hero)
            use_hero = False
        if random.randint(1, 2) == 1:
            human_action(*S[1])
        human_action(*S2[1])
        if event:
            print("Event de troupe detecter")
            if troupe == 1:
                
                for x, y in points_depart1: human_long_press(x, y, random.randint(3200, 4000))
                for a, b in points_attaque1: human_long_press(a, b, random.randint(3200, 4000))
            elif troupe == 2:
                for x, y in points_depart1: human_long_press(x, y, random.randint(50, 100))
                for a, b in points_attaque1: human_long_press(a, b, random.randint(50, 100))

            elif troupe == 4 :
                for x, y in points_depart1: human_long_press(x, y, random.randint(1500, 3500))
                for a, b in points_attaque1: human_long_press(a, b, random.randint(1500, 3500))


        else:
            for x, y in points_depart1: human_long_press(x, y, random.randint(2500, 3500))
            for a, b in points_attaque1: human_long_press(a, b, random.randint(1500, 2500))