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

def human_tap(x, y, variation=5):
    rand_x = x + random.randint(-variation, variation)
    rand_y = y + random.randint(-variation, variation)
    device.shell(f'input tap {rand_x} {rand_y}')

def human_action(x, y, var_pos=10, attente_min=0.8, attente_max=1.4):
    human_tap(x, y, variation=var_pos)
    temps_humain = random.uniform(attente_min, attente_max)
    # print(f"🖱️ Tap ({x},{y}) | Pause: {round(temps_humain, 2)}s")
    time.sleep(temps_humain)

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
        
        cv2.imshow(f"RECHERCHE_{debug_name}", roi_big)
        cv2.waitKey(1)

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

def demarer_recherche():
    print("🛰️ Ouverture du menu d'attaque...")
    human_action(150, 830, var_pos=10, attente_min=1.0, attente_max=1.5)

    print("🔍 Clic sur 'Trouver une partie'...")
    # Bouton Multijoueur
    human_action(450, 650, var_pos=10, attente_min=0.5, attente_max=2.0)
    
    # Confirmation / Recherche (Bouton loupe)
    human_action(1420, 806, var_pos=10, attente_min=0.5, attente_max=1.5)
    
    print("☁️ Attente des nuages...")
    time.sleep(3) 

def recherche_village(gold_min, elixir_min):
    global current_frame
    print("\n🔴 Analyse du village...")
    current_frame = None 
    
    # Coordonnées ajustées pour les ressources en haut à gauche pendant l'attaque
    gold = get_ressource_img(130, 155, 80, 260, "Or_Village")
    elixir = get_ressource_img(175, 200, 80, 260, "Elixir_Village")
    
    print(f"💰 Or: {gold} | 🟣 Elixir: {elixir}")

    # Sécurité Anti-Hallucination
    if gold > 2000000: 
        print("⚠️ Chiffre suspect, on ignore.")
        gold = 0

    # --- CRITÈRES DE RENTABILITÉ ---
    # Tu peux changer ces valeurs selon tes besoins
    if gold >= gold_min or elixir >= elixir_min:
        print("✅ VILLAGE RENTABLE !")
        return True, gold, elixir
    else:
        print("❌ Pas assez riche... Suivant !")
        # Bouton "Suivant" (En bas à droite)
        human_action(1417, 638, var_pos=15, attente_min=3.5, attente_max=5.0)
        return False, gold, elixir

