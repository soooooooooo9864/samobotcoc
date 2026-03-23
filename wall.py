import cv2
import numpy as np
from ppadb.client import Client as AdbClient
import time
import random
import easyocr
import subprocess
import socket
# --- INITIALISATION ---
device = None
reader = easyocr.Reader(['en'], gpu=False)

def get_device_wall(get_device):
    global device
    device = get_device
    return



# def init_adb():
#     device = None
#     compteur = 0
#     port = []
#     devices = []
#     subprocess.run([r"C:\Program Files\BlueStacks_nxt\HD-Adb.exe", f"start-server"], capture_output=True, text=False)
#     client = AdbClient(host="127.0.0.1", port=5037)

#     for i in range(5555, 5700):
        
#         s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
#         s.settimeout(0.1)
#         result = s.connect_ex(('127.0.0.1', i))
        
#         if compteur == 2:
#             # for j in range(len(port)):
#                 # print(f"127.0.0.1:{port[j]}")
#             s.close()
#             break
#         if result == 0 :
#             port.append(i)
#             compteur += 1
#             continue
        
#         s.close()

#     compteur = 0


#     for p in port:
#         c = client.remote_connect(f"127.0.0.1",p)
#         if c:
#             device = client.device(f"127.0.0.1:{p}")
#             devices.append(device)
#             # print(f"{device}")
#             compteur += 1
#         else:
#             print("Aucun Emulateur trouver")
#             device_rep = None
#             return device_rep
#     print(f"\n🔍​ Emulateur trouver (2 max):")
#     if compteur == 1:
#         print(f"​✅​ Connecter sur le port : 127.0.0.1:{port[0]}")
#         subprocess.run([r"C:\Program Files\BlueStacks_nxt\HD-Adb.exe", f"connect 127.0.0.1:{p}"], capture_output=True, text=False)
#         device_rep = devices[0]
#         return device_rep
#         pass
#     if compteur > 1:
#         print(f"\n1 |Emmulateur 127.0.0.1:{port[0]} \n")
#         print(f"\n2 |Emmulateur 127.0.0.1:{port[1]} \n")
#         rep = int(input("Choisiser l'emulateur (ex 1):"))
#         device_rep = devices[rep-1]
#         print(f"​✅​ Connecter sur le port : 127.0.0.1:{port[rep-1]}")
#         subprocess.run([r"C:\Program Files\BlueStacks_nxt\HD-Adb.exe", f"connect 127.0.0.1:{port[rep-1]}"], capture_output=True, text=False)
#         return device_rep





# device = init_adb()






# Variables de contrôle pour l'alerte
error_count_gold = 0
error_count_elixir = 0

# --- FONCTIONS TURBO ---

def human_action_fast(x, y, variation=8):
    rand_x = x + random.randint(-variation, variation)
    rand_y = y + random.randint(-variation, variation)
    duration = random.randint(50, 100)
    device.shell(f'input swipe {rand_x} {rand_y} {rand_x} {rand_y} {duration}')
    time.sleep(random.uniform(0.05, 0.15))

def human_action_ultrafast(x, y, variation=4):
    rand_x = x + random.randint(-variation, variation)
    rand_y = y + random.randint(-variation, variation)
    duration = random.randint(30, 70)
    device.shell(f'input swipe {rand_x} {rand_y} {rand_x} {rand_y} {duration}')
    time.sleep(random.uniform(0.005, 0.02))

def human_swipe(x1, y1, x2, y2):
    v = 20
    rx1, ry1 = x1 + random.randint(-v, v), y1 + random.randint(-v, v)
    rx2, ry2 = x2 + random.randint(-v, v), y2 + random.randint(-v, v)
    duration = random.randint(180, 300)
    device.shell(f'input swipe {rx1} {ry1} {rx2} {ry2} {duration}')
    time.sleep(random.uniform(0.4, 0.7))

# --- RECHERCHE OCR OPTIMISÉE ---

def recherche_ajouter():
    Y1, Y2, X1, X2 = 700, 780, 650, 900
    screenshot = device.screencap()
    frame = cv2.imdecode(np.frombuffer(screenshot, np.uint8), cv2.IMREAD_COLOR)
    if frame is not None:
        crop = frame[Y1:Y2, X1:X2]
        results = reader.readtext(crop)
        for (bbox, text, prob) in results:
            t = text.lower()
            if any(x in t for x in ["outer", "ajouter", "ajou"]):
                (tl, tr, br, bl) = bbox
                cx, cy = int(X1 + (tl[0] + br[0]) / 2), int(Y1 + (tl[1] + br[1]) / 2)
                human_action_fast(cx, cy,variation=2)
                return True
    return False

def recherche_supprimer():
    Y1, Y2, X1, X2 = 700, 780, 200, 700
    screenshot = device.screencap()
    frame = cv2.imdecode(np.frombuffer(screenshot, np.uint8), cv2.IMREAD_COLOR)
    if frame is not None:
        crop = frame[Y1:Y2, X1:X2]
        results = reader.readtext(crop)
        for (bbox, text, prob) in results:
            t = text.lower()
            if any(x in t for x in ["pp", "supp", "rim", "mer"]):
                (tl, tr, br, bl) = bbox
                cx, cy = int(X1 + (tl[0] + br[0]) / 2), int(Y1 + (tl[1] + br[1]) / 2)
                human_action_fast(cx, cy)
                return True
    return False


def chercher_plus():
    time.sleep(0.2)
    Y1, Y2, X1, X2 = 700, 780, 400, 1500
    for _ in range(2):
        screenshot = device.screencap()
        frame = cv2.imdecode(np.frombuffer(screenshot, np.uint8), cv2.IMREAD_COLOR)
        if frame is not None:
            results = reader.readtext(frame[Y1:Y2, X1:X2])
            for (bbox, text, prob) in results:
                t = text.lower()
                if any(x in t for x in ["plus", "lus", "us"]):
                    (tl, tr, br, bl) = bbox
                    human_action_fast(int(X1 + (tl[0] + br[0]) / 2), int(Y1 + (tl[1] + br[1]) / 2),variation=2)
                    return True
        time.sleep(0.2)
    return False

def chercher_rempart_avec_swipe():
    # Ouverture menu ouvriers
    human_action_fast(788, 55)
    time.sleep(0.6) 
    
    Y1, Y2, X1, X2 = 158, 680, 580, 850
    
    for tentative in range(4):
        screenshot = device.screencap()
        frame = cv2.imdecode(np.frombuffer(screenshot, np.uint8), cv2.IMREAD_COLOR)
        if frame is None: continue

        results = reader.readtext(frame[Y1:Y2, X1:X2])
        for (bbox, text, prob) in results:
            if "empart" in text.lower():
                (tl, tr, br, bl) = bbox
                abs_x_debut = int(X1 + tl[0]) 
                abs_y_haut = int(Y1 + tl[1])
                abs_y_bas = int(Y1 + br[1])

                # Calibration de la zone de lecture du chiffre
                scan_x1 = abs_x_debut + 110
                scan_x2 = scan_x1 + 75
                scan_y1 = abs_y_haut - 4
                scan_y2 = abs_y_bas + 4
                
                multi_crop = frame[scan_y1:scan_y2, scan_x1:scan_x2]
                if multi_crop.size > 0:
                    multi_results = reader.readtext(multi_crop)
                    raw_val = multi_results[0][1] if multi_results else "0"
                    nombre = "".join(filter(str.isdigit, raw_val))
                    
                    # On clique sur la ligne pour aller au village
                    cx = int(X1 + (tl[0] + br[0]) / 2)
                    cy = int(Y1 + (tl[1] + br[1]) / 2)
                    human_action_fast(cx, cy)
                    
                    return int(nombre) if nombre else 0

        human_swipe(950, 500, 950, 250)
        time.sleep(0.4)
    return None



# --- LOGIQUES D'ACHAT TURBO ---

def ameliorer_gold(nb_restant):
    rempart_gold = 0
    # Si nb <= 9, le bouton +10 n'est pas là, donc on décale le pixel
    pixel_x = 930 if nb_restant > 9 else 927 # Exemple: 710 est ton pixel décalé

    for i in range(20):
        screenshot = device.screencap()
        frame = cv2.imdecode(np.frombuffer(screenshot, np.uint8), cv2.IMREAD_COLOR)
        if frame is not None:
            pix = frame[646, pixel_x]
            hsv = cv2.cvtColor(np.uint8([[pix]]), cv2.COLOR_BGR2HSV)[0][0]
            
            is_red = (hsv[0] < 15 or hsv[0] > 165) and hsv[1] > 50
            is_white = hsv[1] < 40 and hsv[2] > 180
            time.sleep(0.3)
            if is_red:
                if i > 0:
                    recherche_supprimer()
                    human_action_fast(917, 700, variation=3) 
                    human_action_fast(973, 581)
                    time.sleep(0.3) 
                    return True, i
                else:
                    human_action_fast(973, 581)
                    time.sleep(0.3)
                    return True, 0
            if is_white:
                recherche_ajouter()
                
    human_action_fast(917, 700) 
    human_action_fast(973, 581)
    time.sleep(0.3)
    return False, 0

def ameliorer_elixir(nb_restant):
    time.sleep(0.5)
    pixel_x = 1107 if nb_restant > 9 else 1005 # Exemple: 880 est ton pixel décalé

    for i in range(20):
        screenshot = device.screencap()
        frame = cv2.imdecode(np.frombuffer(screenshot, np.uint8), cv2.IMREAD_COLOR)
        if frame is not None:
            pix = frame[646, pixel_x]
            hsv = cv2.cvtColor(np.uint8([[pix]]), cv2.COLOR_BGR2HSV)[0][0]
            
            is_red = (hsv[0] < 15 or hsv[0] > 165) and hsv[1] > 50
            is_white = hsv[1] < 40 and hsv[2] > 180
            time.sleep(0.3)
            if is_red:
                if i > 0:
                    recherche_supprimer()
                    human_action_fast(1096, 700) 
                    human_action_fast(973, 581) 
                    return True, i
                else:
                    human_action_fast(973, 581)
                    return True, 0
            
            if is_white:
                recherche_ajouter()
                time.sleep(0.3)

    human_action_fast(1096, 700) 
    human_action_fast(973, 581)
    return False, 0











# def ameliorer_elixir():
#     rempart_elixir = 0
#     """Renvoie True si fini par manque d'elixir, False si atteint 20 itérations"""
#     for i in range(20):
#         screenshot = device.screencap()
#         frame = cv2.imdecode(np.frombuffer(screenshot, np.uint8), cv2.IMREAD_COLOR)

#         if frame is not None:
#             # Vérification des dimensions pour éviter l'erreur d'indice
#             height, width, _ = frame.shape
#             posX, posY = 1009, 646
            
#             if posY < height and posX < width:
#                 pix = frame[posY, posX] # OpenCV utilise [y, x]
#                 # On s'assure que pix est bien un format compatible pour cvtColor
#                 pixel_np = np.uint8([[pix]])
#                 hsv = cv2.cvtColor(pixel_np, cv2.COLOR_BGR2HSV)[0][0]
                
#                 is_red = (hsv[0] < 15 or hsv[0] > 165) and hsv[1] > 50
#                 is_white = hsv[1] < 40 and hsv[2] > 180
            
#             # if frame is not None:
#             #     pix = frame[646, 1193]
#             #     hsv = cv2.cvtColor(np.uint8([[pix]]), cv2.COLOR_BGR2HSV)[0][0]
#             #     is_red = (hsv[0] < 15 or hsv[0] > 165) and hsv[1] > 50
#             #     is_white = hsv[1] < 40 and hsv[2] > 180           

#             if is_red:
#                 if i > 0:
#                     recherche_supprimer()
#                     human_action_fast(1094, 700) 
#                     human_action_fast(973, 581) 
#                     rempart_elixir = i     
#                     return True, rempart_elixir # Succès : plus d'elixir
#                 else:
#                     print("Pas assez d'elixir")
#                     rempart_elixir = 0
#                     return True, rempart_elixir
#             if is_white:
#                 recherche_ajouter()
#     human_action_fast(1094, 700) 
#     human_action_fast(973, 581)
#     time.sleep(random.uniform(0.4, 0.7))
#     return False, rempart_elixir # Echec : Boucle de 20 atteinte

# --- BOUCLE INFINIE ---




# try:
#     # --- CYCLE GOLD ---
#     if chercher_rempart_avec_swipe():
#         if chercher_plus():
#             res_gold = ameliorer_gold()
#             if res_gold:
#                 error_count_gold = 0 # Reset si succès
#             else:
#                 error_count_gold += 1
#                 print(f"⚠️ Gold : Limite 20 atteinte ({error_count_gold}/2)")
                
#                 if error_count_gold >= 2:
#                     print("🚨 ENVOIE MESSAGE DISCORD : BOT GOLD BLOQUÉ")
#                     error_count_gold = 0 # Reset après alerte
    
#     # --- CYCLE ELIXIR ---
#     if chercher_rempart_avec_swipe():
#         if chercher_plus():
#             res_elixir = ameliorer_elixir()
#             if res_elixir:
#                 error_count_elixir = 0 # Reset si succès
#             else:
#                 error_count_elixir += 1
#                 print(f"⚠️ Elixir : Limite 20 atteinte ({error_count_elixir}/2)")
                
#                 if error_count_elixir >= 2:
#                     print("🚨 ENVOIE MESSAGE DISCORD : BOT ELIXIR BLOQUÉ")
#                     error_count_elixir = 0 # Reset après alerte
            
# except Exception as e:
#     print(f"⚠️ Erreur système: {e}")
#     time.sleep(5)



# try:
#     # --- CYCLE GOLD ---
#     # La fonction renvoie maintenant le NOMBRE (ex: 25) ou None
#     nb_remparts = chercher_rempart_avec_swipe() 
    
#     if nb_remparts is not None:
#         if chercher_plus():
#             # On passe le nombre à la fonction pour choisir le bon pixel
#             res_gold, rempart_gold = ameliorer_gold(nb_remparts)
            
#             if res_gold:
#                 error_count_gold = 0 
#                 print(f"✅ Succès Gold : {rempart_gold} remparts faits.")
#             else:
#                 error_count_gold += 1
#                 print(f"⚠️ Gold : Problème ou limite atteinte ({error_count_gold}/2)")
                
#                 if error_count_gold >= 2:
#                     print("🚨 ALERTE DISCORD : BOT GOLD BLOQUÉ")
#                     error_count_gold = 0 

#     # --- CYCLE ELIXIR ---
#     # On rescale pour mettre à jour le nombre après les modifs Gold
#     nb_remparts = chercher_rempart_avec_swipe()
    
#     if nb_remparts is not None:
#         if chercher_plus():
#             # On passe aussi le nombre ici
#             res_elixir, rempart_elixir = ameliorer_elixir(nb_remparts)
            
#             if res_elixir:
#                 error_count_elixir = 0 
#                 print(f"✅ Succès Elixir : {rempart_elixir} remparts faits.")
#             else:
#                 error_count_elixir += 1
#                 print(f"⚠️ Elixir : Problème ou limite atteinte ({error_count_elixir}/2)")
                
#                 if error_count_elixir >= 2:
#                     print("🚨 ALERTE DISCORD : BOT ELIXIR BLOQUÉ")
#                     error_count_elixir = 0 
            
# except Exception as e:
#     print(f"⚠️ Erreur système: {e}")
#     time.sleep(5)