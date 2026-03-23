import cv2
import numpy as np
from ppadb.client import Client as AdbClient
import time
import random
import easyocr
import requests
import subprocess
import os
import math
# --- INITIALISATION ADB ---
# --- INITIALISATION ADB ---





from abd import init_adb
from recherche import recherche_village, demarer_recherche, compo, get_device
from interface import menu, logo, menu_change_ressources, menu_config_ressources, tuto, menu_compo
from attaque import executer_attaque_strategique, deploy_max_camps, get_device_attaque
from wall import chercher_rempart_avec_swipe, chercher_plus, ameliorer_gold, ameliorer_elixir, get_device_wall

device = init_adb()
get_device(device)
get_device_attaque(device)
get_device_wall(device)
current_frame = None
gold, elixir, m_gold, m_elixir = 0, 0, 0, 0
gold_min, elixir_min = 850000, 850000
webhook = None
erreur_scan = 0
reader = easyocr.Reader(['en'], gpu=False)

YELLOW, PURPLE, RESET, RED = "\033[93m", "\033[95m", "\033[0m", "\033[91m"

# --- FONCTIONS OUTILS ---

def human_action(x, y, variation=5):
    global device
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
    global device
    rand_x = x + random.randint(-variation, variation)
    rand_y = y + random.randint(-variation, variation)
    duration = random.randint(80, 150)
    device.shell(f'input swipe {rand_x} {rand_y} {rand_x} {rand_y} {duration}')
    time.sleep(random.uniform(0.1, 0.3))

def get_ressource_img(y1, y2, x1, x2):
    global device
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


def get_clean_scan(y1, y2, x1, x2, win_name, attempt):
    global device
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



def get_all_ressources():
    global device
    global current_frame
    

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
            tentative += 1
            if tentative % 4 == 0:
                x1_e += 15 # On décale le scan vers la gauche
                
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
            tentative += 1
            
            if tentative % 4 == 0:
                x1_g += 15
                # print(f"{x1_g}")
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
    global device
    global current_frame

    # 1. Ressources actuelles
    current_frame = None 
    g = clean_int(get_ressource_img(37, 67, 1230, 1510))
    e = clean_int(get_ressource_img(114, 156, 1230, 1510))



    x1_e, x2_e = 1230, 1510
    tentative = 0
    
    while (e < 1000 or e >= 40000000) and tentative < 8:
        current_frame = None
        e_val = get_clean_scan(180, 220, x1_e, x2_e, "DEBUG_ELIXIR", tentative)
        e = clean_int(e_val)
        
        if e < 1000 or e >= 40000000:
            tentative += 1
            if tentative % 4 == 0:
                x1_e += 15 # On décale le scan vers la gauche
                
        else:
            break


    x1_g, x2_g = 1230, 1510
    tentative = 0

    while (g < 1000 or g >= 40000000) and tentative < 8:
        current_frame = None
        g_val = get_clean_scan(95, 135, x1_g, x2_g, "DEBUG_OR", tentative)
        g = clean_int(g_val)

        if g < 1000 or g >= 40000000:
            tentative += 1
            
            if tentative % 4 == 0:
                x1_g += 15
                # print(f"{x1_g}")
        else:
            break

    return clean_int(g), clean_int(e)

# def get_ressources():
#     global current_frame
#     # On force la capture d'une nouvelle image pour être à jour
#     current_frame = None 
#     time.sleep(0.3)

#     # 1. Lecture de l'OR (Zone en haut à droite)
#     # y1, y2, x1, x2 (à ajuster selon ta résolution)
#     g_val_raw = get_ressource_img(35, 75, 1220, 1550)
    
#     # 2. Lecture de l'ELIXIR (Juste en dessous de l'Or)
#     e_val_raw = get_ressource_img(115, 155, 1220, 1550)

#     # Nettoyage des caractères bizarres (points, virgules, lettres)
#     gold = clean_int(g_val_raw)
#     elixir = clean_int(e_val_raw)

#     return gold, elixir







def get_loot_report():
    global device
    
    """Double scan optimisé pour capturer le butin final.""" # Un peu plus de temps pour l'animation

    tentative = 0
    x1_g, x2_g = 530, 820
    y1_g, y2_g = 371, 422
    
    x1_e, x2_e = 530, 820
    y1_e, y2_e = 429, 480
    
    global current_frame # Pour être sûr d'accéder à la variable globale
    
    def get_clean_scan(y1, y2, x1, x2, win_name, attempt):
        raw_val = get_ressource_img(y1, y2, x1, x2)
        if current_frame is not None:
            # On récupère la zone
            crop = current_frame[y1:y2, x1:x2]
            # On agrandit l'image (x3) pour mieux voir les détails
            h, w = crop.shape[:2]
            zoom = cv2.resize(crop, (w*3, h*3), interpolation=cv2.INTER_NEAREST)
            
            # Affichage de la fenêtr
            
            # cv2.imshow(win_name, zoom)

            # # On déplace la fenêtre sur l'écran pour simuler le décalage visuellement
            # # Elle se décale de 30px vers la gauche à chaque tentative

            # cv2.moveWindow(win_name, 500 - (attempt * 30), 200)

            # cv2.waitKey(500)
            
             # On attend 0.5s pour que tu puisses voir l'image
            
            return raw_val
        return raw_val    

    screenshot = device.screencap()
    img_np = np.frombuffer(screenshot, np.uint8)
    current_frame = cv2.imdecode(img_np, cv2.IMREAD_COLOR)
            

    scan_g = get_clean_scan(y1_g, y2_g, x1_g, x2_g, "DEBUG_OR", tentative)
    scan_e = get_clean_scan(y1_e, y2_e, x1_e, x2_e, "DEBUG_ELIXIR", tentative)


    # On nettoie les valeurs pour avoir des nombres (int)
    g = clean_int(get_ressource_img(y1_g, y2_g, x1_g, x2_g))
    e = clean_int(get_ressource_img(y1_e, y2_e, x1_e, x2_e))
    x1_e, x2_e = 530, 820
    tentative = 0
            
    while (e < 1000 or e >= 40000000) and tentative < 10:
        # current_frame = None
        scan_e = get_clean_scan(429, 480, x1_e, x2_e, "DEBUG_ELIXIR", tentative)
        e = clean_int(scan_e)
                    
        if e < 1000 or e >= 40000000:
            tentative += 1
            if tentative < 10:
                x1_e += 30 # On décale le scan vers la gauche
                # print(f"{x1_e}")
                if tentative % 4 == 0:
                    x1_e, x2_e = 530, 820
                    # print(f"{x1_e}")
        else:
            break
    

    time.sleep(0.4)
    m_g = 0
    x1_g, x2_g = 530, 820
    tentative = 0
    while (g < 1000 or g >= 40000000) and tentative < 10:
        # current_frame = None
        scan_g = get_clean_scan(y1_g, y2_g, x1_g, x2_g, "DEBUG_OR", tentative)
        g = clean_int(scan_g)
        if g < 1000 or g >= 40000000:
            tentative += 1
            if tentative < 10:
                x1_g += 30 # On décale le scan vers la gauche
                # print(f"{x1_g}")
                if tentative % 4 == 0:
                    x1_g, x2_g = 530, 820
        else:
            break
            
    return g, e

def envoyer_discord(url, message):
    if not url: return
    try: requests.post(url, json={"content": message})
    except: pass


def temps_troupe(temps, max_camp):
    ajout_temps = 0
    if max_camp <= 50:
        ajout_temps = 0
    elif max_camp <= 150:
        ajout_temps = 5 
    elif max_camp <= 300:
        ajout_temps = 10
    else:
        ajout_temps = 15
    t = temps + ajout_temps
    return t


error_count_gold = 0
error_count_elixir = 0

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
        gold, elixir, m_gold, m_elixir = get_all_ressources()
        gold_str = f"{gold:,}".replace(",", " ")
        maxgold_str = f"{m_gold:,}".replace(",", " ")
        elixir_str = f"{elixir:,}".replace(",", " ")
        maxelixir_str = f"{m_elixir:,}".replace(",", " ")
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
        print(f"🚀 {YELLOW}Bot lancer{RESET}")
        erreurs_ocr = 0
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
                    time.sleep(random.uniform(2.8 , 3))
                    gold, elixir, m_gold, m_elixir = get_all_ressources()
                    time.sleep(random.uniform(1 , 1.2))
                    demarer_recherche()
                    erreurs_ocr = 0
                    continue
            else:
                erreurs_ocr = 0
            if trouve: 
                executer_attaque_strategique(device, slot, troupe, hero, sort, max_sort, engin, max_camp)

                if troupe == 1: temps_base = 10
                elif troupe == 2: temps_base = 35
                elif troupe == 4: temps_base = 15
                else: temps_base = 15


                t_pillage = temps_troupe(temps_base, max_camp)

                t_pillage_max = t_pillage +random.randint(4 , 7)
                time.sleep(random.uniform(t_pillage, t_pillage_max))

                human_action(113, 683) # Abandon
                human_action(973, 585) # OK
                
                res_g, res_e = get_loot_report()

                # envoyer_discord(webhook, f"✅ Pillage : 💰 {res_g:,} | 🟣 {res_e:,}".replace(",", " "))

                human_action(800, 800) # Retour base
                time.sleep(random.uniform(1.6, 2))
                gold, elixir = get_ressources()
                gold_str = f"{gold:,}".replace(",", " ")
                elixir_str = f"{elixir:,}".replace(",", " ")
                if gold > m_gold and elixir > m_elixir:
                    time.sleep(random.uniform(1, 1.5))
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
                        
                        try:
                            if chercher_rempart_avec_swipe():
                                if chercher_plus():
                                    res_gold, rempart_gold = ameliorer_gold()
                                    if res_gold:
                                        error_count_gold = 0 # Reset si succès
                                        msg = f"@everyone 🤩​ {rempart_gold + 1} Rempart ameliorer en gold !"
                                        print(msg)
                                        envoyer_discord(webhook, msg)
                                    else:
                                        error_count_gold += 1
                                        print(f"⚠️ Gold : Limite 20 atteinte ({error_count_gold}/2)")
                                        
                                        if error_count_gold >= 2:
                                            print("🚨 ENVOIE MESSAGE DISCORD : BOT GOLD BLOQUÉ")
                                            msg = f"@everyone 🚨 Bloquer au rempart or"
                                            print(msg)
                                            envoyer_discord(webhook, msg)
                                            error_count_gold = 0 # Reset après alerte
                            
                            # --- CYCLE ELIXIR ---
                            if chercher_rempart_avec_swipe():
                                if chercher_plus():
                                    res_elixir, rempart_elixir = ameliorer_elixir()
                                    if res_elixir:
                                        error_count_elixir = 0 # Reset si succès
                                        msg = f"@everyone 🤩​ {rempart_elixir + 1} Rempart ameliorer en elixir !"
                                        print(msg)
                                        envoyer_discord(webhook, msg)
                                    else:
                                        error_count_elixir += 1
                                        print(f"⚠️ Elixir : Limite 20 atteinte ({error_count_elixir}/2)")
                                        
                                        if error_count_elixir >= 2:
                                            print("🚨 ENVOIE MESSAGE DISCORD : BOT ELIXIR BLOQUÉ")
                                            msg = f"@everyone 🚨 Bloquer au rempart elixir"
                                            print(msg)
                                            envoyer_discord(webhook, msg)
                                            error_count_elixir = 0 # Reset après alerte
                                    
                        except Exception as e:
                            print(f"⚠️ Erreur système: {e}")
                            time.sleep(5)
                        

                demarer_recherche()
    elif choix == "q":
        break