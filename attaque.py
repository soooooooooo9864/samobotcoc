import time
import random
from ppadb.client import Client as AdbClient

# --- TES NOUVELLES POSITIONS (RELEVÉES) ---
# ZONE BAS (Après scroll bas-gauche)
BAS_B = (887, 686)
BAS_G = (156, 107)
BAS_D = (1587, 139)

# ZONE HAUT (Après scroll haut-droite)
HAUT_H = (712, 98)
HAUT_G = (13, 578)
HAUT_D = (1423, 614)

SLOT_1 = (193, 815)

def human_deploy_hard(device, start, end):
    """Appui long fixe 3.5s puis glissade lente pour vider le camp."""
    x1, y1 = start[0] + random.randint(-30, 30), start[1] + random.randint(-30, 30)
    x2, y2 = end[0] + random.randint(-30, 30), end[1] + random.randint(-30, 30)
    
    # 1. L'APPUI LONG (Indispensable pour que les troupes sortent en boucle)
    press_time = random.randint(3200, 4200)
    print(f"⚓ Fixe {press_time}ms en ({x1},{y1})")
    device.shell(f"input swipe {x1} {y1} {x1} {y1} {press_time}")
    
    # 2. LA GLISSADE (Tracé de la ligne)
    move_time = random.randint(2500, 4000)
    print(f"➡️ Glisse vers ({x2},{y2})")
    device.shell(f"input swipe {x1} {y1} {x2} {y2} {move_time}")
    time.sleep(random.uniform(0.4, 0.8))

def scroll_vers(device, cible="bas_gauche"):
    """Scroll diagonal pour atteindre les coins de la map."""
    # Coordonnées de balayage randomisées
    x_mid, y_mid = random.randint(700, 900), random.randint(400, 500)
    
    if cible == "bas_gauche":
        # Pour voir le bas-gauche, on tire l'écran vers le haut-droite
        print("📜 Scroll vers le BAS-GAUCHE...")
        device.shell(f"input swipe {x_mid} {y_mid} {x_mid+400} {y_mid-300} {random.randint(400, 700)}")
    else:
        # Pour voir le haut-droite, on tire l'écran vers le bas-gauche
        print("📜 Scroll vers le HAUT-DROITE...")
        device.shell(f"input swipe {x_mid} {y_mid} {x_mid-400} {y_mid+300} {random.randint(400, 700)}")
    time.sleep(1.2)

def executer_attaque_strategique(device):
    # 1. DEZOOM INITIAL
    for _ in range(2):
        device.shell(f"input swipe 500 500 800 800 200")
        device.shell(f"input swipe 1100 800 800 500 200")
    
    # 2. SÉLECTION TROUPE
    device.shell(f"input tap {SLOT_1[0]} {SLOT_1[1]}")
    time.sleep(0.7)

    # --- PHASE 1 : BAS-GAUCHE ---
    scroll_vers(device, "bas_gauche")
    # On fait un V entre Gauche-Bas et Droite-Bas
    segments_bas = [(BAS_G, BAS_B), (BAS_D, BAS_B)]
    random.shuffle(segments_bas)
    for s, e in segments_bas:
        # Sens du trait aléatoire
        if random.choice([True, False]): human_deploy_hard(device, s, e)
        else: human_deploy_hard(device, e, s)

    # --- PHASE 2 : HAUT-DROITE ---
    # On fait deux scrolls pour bien remonter au fond
    scroll_vers(device, "haut_droite")
    scroll_vers(device, "haut_droite")
    
    segments_haut = [(HAUT_G, HAUT_H), (HAUT_D, HAUT_H)]
    random.shuffle(segments_haut)
    for s, e in segments_haut:
        if random.choice([True, False]): human_deploy_hard(device, s, e)
        else: human_deploy_hard(device, e, s)

    print("✅ Attaque terminée !")

if __name__ == "__main__":
    client = AdbClient(host="127.0.0.1", port=5037)
    if client.devices():
        executer_attaque_strategique(client.devices()[0])