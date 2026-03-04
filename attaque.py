import time
import random
from ppadb.client import Client as AdbClient


client = AdbClient(host="127.0.0.1", port=5037)
device = client.devices()[0] # On prend le premier appareil
# --- CONFIGURATION DES SLOTS ---
# Assure-toi que c'est bien la position de ton barbare
SLOT_1 = (200, 800) 
SLOT_2 = (300, 810)


def human_action(x, y, variation=15):
    """Clic plus humain avec zone de clic large et micro-mouvement."""
    rand_x = x + random.randint(-variation, variation)
    rand_y = y + random.randint(-variation, variation)
    
    # Simuler un appui très court (swipe sur le même point) 
    # au lieu d'un 'input tap' sec.
    duration = random.randint(80, 150)
    device.shell(f'input swipe {rand_x} {rand_y} {rand_x} {rand_y} {duration}')
    
    # Pause après action très variable
    time.sleep(random.uniform(0.6, 1.5))


def human_action_attaque(x, y, variation=15):
    """Clic plus humain avec zone de clic large et micro-mouvement."""
    rand_x = x + random.randint(-variation, variation)
    rand_y = y + random.randint(-variation, variation)
    
    # Simuler un appui très court (swipe sur le même point) 
    # au lieu d'un 'input tap' sec.
    duration = random.randint(80, 150)
    device.shell(f'input swipe {rand_x} {rand_y} {rand_x} {rand_y} {duration}')
    time.sleep(random.uniform(0.1, 0.2))
    
    

def human_swipe(x1, y1, x2, y2):
    # On ajoute de l'aléatoire aux points de départ et d'arrivée
    v = 20
    rx1, ry1 = x1 + random.randint(-v, v), y1 + random.randint(-v, v)
    rx2, ry2 = x2 + random.randint(-v, v), y2 + random.randint(-v, v)
    
    # Durée variable pour ne pas avoir une vitesse constante
    duration = random.randint(400, 700)
    
    # La commande de mouvement
    device.shell(f'input swipe {rx1} {ry1} {rx2} {ry2} {duration}')
    
    # Temps de pause après le mouvement (le temps que la carte s'arrête)
    time.sleep(random.uniform(0.5, 1.0))





def human_long_press(x, y, duration_ms, variation=10):
    """Reste appuyé avec une durée et une position légèrement aléatoires."""
    rand_x = x + random.randint(-variation, variation)
    rand_y = y + random.randint(-variation, variation)
    
    # On ajoute une variation de +/- 10% à la durée demandée
    # Exemple : pour 5000ms, ça oscillera entre 4500ms et 5500ms
    marge = int(duration_ms * 0.1)
    rand_duration = duration_ms + random.randint(-marge, marge)
    
    print(f"⏳ Appui long : {rand_duration}ms sur ({rand_x}, {rand_y})")
    
    # Commande ADB
    device.shell(f'input swipe {rand_x} {rand_y} {rand_x} {rand_y} {rand_duration}')
    




# Bornes (X, Y)
# Haut Droite : 1116, 30
# Bas Droite  : 1215, 675

def human_curved_swipe(x1, y1, x2, y2, duration):
    # 1. On calcule un point milieu légèrement décalé pour casser la ligne droite
    mid_x = (x1 + x2) // 2 + random.randint(-40, 40)
    mid_y = (y1 + y2) // 2 + random.randint(-40, 40)
    
    # 2. On fait le trajet en deux étapes rapides (ou un swipe avec point de passage)
    # Sur Android, 'input swipe' ne gère qu'une ligne droite.
    # L'astuce pour simuler l'imperfection est de varier énormément les points de départ/arrivée
    
    # On ajoute du "bruit" aux coordonnées
    ax, ay = x1 + random.randint(-15, 15), y1 + random.randint(-15, 15)
    bx, by = x2 + random.randint(-15, 15), y2 + random.randint(-15, 15)
    
    print(f"↪️ Trajet courbe de ({ax},{ay}) vers ({bx},{by})")
    device.shell(f'input swipe {ax} {ay} {bx} {by} {duration}')

# 623 827sort 803 416sortjeter

def executer_attaque_strategique(device):
    print("🚀 Début de la séquence d'attaque...")
    # human_swipe(800, 600, 800, 400)
    # human_swipe(800, 600, 800, 400)
    # human_swipe(800, 600, 800, 400)
    # human_swipe(800, 600, 800, 400)
    H_DROITE = (1116, 30)
    B_DROITE = (1215, 675)
    H_GAUCHE = (408, 39)
    B_GAUCHE = (261, 640)
    time.sleep(random.uniform(0.6, 1.5))
    print("Prend unite")
    human_action(300, 835)
    time.sleep(random.uniform(0.6, 1.5))
    # Bornes de ton côté droit
# 1. On crée une liste avec tes 4 points (x, y)
    # random_ajout = random.randint(1,2)                            
    # if random_ajout == 1:
    #     points_depart.append((1345, 329))
    #     print("Rajout de 1 attaque pour randomizer")
    # else:
    #     points_depart.append((488, 692), (1075, 721))
    #     print("Rajout de 2 attaque pour randomizer")

    points_depart = [
        (986, 739), (874, 46), (389, 313), (545, 720), (1237, 600),
        (1391, 455), (1287, 361), (1194, 281), (1052, 185), (940, 49),
        (641, 56), (543, 135), (432, 231), (156, 425), (311, 563),(1299 ,542)
    ]                                                           

    points_attaque = [
        (986, 739), (874, 46), (389, 313), (545, 720), (1237, 600),
        (1391, 455), (1287, 361), (1194, 281), (1052, 185), (940, 49),
        (641, 56), (543, 135), (432, 231), (156, 425), (311, 563),(1299 ,542)
    ]


    


    
    
    # 3. On exécute les clics dans le nouvel ordre
    print("📍 Marquage des coins dans un ordre aléatoire...")
    # t = random.randint(1,2)
    random.shuffle(points_depart)
    for x, y in points_depart:
        # t = random.randint(2000, 2200) multi troupe
        t = random.randint(500, 1200)
        human_long_press(x, y, t)

    random.shuffle(points_attaque)
    for a, b in points_attaque:
        i = random.randint(500, 1200)
        human_long_press(a, b, i)
    
        
    time.sleep(random.uniform(0.5, 1.2))





