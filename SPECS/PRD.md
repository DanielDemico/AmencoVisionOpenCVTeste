# Product Requirement Document (PRD) & Technical Specification
## Sistema de Classificação de Amendoins em Tempo Real (Amenco MVP)

---

## 1. Visão Geral e Objetivo do Produto
O objetivo deste MVP é desenvolver um sistema de visão computacional em tempo real para classificar e contar amendoins dispostos em uma bandeja vibratória fixa. O sistema irá categorizar os grãos em três tipos:
1. **Inteiro:** Grãos completos e ovalados.
2. **Partido:** Metades naturais divididas (cotilédone exposto), com formato de meia elipse simétrica e ranhura central visível.
3. **Quebrado:** Fragmentos e pedaços irregulares e totalmente assimétricos.

A bandeja vibratória se move para expor todas as faces dos amendoins. O sistema usará inteligência artificial baseada em segmentação de instâncias (YOLOv8-Seg) combinada com rastreamento (ByteTrack) para consolidar a identificação de cada amendoim de forma contínua, sem contagem redundante ou perdas de ID durante o movimento.

---

## 2. Escopo do Projeto

### Dentro do Escopo (MVP)
* **Captura de Imagem:** Transmissão de vídeo em tempo real a partir de um celular posicionado acima da bandeja para uma API local dedicada.
* **Segmentação e Detecção:** Reconhecer e separar amendoins que estejam encostados ou parcialmente sobrepostos.
* **Rastreamento (Tracking):** Identificar de forma única cada grão (`track_id`) e acompanhar sua trajetória enquanto a bandeja vibra.
* **Consolidação Temporal:** Coletar previsões de múltiplas faces exibidas pelo mesmo amendoim sob rotação e aplicar uma lógica de votação ponderada ou prioridade para determinar a classificação final do ID.
* **Hardware de Inferência:** Processamento em tempo real executado em computador local dedicado equipado com GPU dedicada de alto desempenho.
* **Dashboard Simples:** Interface web local que exibe o feed de vídeo processado (com caixas delimitadoras e IDs) e a contagem consolidada das categorias em tempo real.

### Fora do Escopo (MVP)
* Processamento local direto no hardware do celular (offline).
* Integração física de atuadores pneumáticos ou esteiras separadoras mecânicas.
* Banco de dados persistente de longo prazo para armazenamento de históricos de lotes (relatórios estatísticos complexos).

---

## 3. Requisitos de Produto

### 3.1. Requisitos Funcionais
* **RF01 (Stream de Vídeo):** O sistema deve aceitar e processar um fluxo de vídeo contínuo em formato RTSP, HTTP Stream ou WebSocket transmitido pelo celular.
* **RF02 (Segmentação de Instâncias):** O modelo deve traçar a máscara e a caixa delimitadora de cada amendoim, distinguindo grãos encostados.
* **RF03 (Rastreamento em Tempo Real):** O sistema deve associar um ID numérico incremental a cada amendoim e mantê-lo ativo enquanto o grão estiver visível na bandeja vibratória.
* **RF04 (Classificação por Grão):** Para cada ID rastreado, o sistema deve analisar e classificar se é Inteiro, Partido ou Quebrado.
* **RF05 (Filtro de Votação por ID):** O sistema deve registrar o histórico de predições de cada ID e definir a classe final baseada na maior frequência ou gravidade do defeito (ex: se o ID for detectado como Quebrado com alta confiança em 3 de 15 frames, ele é consolidado como Quebrado).
* **RF06 (Dashboard em Tempo Real):** Exibição em tela do vídeo com as detecções sobrepostas e a contagem total de cada categoria no momento da análise da bandeja.

### 3.2. Requisitos Não-Funcionais
* **RNF01 (Desempenho/Latência):** O pipeline de processamento (inferência + tracking + lógica de contagem) deve rodar na GPU local com taxa de quadros superior a 25 FPS (tempo real).
* **RNF02 (Confiabilidade do Rastreamento):** O rastreador deve reter a ID de pelo menos 90% dos grãos mesmo sob movimento rápido de vibração da bandeja.
* **RNF03 (Escalabilidade de Modelo):** A arquitetura deve permitir treinar e substituir a rede YOLO com novos datasets sem necessidade de alterar o pipeline de tracking e a API.

---

## 4. Arquitetura e Engenharia de Software

### 4.1. Fluxo de Dados e Componentes
O pipeline de execução assíncrona será programado em Python utilizando os seguintes componentes principais:

```mermaid
graph TD
    Celular[Câmera do Celular] -->|1. Stream MJPEG / WebSockets| API[FastAPI Server]
    API -->|2. Frame numpy| YOLO[YOLOv8-Seg GPU Inference]
    YOLO -->|3. Bounding Boxes / Masks / Confianças| Tracker[ByteTrack / BoT-SORT]
    Tracker -->|4. Track ID + Coordenadas| Logic[Módulo de Consolidação Temporal]
    Logic -->|5. Histórico de Predições por ID| State[Gerenciador de Estado e Contagem]
    State -->|6. JSON Output com estatísticas + Frame Anotado| Dashboard[Dashboard Web / Interface Celular]
```

* **Backend API (FastAPI):** Gerencia conexões assíncronas de vídeo e envia os frames anotados e metadados estatísticos via WebSocket.
* **Inferência YOLOv8-Seg:** Responsável pela segmentação precisa de contornos, permitindo isolar amendoins acumulados.
* **Rastreador (ByteTrack):** Algoritmo baseado em filtro de Kalman e associação por interseção sobre união (IoU) que rastreia os amendoins ao longo dos frames utilizando as caixas delimitadoras detectadas.
* **Filtro de Acumulação Temporal:** Implementa uma fila circular (tamanho $N$ frames) por ID para armazenar as últimas classificações e retornar a predição final estabilizada.

---

## 5. Casos de Borda e Tratamento de Erros

* **Caso de Borda 1: Perda de ID por Oclusão Total:**
  * *Ocorrência:* Um amendoim passa por baixo de outro devido à vibração e o tracking perde o ID.
  * *Mitigação:* O ByteTrack retém IDs inativos por um número limite de frames (ex: 30 frames). Se o amendoim reaparecer próximo à sua última posição com características semelhantes, o ID original é reatribuído.
* **Caso de Borda 2: Motion Blur (Desfoque de Movimento):**
  * *Ocorrência:* Vibração muito intensa gera frames embaçados, reduzindo a confiança da IA.
  * *Mitigação:* Frames com confiança média de detecção abaixo de 50% são ignorados pelo acumulador de tracking para evitar falsas classificações. O operador deve ajustar a iluminação para reduzir o tempo de exposição da câmera do celular.
* **Caso de Borda 3: Grãos se fundindo (Erro de Segmentação):**
  * *Ocorrência:* Dois amendoins inteiros são reconhecidos como um único amendoim grande partido.
  * *Mitigação:* O pós-processamento de máscara do YOLOv8-Seg e a detecção de área descartam saltos bruscos de tamanho e formato geométrico para o mesmo `track_id` entre frames consecutivos.

---

## 6. Plano de Implementação e Validação

### Fase 1: Análise e Preparação de Dados (Imagens na pasta `IMAGES`)
1. Inspecionar as 5 fotos fornecidas pelo usuário em `c:/Users/ddemi/Desktop/Inovaskill_2026/Amenco/IMAGES`.
2. Criar uma base de dados anotada usando YOLO format (classes: 0 - Inteiro, 1 - Partido, 2 - Quebrado).
3. Aumentar o dataset com técnicas de Data Augmentation (rotação, variação de contraste, desfoque para simular a vibração).

### Fase 2: Desenvolvimento do Modelo e Pipeline de Rastreamento
1. Treinar um modelo YOLOv8-Seg a partir do modelo pré-treinado `yolov8n-seg.pt` (nano) ou `yolov8s-seg.pt` (small) com o dataset de amendoins.
2. Escrever o script em Python que consome o vídeo, aplica a detecção YOLOv8-Seg e invoca o ByteTrack nativo da Ultralytics.
3. Desenvolver o algoritmo de votação e contagem baseada nos IDs.

### Fase 3: Desenvolvimento da API e Frontend do Dashboard
1. Implementar o servidor FastAPI que expõe endpoints de stream e WebSocket de estatísticas.
2. Desenvolver a página web do Dashboard que desenha os boxes, os contornos segmentados, o ID do grão e plota gráficos em tempo real da contagem de Inteiros, Partidos e Quebrados.

### Fase 4: Teste e Validação
1. Validar a acurácia de classificação comparando a contagem manual da bandeja com a contagem fornecida pelo sistema.
2. Ajustar os limiares de confiança de detecção e tempo de retenção do tracking.
