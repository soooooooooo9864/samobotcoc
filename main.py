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
gold_min, elixir_min = 500000, 500000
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
    current_frame = None
    time.sleep(random.uniform(0.5, 0.8))
    g_val_raw = get_ressource_img(35, 67, 1220, 1520)
    e_val_raw = get_ressource_img(114, 156, 1216, 1500)
    
    human_action(1400, 135) # Info Elixir
    current_frame = None
    time.sleep(random.uniform(0.8, 1.2))
    max_e_raw = get_ressource_img(180, 220, 1390, 1600)
    
    human_action(1400, 55)  # Info Or
    current_frame = None
    time.sleep(random.uniform(0.8, 1.2))
    max_g_raw = get_ressource_img(95, 135, 1390, 1600)

    human_action(800, 800)
    m_g, m_e = clean_int(max_g_raw), clean_int(max_e_raw)
    return clean_int(g_val_raw, m_g), clean_int(e_val_raw, m_e), m_g, m_e




def get_ressources():
    global current_frame, m_gold, m_elixir
    time.sleep(random.uniform(4, 6)) # Attente retour base
    current_frame = None
    g_raw = get_ressource_img(36, 68, 1220, 1520)
    e_raw = get_ressource_img(115, 155, 1220, 1500)
    return clean_int(g_raw, m_gold), clean_int(e_raw, m_elixir)

def get_loot_report():
    """Double scan pour éviter le bug du 'Butin : 0' pendant l'animation."""
    for _ in range(2):
        time.sleep(random.uniform(1, 1.5))
        try:
            screenshot = device.screencap()
            img_np = np.frombuffer(screenshot, np.uint8)
            frame = cv2.imdecode(img_np, cv2.IMREAD_COLOR)
            roi_g = frame[365:435, 510:970]
            roi_e = frame[425:495, 510:970]
            def proc(roi):
                gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
                th = cv2.threshold(gray, 180, 255, cv2.THRESH_BINARY_INV)[1]
                res = reader.readtext(th, allowlist='0123456789')
                return clean_int(res[0][1]) if res else 0
            g, e = proc(roi_g), proc(roi_e)
            if g > 0 or e > 0: return g, e
        except: pass
    return 0, 0

def envoyer_discord(url, message):
    if not url: return
    try: requests.post(url, json={"content": message})
    except: pass



# --- BOUCLE PRINCIPALE ---
logo()
tuto()
print("🚨 Sync ressources...")
gold, elixir, m_gold, m_elixir = get_all_ressources()

gold_str = f"{gold:,}".replace(",", " ")
maxgold_str = f"{m_gold:,}".replace(",", " ")
elixir_str = f"{elixir:,}".replace(",", " ")
maxelixir_str = f"{m_elixir:,}".replace(",", " ")

print(f"{YELLOW}--------------------------------------{RESET}")
print(f"{YELLOW}Or 🪙   : {gold_str} / {maxgold_str}{RESET}" + (f" {RED}❗PLEINE❗{RESET}" if gold >= (m_gold*0.98) else ""))
print(f"{PURPLE}Elixir 🟣 : {elixir_str} / {maxelixir_str}{RESET}" + (f" {RED}❗PLEINE❗{RESET}" if elixir >= (m_elixir*0.98) else ""))
print(f"{YELLOW}--------------------------------------{RESET}\n")

menu(gold_min, elixir_min)
slot, max_camp, troupe, hero, sort, cree_compo, max_sort, engin = 2, 200, 4, 1, False, True, 11, True

while True:
    choix = input("Choix :")
    if choix == "1":
        gold, elixir, m_gold, m_elixir = menu_change_ressources(gold, elixir, m_gold, m_elixir)
        menu(gold_min, elixir_min)
    elif choix == "3":
        gold, elixir, m_gold, m_elixir = get_all_ressources()
        menu(gold_min, elixir_min)
    elif choix == "4":
        webhook = input("Webhook URL : ")
        envoyer_discord(webhook, "🤖 Pret a faire sortir les ressources par les fenetres de l'hdv !")
        menu(gold_min, elixir_min)
    elif choix == "5":
        gold_min, elixir_min = menu_config_ressources(gold_min, elixir_min)
        menu(gold_min, elixir_min)
    elif choix == "6":
        slot, max_camp, troupe, hero, sort, cree_compo, max_sort, engin = menu_compo()
        compo(slot, max_camp, troupe, hero, sort, cree_compo, max_sort, engin)
        menu(gold_min, elixir_min)
    elif choix == "7":
        print("🚀 Lancement du bot...")
        demarer_recherche() 
        while True:
            trouve, g_atk, e_atk = recherche_village(gold_min, elixir_min)
            if gold == 0 and elixir == 0:
                erreur_scan += 1
            if trouve: 
                executer_attaque_strategique(device, slot, troupe, hero, sort, max_sort, engin)
                time.sleep(random.uniform(38, 42))
                human_action(113, 683) # Abandon
                time.sleep(random.uniform(0.5, 1))
                human_action(973, 585) # OK
                
                res_g, res_e = get_loot_report()
                envoyer_discord(webhook, f"✅ Pillage : 💰 {res_g:,} | 🟣 {res_e:,}".replace(",", " "))
                
                human_action(800, 800) # Retour base
                gold, elixir = get_ressources()
                
                print(f"📊 Stock : Or {gold:,} | Elixir {elixir:,}".replace(",", " "))

                if gold >= (m_gold * 0.98) and elixir >= (m_elixir * 0.98):
                    msg = f"@everyone 🎉 PLEIN ! Or: {gold}/{m_gold} | Elixir: {elixir}/{m_elixir}"
                    print(msg)
                    envoyer_discord(webhook, msg)
                    break 
                demarer_recherche()
    elif choix == "q":
        break