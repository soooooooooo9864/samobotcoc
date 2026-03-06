import cv2
import numpy as np
from ppadb.client import Client as AdbClient
import time
import random
import easyocr
import requests
import logging
import warnings
import os
import subprocess
import keyboard

# --- INITIALISATION ADB AVANT LES IMPORTS LOCAUX ---
def init_adb():
    # On définit le chemin complet vers l'exécutable ADB de BlueStacks
    # Note le "r" avant les guillemets pour gérer les anti-slashs (\)
    adb_path = r"C:\Program Files\BlueStacks_nxt\HD-adb.exe"
    
    try:
        # On lance directement le serveur avec le chemin complet
        print("⏳ Démarrage du serveur ADB BlueStacks...")
        subprocess.run([adb_path, "start-server"], check=True, stdout=subprocess.DEVNULL)
        
        # Connexion au client
        client = AdbClient(host="127.0.0.1", port=5037)
        devices = client.devices()
        
        if len(devices) == 0:
            print("❌ Aucun émulateur détecté. Allume ton émulateur BlueStacks !")
            exit()
            
        return devices[0]
        
    except FileNotFoundError:
        print(f"❌ Erreur : Impossible de trouver HD-adb.exe à l'endroit : {adb_path}")
        exit()
    except Exception as e:
        print(f"❌ Erreur ADB : {e}")
        exit()

device = init_adb()
print(f"✅ Connecté à : {device.serial}")

# --- MAINTENANT ON IMPORTE LE RESTE ---
from recherche import recherche_village, demarer_recherche, compo
from interface import menu, logo, menu_change_ressources, menu_config_ressources, tuto, menu_compo
from attaque import executer_attaque_strategique
current_frame = None
gold, elixir, m_gold, m_elixir = 0, 0, 0, 0
gold_min = 500000  # Valeur par défaut
elixir_min = 500000 # Valeur par défaut
webhook = None
gold_gagner = None
elixir_gagner = None
fini = False
hotkey = None
reader = easyocr.Reader(['en'], gpu=False)


YELLOW, PURPLE, RESET, RED = "\033[93m", "\033[95m", "\033[0m", "\033[91m"

# --- FONCTIONS OUTILS ---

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
    current_frame = None
    time.sleep(random.uniform(0.3, 0.5))
    
    # Lecture des valeurs actuelles (on les garde en string pour le traitement de texte après)
    g_val_raw = get_ressource_img(35, 67, 1220, 1520)
    time.sleep(random.uniform(0.2, 0.4))
    e_val_raw = get_ressource_img(114, 156, 1216, 1500)
    
    # --- Lecture des MAX ---
    human_action(1400, 135) # Info Elixir
    current_frame = None
    time.sleep(random.uniform(0.5, 0.8)) # Petit délai pour que la fenêtre s'ouvre
    max_e_raw = get_ressource_img(180, 220, 1390, 1600)
    
    human_action(1400, 55)  # Info Or
    current_frame = None
    time.sleep(random.uniform(0.5, 0.8))
    max_g_raw = get_ressource_img(95, 135, 1390, 1600)

    # Fonction de secours pour nettoyer les strings et convertir en int proprement
    def clean_int(val):
        try:
            # On enlève tout ce qui n'est pas un chiffre au cas où l'OCR bug
            cleaned = ''.join(filter(str.isdigit, str(val)))
            return int(cleaned) if cleaned else 0
        except:
            return 0

    g_val, e_val = clean_int(g_val_raw), clean_int(e_val_raw)
    max_g, max_e = clean_int(max_g_raw), clean_int(max_e_raw)

    # --- Correction si lecture > max (Ton système de slice) ---
    # On compare les longueurs de string pour voir si l'OCR a ajouté un chiffre en trop au début
    if len(str(g_val)) > len(str(max_g)) and g_val > max_g:
        g_val = clean_int(str(g_val)[1:])
        
    if len(str(e_val)) > len(str(max_e)) and e_val > max_e:
        e_val = clean_int(str(e_val)[1:])

    # --- Sécurité Scan ---
    if max_g <= 1000 or max_e <= 1000:
        print(f"{RED}Scan échoué (valeur trop basse). Merci de rescan avec 3 en zoom/dezoom.{RESET}")
        
    if max_g >= 55000000 or max_e >= 55000000:
        print(f"{RED}Scan délirant (>55M). Merci de rescan avec 3.{RESET}")

    return g_val, e_val, max_g, max_e



def get_ressources():
    global current_frame
    time.sleep(3) # Temps de chargement du village
    current_frame = None
    
    try:
        g_raw = get_ressource_img(36, 68, 1220, 1520)
        e_raw = get_ressource_img(115, 155, 1220, 1500)
        
        # Sécurité : si la lecture est vide, on met "0"
        gold_val = int(g_raw) if (g_raw and g_raw.isdigit()) else 0
        elixir_val = int(e_raw) if (e_raw and e_raw.isdigit()) else 0
        
        return gold_val, elixir_val
    except:
        return 0, 0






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
    except Exception as e:
        print(f"❌ Erreur Webhook : {e}")
        menu(gold_min, elixir_min)
        

















# def get_loot_report():
#     """Lit l'or et l'elixir gagnés sur l'écran de fin de combat."""
#     screenshot = device.screencap()
#     img_np = np.frombuffer(screenshot, np.uint8)
#     frame = cv2.imdecode(img_np, cv2.IMREAD_COLOR)

#     # Zone Or : [y1:y2, x1:x2]
#     roi_gold = frame[370:430, 550:950]
#     # Zone Elixir : [y1:y2, x1:x2]
#     roi_elixir = frame[430:490, 550:960]

#     def clean_ocr(roi):
#         # Prétraitement pour améliorer la lecture (Gris + Seuil)
#         gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
#         _, thresh = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY_INV)
#         res = reader.readtext(thresh, allowlist='0123456789')
#         if res:
#             return "".join(filter(str.isdigit, res[0][1]))
#         return "0"

#     gold_gagne = clean_ocr(roi_gold)
#     elixir_gagne = clean_ocr(roi_elixir)

#     return gold_gagne, elixir_gagne




def get_loot_report():
    try:
        # 1. Capture de l'écran de fin
        time.sleep(1.5)
        screenshot = device.screencap()
        img_np = np.frombuffer(screenshot, np.uint8)
        frame = cv2.imdecode(img_np, cv2.IMREAD_COLOR)

        # 2. Définition des zones (Coordonnées de l'écran de fin)
        # Zone Or : [y1:y2, x1:x2] | Zone Elixir : [y1:y2, x1:x2]
        time.sleep(1)
        roi_gold = frame[370:430, 545:960]
        roi_elixir = frame[430:490, 545:960]

        # 3. Fonction de nettoyage interne
        def clean_value(roi):
            # Prétraitement pour EasyOCR
            gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
            _, thresh = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY_INV)
            
            # Lecture
            res = reader.readtext(thresh, allowlist='0123456789')
            if res:
                digits = "".join(filter(str.isdigit, res[0][1]))
                return int(digits) if digits != "" else 0
            return 0

        # 4. Conversion et retour
        res_gold = clean_value(roi_gold)
        res_elixir = clean_value(roi_elixir)

        return res_gold, res_elixir

    except Exception as e:
        print(f"⚠️ Erreur OCR Butin : {e}")
        return 0, 0





# --- BOUCLE PRINCIPALE ---

logo()
tuto()
print("🚨 Le bot va recuperer vos ressources 🚨\n")
gold, elixir, m_gold, m_elixir = get_all_ressources()

# On prépare les versions formatées (ex: 8450000 -> 8 450 000)
gold_str = f"{gold:,}".replace(",", " ")
maxgold_str = f"{m_gold:,}".replace(",", " ")
elixir_str = f"{elixir:,}".replace(",", " ")
maxelixir_str = f"{m_elixir:,}".replace(",", " ")

print(f"{YELLOW}--------------------------------------{RESET}\n")
if gold >= m_gold:
    print(f"{YELLOW}Or 🪙   : {gold_str} / {maxgold_str}{RESET} {RED}❗​PLEINE❗​{RESET}".replace(",", " "))
else:
    print(f"{YELLOW}Or 🪙   : {gold_str} / {maxgold_str}{RESET}".replace(",", " "))
if elixir >= m_elixir:
    print(f"{PURPLE}Elixir 🟣 : {elixir_str} / {maxelixir_str}{RESET}{RED}❗​PLEINE❗​{RESET}\n".replace(",", " "))
else:
   print(f"{PURPLE}Elixir 🟣 : {elixir_str} / {maxelixir_str}{RESET}\n".replace(",", " ")) 

menu(gold_min, elixir_min)
# Dès que F4 est pressé, il exécute 'stop_bot_urgence'
slot, max_camp, troupe, hero, sort, cree_compo, max_sort, engin = 2, 200, 4, 1, False, True, 11, True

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
            gold_str = f"{gold:,}".replace(",", " ")
            maxgold_str = f"{m_gold:,}".replace(",", " ")
            elixir_str = f"{elixir:,}".replace(",", " ")
            maxelixir_str = f"{m_elixir:,}".replace(",", " ")

            print(f"{YELLOW}--------------------------------------{RESET}\n")
            if gold > m_gold or elixir > m_elixir:
                print(f"{RED}Merci de decaler la camera des interferance peuvent biaser le scan !{RESET}")
            if gold == m_gold:
                print(f"{YELLOW}Or 🪙   : {gold_str} / {maxgold_str}{RESET} {RED}❗​PLEINE❗​{RESET}".replace(",", " "))
            else:
                print(f"{YELLOW}Or 🪙   : {gold_str} / {maxgold_str}{RESET}".replace(",", " "))
            if elixir == m_elixir:
                print(f"{PURPLE}Elixir 🟣 : {elixir_str} / {maxelixir_str}{RESET}{RED}❗​PLEINE❗​{RESET}\n".replace(",", " "))
            else:
                print(f"{PURPLE}Elixir 🟣 : {elixir_str} / {maxelixir_str}{RESET}\n".replace(",", " ")) 
            
        elif choix == "4":
            # webhook = input("URL Webhook Discord :")
            webhook = input("Met ton webhook: ")
            print(f"✅ Webhook ajouté.")
            msg = f"🤖​ Yo je suis pret a faire le sale boulot 🤖​"
            envoyer_discord(webhook, msg)
            menu(gold_min, elixir_min)
        
        elif choix == "5":
            gold_min, elixir_min = menu_config_ressources(gold_min, elixir_min)
            menu(gold_min, elixir_min)


        elif choix == "6":
            slot, max_camp, troupe, hero, sort, cree_compo, max_sort, engin = menu_compo()
            compo(slot, max_camp, troupe, hero, sort, cree_compo, max_sort, engin)
            menu(gold_min, elixir_min)
            
        elif choix == "7":
            erreurs_ocr = 0
            print("🚀 Lancement du bot...")
            demarer_recherche() 

            while True:

                trouve, gold_attaque, elixir_attaque = recherche_village(gold_min, elixir_min)


                
                gold_attaque_str = f"{gold_attaque:,}".replace(",", " ")
                elixir_attaque_str = f"{elixir_attaque:,}".replace(",", " ")

                if gold_attaque == 0 and elixir_attaque == 0:
                    erreurs_ocr += 1
                    if erreurs_ocr >= 3:
                        envoyer_discord(webhook, "⚠️ @everyone Bloqué ! Tentative de déblocage...")
                        time.sleep(random.uniform(0.2, 0.6))
                        human_action(800, 800)
                        human_action(499, 535)
                        time.sleep(random.uniform(3, 4))
                        demarer_recherche()
                        continue
                else:
                    erreurs_ocr = 0



                if trouve: 
                    # if webhook:
                    #     envoyer_discord(webhook, f"🎯 Cible trouvée : {gold_attaque_str} 🪙 / {elixir_attaque_str} 🟣 !")
                    
                    # 3. Attaque
                    executer_attaque_strategique(device, slot, troupe, hero, sort, max_sort, engin)
                    
                    # 4. Attente pillage (on attend que les troupes fassent le travail)
                    print("⏳ Pillage en cours... (30s)")
                    time.sleep(random.uniform(38, 40))
                    
                    # 5. Fin de combat volontaire
                    print("🏳️ Capitulation...")
                    human_action(113, 683) # Bouton Abandonner
                    time.sleep(random.uniform(0.2, 0.6))
                    human_action(973, 585) # Bouton OK
                    
                    # --- ANALYSE DU SCORE ---
                    print("📊 Analyse du butin gagné...")
                    time.sleep(random.uniform(0.7, 1))
                    # On attend que les chiffres s'affichent bien
                    # On récupère les valeurs DÉJÀ nettoyées (ce sont des nombres maintenant)
                    res_gold, res_elixir = get_loot_report()
                
        
                    if webhook:
                        envoyer_discord(webhook, f"✅ Pillage terminé :\n💰 Or : {res_gold} | 🟣 Elixir : {res_elixir}")



                    
                    # 6. RETOUR AU VILLAGE
                    print("🏠 Retour à la base...")
                    human_action(800, 800) 

                    print("🚨 Scan ressources")
                    gold, elixir = get_ressources()
                    gold_str = f"{gold:,}".replace(",", " ")
                    elixir_str = f"{elixir:,}".replace(",", " ")
                    print(f"Gold: {gold} Elixir: {elixir}")

                    if gold == m_gold and elixir == m_elixir:
                        # if gold > or elixir
                        msg_fin = f"@everyone 🎉 RÉSERVES PLEINES ! Or: {gold}/{m_gold} | Elixir: {elixir}/{m_elixir}"
                        fini = True
                        if webhook:
                            envoyer_discord(webhook, msg_fin)
                            print(msg_fin)
                            break
                    
                    demarer_recherche() 
        
        elif choix == "q":
            print("Bye :)")
            break
