import cv2
import numpy as np
from ppadb.client import Client as AdbClient
from PIL import Image
import io
import pytesseract

pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
client = AdbClient(host="127.0.0.1", port=5037)
device = client.devices()[0]

print("🚀 Mode Soudure de Force Actif... Lecture de gauche à droite.")

while True:
    screenshot = device.screencap()
    img_raw = Image.open(io.BytesIO(screenshot))
    frame = np.array(img_raw)

    # 1. ZONE CIBLÉE : On élargit un peu à gauche et on coupe AVANT l'apostrophe à droite
    # y1:y2 (hauteur), x1:x2 (largeur)
    # elixir_val = get_ressource_img(115, 160, 1200, 1530)

    roi = frame[110:165, 1150:1530] 
    hsv = cv2.cvtColor(roi, cv2.COLOR_RGB2HSV)
    
    # 2. FILTRE BLANC : On garde ton réglage qui marche bien (lumineux)
    lower_white = np.array([0, 0, 215]) 
    upper_white = np.array([180, 40, 255]) 
    mask = cv2.inRange(hsv, lower_white, upper_white)
    
    # 3. INVERSION SIMPLE (Noir sur Blanc)
    processed = cv2.bitwise_not(mask)

    # 4. AGRANDISSEMENT PROPRE (x3)
    # On utilise INTER_CUBIC pour que les chiffres soient lisses, pas "en escalier"
    processed = cv2.resize(processed, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)

    # 5. MARGE BLANCHE (Très important pour que Tesseract respire)
    processed = cv2.copyMakeBorder(processed, 30, 30, 30, 30, cv2.BORDER_CONSTANT, value=[255, 255, 255])

    # 6. LECTURE AVEC PARAMÈTRES SIMPLES
    # PSM 7 est fait pour une seule ligne de texte
    config = r'--oem 3 --psm 7 -c tessedit_char_whitelist=0123456789'
    lecture = pytesseract.image_to_string(processed, config=config).strip()
    
    # Nettoyage pour ne garder que les chiffres
    resultat = "".join(filter(str.isdigit, lecture))

    cv2.imshow("VERSION_PROPRE", processed)
    print(f"Lu: [{resultat}]")

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break
cv2.destroyAllWindows()