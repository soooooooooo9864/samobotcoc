import cv2
import numpy as np
from ppadb.client import Client as AdbClient
from PIL import Image
import time
import io
import pytesseract
import random

# --- CONFIGURATION TESSERACT ---
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# --- CONNEXION ---
client = AdbClient(host="127.0.0.1", port=5037)
device = client.devices()[0]
current_frame = None

def get_ressource_img(y1, y2, x1, x2, debug_name="OCR"):
    global current_frame
    if current_frame is None:
        screenshot = device.screencap()
        img_raw = Image.open(io.BytesIO(screenshot))
        current_frame = np.array(img_raw)
    
    roi = current_frame[y1:y2, x1:x2] 
    hsv = cv2.cvtColor(roi, cv2.COLOR_RGB2HSV)
    
    # --- MASQUE ANTI-BRUIT / ANTI-TERRE ---
    
    # OR : On monte la Valeur à 185 (très brillant) pour ignorer la terre sombre
    # On baisse la Saturation à 15 pour attraper le blanc du centre des chiffres
    m1 = cv2.inRange(hsv, np.array([10, 15, 185]), np.array([45, 255, 255]))
    
    # ELIXIR : Même logique, on ne prend que le rose/blanc très brillant
    m2 = cv2.inRange(hsv, np.array([130, 10, 185]), np.array([179, 255, 255]))
    
    mask = cv2.bitwise_or(m1, m2)
    
    # --- NETTOYAGE RADICAL ---
    # Opening : supprime les petits grains de sable (bruit)
    kernel = np.ones((2,2), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    
    # Filtre de taille : on vire tout ce qui est plus petit qu'un bout de chiffre
    nb, out, stats, cent = cv2.connectedComponentsWithStats(mask, connectivity=8)
    clean = np.zeros(mask.shape, dtype=np.uint8)
    for i in range(1, nb):
        # Un chiffre fait généralement plus de 40-50 pixels
        if stats[i, cv2.CC_STAT_AREA] > 45: 
            clean[out == i] = 255
            
    # --- PRÉPARATION OCR ---
    processed = cv2.bitwise_not(clean)
    processed = cv2.resize(processed, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC)
    
    # Un petit flou pour lisser les bords après le nettoyage
    processed = cv2.GaussianBlur(processed, (3,3), 0)
    
    cv2.imshow(f"Filtre_{debug_name}", processed) 
    
    config = '--psm 6 -c tessedit_char_whitelist=0123456789'
    lecture = pytesseract.image_to_string(processed, config=config).strip()
    return "".join(filter(str.isdigit, lecture)) or "0"






# def debug_img(y1, y2, x1, x2, nom):
#     global current_frame
#     if current_frame is None:
#         screenshot = device.screencap()
#         img_raw = Image.open(io.BytesIO(screenshot))
#         current_frame = np.array(img_raw)
#     roi = current_frame[y1:y2, x1:x2] 
#     zoom = cv2.resize(cv2.cvtColor(roi, cv2.COLOR_RGB2BGR), None, fx=4, fy=4, interpolation=cv2.INTER_NEAREST)
#     cv2.imshow(nom, zoom)

# --- BOUCLE DE RÉGLAGE ---
print("🚀 Mode Debug lancé ! Appuie sur 'q' pour quitter.")

while True:
    current_frame = None 

    # RÉGLAGE OR : (y1, y2, x1, x2)
    debug_img(125, 155, 80, 200, "Vue_Or")
    gold = get_ressource_img(125, 155, 80, 200, "Or")

    # RÉGLAGE ELIXIR : (y1, y2, x1, x2)
    debug_img(175, 205, 80, 200, "Vue_Elixir")
    elixir = get_ressource_img(175, 205, 80, 200, "Elixir")

    print(f"💰 Or: {gold.ljust(8)} | 🟣 Elixir: {elixir.ljust(8)}")

    if cv2.waitKey(1) & 0xFF == ord('q'): 
        break

cv2.destroyAllWindows()