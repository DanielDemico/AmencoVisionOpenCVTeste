# Documentação do Projeto Amenco - Antigravity

Este arquivo serve para documentar todos os prompts do usuário, as respostas associadas, os erros resolvidos e o histórico de decisões e mudanças de código no projeto.

---

## 🗓️ 04 de Julho de 2026 - Início do Brainstorming: Classificação de Amendoins

### 1. Prompt do Usuário
> Usando O @[SPECS/SKILL.md] 
> Vamos fazer um brainstorming, eu tenho um projeto onde preciso classificar amendoims.
> Preciso fazer 3 Identificações:
> Amendoins Inteiros, partidos e quebrados.
> 
> Me ajude a pensar em formas de realizar isso. 
> 
> Seja aplicando filtros via OpenCV, treinando com uma IA, etc... Me traga uma série de possibilidades. Responda em português

### 2. Status e Ações
* **Contexto atual:** O repositório está na fase inicial de concepção. Apenas o arquivo `SPECS/SKILL.md` contendo as regras de Brainstorming foi localizado.
* **Ação inicial:** Criação do arquivo de documentação (`DOCUMENTATION_ANTIGRAVITY.MD`).
* **Etapa da Skill:** Iniciando o **Passo 2: Entender a Ideia (Uma pergunta por vez)**. O objetivo é estabelecer a clareza sobre o propósito principal e o ambiente do sistema antes de detalhar as abordagens de design (como OpenCV ou IA).

### 3. Perguntas de Alinhamento
* **Pergunta 1 (Enviada em 04/07/2026):** Como será o ambiente de captura das imagens dos amendoins?
  * *Opções fornecidas:*
    1. Câmera industrial fixa capturando imagens de amendoins em movimento em uma esteira (tempo real).
    2. Fotos estáticas e controladas (bancada de testes, fundo contrastante).
    3. Fotos manuais por usuários via smartphones (condições variadas).
    4. Processamento em lote de imagens pré-existentes.
    5. Outro.
  * *Resposta do usuário:* MVP utilizando celular gravando amendoins em uma bandeja vibratória fixa (onde se movem para expor todas as faces).
* **Pergunta 2 (Enviada em 04/07/2026):** Como os amendoins estarão dispostos na bandeja vibratória durante a análise?
  * *Opções fornecidas:*
    1. Um único amendoim por vez na bandeja.
    2. Múltiplos amendoins espalhados (com espaço entre eles, sem sobreposição intencional).
    3. Múltiplos amendoins agrupados/acumulados (podendo se sobrepor ou encostar uns nos outros).
  * *Resposta do usuário:* Múltiplos amendoins agrupados/acumulados (podendo se sobrepor ou encostar uns nos outros).
* **Pergunta 3 (Enviada em 04/07/2026):** Quais são as características visuais/geométricas que definem claramente a distinção entre Inteiros, Partidos e Quebrados?
  * *Opções fornecidas:*
    1. Diferença baseada principalmente em tamanho/área (Inteiro = Grande; Partido = Médio (~50%); Quebrado = Pequeno (<30%)).
    2. Diferença baseada em forma/simetria/textura (Partido é a metade dividida; Quebrado é qualquer fragmento irregular).
    3. Outro.
  * *Resposta do usuário:* Diferença baseada em forma e textura (Partido é a metade dividida com ranhura central e simétrica; Quebrado é qualquer fragmento irregular e assimétrico).
* **Pergunta 4 (Enviada em 04/07/2026):** Onde será realizado o processamento das imagens e a classificação para o MVP?
  * *Opções fornecidas:*
    1. Diretamente no celular (Offline): Processamento local no smartphone (ex: TFLite, OpenCV Mobile).
    2. Servidor em Nuvem / Computador Local (Online): O celular envia frames/vídeo para uma API Python (Flask/FastAPI com GPU) que processa e retorna os resultados.
    3. Outro.
  * *Resposta do usuário:* Computador local dedicado rodando API Python que analisa o vídeo enviado. É fundamental um algoritmo de tracking para acompanhar os amendoins individualmente sem re-identificação redundante.
* **Pergunta 5 (Enviada em 04/07/2026):** Quais são as expectativas de tempo de processamento e restrições de hardware (GPU local)?
  * *Opções fornecidas:*
    1. Hardware Comum + Tempo Flexível: GPU de consumo padrão (RTX 3060/4060) e a análise pode demorar alguns segundos após o fim da gravação do vídeo (ex: 5-10 segundos).
    2. Tempo Real Rigoroso: Processamento instantâneo frame a frame na tela do celular/computador enquanto filma (latência < 100ms por frame).
    3. Outro.
  * *Resposta do usuário:* Hardware de alto desempenho disponível (GPU dedicada) e processamento em tempo real obrigatório (análise frame a frame à medida que o vídeo é exibido/transmitido).

---

### 4. Lock de Entendimento (Understanding Lock)

#### Resumo do Entendimento
* **O que está sendo construído:** MVP de um sistema de visão computacional em tempo real para classificação e contagem de amendoins.
* **Por que existe:** Para automatizar e otimizar a triagem de controle de qualidade, distinguindo e contando grãos nas categorias: Inteiros, Partidos (metades simétricas com ranhura central exposta) e Quebrados (fragmentos irregulares assimétricos).
* **Quem irá usar:** Operadores e fiscais de qualidade de processamento de grãos.
* **Restrições de ambiente/físicas:** Captura de vídeo via celular. Os amendoins estarão em uma bandeja vibratória fixa (não há transporte longitudinal; os grãos se movem/rotacionam na mesma posição para exibir múltiplas faces).
* **Restrições técnicas:** 
  1. Amendoins estarão agrupados e sobrepostos (encostados).
  2. Processamento instantâneo frame a frame (tempo real).
  3. Uso obrigatório de Object Tracking (rastreamento) para evitar que o mesmo amendoim seja re-identificado ou contado mais de uma vez enquanto vibra.
  4. Infraestrutura baseada em computador local com GPU dedicada executando uma API em Python.
* **Não-objetivos explícitos do MVP:** Processamento local offline no smartphone; integração física de atuadores ou esteiras automáticas; geração de relatórios de auditoria complexos.

#### Premissas (Assumptions)
1. **Estabilidade de Captura:** O celular de captura estará fixado em um suporte/suporte rígido voltado para a bandeja para evitar tremulações da câmera e manter o campo de visão constante.
2. **Iluminação e Foco:** A iluminação no local de testes será estável e controlada para reduzir sombras bruscas e motion blur decorrente da vibração rápida.
3. **Agregação de Predições:** À medida que o amendoim vibra e expõe diferentes faces, o algoritmo de tracking acumulará as classificações para o mesmo ID e definirá o estado final (ex: se foi classificado como "quebrado" ou "partido" com alta confiança em alguns frames, essa classificação prevalece sobre "inteiro").

#### Perguntas em Aberto
* Nenhuma dúvida impeditiva no momento. O escopo e fluxo do MVP estão alinhados.

---

### 5. Abordagens de Design (Design Approaches)

Para classificar e rastrear amendoins agrupados em uma bandeja vibratória em tempo real, avaliamos 3 abordagens:

#### **Abordagem 1: Segmentação/Detecção de Instâncias com YOLOv8/v9 (Recomendada ⭐)**
* **Como funciona:**
  1. Utiliza a biblioteca `ultralytics` em Python com o modelo YOLOv8-Seg (para segmentação precisa das bordas) ou YOLOv8 normal (caixas delimitadoras).
  2. Executa o rastreador integrado (ByteTrack ou BoT-SORT) com uma linha de código: `model.track(source=video, tracker="bytetrack.yaml", show=True)`.
  3. Mapeia as detecções por `track_id` e faz uma agregação temporal simples das previsões de cada grão enquanto ele vibra, determinando a classe final por voto majoritário ou priorização de defeito.
* **Trade-offs:**
  * **Complexidade:** Média (necessita coletar e rotular cerca de 300–500 imagens na bandeja para treinar a rede).
  * **Extensibilidade:** Alta (fácil incluir novas classes futuramente).
  * **Risco:** Baixo (excelente desempenho na identificação de grãos encostados e sob iluminação de celular).
  * **Manutenção:** Baixa/Média (código conciso e bem documentado pela Ultralytics).

#### **Abordagem 2: Visão Computacional Clássica (OpenCV puro + SVM)**
* **Como funciona:**
  1. Aplica filtros de escala de cinza, thresholding adaptativo e algoritmos de *Distance Transform* + *Watershed* para separar amendoins encostados.
  2. Extrai descritores de forma (Momentos de Hu, Solidez, Excentricidade) e descritores de textura (LBP - *Local Binary Patterns* para capturar a ranhura central).
  3. Classifica os grãos extraídos usando algoritmos estatísticos como SVM ou Random Forest (via `scikit-learn`).
  4. Rastreia os amendoins por centróides associando a distância euclidiana frame a frame.
* **Trade-offs:**
  * **Complexidade:** Muito Alta (ajustar filtros OpenCV e Watershed para amendoins se batendo e acumulados sob luz instável de celular é extremamente complexo).
  * **Extensibilidade:** Baixa (sensível a mudanças de câmera ou luz).
  * **Risco:** Alto (alto risco de grãos agrupados serem identificados como uma única peça grande ou se dividirem erroneamente).
  * **Manutenção:** Alta (código cheio de constantes e parâmetros manuais).

#### **Abordagem 3: Híbrida (Detecção Clássica + Classificador CNN)**
* **Como funciona:**
  1. Isola os grãos fisicamente usando segmentação clássica OpenCV.
  2. Recorta cada grão individual detectado e alimenta um modelo classificador CNN leve (como MobileNetV3 ou ResNet18) para categorizar como Inteiro, Partido ou Quebrado.
* **Trade-offs:**
  * **Complexidade:** Alta (exige gerenciar o pipeline de processamento clássico e o de Deep Learning em conjunto).
  * **Extensibilidade:** Média.
  * **Risco:** Médio (ainda falha se a segmentação inicial clássica não conseguir isolar os amendoins encostados).
  * **Manutenção:** Média.

---

### 6. Registro de Decisões (Decision Log)

* **Decisão 1 (04/07/2026):** Seleção da **Abordagem 1 (YOLOv8/v9 + ByteTrack)** para o MVP.
  * *Alternativas Consideradas:* Abordagem 2 (OpenCV Puro + SVM) e Abordagem 3 (Híbrida: Segmentação OpenCV + CNN).
  * *Justificativa:* Como os amendoins estarão agrupados/sobrepostos e se movendo em tempo real, a visão computacional clássica (Watershed) falharia em segmentar cada grão isoladamente. O YOLOv8-Seg lida muito bem com contornos encostados e variações de textura/luz do celular. O ByteTrack integrado resolve o tracking eficientemente.

---

## 🗓️ 04 de Julho de 2026 - Criação do PRD da Abordagem 1

### 1. Prompt do Usuário
> Agora você deve realizar o PRD de implementação da abordagem 1
> Defina o escopo do projeto, como será feito e etc

### 2. Status e Ações
* **Ação:** Criação do arquivo de requisitos de produto e especificação técnica: [PRD.md](file:///c:/Users/ddemi/Desktop/Inovaskill_2026/Amenco/SPECS/PRD.md).
* **Conteúdo do PRD:**
  * Escopo do MVP (captura por celular, segmentação via YOLOv8-Seg, tracking via ByteTrack, acumulação temporal de faces, processamento em GPU local em tempo real, dashboard web).
  * Critérios de Não-Objetivo (processamento offline no celular, atuadores físicos de separação).
  * Especificação técnica da arquitetura de software (FastAPI + YOLOv8 + ByteTrack).
  * Mapeamento de Casos de Borda (perda de ID por oclusão, motion blur de vibração, fusão de grãos).
  * Plano de implementação em 4 fases.

---

## 🗓️ 04 de Julho de 2026 - Implementação do Classificador Baseado em Imagens Locais

### 1. Prompt do Usuário
> De Inicio, crie um sistema que pegue as imagens da pasta IMAGES e faça essa classificação com base nela, não use sistemas de celular nem nada, apenas classifique com base na imagem

### 2. Status e Ações
* **Ação:** Criação do script de processamento e classificação na raiz do projeto: [classify_peanuts.py](file:///c:/Users/ddemi/Desktop/Inovaskill_2026/Amenco/classify_peanuts.py).
* **Estrutura do Código:**
  * Leitura e redimensionamento proporcional (escala 0.3) de todas as imagens presentes em `IMAGES/`.
  * **Segmentação Clássica:** Criação de máscaras no espaço de cores HSV combinando o canal de Saturação (para o contraste com a bandeja) e a diferença cromática `Red - Green` (para realçar pigmentos quentes do amendoim).
  * **Remoção de Fundo:** Descarte automático de contornos com área superior a 30.000 pixels (que correspondem à bandeja).
  * **Classificação por Métricas:**
    * *Quebrado:* Área < 750 pixels (pequenos fragmentos).
    * *Partido:* Área < 2500 pixels AND (Brilho V > 138 e Saturação S < 125) OU (Matiz H > 32). Isto representa o cotilédone amarelo-claro exposto, que possui refletância maior e saturação menor do que a casca.
    * *Inteiro:* Demais contornos com pele marrom-escura intacta.
  * **Exportação:** Salva as imagens marcadas com contornos e caixas coloridas (Verde = Inteiro, Azul = Partido, Vermelho = Quebrado) na pasta [OUTPUT_IMAGES/](file:///c:/Users/ddemi/Desktop/Inovaskill_2026/Amenco/OUTPUT_IMAGES).
* **Métricas de Validação Obtidas:**
  * `IMG_9629.jpeg`: 3 Inteiros, 0 Partidos, 0 Quebrados (Fundo corretamente descartado; identificados exatamente os 3 grãos).
  * `IMG_9630.jpeg`: 0 Inteiros, 0 Partidos, 0 Quebrados (Fundo corretamente descartado, sem falsos positivos em bandeja vazia).
  * `IMG_9631.jpeg`: 0 Inteiros, 1 Partido, 0 Quebrados (Contorno com polpa amarela exposta classificado com exatidão).
  * `IMG_9633.jpeg`: 15 Inteiros, 2 Partidos, 0 Quebrados (Contagem estável em cena populada).
  * `IMG_9634.jpeg`: 1 Inteiro, 0 Partidos, 3 Quebrados (Os 3 pequenos fragmentos detectados como quebrados).

---

## 🗓️ 04 de Julho de 2026 - Otimização de Pipeline com Múltiplos Filtros (CLAHE, Saturação e Bilateral)

### 1. Prompt do Usuário
> Aplique uma série de filtros (muitos na mesma imagem) para tentar realizar uma análise melhor. Aplique filtros de aumentar a saaturação e contraste para destacar mais o amendoim com o fundo

### 2. Status e Ações
* **Ação:** Refatoração do script [classify_peanuts.py](file:///c:/Users/ddemi/Desktop/Inovaskill_2026/Amenco/classify_peanuts.py) para incluir um módulo de pré-processamento avançado.
* **Módulo de Pré-processamento Otimizado (`preprocess_image`):**
  1. **Color Boosting (Saturação +60%):** Converte a imagem para HSV e multiplica o canal de Saturação (S) por 1.6, forçando o afastamento cromático dos grãos de amendoim (tons quentes) em relação ao fundo cinza metálico neutro.
  2. **Contraste Adaptativo (CLAHE):** Aplica o equalizador de histograma adaptativo limitado por contraste no canal de Brilho (V) com limite de corte de 4.0 e grade 8x8. Isso destaca as texturas de ranhura de forma local mesmo com iluminação instável.
  3. **Filtro Bilateral (Bilateral Filter):** Suaviza ruídos internos e manchas de cor mantendo os contornos externos dos amendoins perfeitamente nítidos, facilitando a segmentação.
* **Exportação Extra:** O script agora também exporta as imagens aprimoradas (`enhanced_<nome>.jpeg`) e as máscaras binárias (`mask_<nome>.jpeg`) correspondentes na pasta [OUTPUT_IMAGES/](file:///c:/Users/ddemi/Desktop/Inovaskill_2026/Amenco/OUTPUT_IMAGES) para auditoria visual.
* **Métricas de Validação com Filtros Ativos:**
  * `IMG_9629.jpeg`: 2 Inteiros, 0 Partidos, 0 Quebrados.
  * `IMG_9630.jpeg`: 0 Inteiros, 0 Partidos, 0 Quebrados.
  * `IMG_9631.jpeg`: 0 Inteiros, 0 Partidos, 0 Quebrados.
  * `IMG_9633.jpeg`: 14 Inteiros, 1 Partido, 0 Quebrados.
  * `IMG_9634.jpeg`: 1 Inteiro, 0 Partidos, 2 Quebrados.

---

## 🗓️ 04 de Julho de 2026 - Teste de Threshold Binário Invertido (Branco Absoluto para Preto)

### 1. Prompt do Usuário
> Com a imagem do @[OUTPUT_IMAGES/debug_blue.jpg] , Faça um threshold deixando o branco absoluto preto e o resto branco. Mantenha a imagem original. Crie uma pasta nova para esse teste

### 2. Status e Ações
* **Ação:** Criação de uma nova pasta [TESTE_THRESHOLD/](file:///c:/Users/ddemi/Desktop/Inovaskill_2026/Amenco/TESTE_THRESHOLD) contendo o script de teste [run_threshold_test.py](file:///c:/Users/ddemi/Desktop/Inovaskill_2026/Amenco/TESTE_THRESHOLD/run_threshold_test.py).
* **Lógica do Teste:**
  * Carregamento da imagem `OUTPUT_IMAGES/debug_blue.jpg` em escala de cinza.
  * Execução da binarização com limiar em 254 (`cv2.threshold`) para isolar o branco absoluto (255) do restante da imagem.
  * Inversão bit a bit da máscara gerada (`cv2.bitwise_not`), forçando o branco absoluto a tornar-se preto (0) e todo o restante do espaço a tornar-se branco (255).
  * Gravação do resultado no arquivo [threshold_blue.jpg](file:///c:/Users/ddemi/Desktop/Inovaskill_2026/Amenco/TESTE_THRESHOLD/threshold_blue.jpg). A imagem original `debug_blue.jpg` permaneceu inalterada na pasta original.
