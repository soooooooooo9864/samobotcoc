import time
import random
from ppadb.client import Client as AdbClient
import math

client = AdbClient(host="127.0.0.1", port=5037)
device = client.devices()[0]

# --- FONCTIONS DE BASE ---
def human_action(x, y, variation=5):
    """
    Version améliorée de ta fonction actuelle. 
    Utilise une forme circulaire pour ne pas cliquer à côté des petits boutons.
    """
    # 1. On calcule un décalage circulaire (plus précis qu'un carré)
    # On utilise la racine carrée pour que les clics soient plus denses au centre
    angle = random.uniform(0, 2 * math.pi)
    dist = (random.random()**0.5) * variation
    
    rand_x = int(x + dist * math.cos(angle))
    rand_y = int(y + dist * math.sin(angle))
    
    # 2. Durée de pression variable (simule le doigt qui reste plus ou moins longtemps)
    duration = random.randint(65, 130)
    
    try:
        # On utilise le swipe sur un point fixe pour simuler un appui humain
        device.shell(f'input swipe {rand_x} {rand_y} {rand_x} {rand_y} {duration}')
    except Exception as e:
        print(f"⚠️ Erreur ADB Clic : {e}")
        
    # 3. Temps de réaction humain (très important !)
    # On attend un peu après chaque clic pour ne pas paraître trop rapide
    time.sleep(random.uniform(0.3, 0.7))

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
    time.sleep(random.uniform(1, 2))
    if hero_count >= 1:
        if random.randint(1, 2) == 1: human_action(*h1, variation=5)
        human_action_fast(*h1_2, variation=3)
        human_action_fast(r, w, variation=3)
        if hero_count >= 2:
            human_action_fast(*h2_2, variation=3)
            human_action_fast(r, w, variation=3)
            if hero_count >= 3:
                human_action_fast(*h3_2, variation=3)
                human_action_fast(r, w, variation=3)
                if hero_count >= 4:
                    if random.randint(1, 2) == 1: human_action(*h4, variation=5)
                    human_action_fast(*h4_2, variation=3)
                    human_action_fast(r, w, variation=3)


def deploy_max_camps(max_camp, temps_min):
    # On ajuste le temps de base selon le camp
    # Plus le camp est gros, plus on ajoute du temps à la pression
    ajout_temps = 0
    
    if max_camp <= 50:
        ajout_temps = 0
    elif max_camp <= 150:
        ajout_temps = 2200 # Exemple : on appuie 1s de plus
    elif max_camp <= 300:
        ajout_temps = 3200
    else:
        ajout_temps = 3700

    # On calcule les bornes une seule fois sans risque d'inversion
    t_min = temps_min + ajout_temps
    t_max = t_min + 1500 

    # Une seule boucle for suffit pour tout le monde !
    for x, y in points_depart1: 
        human_long_press(x, y, random.randint(t_min, t_max))
    for a, b in points_attaque1: 
        human_long_press(a, b, random.randint(t_min, t_max))








def executer_attaque_strategique(device, slot, troupe, hero, sort, max_sort, engin, max_camp):
    # Coordonnées des slots en bas de l'écran
    S = [(290, 826), (400, 831), (467, 823), (574, 826), (655, 826), (809, 820), (900, 820), (985, 825)]
    S2 = [(320, 826), (420, 831), (485, 823), (595, 826), (680, 826), (810, 820), (920, 824), (1000, 826)]
    


    # --- CALCUL DES EMPLACEMENTS (VARIABLES SIMPLES) ---
    

    

    # 2. Décalage si l'engin est présent pour pousser les héros
    if engin:
        slot_engin = 1
    else:
        slot_engin = 0

    print(f"slot:{slot} engin: {slot_engin} hero: {hero}")
    slot_sort = slot + slot_engin + hero
    engin_pos = slot
    h = slot + slot_engin

# Héros 1
    h1, h1_2 = S[h], S2[h]
    # Héros 2 (on avance d'une case : h + 1)
    h2, h2_2 = S[h+1], S2[h+1]
    # Héros 3 (on avance de deux cases : h + 2)
    h3, h3_2 = S[h+2], S2[h+2]
    # Héros 4 (on avance de trois cases : h + 3)
    h4, h4_2 = S[h+3], S2[h+3]


    
    # --- LOGIQUE D'ATTAQUE ---

    points_attaque1 = [(543, 135), (545, 720), (311, 563), (1299, 542), (1080, 736), (385, 636), (478, 700), (641, 56), (1347, 325), (1371, 503), (1253, 604), (1140, 172), (1009, 80), (1178, 645)]
    points_depart1 = [(986, 739), (1287, 361), (156, 425), (641, 56), (1086, 739), (382, 634), (475, 706), (545, 720), (543, 135), (1289, 542), (1347, 325), (1371, 503), (1253, 604), (1140, 172), (1009, 80), (1178, 645)]
    random.shuffle(points_attaque1)
    random.shuffle(points_depart1)
    r, w = random.choice(points_attaque1)
    
    event = False

    # --- 1. SÉQUENCE SORTS ---
    if sort:
        time.sleep(random.uniform(0.2, 0.5))
        human_action(*S2[slot_sort], variation=5) # Utilise l'emplacement calculé
        for _ in range(max_sort):
            human_action_fast(786, 386, variation=200)

    # --- 2. SÉQUENCE ENGIN ---
    if engin:
        human_action(*S2[engin_pos], variation=5) # Utilise l'emplacement calculé
        human_action_fast(r, w, variation=3)

    if hero > 0:
        hero_deploy_func(h1, h1_2, h2, h2_2, h3, h3_2, h4, h4_2, r, w, hero)



    # --- 4. SÉQUENCE TROUPES ---
    if troupe == 1:
        human_action(*S2[0],variation=3)
        if slot == 1:
            i = random.randint(1,3)
            points_attaque1 = points_attaque1[:-i] 
            points_depart1 = points_depart1[:-i]
            deploy_max_camps(max_camp, 1200) 
        else:
            event = True
            for x, y in points_depart1: human_long_press(x, y, random.randint(50, 100))
            for a, b in points_attaque1: human_long_press(a, b, random.randint(50, 100))

    if troupe == 2:
        human_action(*S2[0],variation=3)
        points_attaque1 = points_attaque1[:-7] 
        points_depart1 = points_depart1[:-9]
        if slot == 1:
            for x, y in points_depart1: human_long_press(x, y, random.randint(50, 100))
            for a, b in points_attaque1: human_long_press(a, b, random.randint(50, 100))
        else:
            event = True
            for x, y in points_depart1: human_long_press(x, y, random.randint(50, 100))
            for a, b in points_attaque1: human_long_press(a, b, random.randint(50, 100))

    if troupe == 4:
        human_action(*S2[0], variation=3)
        i = random.randint(3,6)
        points_attaque1 = points_attaque1[:-i] 
        points_depart1 = points_depart1[:-i]
        if slot == 1:
                deploy_max_camps(max_camp, 1200)
        else:
            event = True
            for x, y in points_depart1: human_long_press(x, y, random.randint(50, 100))
            for a, b in points_attaque1: human_long_press(a, b, random.randint(50, 100))

    # --- 5. LOGIQUE SI DEUXIÈME SLOT DE TROUPES ---
    if slot == 2:
        human_action(*S2[1], variation=3) # Sélectionne le deuxième slot
        if event:
            if troupe == 1:
                deploy_max_camps(max_camp, 1800)
            elif troupe == 2: 
                for x, y in points_depart1: human_long_press(x, y, random.randint(50, 100))
                for a, b in points_attaque1: human_long_press(a, b, random.randint(50, 100))
            elif troupe == 4:
                i = random.randint(1,6)
                deploy_max_camps(max_camp, 1200)
        else:
            for x, y in points_depart1: human_long_press(x, y, random.randint(2500, 3500))
            for a, b in points_attaque1: human_long_press(a, b, random.randint(1500, 2500))


# def test():
#     human_action(900, 820)

# executer_attaque_strategique(device, 2, 2, 4, True, 11, True)
