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
devices = client.devices()


    
# for i in range(devices):
#     print(f"devices : {devices}")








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







def get_clean_scan(y1, y2, x1, x2, win_name, attempt):
    raw_val = get_ressource_img(y1, y2, x1, x2)
    if current_frame is not None:
            # On récupère la zone
        crop = current_frame[y1:y2, x1:x2]
            # On agrandit l'image (x3) pour mieux voir les détails
        h, w = crop.shape[:2]
        zoom = cv2.resize(crop, (w*3, h*3), interpolation=cv2.INTER_NEAREST)
            
            # Affichage de la fenêtr
            
        cv2.imshow(win_name, zoom)

            # # On déplace la fenêtre sur l'écran pour simuler le décalage visuellement
            # # Elle se décale de 30px vers la gauche à chaque tentative

        cv2.moveWindow(win_name, 500 - (attempt * 30), 200)

        cv2.waitKey(500)
            
             # On attend 0.5s pour que tu puisses voir l'image
            
        return raw_val
    return raw_val    

def clean_int(val, maximum=None):
    try:
        cleaned = ''.join(filter(str.isdigit, str(val)))
        num = int(cleaned) if cleaned else 0
        if maximum and num > maximum: return maximum
        return num
    except: return 0




# --- FONCTION DE LECTURE IA (Identique au Main) ---
def get_ressource_img(y1, y2, x1, x2, debug_name="IA"):
    global current_frame
    
    for tentative in range(2):
        if current_frame is None:
            screenshot = device.screencap()
            img_np = np.frombuffer(screenshot, np.uint8)
            current_frame = cv2.imdecode(img_np, cv2.IMREAD_COLOR)
        
        roi = current_frame[y1:y2, x1:x2]
        
        # --- MODIFICATION ICI : On descend à 170 pour attraper plus de blanc ---
        mask = cv2.inRange(roi, np.array([170, 170, 170]), np.array([255, 255, 255]))
        
        # On agrandit encore un peu plus pour aider EasyOCR
        roi_big = cv2.resize(mask, None, fx=5, fy=5, interpolation=cv2.INTER_CUBIC)
        
        # DEBUG : Décommente la ligne suivante pour VOIR ce que le bot voit
        # cv2.imshow(f"DEBUG_{debug_name}", roi_big) ; cv2.waitKey(1)

        result = reader.readtext(roi_big, allowlist='0123456789')
        
        if result:
            res = "".join(filter(str.isdigit, result[0][1]))
            if res and int(res) > 0:
                return int(res)
        
        # Si échec, on vide le cache et on réessaie une fois
        current_frame = None
        time.sleep(0.2)
        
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
    current_frame = None
    print("\n🔴 Analyse du village...")
    gold = get_ressource_img(128, 153, 70, 260, "Or_Village")
    elixir = get_ressource_img(175, 200, 70, 260, "Elixir_Village")

    x1_g, x2_g = 70, 260
    x1_e, x2_e = 70, 260
    tentative = 0
            
    while (elixir < 1000 or elixir >= 40000000) and tentative < 10:
        current_frame = None
        scan_e = get_clean_scan(175, 200, x1_e, x2_e, "DEBUG_ELIXIR", tentative)
        elixir = clean_int(scan_e)
                    
        if elixir < 1000 or elixir >= 2500000:
            tentative += 1
            if tentative < 10:
                x1_e += 30 # On décale le scan vers la gauche
                # print(f"{x1_e}")
                if tentative % 4 == 0:
                    x1_e, x2_e = 65, 360
                    # print(f"{x1_e}")
        else:
            break
        

    while (gold < 1000 or gold >= 40000000) and tentative < 10:
        current_frame = None
        scan_g = get_clean_scan(125, 150, x1_g, x2_g, "DEBUG_OR", tentative)
        gold = clean_int(scan_g)
        if gold < 1000 or gold >= 2500000:
            tentative += 1
            if tentative < 10:
                x1_g += 30 # On décale le scan vers la gauche
                # print(f"{x1_e}")
                if tentative % 4 == 0:
                    x1_g, x2_g = 65, 360
                    # print(f"{x1_e}")
        else:
            break



    gold_str = f"{gold:,}".replace(",", " ")
    elixir_str = f"{elixir:,}".replace(",", " ")



    print(f"💰 Or: {gold_str} | 🟣 Elixir: {elixir_str}")

    if gold >= gold_min or elixir >= elixir_min:
        print("✅ VILLAGE RENTABLE !")
        return True, gold, elixir
    elif gold == 0 and elixir == 0:
        print("🔍 Rien détecté , on considère que c'est un échec de lecture.")
        return False, 0, 0  # <--- Remplace 'continue' par ça
    else:
        print("❌ Pas assez riche... Suivant !")
        # Bouton "Suivant" (En bas à droite)
        time.sleep(random.uniform(0.3, 0.5))
        human_action(1417, 638, variation=20)
        return False, gold, elixir











# def get_all_ressources():
#     global current_frame
    
#     def get_clean_scan(y1, y2, x1, x2, win_name, attempt):
#         raw_val = get_ressource_img(y1, y2, x1, x2)
#         if current_frame is not None:
#             # On récupère la zone
#             crop = current_frame[y1:y2, x1:x2]
#             # On agrandit l'image (x3) pour mieux voir les détails
#             h, w = crop.shape[:2]
#             zoom = cv2.resize(crop, (w*3, h*3), interpolation=cv2.INTER_NEAREST)
            
#             # Affichage de la fenêtre
#             cv2.imshow(win_name, zoom)
#             # On déplace la fenêtre sur l'écran pour simuler le décalage visuellement
#             # Elle se décale de 30px vers la gauche à chaque tentative
#             cv2.moveWindow(win_name, 500 - (attempt * 30), 200)
#             cv2.waitKey(500) # On attend 0.5s pour que tu puisses voir l'image
            
#             return raw_val
#         return raw_val

#     # 1. Ressources actuelles
#     current_frame = None 
#     g_raw = get_ressource_img(37, 67, 1230, 1510)
#     e_raw = get_ressource_img(114, 156, 1230, 1510)

#     # 2. Max Elixir
#     human_action_fast(1400, 135) 
#     # time.sleep(0.4)
#     m_e = 0
#     x1_e, x2_e = 1390, 1600
#     tentative = 0
    
#     while (m_e < 1000 or m_e >= 40000000) and tentative < 8:
#         current_frame = None
#         m_e_val = get_clean_scan(180, 220, x1_e, x2_e, "DEBUG_ELIXIR", tentative)
#         m_e = clean_int(m_e_val)
        
#         if m_e < 1000 or m_e >= 40000000:
#             if tentative < 4:
#                 x1_e += 15 # On décale le scan vers la gauche
#                 print(f"{x1_e}")
#                 tentative += 1
#         else:
#             break

#     # 3. Max Or
#     human_action_fast(1400, 55)
#     # time.sleep(0.4)
#     m_g = 0
#     x1_g, x2_g = 1390, 1600
#     tentative = 0

#     while (m_g < 1000 or m_g >= 40000000) and tentative < 8:
#         current_frame = None
#         m_g_val = get_clean_scan(95, 135, x1_g, x2_g, "DEBUG_OR", tentative)
#         m_g = clean_int(m_g_val)

#         if m_g < 1000 or m_g >= 40000000:
#             if tentative < 4:
#                 x1_g += 15
#                 print(f"{x1_g}")
#                 tentative += 1
#         else:
#             break
#     cv2.destroyWindow("DEBUG_OR")
#     human_action_fast(800, 500,variation=100)

#     return clean_int(g_raw), clean_int(e_raw), m_g, m_e

    
# YELLOW = "\033[93m"
# GREEN = "\033[92m"
# RED = "\033[91m"
# RESET = "\033[0m"
# BOLD = "\033[1m"
# BLUE = "\033[94m"
# MAGENTA = "\033[95m"
# CYAN = "\033[96m"
# WHITE = "\033[97m"
# ORANGE = "\033[33m"
# PURPLE = "\033[95m"
# gold, elixir, m_gold, m_elixir = get_all_ressources()

# gold_str = f"{gold:,}".replace(",", " ")
# maxgold_str = f"{m_gold:,}".replace(",", " ")
# elixir_str = f"{elixir:,}".replace(",", " ")
# maxelixir_str = f"{m_elixir:,}".replace(",", " ")


# print(f"{YELLOW}--------------------------------------{RESET}")
# print(f"{YELLOW}Or 🪙   : {gold_str} / {maxgold_str}{RESET}" + (f" {RED}❗PLEINE❗{RESET}" if gold >= (m_gold*0.98) else ""))
# print(f"{PURPLE}Elixir 🟣 : {elixir_str} / {maxelixir_str}{RESET}" + (f" {RED}❗PLEINE❗{RESET}" if elixir >= (m_elixir*0.98) else ""))


# def get_loot_report():
#     """Double scan optimisé pour capturer le butin final."""
#     time.sleep(1) # Un peu plus de temps pour l'animation

#     tentative = 0
#     x1_g, x2_g = 530, 820
#     y1_g, y2_g = 371, 422
    
#     x1_e, x2_e = 530, 820
#     y1_e, y2_e = 429, 480
    
#     global current_frame # Pour être sûr d'accéder à la variable globale
    
#     def get_clean_scan(y1, y2, x1, x2, win_name, attempt):
#         raw_val = get_ressource_img(y1, y2, x1, x2)
#         if current_frame is not None:
#             # On récupère la zone
#             crop = current_frame[y1:y2, x1:x2]
#             # On agrandit l'image (x3) pour mieux voir les détails
#             h, w = crop.shape[:2]
#             zoom = cv2.resize(crop, (w*3, h*3), interpolation=cv2.INTER_NEAREST)
            
#             # Affichage de la fenêtr
            
#             # cv2.imshow(win_name, zoom)

#             # # On déplace la fenêtre sur l'écran pour simuler le décalage visuellement
#             # # Elle se décale de 30px vers la gauche à chaque tentative

#             # cv2.moveWindow(win_name, 500 - (attempt * 30), 200)

#             # cv2.waitKey(500)
            
#              # On attend 0.5s pour que tu puisses voir l'image
            
#             return raw_val
#         return raw_val    

#     screenshot = device.screencap()
#     img_np = np.frombuffer(screenshot, np.uint8)
#     frame = cv2.imdecode(img_np, cv2.IMREAD_COLOR)
            
#     current_frame = None
#     scan_g = get_clean_scan(y1_g, y2_g, x1_g, x2_g, "DEBUG_OR", tentative)
#     scan_e = get_clean_scan(y1_e, y2_e, x1_e, x2_e, "DEBUG_ELIXIR", tentative)





#     current_frame = None
#     g, e = get_ressource_img(y1_g, y2_g, x1_g, x2_g), get_ressource_img(y1_e, y2_e, x1_e, x2_e)

#     time.sleep(0.4)
#     x1_e, x2_e = 530, 820
#     tentative = 0
            
#     while (e < 5000 or e >= 40000000) and tentative < 10:
#         current_frame = None
#         scan_e = get_clean_scan(429, 480, x1_e, x2_e, "DEBUG_ELIXIR", tentative)
#         e = clean_int(scan_e)
                    
#         if e < 5000 or e >= 40000000:
#             tentative += 1
#             if tentative < 10:
#                 x1_e += 50 # On décale le scan vers la gauche
#                 # print(f"{x1_e}")
#                 if tentative % 4 == 0:
#                     x1_e, x2_e = 530, 820
#                     # print(f"{x1_e}")
#         else:
#             break
    

#     time.sleep(0.4)
#     m_g = 0
#     x1_g, x2_g = 530, 820
#     tentative = 0
#     while (g < 5000 or g >= 40000000) and tentative < 10:
#         current_frame = None
#         scan_g = get_clean_scan(429, 480, x1_g, x2_g, "DEBUG_OR", tentative)
#         g = clean_int(scan_g)
#         if g < 5000 or g >= 40000000:
#             tentative += 1
#             if tentative < 10:
#                 x1_g += 50 # On décale le scan vers la gauche
#                 # print(f"{x1_g}")
#                 if tentative % 4 == 0:
#                     x1_g, x2_g = 530, 820
#         else:
#             break
            
#     return g, e



# gold, elixir =get_loot_report() 

# print(f"{gold} {elixir}")