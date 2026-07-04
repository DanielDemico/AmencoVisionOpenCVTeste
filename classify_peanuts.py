import cv2
import os
import numpy as np

def create_output_directory(dir_name='OUTPUT_IMAGES'):
    """Cria a pasta de saída se ela não existir."""
    if not os.path.exists(dir_name):
        os.makedirs(dir_name)
        print(f"Diretório '{dir_name}' criado com sucesso.")
    return dir_name

def preprocess_image(img):
    """
    Aplica uma sequência de filtros avançados na imagem para destacar os amendoins:
    1. Conversão para HSV.
    2. Aumento de Saturação (Color Boosting) no canal S para afastar do fundo cinza.
    3. Equalização Adaptativa de Histograma (CLAHE) no canal V para restaurar o contraste local.
    4. Filtro Bilateral para suavizar texturas internas preservando contornos de borda.
    """
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    h, s, v = cv2.split(hsv)
    
    # Amplifica a saturação em 60% (mantendo limite de 255) para destacar grãos
    s = cv2.multiply(s, 1.6)
    
    # Aplica contraste adaptativo no canal de intensidade/brilho
    clahe = cv2.createCLAHE(clipLimit=4.0, tileGridSize=(8, 8))
    v = clahe.apply(v)
    
    # Reconstrói a imagem HSV melhorada
    enhanced_hsv = cv2.merge([h, s, v])
    enhanced_bgr = cv2.cvtColor(enhanced_hsv, cv2.COLOR_HSV2BGR)
    
    # Filtro Bilateral suaviza ruídos de cor internos preservando contornos e bordas afiadas
    smoothed_bgr = cv2.bilateralFilter(enhanced_bgr, d=9, sigmaColor=75, sigmaSpace=75)
    
    return smoothed_bgr, cv2.cvtColor(smoothed_bgr, cv2.COLOR_BGR2HSV)

def segment_peanuts(enhanced_bgr, enhanced_hsv):
    """
    Segmenta os amendoins usando a imagem aprimorada.
    Aplica a diferença cromática R - G e o limite de Saturação na imagem com contraste estendido.
    """
    # 1. Diferença de cor R - G na imagem aprimorada
    r_minus_g = cv2.subtract(enhanced_bgr[:, :, 2], enhanced_bgr[:, :, 1])
    _, mask_rmg = cv2.threshold(r_minus_g, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    
    # 2. Máscara de saturação baseada no canal S do HSV aprimorado
    s_channel = enhanced_hsv[:, :, 1]
    _, mask_sat = cv2.threshold(s_channel, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    
    # Combina as duas máscaras
    combined_mask = cv2.bitwise_or(mask_rmg, mask_sat)
    
    # Operações morfológicas
    kernel_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))
    kernel_open = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    
    mask_closed = cv2.morphologyEx(combined_mask, cv2.MORPH_CLOSE, kernel_close)
    mask_cleaned = cv2.morphologyEx(mask_closed, cv2.MORPH_OPEN, kernel_open)
    
    return mask_cleaned

def classify_peanut(contour, hsv_crop):
    """
    Classifica o contorno de amendoim em Inteiro, Partido ou Quebrado
    com base em sua área e na assinatura de cor (brilho V e matiz H na imagem pré-processada).
    """
    area = cv2.contourArea(contour)
    
    # Ignora o contorno da bandeja/fundo (gigante)
    if area > 30000:
        return "Fundo", (100, 100, 100)
        
    # 1. Quebrado: Qualquer fragmento menor que 750 pixels (escala 0.3)
    if area < 750:
        return "Quebrado", (0, 0, 255) # Vermelho (BGR: 0, 0, 255)
        
    # Extraímos estatísticas de cor do recorte no HSV aprimorado
    if hsv_crop.size > 0:
        mean_h = np.mean(hsv_crop[:, :, 0])
        mean_s = np.mean(hsv_crop[:, :, 1])
        mean_v = np.mean(hsv_crop[:, :, 2])
    else:
        mean_h, mean_s, mean_v = 0, 0, 0

    # 2. Partido vs Inteiro:
    # O amendoim partido (cotilédone exposto) é amarelo claro e sem pele.
    # Com CLAHE e saturação ampliada, o cotilédone exposto assume um brilho muito alto (V > 165)
    # e um tom de matiz deslocado para o amarelo (H > 30).
    is_bright_yellow = (mean_v > 165 and mean_s < 135) or (mean_h > 31)
    
    if area < 2500 and is_bright_yellow:
        return "Partido", (255, 0, 0) # Azul (BGR: 255, 0, 0)
    elif mean_v > 185: # Brilho extremo da polpa amarela sob CLAHE
        return "Partido", (255, 0, 0)
        
    # 3. Inteiro: Grãos grandes e com pele marrom-avermelhada escura (V mais baixo)
    return "Inteiro", (0, 255, 0) # Verde (BGR: 0, 255, 0)

def process_images(images_dir='IMAGES', output_dir='OUTPUT_IMAGES'):
    create_output_directory(output_dir)
    images = [f for f in os.listdir(images_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
    
    if not images:
        print(f"Nenhuma imagem encontrada na pasta '{images_dir}'.")
        return
        
    print(f"Iniciando a classificação aprimorada com filtros em {len(images)} imagens...")
    
    for img_name in images:
        img_path = os.path.join(images_dir, img_name)
        img = cv2.imread(img_path)
        if img is None:
            print(f"Erro ao carregar a imagem {img_name}")
            continue
            
        # Redimensiona para escala uniforme (30%)
        scale = 0.3
        h, w = img.shape[:2]
        new_w, new_h = int(w * scale), int(h * scale)
        resized_img = cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_AREA)
        
        # 1. Aplica o pré-processamento de múltiplos filtros (CLAHE, Saturação, Bilateral)
        enhanced_bgr, enhanced_hsv = preprocess_image(resized_img)
        
        # 2. Segmentação baseada no feed aprimorado
        mask = segment_peanuts(enhanced_bgr, enhanced_hsv)
        
        # Encontra contornos
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        counts = {"Inteiro": 0, "Partido": 0, "Quebrado": 0}
        annotated_img = resized_img.copy()
        
        valid_contour_idx = 0
        for i, c in enumerate(contours):
            area = cv2.contourArea(c)
            if area < 150:
                continue
                
            x, y, w_box, h_box = cv2.boundingRect(c)
            
            # Recorta a região correspondente no HSV aprimorado para classificação cromática
            hsv_crop = enhanced_hsv[y:y+h_box, x:x+w_box]
            
            # Classifica
            label, color = classify_peanut(c, hsv_crop)
            
            if label == "Fundo":
                continue
                
            counts[label] += 1
            valid_contour_idx += 1
            
            # Desenha os contornos e caixas sobre a imagem original
            cv2.drawContours(annotated_img, [c], -1, color, 2)
            cv2.rectangle(annotated_img, (x, y), (x + w_box, y + h_box), color, 1)
            cv2.putText(annotated_img, f"{label} #{valid_contour_idx}", (x, y - 5),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, 1, cv2.LINE_AA)
        
        # Salva o arquivo de saída anotado
        output_path = os.path.join(output_dir, f"classified_{img_name}")
        cv2.imwrite(output_path, annotated_img)
        
        # Salva também a imagem pré-processada e a máscara para avaliação visual do usuário
        cv2.imwrite(os.path.join(output_dir, f"enhanced_{img_name}"), enhanced_bgr)
        cv2.imwrite(os.path.join(output_dir, f"mask_{img_name}"), mask)
        
        print(f"\nResultados para {img_name}:")
        print(f"  - Inteiros: {counts['Inteiro']}")
        print(f"  - Partidos: {counts['Partido']}")
        print(f"  - Quebrados: {counts['Quebrado']}")
        print(f"  Imagens salvas em: {output_dir}")

if __name__ == "__main__":
    process_images()
