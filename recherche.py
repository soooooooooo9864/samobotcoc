import cv2
import numpy as np
from ppadb.client import Client as AdbClient
import time
import io
import random
import easyocr

# Initialisation de l'IA (On garde le même reader que dans le main)
reader = easyocr.Reader(['en'], gpu=False)

client = AdbClient(host="127.0.0.1", port=5037)
device = client.devices()[0]
current_frame = None 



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

def human_action_fast(x, y, variation=15):
    rand_x = x + random.randint(-variation, variation)
    rand_y = y + random.randint(-variation, variation)
    duration = random.randint(80, 150)
    device.shell(f'input swipe {rand_x} {rand_y} {rand_x} {rand_y} {duration}')
    time.sleep(random.uniform(0.1, 0.3))

def human_action_ultrafast(x, y, variation=15):
    rand_x = x + random.randint(-variation, variation)
    rand_y = y + random.randint(-variation, variation)
    duration = random.randint(80, 150)
    device.shell(f'input swipe {rand_x} {rand_y} {rand_x} {rand_y} {duration}')
    time.sleep(random.uniform(0.0003, 0.001))

    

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




def human_long_press(x, y, duration_ms, variation=5):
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
    
    # Pause variable après l'action
    time.sleep(random.uniform(0.8, 1.4))





# --- FONCTION DE LECTURE IA (Identique au Main) ---
def get_ressource_img(y1, y2, x1, x2, debug_name="IA"):
    global current_frame
    
    for tentative in range(2):
        if current_frame is None:
            screenshot = device.screencap()
            img_np = np.frombuffer(screenshot, np.uint8)
            current_frame = cv2.imdecode(img_np, cv2.IMREAD_COLOR)
        
        roi = current_frame[y1:y2, x1:x2]
        # On garde ton filtre InRange qui marche super bien
        mask = cv2.inRange(roi, np.array([200, 200, 200]), np.array([255, 255, 255]))
        roi_big = cv2.resize(mask, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC)
        
        # cv2.imshow(f"RECHERCHE_{debug_name}", roi_big)
        # cv2.waitKey(1)

        result = reader.readtext(roi_big, allowlist='0123456789')
        
        if result:
            # On prend le bloc de texte le plus probable
            res = "".join(filter(str.isdigit, result[0][1]))
            if res and int(res) > 0:
                return int(res)
        
        # Si échec, on reprend une capture
        current_frame = None
        time.sleep(0.5)
        
    return 0


def compo(slot, max_camp, troupe, hero, sort,max_sort, engin, super_troupe):
    print("🛰️ Ouverture du menu d'attaque...")
    human_action(150, 830)

    print("🔍 Clic sur 'Trouver une partie'...")
    human_action(350, 660)
    print("🔵​ Suprrime la compo")
    human_action(1546.1, 210, variation=3)
    human_action(1017, 641, variation=5)
    human_action(1095, 300, variation=5)
    if troupe == 1:
        human_long_press(115, 600, 6000)
                
    elif troupe == 2:
        human_long_press(1100, 617.7, 2000)
    elif troupe == 3:
        moitier_camps = max_camp // 2
        for i in range(moitier_camps):
            human_action_ultrafast(115, 600, variation=8)
        for i in range(moitier_camps):
            human_action_ultrafast(120, 787, variation=8)

    elif troupe == 4:
        human_swipe(1042, 699, 110, 699)
        human_long_press(663, 797.7, 3000)
    elif troupe == 5:
        human_long_press(115, 600, 6000)
    elif troupe == 6:
        human_long_press(772, 615, 2500)
    elif troupe == 7:
        human_swipe(1042, 699, 110, 699)
        human_long_press(1323, 782, 4000)
                
    elif troupe == 8:
        if super_troupe == 1:
            human_swipe(1042, 699, 110, 699)
            human_long_press(1323, 782, 4000)
        else:
            human_swipe(1042, 699, 110, 699)
            human_long_press(1491, 615, 2500)
        
    human_action(1546, 81, variation=5)
    time.sleep(random.uniform(0.2, 0.5)) 

    if sort:
        human_action(1224, 433, variation=3)
        human_action(1035, 640, variation=5)
        human_action(1144, 527, variation=5)
        human_long_press(131, 620, 2000)
        human_action(1546, 81, variation=5)
    human_action(1548, 78, variation=5)

        

def demarer_recherche():
        
        print("🛰️ Ouverture du menu d'attaque...")
        human_action(150, 830)
    
        print("🔍 Clic sur 'Trouver une partie'...")
        human_action(350, 660)
        human_action(1420, 806)
    
    
    

def recherche_village(gold_min, elixir_min):
    global current_frame
    print("☁️ Attente des nuages...")
    time.sleep(random.uniform(3, 3.5))  

    print("\n🔴 Analyse du village...")
    current_frame = None 
    
    # Coordonnées ajustées pour les ressources en haut à gauche pendant l'attaque
    time.sleep(random.uniform(0.2, 0.8))
    gold = get_ressource_img(125, 150, 75, 260, "Or_Village")
    elixir = get_ressource_img(175, 200, 80, 260, "Elixir_Village")
    
    print(f"💰 Or: {gold} | 🟣 Elixir: {elixir}")


 
    if gold > 3000000: 
        print("⚠️ Chiffre suspect, on ignore.")
        gold = 0

    # if gold == 0:
    #     time.sleep(random.uniform(0.6, 1.5))
    #     human_action(800, 800)


    # --- CRITÈRES DE RENTABILITÉ ---
    # Tu peux changer ces valeurs selon tes besoins
    if gold >= gold_min or elixir >= elixir_min:
        print("✅ VILLAGE RENTABLE !")
        return True, gold, elixir
    elif gold == 0 and elixir == 0:
        print("🔍 Rien détecté , on considère que c'est un échec de lecture.")
        return False, 0, 0  # <--- Remplace 'continue' par ça
    else:
        print("❌ Pas assez riche... Suivant !")
        # Bouton "Suivant" (En bas à droite)
        time.sleep(random.uniform(0.3, 1.5))
        human_action(1417, 638, variation=20)
        return False, gold, elixir


# compo(2, 100, 7, 0, False,0, False, 2)