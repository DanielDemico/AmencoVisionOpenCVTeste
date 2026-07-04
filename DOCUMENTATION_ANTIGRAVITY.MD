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

## 🗓️ Execução de Teste da Abordagem 2 (Visão Computacional Clássica)

### 1. Prompt do Usuário
> Apenas para quesitos de Teste. Você deve implementar a abordagem dois seguindo a seguinte ideia, use as imagens da pasta IMAGES e realize a abordagem proposta.

### 2. Status e Ações
* **Contexto atual:** O usuário solicitou a implementação da "Abordagem 2" (OpenCV + extração de features clássicas) baseada nas imagens de teste localizadas no diretório `IMAGES/`.
* **Decisão do Plano:** Foi criado um plano (`implementation_plan.md`) para desenvolver o script `abordagem2.py`. O pipeline foi composto por:
  1. Pré-processamento com Gaussian Blur.
  2. Segmentação com Adaptive Threshold (Otsu) e Distance Transform + Watershed para isolar os amendoins (mesmo os agrupados).
  3. Extração de características (Momentos de Hu, Solidez, Excentricidade e LBP).
  4. Agrupamento (Clustering) usando K-Means (`n_clusters=3`) para separar de forma não-supervisionada os inteiros, partidos e quebrados.
* **Ações Tomadas:**
  * O script foi desenvolvido com sucesso.
  * Foram instaladas as dependências `scikit-image` e `scikit-learn`.
  * O script foi executado extraindo as *features* que foram salvas em `features.csv`.
  * As imagens segmentadas com os contornos e os agrupamentos gerados pelo K-Means foram salvas na pasta `OUTPUT_IMAGES/`.

### 3. Resultados
O pipeline funcionou gerando sucesso na extração de múltiplas instâncias de amendoins presentes nas imagens fornecidas, comprovando a viabilidade de segmentar grãos agrupados utilizando o método de separação de Watershed na visão clássica. Os resultados tabulares também foram formatados para um futuro classificador.
