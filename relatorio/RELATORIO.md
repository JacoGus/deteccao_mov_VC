# Relatório — Detecção e Análise de Movimento

Pontifícia Universidade Católica de Minas Gerais — Campus Poços de Caldas  
Curso de Ciência da Computação — Processamento Digital de Imagens  
Alunos: Artur Carlo Costa Pádua e Gustavo Jacó  
Novembro de 2026

## 1. Identificação e introdução

**Alunos:** Artur Carlo Costa Pádua e Gustavo Jacó.

Este relatório apresenta os resultados, análises e comparações das quatro questões do trabalho de Detecção e Análise de Movimento. Tudo está implementado num único programa, `detectacao_mov.py`, escrito em Python com OpenCV, NumPy e Matplotlib.

A função `main()` executa as etapas nesta ordem:

1. `detect_movement`: detecção de movimento (Questão 1).
2. `track_movement`: rastreamento em escala reduzida e mapa vetorial em HD (Questão 2).
3. `create_demo_video`: vídeo demonstrativo (entregável).
4. `demonstrate_filters`: High-Boost próprio comparado ao Laplaciano (Questão 3).
5. `compare_spatial_and_fft`: convolução espacial comparada ao domínio da frequência (Questão 4, opcional).

O programa aceita três parâmetros: `--imagens` (pasta de entrada, padrão `image_folder`), `--saida` (pasta de resultados, padrão `resultados`) e `--area` (área mínima em pixels, padrão 500).

**Conjunto de imagens usado nos resultados deste relatório:** 15 imagens coloridas em JPG, de `frame_00.jpg` a `frame_14.jpg`, com resolução de 768×576 pixels. O programa aceita qualquer resolução e converte as coordenadas para o mapa HD.

**Ambiente da execução registrada:** Python 3.13, OpenCV 5.1.0 e NumPy 2.5.5. O readme recomenda Python 3.11. Os tempos da Questão 4 dependem da máquina e variam entre execuções.

## 2. Questão 1 — Detecção de movimento acima de 500 pixels

A detecção identificou movimento em todos os 14 pares de quadros consecutivos da amostra, com 2 a 5 regiões acima de 500 pixels por quadro. Tudo que fica abaixo desse limite é descartado como fundo ou ruído.

### 2.1 Método implementado (`detect_movement`)

O método é a diferença entre quadros consecutivos:

1. **Leitura:** a função `get_image_paths` lista os arquivos PNG, JPG, JPEG e BMP do diretório e os ordena pelo nome.
2. **Pré-processamento:** cada quadro colorido é convertido para tons de cinza e suavizado com um filtro gaussiano 21×21, para reduzir ruído.
3. **Diferença:** calcula-se a diferença absoluta (`cv2.absdiff`) entre o quadro atual e o anterior.
4. **Binarização:** pixels com diferença acima de 25 viram 255 (movimento); os demais viram 0 (fundo).
5. **Dilatação:** a máscara binária é dilatada 2 vezes para unir fragmentos próximos.
6. **Contornos:** `cv2.findContours` extrai os contornos externos da máscara.
7. **Filtro de área:** só é considerado objeto em movimento o contorno com área maior que 500 pixels, valor ajustável por `--area`. Os demais contornos são tratados como fundo ou ruído.
8. **Saída:** cada objeto válido recebe um retângulo verde e o rótulo "Movimento: N px". O quadro anotado é salvo como `detection_NNN.jpg`.

O primeiro quadro (`frame_00.jpg`) serve só de referência e não gera arquivo de detecção. Por isso são gerados 14 arquivos, de `detection_001.jpg` a `detection_014.jpg`.

### 2.2 Resultados

Retângulos no formato (x, y, largura, altura), em pixels da imagem original de 768×576, como o programa imprime no terminal.

| Quadro | Objetos > 500 px | Retângulos detectados |
| --- | --- | --- |
| 1 | 2 | (632, 237, 55, 91); (249, 216, 56, 93) |
| 2 | 2 | (630, 239, 57, 85); (255, 215, 55, 89) |
| 3 | 3 | (614, 236, 64, 92); (255, 212, 57, 99); (492, 185, 31, 46) |
| 4 | 2 | (595, 237, 59, 90); (271, 210, 48, 91) |
| 5 | 2 | (588, 238, 63, 90); (277, 210, 48, 90) |
| 6 | 3 | (590, 235, 59, 94); (279, 211, 52, 87); (500, 169, 20, 46) |
| 7 | 4 | (583, 234, 54, 95); (283, 211, 52, 89); (481, 173, 16, 45); (498, 165, 18, 66) |
| 8 | 4 | (567, 234, 48, 98); (289, 210, 46, 95); (475, 175, 17, 41); (488, 173, 26, 62) |
| 9 | 2 | (549, 234, 59, 97); (298, 208, 43, 93) |
| 10 | 4 | (745, 316, 23, 95); (547, 234, 62, 96); (304, 206, 57, 87); (461, 163, 47, 88) |
| 11 | 4 | (736, 294, 32, 99); (540, 232, 48, 93); (314, 206, 47, 90); (462, 180, 34, 58) |
| 12 | 5 | (729, 292, 39, 103); (521, 232, 50, 94); (314, 204, 47, 94); (464, 203, 32, 40); (477, 177, 24, 37) |
| 13 | 4 | (716, 290, 52, 119); (505, 233, 64, 96); (318, 198, 53, 97); (450, 176, 42, 77) |
| 14 | 5 | (711, 287, 57, 119); (505, 232, 55, 97); (440, 226, 28, 27); (331, 199, 44, 85); (450, 178, 31, 51) |

### 2.3 Análise

- **Fundo e ruído:** a suavização 21×21 e o limiar de 25 eliminam pequenas variações de iluminação. O filtro de 500 pixels descarta as regiões pequenas que ainda sobram.
- **Trajetória visível nos números:** os dois objetos presentes em todos os quadros se deslocam de forma contínua. Um vai de x = 632 a x = 505 (para a esquerda) e o outro de x = 249 a x = 331 (para a direita).
- **Número de objetos:** o enunciado considera que haverá apenas um ou nenhum objeto em movimento. O código não limita a detecção a um objeto: ele marca todas as regiões acima de 500 pixels. Na amostra usada, mais de uma pessoa se move ao mesmo tempo, por isso aparecem de 2 a 5 regiões por quadro.
- **Fragmentação:** em alguns quadros uma mesma pessoa gera dois retângulos vizinhos. Um exemplo são (475, 175, 17, 41) e (488, 173, 26, 62) no quadro 8, em que os rótulos dos dois retângulos ficam sobrepostos em `detection_008.jpg`.

![Quadro 8 com os objetos em movimento marcados](figuras/detection_008.jpg)

*Figura 1 — `detection_008.jpg`: quadro 8 com as quatro regiões acima de 500 pixels marcadas em verde. Os dois retângulos ao centro, com rótulos sobrepostos, pertencem à mesma pessoa.*

Fonte: elaboração própria, saída do programa `detectacao_mov.py`.

## 3. Questão 2 — Mapeamento vetorial em HD com baixo custo de processamento

O rastreamento trabalha com os quadros reduzidos a 25% do tamanho, o que corta em 16 vezes o número de pixels processados. O resultado é uma imagem de 1280×720 com 5 trajetórias identificadas, desenhadas como vetores.

### 3.1 Redução do processamento (`track_movement`)

- **Escala:** cada quadro é reduzido com fator 0,25 em largura e altura (interpolação `INTER_AREA`). O número de pixels cai para 0,25² = 1/16 do original.
- **Efeito por resolução:** a amostra de 768×576 passa a 192×144.
- **Área mínima proporcional:** o limite de 500 pixels é multiplicado por 0,25², resultando em 31,25 pixels na imagem reduzida. Assim o critério continua equivalente a 500 pixels na resolução original.
- **Detecção na imagem reduzida:** tons de cinza, suavização gaussiana 5×5, diferença absoluta entre quadros, limiar 20 e uma dilatação. Como a imagem é menor, o kernel de suavização também é menor que o de 21×21 usado na Questão 1.

### 3.2 Construção dos vetores

1. **Centroide:** para cada objeto válido, o centroide é calculado pelos momentos do contorno (`cv2.moments`). Em seguida é dividido pelo fator de escala, voltando às coordenadas da imagem original.
2. **Associação entre quadros:** cada trajetória recebe o centroide mais próximo do seu último ponto, desde que a distância seja menor que 150 pixels e o centroide ainda não tenha sido usado. Um centroide que não é associado a nenhuma trajetória inicia uma nova.
3. **Conversão para HD:** as coordenadas são reescaladas da resolução original para 1280×720.
4. **Desenho:** sobre um fundo preto de 1280×720, cada deslocamento entre dois pontos consecutivos vira uma seta (`cv2.arrowedLine`). Os pontos intermediários são marcados em vermelho e o ponto final em verde. As trajetórias alternam entre 6 cores, e as que têm um único ponto não são desenhadas.
5. **Saída:** o mapa é salvo em `trajetoria_movimento_hd.png`.

![Mapa vetorial das trajetórias em 1280x720](figuras/trajetoria_movimento_hd.png)

*Figura 2 — `trajetoria_movimento_hd.png`: mapa vetorial de 1280×720. Cada cor é uma trajetória; os pontos vermelhos são posições intermediárias e o ponto verde é a posição final.*

Fonte: elaboração própria, saída do programa `detectacao_mov.py`.

### 3.3 Resultado e análise

- O programa reportou **5 trajetórias identificadas** na amostra.
- As trajetórias mais longas correspondem às duas pessoas que aparecem em todos os quadros da Questão 1. Seus vetores formam caminhos quase horizontais, em sentidos opostos.
- O enunciado pede a representação em uma janela de tamanho HD. O código gera a imagem em 1280×720 e a salva em arquivo, mas não a exibe numa janela na tela.
- A economia de processamento vale para o rastreamento. A detecção da Questão 1, que gera os quadros anotados e o vídeo, é uma etapa separada e roda na resolução original.

## 4. Questão 3 — Filtro High-Boost próprio comparado ao filtro passa-alta

O Laplaciano (passa-alta) mantém apenas as bordas e zera as regiões homogêneas. O High-Boost implementado preserva a forma original e acrescenta realce nas bordas, mas com ganho A = 1,5 as regiões claras e uniformes ficam com metade da intensidade.

### 4.1 Implementação própria (`high_boost_filter`)

A função recebe a imagem, o ganho A (padrão 1,5) e o tamanho do kernel de suavização (padrão 15×15). Os passos são:

1. Converte a imagem para ponto flutuante (`float32`).
2. Calcula a versão suavizada com um filtro gaussiano 15×15 (`cv2.GaussianBlur`).
3. Aplica a fórmula do High-Boost e limita o resultado ao intervalo de 0 a 255.

$$
g(x,y) = A\,f(x,y) - \bar{f}(x,y) = (A-1)\,f(x,y) + \left[f(x,y) - \bar{f}(x,y)\right]
$$

Na fórmula, f é a imagem original e f̄ é a imagem suavizada. O termo f − f̄ é a máscara de nitidez (componente de alta frequência), e o termo (A − 1)·f preserva parte da imagem original.

### 4.2 Filtro passa-alta de comparação

O filtro passa-alta usado é o Laplaciano do OpenCV (`cv2.Laplacian`), calculado em `CV_64F`. O programa toma o valor absoluto e limita o resultado ao intervalo de 0 a 255.

### 4.3 Imagem de teste e arquivos gerados

A função `demonstrate_filters` cria uma imagem sintética de 300×300 pixels em tons de cinza: fundo preto (0) com o texto "PDI" em branco (255). Os dois filtros são aplicados a essa imagem, e não aos quadros da sequência de movimento.

Arquivos gerados: `comparacao_filtros.png` (original, Laplaciano e High-Boost lado a lado), `high_boost.png` e `laplaciano.png`.

![Comparação entre imagem original, Laplaciano e High-Boost](figuras/comparacao_filtros.png)

*Figura 3 — `comparacao_filtros.png`: da esquerda para a direita, imagem original, filtro passa-alta Laplaciano e High-Boost com A = 1,5.*

Fonte: elaboração própria, saída do programa `detectacao_mov.py`.

### 4.4 Análise e comparação

| Região da imagem | Laplaciano (passa-alta) | High-Boost (A = 1,5) |
| --- | --- | --- |
| Fundo preto uniforme (f = 0) | 0 (preto) | 0 (preto) |
| Interior das letras (f = 255, f̄ ≈ 255) | 0 (preto) | 1,5·255 − 255 ≈ 127 (cinza médio) |
| Borda, lado de dentro das letras (f = 255, f̄ < 255) | Alto (contorno claro) | Acima de 127, até 255 (borda mais clara que o interior) |
| Borda, lado de fora das letras (f = 0, f̄ > 0) | Alto (contorno claro) | Negativo, limitado a 0 (preto) |

- **Laplaciano:** responde apenas às transições de intensidade. No resultado sobram só os contornos das letras; o interior e o fundo ficam pretos, ou seja, a informação das regiões homogêneas se perde.
- **High-Boost:** as letras continuam visíveis como regiões preenchidas, porque o termo (A − 1)·f mantém o conteúdo original. A máscara f − f̄ deixa a faixa junto à borda mais clara que o interior, o que realça a transição.
- **Efeito do ganho:** com A = 1,5 o termo que preserva a imagem vale 0,5·f. Por isso o interior branco das letras cai de 255 para cerca de 127 e aparece cinza no resultado. Um ganho maior aproximaria as regiões uniformes da intensidade original.
- **Conclusão da comparação:** o passa-alta isola as bordas; o High-Boost combina a imagem original com o realce das bordas. Essa é a mesma conclusão registrada no readme do projeto.

Observação: a fórmula e a combinação dos termos são implementação própria. A suavização usada dentro da função é a do OpenCV (`cv2.GaussianBlur`).

## 5. Questão 4 (opcional) — Teorema da Convolução: espacial × frequência

Na execução registrada, a filtragem por FFT levou 0,643 s e a função de convolução do OpenCV levou 0,013 s. O resultado medido é o inverso do ganho previsto pelo Teorema da Convolução, porque o OpenCV já usa o domínio da frequência internamente para kernels desse tamanho.

### 5.1 Fundamento

O Teorema da Convolução diz que a convolução no domínio espacial equivale a uma multiplicação ponto a ponto no domínio da frequência:

$$
f * h \;\Longleftrightarrow\; F \cdot H \qquad\Rightarrow\qquad f * h = \mathcal{F}^{-1}\{\, \mathcal{F}\{f\} \cdot \mathcal{F}\{h\} \,\}
$$

Para uma imagem N×N e um kernel K×K, a convolução direta custa da ordem de N²·K² operações. Pela FFT o custo é da ordem de N²·log N e não depende de K. Com os valores usados no programa (N = 2000, K = 51), a convolução direta exigiria 2000² × 51² ≈ 1,04 × 10¹⁰ multiplicações e somas.

### 5.2 Implementação (`compare_spatial_and_fft`)

- **Imagem:** 2000×2000 pixels em tons de cinza, com o texto "FFT vs Espacial" em branco e ruído aleatório de 0 a 49 somado.
- **Kernel:** gaussiano 51×51, desvio padrão 10, normalizado para soma 1.
- **Domínio espacial:** `cv2.filter2D` com borda constante (zeros fora da imagem).
- **Domínio da frequência:** o kernel é preenchido com zeros até 2000×2000 e deslocado para que seu centro fique na origem. Em seguida calcula-se a FFT da imagem e a do kernel (`np.fft.fft2`), multiplica-se uma pela outra, aplica-se a transformada inversa (`np.fft.ifft2`) e toma-se a parte real.
- **Medição:** cada operação é cronometrada uma vez com `time.perf_counter`, e os dois tempos são exibidos no terminal.
- **Saída:** `comparacao_convolucao_fft.png`, com os dois resultados lado a lado.

### 5.3 Tempos obtidos

| Método | Função usada | Tempo medido |
| --- | --- | --- |
| Convolução "espacial" | `cv2.filter2D` (OpenCV) | 0,012961 s |
| Domínio da frequência | `np.fft.fft2` / `np.fft.ifft2` (NumPy) | 0,642708 s |

Nesta execução, a versão por FFT foi cerca de 50 vezes mais lenta.

### 5.4 Análise dos tempos

- **O `filter2D` não faz convolução direta com esse kernel.** A documentação embutida na própria função (`cv2.filter2D.__doc__`, OpenCV 5.1.0) informa que ela usa o algoritmo baseado em DFT para kernels suficientemente grandes, de cerca de 11×11 ou mais, e o algoritmo direto só para kernels pequenos. Com o kernel de 51×51, os dois lados da comparação trabalham no domínio da frequência.
- **O que a medição compara de fato:** a implementação interna e otimizada do OpenCV contra a FFT do NumPy. A versão NumPy calcula três transformadas de 2000×2000 (imagem, kernel e inversa) em números complexos, inclusive a do kernel, que é quase todo zeros.
- **Consequência:** os tempos obtidos não demonstram o ganho do Teorema da Convolução sobre a convolução direta. Para isso o lado espacial precisaria usar uma convolução direta, cujo custo estimado para este caso é de 1,04 × 10¹⁰ operações.
- **Medição única:** cada tempo vem de uma única execução, sem repetição nem média, e varia conforme a máquina.

### 5.5 Comparação dos resultados das imagens

- **Miolo da imagem:** os dois métodos produzem o mesmo resultado. Longe das bordas, a diferença máxima entre eles é de 1 nível de cinza, causada por arredondamento.
- **Bordas:** a diferença chega a 18 níveis de cinza numa faixa de 25 pixels junto às bordas. A multiplicação de FFTs equivale a uma convolução circular (a imagem se repete nas bordas), enquanto o `filter2D` foi chamado com borda constante de zeros.
- **Figura:** em `comparacao_convolucao_fft.png` o fundo da imagem por FFT aparece mais escuro. Isso vem da exibição: o Matplotlib normaliza cada imagem pelo seu próprio mínimo e máximo. O resultado espacial tem mínimo menor por causa das bordas escurecidas pelos zeros, então seu fundo é mapeado para um cinza mais claro.

Os números desta seção 5.5 foram obtidos repetindo os mesmos cálculos da função e comparando as duas imagens pixel a pixel. O ruído é aleatório, então os valores exatos podem mudar um pouco entre execuções.

![Comparação entre convolução espacial e filtragem por FFT](figuras/comparacao_convolucao_fft.png)

*Figura 4 — `comparacao_convolucao_fft.png`: à esquerda o resultado do `cv2.filter2D`, à direita o da filtragem por FFT. A diferença no tom do fundo vem da normalização de exibição do Matplotlib (seção 5.5).*

Fonte: elaboração própria, saída do programa `detectacao_mov.py`.

## 6. Entregáveis, execução e conclusão

### 6.1 Entregáveis

| Item exigido | Arquivo | Observação |
| --- | --- | --- |
| Código-fonte | `detectacao_mov.py` | Programa único com as quatro questões |
| Executável | `detectacao_mov.exe` | Gerado com PyInstaller (`--onefile --console`) |
| readme.txt | `readme.txt` | Requisitos, instalação, execução, parâmetros e resultados gerados |
| Vídeo demonstrativo | `resultados/demonstracao.movimento.mp4` | Os 15 quadros em sequência a 5 quadros por segundo, com retângulos de detecção e número do quadro |
| Relatório (entrega em dupla) | Este documento | Resultados, análises e comparações de cada questão |

### 6.2 Como executar

Com Python e os pacotes `opencv-python`, `numpy` e `matplotlib` instalados, na pasta do projeto:

```
python detectacao_mov.py --imagens image_folder --saida resultados --area 500
```

Sem Python instalado, basta executar `detectacao_mov.exe` na pasta do projeto. Os resultados são gravados em `resultados`.

### 6.3 Conclusão

O programa implementa as quatro questões do enunciado e gera todos os arquivos de resultado em uma única execução.

- **Questão 1:** a diferença entre quadros com filtro de área de 500 pixels detectou o movimento nos 14 pares de quadros da amostra.
- **Questão 2:** o rastreamento em 25% da resolução processa 16 vezes menos pixels e gerou o mapa vetorial de 1280×720 com 5 trajetórias.
- **Questão 3:** o High-Boost próprio preserva a imagem e realça as bordas, enquanto o Laplaciano mantém apenas as bordas.
- **Questão 4:** os dois caminhos produzem a mesma imagem filtrada no miolo, mas os tempos medidos não mostram o ganho da FFT, porque o `filter2D` já usa DFT internamente para o kernel de 51×51.

### 6.4 Limitações observadas em relação ao enunciado

| Ponto do enunciado | Situação no código e nos resultados |
| --- | --- |
| Apenas um ou nenhum objeto em movimento (Questão 1) | O código marca todas as regiões acima de 500 px; a amostra tem mais de uma pessoa em movimento |
| Representação dos vetores em uma janela HD (Questão 2) | A imagem de 1280×720 é salva em arquivo, sem exibição em janela |
| Menor poder de processamento possível (Questão 2) | A redução de escala vale para o rastreamento; a detecção da Questão 1 roda em resolução cheia |
| Comparar High-Boost e passa-alta (Questão 3) | Comparados numa imagem sintética com o texto "PDI", não nos quadros da sequência |
| Demonstrar o ganho do Teorema da Convolução (Questão 4) | O lado "espacial" usa `filter2D`, que já opera por DFT com kernel de 51×51 |
