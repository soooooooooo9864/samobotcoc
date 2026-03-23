import cv2
import numpy as np
from ppadb.client import Client
import easyocr
import time
import random
# Connexion à l'émulateur
client = Client(host="127.0.0.1", port=5037) # Vérifie ton port ADB
devices = client.devices()
reader = easyocr.Reader(['en'], gpu=False)
if not devices:
    print("Aucun appareil trouvé")
    exit()

device = devices[0]

# def voir_pixel():
#     print("Captures en cours... Appuie sur 'q' pour quitter.")
    
#     while True:
#         # 1. Prendre le screenshot
#         screenshot = device.screencap()
#         frame = cv2.imdecode(np.frombuffer(screenshot, np.uint8), cv2.IMREAD_COLOR)

#         if frame is not None:
#             # Coordonnées à tester
#             posX, posY = 1108, 646
            
#             # 2. Dessiner une croix et un cercle pour bien voir
#             # Cercle autour du point
#             cv2.circle(frame, (posX, posY), 10, (0, 0, 255), 2)
#             # Ligne horizontale (croix)
#             cv2.line(frame, (posX - 20, posY), (posX + 20, posY), (0, 0, 255), 1)
#             # Ligne verticale (croix)
#             cv2.line(frame, (posX, posY - 20), (posX, posY + 20), (0, 0, 255), 1)

#             # 3. Afficher la couleur HSV du pixel visé sur l'image
#             pix = frame[posY, posX]
#             hsv = cv2.cvtColor(np.uint8([[pix]]), cv2.COLOR_BGR2HSV)[0][0]
#             text = f"X:{posX} Y:{posY} | HSV:{hsv}"
#             cv2.putText(frame, text, (posX - 100, posY - 30), 
#                         cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

#             # 4. Redimensionner pour que ça rentre sur ton écran PC (optionnel)
#             display_frame = cv2.resize(frame, (0, 0), fx=0.7, fy=0.7)
            
#             # 5. Affichage
#             cv2.imshow("Debug Coordonnees", display_frame)

#         # Quitter avec la touche 'q'
#         if cv2.waitKey(1) & 0xFF == ord('q'):
#             break

#     cv2.destroyAllWindows()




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


while True:
    # 1. Zone du menu ouvrier (1600x900)
    Y1, Y2, X1, X2 = 158, 680, 580, 850
    
    screenshot = device.screencap()
    if screenshot is None: continue
    
    frame = cv2.imdecode(np.frombuffer(screenshot, np.uint8), cv2.IMREAD_COLOR)
    if frame is None: continue

    debug_img = frame.copy()
    
    # OCR sur la zone du menu
    menu_crop = frame[Y1:Y2, X1:X2]
    results = reader.readtext(menu_crop)
    
    for (bbox, text, prob) in results:
        t = text.lower()
        
        # On cible le mot "Rempart"
        if "empart" in t:
            (tl, tr, br, bl) = bbox
            
            # Coordonnées du début du mot (le "R")
            abs_x_debut = int(X1 + tl[0]) 
            abs_y_haut = int(Y1 + tl[1])
            abs_y_bas = int(Y1 + br[1])

            # ==========================================================
            # --- RÉGLAGES CALIBRÉS SUR TON IMAGE ---
            # ==========================================================
            
            # On part du "R" et on avance de 115 pixels pour tomber sur le "x"
            decalage_x = 110   # Si c'est encore trop à droite, descends à 110
            
            # Largeur pour bien prendre "x31" sans déborder dans le vide
            largeur_scan = 75  
            
            # Marge pour la hauteur
            marge_y = 4
            
            # Calcul final des coordonnées du rectangle VERT
            scan_x1 = abs_x_debut + decalage_x
            scan_x2 = scan_x1 + largeur_scan
            scan_y1 = abs_y_haut - marge_y
            scan_y2 = abs_y_bas + marge_y
            
            # Sécurité pour ne pas sortir des limites de l'image
            h, w = frame.shape[:2]
            scan_x2 = min(scan_x2, w - 1)
            scan_y2 = min(scan_y2, h - 1)
            # ==========================================================

            # Découpe de la zone du chiffre
            multi_crop = frame[scan_y1:scan_y2, scan_x1:scan_x2]
            
            if multi_crop.size > 0 and multi_crop.shape[0] > 0 and multi_crop.shape[1] > 0:
                # Scan OCR uniquement sur le rectangle vert
                multi_results = reader.readtext(multi_crop)
                raw_val = multi_results[0][1] if multi_results else "?"
                
                # On extrait uniquement les chiffres
                nombre_only = "".join(filter(str.isdigit, raw_val))
                
                # --- DESSIN DES DEBUG ---
                # Bleu : L'OCR global (ton "Rempart x31")
                cv2.rectangle(debug_img, (int(X1+tl[0]), int(Y1+tl[1])), (int(X1+tr[0]), int(Y1+br[1])), (255, 0, 0), 2)
                
                # Vert : Ta zone de lecture précise du nombre
                cv2.rectangle(debug_img, (scan_x1, scan_y1), (scan_x2, scan_y2), (0, 255, 0), 2)
                
                # Affichage du texte détecté en haut du rectangle vert
                txt = f"NB: {nombre_only}" if nombre_only else "NB: ?"
                cv2.putText(debug_img, txt, (scan_x1, scan_y1 - 10), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

    # Affichage de la fenêtre (0.8 pour la taille)
    display = cv2.resize(debug_img, (0,0), fx=0.8, fy=0.8)
    cv2.imshow("DEBUG SCAN REMPARTS", display)

    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'): 
        break
    if key == ord('s'): 
        print("🔄 Action : Swipe manuel")
        device.shell("input swipe 950 500 950 200 300")

cv2.destroyAllWindows()































    # print("🚀 Lancement du Debug Live... Appuyez sur 'q' pour fermer la fenêtre.")
    
    # while True:
    #     # 1. Capture d'écran ADB
    #     screenshot = device.screencap()
    #     if screenshot is None:
    #         continue
            
    #     frame = cv2.imdecode(np.frombuffer(screenshot, np.uint8), cv2.IMREAD_COLOR)
        
    #     if frame is not None:
    #         # --- TES COORDONNÉES À TESTER ---
    #         # On teste Elixir et Or en même temps pour gagner du temps
    #         points = [
    #             {"name": "ELIXIR", "pos": (1108, 646), "color": (255, 0, 0)}, # Bleu
    #             {"name": "OR", "pos": (930, 646), "color": (255, 255, 255)}     # Jaune
    #         ]

    #         for pt in points:
    #             posX, posY = pt["pos"]
                
    #             # 2. Récupération de la couleur réelle
    #             pix = frame[posY, posX]
    #             hsv = cv2.cvtColor(np.uint8([[pix]]), cv2.COLOR_BGR2HSV)[0][0]
                
    #             # 3. Dessin sur l'image de debug
    #             # Un cercle
    #             cv2.circle(frame, (posX, posY), 12, pt["color"], 2)
    #             # Une petite croix centrale
    #             cv2.line(frame, (posX-5, posY), (posX+5, posY), pt["color"], 1)
    #             cv2.line(frame, (posX, posY-5), (posX, posY+5), pt["color"], 1)
                
    #             # Affichage des infos HSV juste au dessus du point
    #             info_text = f"{pt['name']} HSV: {hsv}"
    #             cv2.putText(frame, info_text, (posX - 80, posY - 25), 
    #                         cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

    #         # 4. Affichage dans une fenêtre Windows
    #         # On redimensionne un peu (0.8) pour que ça rentre bien sur ton écran
    #         display_resize = cv2.resize(frame, (0, 0), fx=0.8, fy=0.8)
    #         cv2.imshow("DEBUG LIVE - PIXEL TRACKER", display_resize)

    #     # 5. Condition de sortie : appuyer sur la touche 'q'
    #     if cv2.waitKey(1) & 0xFF == ord('q'):
    #         break

    # cv2.destroyAllWindows()
    # print("Ligth out! Debug fermé.")



