LEIA-ME - DETECÇÃO E ANÁLISE DE MOVIMENTO
========================================

ALUNOS: Artur Carlo Costa Pádua, Gustavo Jacó

1. DESCRIÇÃO

O programa detectacao_mov.py contempla as seguintes funcionalidades:

- Detecção de todos os objetos em movimento em sequências de imagens.
- Consideração de objeto como movimento somente quando a área ultrapassa
  o limite configurado de 500 pixels.
- Processamento otimizado em escala reduzida para o rastreamento.
- Geração de mapa vetorial em resolução HD (1280x720).
- Implementação própria do filtro High-Boost.
- Comparação entre High-Boost e filtro passa-alta Laplaciano.
- Comparação opcional dos tempos de convolução espacial e domínio da
  frequência por FFT.
- Geração de vídeo demonstrativo em formato MP4.


2. ARQUIVOS DA ENTREGA

- detectacao_mov.py: código-fonte do programa.
- detectacao_mov.exe: executável do Windows, quando disponível na pasta de entrega.
- readme.txt: instruções de execução.
- image_folder: conjunto de imagens utilizado pelo programa.
- resultados: arquivos gerados pela execução.
- demonstracao.movimento.mp4: vídeo demonstrativo da detecção.


3. REQUISITOS

Para executar o código-fonte:

- Windows 10 ou Windows 11.
- Python 3.11 recomendado.
- Pacotes: opencv-python, numpy e matplotlib.

Para executar diretamente o programa compilado:

- Não é necessário instalar Python.
- Utilizar detectacao_mov.exe na pasta do projeto.


4. PREPARAÇÃO DAS IMAGENS

Coloque as imagens sequenciais em:

  C:\repos\deteccao_mov_VC\image_folder

Os formatos aceitos são PNG, JPG, JPEG e BMP. Os nomes são ordenados por
ordem alfabética, por exemplo: frame_00.jpg, frame_01.jpg, frame_02.jpg.
Para o trabalho solicitado, as imagens de entrada devem ter resolução Full HD
(1920x1080). O programa aceita outras resoluções e ajusta o mapa vetorial para
a resolução de saída 1280x720.

A amostra incluida nesta entrega possui 768x576 pixels. Ela permite verificar
a execução do sistema, mas não corresponde a uma entrada Full HD.


5. EXECUÇÃO COMO CÓDIGO-FONTE

No Prompt de Comando ou PowerShell:

cd C:\repos\deteccao_mov_VC
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install opencv-python numpy matplotlib pyinstaller

Execute com a pasta padrão do projeto:

python detectacao_mov.py

Também é possível informar pastas diferentes:

python detectacao_mov.py --imagens C:\caminho\das\imagens --saida C:\caminho\saida

O valor mínimo da área pode ser alterado na execução:

python detectacao_mov.py --area 500

Para visualizar os parâmetros disponíveis:

python detectacao_mov.py --help


6. EXECUÇÃO COMO EXECUTÁVEL

No Explorador de Arquivos, dê dois cliques em detectacao_mov.exe.

Também é possível executá-lo pelo terminal:

cd C:\repos\deteccao_mov_VC
detectacao_mov.exe

O executável utiliza a pasta image_folder do projeto e cria os resultados em:

  C:\repos\deteccao_mov_VC\resultados


7. GERAÇÃO DO EXECUTÁVEL

Com o ambiente virtual ativo, execute:

python -m PyInstaller --onefile --console --name detectacao_mov detectacao_mov.py

O arquivo gerado ficará em:

  dist\detectacao_mov.exe


8. RESULTADOS GERADOS

A execução automática cria em resultados:

- detection_000.jpg até detection_N.jpg
  Quadros com retângulos verdes quando o movimento supera o limite.

- trajetoria_movimento_hd.png
  Representação gráfica do deslocamento em vetor no formato HD.

- demonstracao.movimento.mp4
  Vídeo mostrando a detecção sequencial das imagens.

- comparacao_filtros.png
  Comparação visual da imagem original, Laplaciano e High-Boost.

- comparacao_convolucao_fft.png
  Comparação visual dos resultados espacial e por FFT.

- high_boost.png
  Resultado da implementação própria do High-Boost.

- laplaciano.png
  Resultado do filtro passa-alta Laplaciano.

Os tempos de execução da convolução espacial e da FFT são exibidos no terminal.


9. PARÂMETROS PRINCIPAIS

- --area 500
  Área mínima considerada movimento.

- --imagens
  Diretório que contém as imagens sequenciais.

- --saida
  Diretório em que os resultados serão armazenados.

O rastreamento interno reduz cada quadro para 25% da resolução original.
Isso diminui o volume de pixels processado em aproximadamente 16 vezes.
A área de detecção utilizada internamente é escalada de forma proporcional.


10. ANÁLISE DOS FILTROS

O Laplaciano realça somente as transições de intensidade e tende a eliminar
as regiões homogêneas. O High-Boost combina a imagem original, multiplicada
por um ganho A, com a sua versão suavizada. Assim, preserva o conteúdo original
e realça ao mesmo tempo as bordas.


11. SOLUÇÃO DE PROBLEMAS

- "É necessário pelo menos duas imagens":
  Verifique se a pasta informada existe e possui pelo menos duas imagens
  PNG, JPG, JPEG ou BMP.

- "No module named cv2":
  Execute:
  python -m pip install opencv-python

- "No module named matplotlib":
  Execute:
  python -m pip install matplotlib

- Nenhum movimento é detectado:
  Confirme a sequência das imagens e ajuste o parâmetro --area.
  Áreas menores tornam a detecção mais sensível, mas podem incluir ruído.

- Nenhum executável é encontrado:
  Gere o executável com PyInstaller conforme a seção 7.

- Vídeo MP4 não abre:
  Confirme que o arquivo demonstracao.movimento.mp4 foi criado na pasta
  resultados e abra-o com um reprodutor compatível.


12. RELATÓRIO E VÍDEO

O relatório com os resultados, análises e comparações de cada questão
está em relatorio/RELATORIO.md:

  https://github.com/JacoGus/deteccao_mov_VC/blob/main/relatorio/RELATORIO.md

O vídeo demonstrando o funcionamento do programa está no YouTube:

  https://www.youtube.com/watch?v=-mJcPb2hEOg
