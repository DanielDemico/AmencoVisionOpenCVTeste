import os
import cv2
import numpy as np
import pandas as pd
from skimage.feature import local_binary_pattern
from sklearn.cluster import KMeans
import warnings

# Suppress sklearn warnings about memory leak on Windows with KMeans
warnings.filterwarnings("ignore", category=UserWarning)

# Configurações
IMAGES_DIR = "IMAGES"
OUTPUT_DIR = "OUTPUT_IMAGES"
CSV_PATH = "features.csv"

# Parâmetros LBP
RADIUS = 3
N_POINTS = 8 * RADIUS
METHOD = 'uniform'

if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

all_features = []
image_files = [f for f in os.listdir(IMAGES_DIR) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]

def extract_features(contour, gray_image, mask):
    # Calcula os Momentos de Hu
    moments = cv2.moments(contour)
    if moments['m00'] == 0:
        return None
    
    hu_moments = cv2.HuMoments(moments).flatten()
    hu_moments_log = [-np.sign(h) * np.log10(abs(h)) if h != 0 else 0 for h in hu_moments]

    # Calcula Solidez
    area = cv2.contourArea(contour)
    hull = cv2.convexHull(contour)
    hull_area = cv2.contourArea(hull)
    solidity = float(area) / hull_area if hull_area > 0 else 0

    # Calcula Excentricidade
    eccentricity = 0
    if len(contour) >= 5:
        (x, y), (MA, ma), angle = cv2.fitEllipse(contour)
        a = ma / 2
        b = MA / 2
        if a > 0 and a >= b:
            eccentricity = np.sqrt(abs(1 - (b**2 / a**2)))
        elif b > a:
             eccentricity = np.sqrt(abs(1 - (a**2 / b**2)))

    # Extração de Textura (LBP)
    x, y, w, h = cv2.boundingRect(contour)
    roi_gray = gray_image[y:y+h, x:x+w]
    roi_mask = mask[y:y+h, x:x+w]
    
    lbp = local_binary_pattern(roi_gray, N_POINTS, RADIUS, METHOD)
    
    n_bins = int(lbp.max() + 1)
    # Safe histogram generation if there's any mask available
    if len(lbp[roi_mask == 255]) > 0:
        hist, _ = np.histogram(lbp[roi_mask == 255], bins=n_bins, range=(0, n_bins), density=True)
    else:
        hist = np.zeros(n_bins)
    
    features = {
        'solidity': solidity,
        'eccentricity': eccentricity,
        'hu1': hu_moments_log[0],
        'hu2': hu_moments_log[1],
        'hu3': hu_moments_log[2],
        'hu4': hu_moments_log[3],
        'hu5': hu_moments_log[4],
        'hu6': hu_moments_log[5],
        'hu7': hu_moments_log[6],
    }
    for i in range(len(hist)):
        features[f'lbp_{i}'] = hist[i]
        
    return features

data_rows = []
contour_data_list = []

print(f"Processando {len(image_files)} imagens...")

for filename in image_files:
    filepath = os.path.join(IMAGES_DIR, filename)
    img = cv2.imread(filepath)
    if img is None:
        continue
    
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    blurred = cv2.GaussianBlur(gray, (11, 11), 0)
    
    ret, thresh = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    
    kernel = np.ones((5,5), np.uint8)
    opening = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel, iterations=2)
    sure_bg = cv2.dilate(opening, kernel, iterations=3)
    
    dist_transform = cv2.distanceTransform(opening, cv2.DIST_L2, 5)
    ret, sure_fg = cv2.threshold(dist_transform, 0.4 * dist_transform.max(), 255, 0)
    sure_fg = np.uint8(sure_fg)
    
    unknown = cv2.subtract(sure_bg, sure_fg)
    
    ret, markers = cv2.connectedComponents(sure_fg)
    markers = markers + 1
    markers[unknown == 255] = 0
    
    markers = cv2.watershed(img, markers)
    
    for label in np.unique(markers):
        if label == 0 or label == 1 or label == -1:
            continue
            
        peanut_mask = np.zeros_like(gray, dtype="uint8")
        peanut_mask[markers == label] = 255
        
        contours, _ = cv2.findContours(peanut_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if len(contours) > 0:
            c = max(contours, key=cv2.contourArea)
            area = cv2.contourArea(c)
            # Threshold empírico para área de um amendoim (variável dependendo da resolução, 500 pode ser baixo, mas deixamos seguro)
            if area < 500:
                continue
                
            features = extract_features(c, gray, peanut_mask)
            if features is not None:
                features['image_name'] = filename
                features['label_id'] = label
                data_rows.append(features)
                contour_data_list.append((filename, c, label))

if len(data_rows) == 0:
    print("Nenhum amendoim detectado.")
else:
    df = pd.DataFrame(data_rows)
    print(f"Extraídas {len(df)} features de instâncias de amendoins. Aplicando K-Means...")
    
    feature_cols = [col for col in df.columns if col not in ['image_name', 'label_id']]
    X = df[feature_cols].values
    
    # Tratando colunas com desvio padrão zero
    stds = X.std(axis=0)
    stds[stds == 0] = 1 # previne div por 0
    X_norm = (X - X.mean(axis=0)) / stds
    X_norm = np.nan_to_num(X_norm)
    
    kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
    clusters = kmeans.fit_predict(X_norm)
    df['cluster'] = clusters
    
    df.to_csv(CSV_PATH, index=False)
    print(f"Features salvas em {CSV_PATH}")
    
    print("Salvando imagens processadas...")
    for filename in image_files:
        filepath = os.path.join(IMAGES_DIR, filename)
        img_out = cv2.imread(filepath)
        if img_out is None: continue
        
        image_data = df[df['image_name'] == filename]
        
        for _, row in image_data.iterrows():
            lbl = row['label_id']
            cluster = row['cluster']
            
            for c_file, c, c_lbl in contour_data_list:
                if c_file == filename and c_lbl == lbl:
                    color = [(0,255,0), (255,0,0), (0,255,255)][int(cluster)]
                    cv2.drawContours(img_out, [c], -1, color, 3)
                    
                    M = cv2.moments(c)
                    if M["m00"] != 0:
                        cX = int(M["m10"] / M["m00"])
                        cY = int(M["m01"] / M["m00"])
                        cv2.putText(img_out, f"C{cluster}", (cX - 20, cY), cv2.FONT_HERSHEY_SIMPLEX, 1.0, color, 3)
                    break
                    
        output_filepath = os.path.join(OUTPUT_DIR, filename)
        cv2.imwrite(output_filepath, img_out)
    print("Concluído!")
