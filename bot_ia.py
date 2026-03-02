import cv2
import numpy as np
from ppadb.client import Client as AdbClient
from PIL import Image
import time
import io
import random
import easyocr
import requests
from interface import menu, logo, menu_change_ressources

# 1. Initialisation de l'IA
print("⏳ Initialisation de la Vision Haute Précision...")
reader = easyocr.Reader(['en'], gpu=False)

# 2. Connexion ADB
client = AdbClient(host="127.0.0.1", port=5037)
devices = client.devices()
if len(devices) == 0:
    print("❌ Aucun appareil détecté.")
    exit()
device = devices[0]

current_frame = None
gold, elixir, m_gold, m_elixir = 0, 0, 0, 0
webhook_url = "" 

YELLOW = "\033[93m"
PURPLE = "\033[95m"
RESET = "\033[0m"

def send_discord(message):
    if webhook_url:
        try: requests.post(webhook_url, json={"content": message})
        except: print("❌ Erreur Webhook")

def get_ressource_img(y1, y2, x1, x2, debug_name="IA"):
    global current_frame
    if current_frame is None:
        screenshot = device.screencap()
        img_np = np.frombuffer(screenshot, np.uint8)
        current_frame = cv2.imdecode(img_np, cv2.IMREAD_COLOR)
    
    roi = current_frame[y1:y2, x1:x2]
    mask = cv2.inRange(roi, np.array([200, 200, 200]), np.array([255, 255, 255]))
    roi_big = cv2.resize(mask, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC)
    
    cv2.imshow(f"VISION_{debug_name}", roi_big)
    cv2.waitKey(1)

    result = reader.readtext(roi_big, allowlist='0123456789')
    if result:
        result.sort(key=lambda x: x[0][0][0], reverse=True)
        res = "".join(filter(str.isdigit, result[0][1]))
        return res if res else "0"
    return "0"

def get_all_ressources():
    global current_frame
    # 1. SCAN DES MAX
    device.shell('input tap 1400 135') # Info Elixir
    time.sleep(2.0) 
    current_frame = None
    max_e = get_ressource_img(180, 220, 1435, 1580, "MAX_E")
    
    device.shell('input tap 1400 55') # Info Or
    time.sleep(2.0)
    current_frame = None
    max_g = get_ressource_img(95, 135, 1435, 1580, "MAX_G")
    
    device.shell('input tap 500 500') 
    time.sleep(1)

    # 2. SCAN DES ACTUELLES
    current_frame = None
    gold_val = get_ressource_img(36, 68, 1220, 1520, "GOLD")
    elixir_val = get_ressource_img(115, 155, 1220, 1520, "ELIXIR")
    
    # Nettoyage intelligent : On ne coupe que si ça dépasse le Max !
    def smart_trim(val, m_val):
        if not val.isdigit() or not m_val.isdigit(): return val
        # Si on lit 160000 pour un max de 16000 -> On enlève le premier chiffre
        if int(val) > int(m_val) and len(val) > len(m_val):
            return val[1:]
        return val

    return smart_trim(gold_val, max_g), smart_trim(elixir_val, max_e), max_g, max_e

# --- BOUCLE ---
logo()
print("🚀 Mode Vision 2.4 (Smart Trim) activé\n")
g, e, mg, me = get_all_ressources()

try:
    gold, elixir, m_gold, m_elixir = int(g), int(e), int(mg), int(me)
except: pass

print(f"{YELLOW}Or 🪙   : {gold} / {m_gold}{RESET}")
print(f"{PURPLE}Elixir 🟣 : {elixir} / {m_elixir}{RESET}\n")
menu()

while True:
    choix = input("Choix :")
    if choix == "3":
        print("🚨 Rescan en cours...")
        g, e, mg, me = get_all_ressources()
        try:
            gold, elixir, m_gold, m_elixir = int(g), int(e), int(mg), int(me)
            print(f"{YELLOW}Or 🪙   : {gold} / {m_gold}{RESET}")
            print(f"{PURPLE}Elixir 🟣 : {elixir} / {m_elixir}{RESET}\n")
        except: pass
    elif choix == "4":
        webhook_url = input("Colle ton URL Webhook Discord : ")
        send_discord(f"✅ Bot connecté !\n💰 Or: {gold}/{m_gold}\n🟣 Elixir: {elixir}/{m_elixir}")
    elif choix == "q": break