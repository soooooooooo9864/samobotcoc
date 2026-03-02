import cv2
import numpy as np
from ppadb.client import Client as AdbClient
import time
import random
import easyocr
import requests
from recherche import recherche_village, demarer_recherche
from interface import menu, logo, menu_change_ressources, menu_config_ressources
from attaque import executer_attaque_strategique
import logging
import warnings

warnings.filterwarnings("ignore", category=UserWarning)
warnings.filterwarnings("ignore", category=UserWarning)
logging.getLogger('easyocr').setLevel(logging.ERROR)

# --- CONFIGURATION ---

reader = easyocr.Reader(['en'], gpu=False)

client = AdbClient(host="127.0.0.1", port=5037)
device = client.devices()[0] # On prend le premier appareil

current_frame = None
gold, elixir, m_gold, m_elixir = 0, 0, 0, 0
gold_min = 150000  # Valeur par défaut
elixir_min = 150000 # Valeur par défaut
webhook = None
gold_gagner = None
elixir_gagner = None

YELLOW, PURPLE, RESET = "\033[93m", "\033[95m", "\033[0m"

# --- FONCTIONS OUTILS ---

def human_action(x, y):
    # Un tap avec une petite pause aléatoire
    rand_x = x + random.randint(-5, 5)
    rand_y = y + random.randint(-5, 5)
    device.shell(f'input tap {rand_x} {rand_y}')
    time.sleep(random.uniform(0.8, 1.2))




def get_ressource_img(y1, y2, x1, x2):
    global current_frame
    if current_frame is None:
        screenshot = device.screencap()
        img_np = np.frombuffer(screenshot, np.uint8)
        current_frame = cv2.imdecode(img_np, cv2.IMREAD_COLOR)
    
    roi = current_frame[y1:y2, x1:x2]
    mask = cv2.inRange(roi, np.array([200, 200, 200]), np.array([255, 255, 255]))
    roi_big = cv2.resize(mask, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC)
    
    result = reader.readtext(roi_big, allowlist='0123456789')
    if result:
        result.sort(key=lambda x: x[0][0][0], reverse=True)
        return "".join(filter(str.isdigit, result[0][1]))
    return "0"




def get_all_ressources():
    global current_frame
    
    # Lecture des MAX
    human_action(1400, 135) # Info Elixir
    current_frame = None
    max_e = get_ressource_img(180, 220, 1435, 1580)
    
    human_action(1400, 55)  # Info Or
    current_frame = None
    max_g = get_ressource_img(95, 135, 1435, 1580)
    
    device.shell('input tap 500 500') # Fermer le menu
    time.sleep(0.5)

    # Lecture des ACTUELLES
    current_frame = None
    g_val = get_ressource_img(36, 68, 1220, 1520)
    e_val = get_ressource_img(115, 155, 1220, 1520)
    
    # Correction si lecture > max
    if int(g_val) > int(max_g) and len(g_val) > len(max_g): g_val = g_val[1:]
    if int(e_val) > int(max_e) and len(e_val) > len(max_e): e_val = e_val[1:]

    return int(g_val), int(e_val), int(max_g), int(max_e)




# def change_value(value, name):
#     global gold, elixir, m_gold, m_elixir, gold_min, elixir_min 
#     if name == "or": gold = value
#     elif name == "elixir": elixir = value
#     elif name == "or_max": m_gold = value
#     elif name == "elixir_max": m_elixir = value
#     elif name == "or_min": gold_min = value
#     elif name == "elixir_min": elixir_min = value
#     print(f"✅ {name} mis à jour.\n")



def envoyer_discord(url, message):
    data = {"content": message}
    try:
        response = requests.post(url, json=data)
        if response.status_code == 204:
            print("📩 Notification envoyée à Discord !")
            menu(gold_min, elixir_min)
    except Exception as e:
        print(f"❌ Erreur Webhook : {e}")
        menu(gold_min, elixir_min)
        


def get_loot_report():
    """Lit l'or et l'elixir gagnés sur l'écran de fin de combat."""
    screenshot = device.screencap()
    img_np = np.frombuffer(screenshot, np.uint8)
    frame = cv2.imdecode(img_np, cv2.IMREAD_COLOR)

    # Zone Or : [y1:y2, x1:x2]
    roi_gold = frame[370:430, 550:950]
    # Zone Elixir : [y1:y2, x1:x2]
    roi_elixir = frame[430:490, 550:950]

    def clean_ocr(roi):
        # Prétraitement pour améliorer la lecture (Gris + Seuil)
        gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY_INV)
        res = reader.readtext(thresh, allowlist='0123456789')
        if res:
            return "".join(filter(str.isdigit, res[0][1]))
        return "0"

    gold_gagne = clean_ocr(roi_gold)
    elixir_gagne = clean_ocr(roi_elixir)

    return gold_gagne, elixir_gagne





# --- BOUCLE PRINCIPALE ---

logo()
print("🚨 Le bot va recuperer vos ressources 🚨\n")
gold, elixir, m_gold, m_elixir = get_all_ressources()
print(f"{YELLOW}--------------------------------------{RESET}\n")
print(f"{YELLOW}Or 🪙   : {gold} / {m_gold}{RESET}")
print(f"{PURPLE}Elixir 🟣 : {elixir} / {m_elixir}{RESET}\n")
menu(gold_min, elixir_min)

while True:
    choix = input("Choix :")
    
    if choix == "1":
        gold, elixir, m_gold, m_elixir = menu_change_ressources(gold, elixir, m_gold, m_elixir)
        menu(gold_min, elixir_min)

    elif choix == "2":
        print(f"\n{YELLOW}Or 🪙   : {gold} / {m_gold}{RESET}")
        print(f"{PURPLE}Elixir 🟣 : {elixir} / {m_elixir}{RESET}\n")
        menu(gold_min, elixir_min)
    elif choix == "3":
        print("🚨 Rescan en cours...\n")
        gold, elixir, m_gold, m_elixir = get_all_ressources()
        print(f"{YELLOW}Or 🪙   : {gold} / {m_gold}{RESET}")
        print(f"{PURPLE}Elixir 🟣 : {elixir} / {m_elixir}{RESET}\n")
        menu(gold_min, elixir_min)
        
    elif choix == "4":
        # webhook = input("URL Webhook Discord :")
        webhook = "https://discordapp.com/api/webhooks/1477945703404929075/dqByCvdLLT2MhndgJxwYJs8Re4uP1wlg3L55Hn1lQRykaQ9AChsQwr_srSYa_3nsPkeq"
        print(f"✅ Webhook ajouté.")
        msg = f"🤖​ Yo je suis pret a faire le sale boulot 🤖​"
        envoyer_discord(webhook, msg)
        menu(gold_min, elixir_min)
    
    elif choix == "5":
        gold_min, elixir_min = menu_config_ressources(gold_min, elixir_min)
        menu(gold_min, elixir_min)
    elif choix == "6":
        print("🚀 Lancement du bot (Mode Speed Farming)...")
        while True:
            # 1. On s'assure d'être sur l'écran de recherche
            demarer_recherche() 
            
            # 2. Recherche du village
            trouve, gold_attaque, elixir_attaque = recherche_village(gold_min, elixir_min)
            
            if trouve: 
                if webhook:
                    envoyer_discord(webhook, f"🎯 Cible trouvée : {gold_attaque} 🪙 / {elixir_attaque} 🟣 !")
                
                # 3. Attaque
                executer_attaque_strategique(device)
                
                # 4. Attente pillage
                print("⏳ Pillage en cours... (60s)")
                time.sleep(60)
                
                # 5. Capitulation
                print("🏳️ Capitulation...")
                human_action(113, 683) # Bouton Abandonner
                time.sleep(1)
                human_action(973, 585) # Bouton OK
                
                # --- NOUVEAU : On attend l'affichage du score ---
                print("📊 Analyse du butin gagné...")
                time.sleep(2) 
                gold_gagner, elixir_gagner = get_loot_report()
                
                # 6. RETOUR AU VILLAGE
                print("🏠 Retour à la base...")
                human_action(800, 840) # Bouton Rentrer
                
                if webhook:
                    envoyer_discord(webhook, f"✅ Pillage terminé :\n💰 Or : {gold_gagner} | 🟣 Elixir : {elixir_gagner}")
                
                # Pause pour le rechargement du village
                time.sleep(5)
        
    elif choix == "q":
        print("Bye :)")
        break