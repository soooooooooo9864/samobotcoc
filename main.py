import cv2
import numpy as np
from ppadb.client import Client as AdbClient
import time
import random
import easyocr
import requests
import subprocess
import os
from flask import Flask, request

# --- INITIALISATION ADB ---
def init_adb():
    adb_path = r"C:\Program Files\BlueStacks_nxt\HD-adb.exe"
    try:
        subprocess.run([adb_path, "kill-server"], check=True, stdout=subprocess.DEVNULL)
        time.sleep(1.5)
        subprocess.run([adb_path, "start-server"], check=True, stdout=subprocess.DEVNULL)
        client = AdbClient(host="127.0.0.1", port=5037)
        devices = client.devices()
        if len(devices) == 0:
            print("❌ Aucun émulateur détecté !")
            exit()
        return devices[0]
    except Exception as e:
        print(f"❌ Erreur ADB : {e}")
        exit()

device = init_adb()


from recherche import recherche_village, demarer_recherche, compo
from interface import menu, logo, menu_change_ressources, menu_config_ressources, tuto, menu_compo
from attaque import executer_attaque_strategique

current_frame = None
gold, elixir, m_gold, m_elixir = 0, 0, 0, 0
gold_min, elixir_min = 850000, 850000
webhook = None
erreur_scan = 0
reader = easyocr.Reader(['en'], gpu=False)

YELLOW, PURPLE, RESET, RED = "\033[93m", "\033[95m", "\033[0m", "\033[91m"

# --- FONCTIONS OUTILS ---

def human_action(x, y, variation=15):
    rand_x = x + random.randint(-variation, variation)
    rand_y = y + random.randint(-variation, variation)
    duration = random.randint(80, 150)
    try:
        device.shell(f'input swipe {rand_x} {rand_y} {rand_x} {rand_y} {duration}')
    except:
        pass
    time.sleep(random.uniform(0.6, 1.2))

def human_action_fast(x, y, variation=15):
    rand_x = x + random.randint(-variation, variation)
    rand_y = y + random.randint(-variation, variation)
    duration = random.randint(80, 150)
    device.shell(f'input swipe {rand_x} {rand_y} {rand_x} {rand_y} {duration}')
    time.sleep(random.uniform(0.1, 0.3))

def get_ressource_img(y1, y2, x1, x2):
    global current_frame
    if current_frame is None:
        try:
            screenshot = device.screencap()
            img_np = np.frombuffer(screenshot, np.uint8)
            current_frame = cv2.imdecode(img_np, cv2.IMREAD_COLOR)
        except:
            return "0"
    
    roi = current_frame[y1:y2, x1:x2]
    mask = cv2.inRange(roi, np.array([180, 180, 180]), np.array([255, 255, 255]))
    roi_big = cv2.resize(mask, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC)
    result = reader.readtext(roi_big, allowlist='0123456789')
    if result:
        result.sort(key=lambda x: x[0][0][0], reverse=True)
        return "".join(filter(str.isdigit, result[0][1]))
    return "0"

def clean_int(val, maximum=None):
    try:
        cleaned = ''.join(filter(str.isdigit, str(val)))
        num = int(cleaned) if cleaned else 0
        if maximum and num > maximum: return maximum
        return num
    except: return 0




def get_all_ressources():
    global current_frame
    
    def get_clean_scan(y1, y2, x1, x2, win_name, attempt):
        raw_val = get_ressource_img(y1, y2, x1, x2)
        if current_frame is not None:
            # On récupère la zone
            crop = current_frame[y1:y2, x1:x2]
            # On agrandit l'image (x3) pour mieux voir les détails
            h, w = crop.shape[:2]
            zoom = cv2.resize(crop, (w*3, h*3), interpolation=cv2.INTER_NEAREST)
            
            # Affichage de la fenêtre
            # cv2.imshow(win_name, zoom)
            # # On déplace la fenêtre sur l'écran pour simuler le décalage visuellement
            # # Elle se décale de 30px vers la gauche à chaque tentative
            # cv2.moveWindow(win_name, 500 - (attempt * 30), 200)
            # cv2.waitKey(500) # On attend 0.5s pour que tu puisses voir l'image
            
            return raw_val
        return raw_val

    # 1. Ressources actuelles
    current_frame = None 
    g_raw = get_ressource_img(37, 67, 1230, 1510)
    e_raw = get_ressource_img(114, 156, 1230, 1510)

    # 2. Max Elixir
    human_action_fast(1400, 135) 
    # time.sleep(0.4)
    m_e = 0
    x1_e, x2_e = 1390, 1600
    tentative = 0
    
    while (m_e < 1000 or m_e >= 40000000) and tentative < 8:
        current_frame = None
        m_e_val = get_clean_scan(180, 220, x1_e, x2_e, "DEBUG_ELIXIR", tentative)
        m_e = clean_int(m_e_val)
        
        if m_e < 1000 or m_e >= 40000000:
            if tentative < 4:
                x1_e += 15 # On décale le scan vers la gauche
                # print(f"{x1_e}")
                tentative += 1
        else:
            break

    # 3. Max Or
    human_action_fast(1400, 55)
    # time.sleep(0.4)
    m_g = 0
    x1_g, x2_g = 1390, 1600
    tentative = 0

    while (m_g < 1000 or m_g >= 40000000) and tentative < 8:
        current_frame = None
        m_g_val = get_clean_scan(95, 135, x1_g, x2_g, "DEBUG_OR", tentative)
        m_g = clean_int(m_g_val)

        if m_g < 1000 or m_g >= 40000000:
            if tentative < 4:
                x1_g += 15
                print(f"{x1_g}")
                tentative += 1
        else:
            break
    # cv2.destroyWindow("DEBUG_OR")
    human_action_fast(800, 800, variation=100)

    return clean_int(g_raw), clean_int(e_raw), m_g, m_e



# def get_ressources():
#     global current_frame, m_gold, m_elixir
#     time.sleep(random.uniform(1, 2))
#     current_frame = None
#     g_val_raw = get_ressource_img(35, 67, 1220, 1520)
#     e_val_raw = get_ressource_img(114, 156, 1216, 1500)
#     return clean_int(e_raw, m_elixir)




def get_ressources():
    global current_frame
    # On force la capture d'une nouvelle image pour être à jour
    current_frame = None 
    time.sleep(0.3)

    # 1. Lecture de l'OR (Zone en haut à droite)
    # y1, y2, x1, x2 (à ajuster selon ta résolution)
    g_val_raw = get_ressource_img(35, 75, 1220, 1550)
    
    # 2. Lecture de l'ELIXIR (Juste en dessous de l'Or)
    e_val_raw = get_ressource_img(115, 155, 1220, 1550)

    # Nettoyage des caractères bizarres (points, virgules, lettres)
    gold = clean_int(g_val_raw)
    elixir = clean_int(e_val_raw)

    return gold, elixir







def get_loot_report():
    """Double scan optimisé pour capturer le butin final."""
    time.sleep(random.uniform(0.5, 0.8)) # Un peu plus de temps pour l'animation
    try:
        screenshot = device.screencap()
        img_np = np.frombuffer(screenshot, np.uint8)
        frame = cv2.imdecode(img_np, cv2.IMREAD_COLOR)
            
            # Zones de butin (Or et Elixir)
        roi_g = frame[371:422, 530:820]
        roi_e = frame[429:480, 530:820]

        def proc(roi):
                # 1. Passage en gris
            gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
                # 2. Threshold pour isoler le texte blanc (Seuillage simple)
            _, th = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY) 
                # 3. Agrandissement (INTER_CUBIC est souvent meilleur pour l'OCR)
            roi_big = cv2.resize(th, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
                
                # detail=0 permet d'avoir directement le texte sans les coordonnées
            res = reader.readtext(roi_big, allowlist='0123456789', detail=0)
            return clean_int(res[0]) if res else 0

        g, e = proc(roi_g), proc(roi_e)
            
        if g >= 40000000 or e >= 40000000:
            print(f"Impossible d'avoir Autant de ressources")
            return 0, 0
            
        if g > 0 or e > 0: 
            return g, e
    except Exception as err:
        print(f"DEBUG OCR Loot: {err}")
        pass
            
    return 0, 0

def envoyer_discord(url, message):
    if not url: return
    try: requests.post(url, json={"content": message})
    except: pass


logo()
tuto()
print("🚨 Recup ressources...")
gold, elixir, m_gold, m_elixir = get_all_ressources()

gold_str = f"{gold:,}".replace(",", " ")
maxgold_str = f"{m_gold:,}".replace(",", " ")
elixir_str = f"{elixir:,}".replace(",", " ")
maxelixir_str = f"{m_elixir:,}".replace(",", " ")

slot, max_camp, troupe, hero, sort, cree_compo, max_sort, engin, super_troupe, troupe_str = 2, 200, 4, 1, False, True, 11, True, 0, f"🟡 {YELLOW}Barbare{RESET}"

menu(gold_min, elixir_min, gold_str, maxgold_str, elixir_str, maxelixir_str, gold, m_gold, elixir, m_elixir, troupe_str)


while True:
    choix = input("Choix :")
    if choix == "1":
        gold, elixir, m_gold, m_elixir = menu_change_ressources(gold, elixir, m_gold, m_elixir)
        menu(gold_min, elixir_min, gold_str, maxgold_str, elixir_str, maxelixir_str, gold, m_gold, elixir, m_elixir, troupe_str)
    elif choix == "2":
        print(f"{YELLOW}Or 🪙   : {gold_str} / {maxgold_str}{RESET}" + (f" {RED}❗PLEINE❗{RESET}" if gold >= (m_gold*0.98) else ""))
        print(f"{PURPLE}Elixir 🟣 : {elixir_str} / {maxelixir_str}{RESET}" + (f" {RED}❗PLEINE❗{RESET}" if elixir >= (m_elixir*0.98) else ""))
        print(f" {RED}❗Si sa scan mal bouger dans le village dezoomer des que le scan passe toucher plus, Ou relancer le Bot❗{RESET}")
        
    elif choix == "3":
        time.sleep(1)
        gold, elixir, m_gold, m_elixir = get_all_ressources()
        menu(gold_min, elixir_min, gold_str, maxgold_str, elixir_str, maxelixir_str, gold, m_gold, elixir, m_elixir, troupe_str)
    elif choix == "4":
        webhook = input("Webhook URL : ")
        envoyer_discord(webhook, "🤖 Pret a faire sortir les ressources par les fenetres de l'hdv !")
        menu(gold_min, elixir_min, gold_str, maxgold_str, elixir_str, maxelixir_str, gold, m_gold, elixir, m_elixir, troupe_str)
    elif choix == "5":
        gold_min, elixir_min = menu_config_ressources(gold_min, elixir_min)
        menu(gold_min, elixir_min, gold_str, maxgold_str, elixir_str, maxelixir_str, gold, m_gold, elixir, m_elixir, troupe_str)
    elif choix == "6":
        slot, max_camp, troupe, hero, sort, cree_compo, max_sort, engin, super_troupe, troupe_str = menu_compo()
        if cree_compo:
            compo(slot, max_camp, troupe, hero, sort, max_sort, engin, super_troupe)
        menu(gold_min, elixir_min, gold_str, maxgold_str, elixir_str, maxelixir_str, gold, m_gold, elixir, m_elixir, troupe_str)
    elif choix == "7":
        erreurs_ocr = 0
        print("🚀 Lancement du bot...")
        demarer_recherche() 
        while True:
            trouve, g_atk, e_atk = recherche_village(gold_min, elixir_min)
            if g_atk == 0 and e_atk == 0:
                erreurs_ocr += 1
                print(f"{erreurs_ocr}/3")
                if erreurs_ocr >= 3:
                    if webhook: envoyer_discord(webhook, "⚠️ Bloqué ou village vide ! Je m'en sort")
                    human_action(800, 800)
                    human_action(499, 535)
                    time.sleep(4)
                    demarer_recherche()
                    erreurs_ocr = 0
                    continue
            else:
                erreurs_ocr = 0
            if trouve: 
                executer_attaque_strategique(device, slot, troupe, hero, sort, max_sort, engin)
                if troupe == 2:
                    time.sleep(random.uniform(35, 45))
                elif troupe == 1:
                    time.sleep(random.uniform(20, 25))
                elif troupe == 4:   
                    time.sleep(random.uniform(26, 29))
                human_action(113, 683) # Abandon
                human_action(973, 585) # OK
                
                res_g, res_e = get_loot_report()
                # envoyer_discord(webhook, f"✅ Pillage : 💰 {res_g:,} | 🟣 {res_e:,}".replace(",", " "))

                human_action(800, 800) # Retour base
                gold, elixir = get_ressources()
                if gold > m_gold and elixir > m_elixir:
                    time.sleep(1.2)
                    gold, elixir = get_ressources()
                envoyer_discord(webhook, f"🏴‍☠️​ J'ai Piller : Or : {res_g:,} | Elixir : {res_e:,}\n".replace(",", " "))
                envoyer_discord(webhook, f"💂‍♂️​ Et tu as actuellement : 💰  Or: {gold:,}/{m_gold:,} || 🟣  Elixir: {elixir:,}/{m_elixir:,} dans tes reserve !".replace(",", " "))
                print(f"📊 Stock : 💰  Or: {gold:,}/{m_gold:,} || 🟣  Elixir: {elixir:,}/{m_elixir:,} dnas tes reserve !".replace(",", " "))
                if m_gold > 0 and m_elixir > 0:
                    if gold >= (m_gold * 0.85) and elixir >= (m_elixir * 0.85):
                        msg = f"@everyone🪖​ J'ai presque fini je suis a 85% : Or : {gold:,}/{m_gold:,} || Elixir : {elixir:,}/{m_elixir:,} !".replace(",", " ")
                        print(msg)
                        envoyer_discord(webhook, msg)
                    if gold >= (m_gold * 0.98) and elixir >= (m_elixir * 0.98):
                        msg = f"@everyone 🎉 PLEIN ! Or: {gold:,}/{m_gold:,} || Elixir: {elixir:,}/{m_elixir:,}".replace(",", " ")
                        print(msg)
                        envoyer_discord(webhook, msg)
                        break 

                demarer_recherche()
    elif choix == "q":
        break