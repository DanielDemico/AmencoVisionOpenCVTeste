import cv2
import os
import numpy as np

def run_test():
    # 1. Define os caminhos
    input_path = 'OUTPUT_IMAGES/debug_blue.jpg'
    output_dir = 'TESTE_THRESHOLD'
    output_path = os.path.join(output_dir, 'threshold_blue.jpg')
    
    # Cria a pasta nova para o teste se ela não existir
    os.makedirs(output_dir, exist_ok=True)
    
    # 2. Carrega a imagem original
    img = cv2.imread(input_path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        print(f"Erro ao carregar a imagem de entrada: {input_path}")
        return
        
    # 3. Aplica o threshold: branco absoluto (255) vira preto (0), o resto vira branco (255)
    # Threshold simples: pixels >= 254 viram 255 (branco), o resto vira 0 (preto)
    _, thresh = cv2.threshold(img, 254, 255, cv2.THRESH_BINARY)
    
    # Inverte a imagem: o que era branco (branco absoluto anterior) vira preto (0)
    # e o que era preto (resto da imagem) vira branco (255)
    result = cv2.bitwise_not(thresh)
    
    # 4. Salva a imagem resultante
    cv2.imwrite(output_path, result)
    print(f"Sucesso! Imagem de teste salva em: {output_path}")
    print("O branco absoluto foi convertido em preto e todo o restante em branco.")

if __name__ == "__main__":
    run_test()
