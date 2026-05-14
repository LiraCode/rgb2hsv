# RGB2HSV Converter

Aplicação desktop em Python que carrega uma imagem colorida, exibe a pré-visualização em RGB (original) e converte para o espaço de cores **HSV** usando **OpenCV**, com interface em **CustomTkinter**.

Projeto de **Computação Gráfica — UFAL 2026.1**.

---

## O que o programa faz

1. **Abrir imagem RGB** — Seleciona um arquivo (JPG, PNG, BMP, TIFF, WebP, etc.). O OpenCV lê a imagem no formato **BGR** (ordem dos canais padrão da biblioteca), embora na interface a pré-visualização da original seja mostrada como RGB para exibição correta.
2. **Converter para HSV** — Aplica `cv2.cvtColor(..., cv2.COLOR_BGR2HSV)` e mostra o resultado ao lado da original.
3. **Salvar HSV** — Grava a matriz HSV resultante em disco (o arquivo continua sendo uma imagem com três canais; os valores representam H, S e V no encoding do OpenCV).
4. **Limpar** — Remove as imagens carregadas e volta o estado inicial.

---

## Por trás da conversão RGB/BGR → HSV

Os comentários no código (`rgb2hsv.py`, método `_convert`) atendem o que foi pedido
pelo professor.

---

## Requisitos

- Python 3.10+ (recomendado)
- Pacotes:
  - `opencv-python`
  - `customtkinter`
  - `pillow`

Instalação exemplo:

```bash
pip install opencv-python customtkinter pillow
```

---

## Como executar

Na pasta do projeto:

```bash
python rgb2hsv.py
```

---

## Estrutura do código (resumo)

| Parte | Função |
|--------|--------|
| Constantes de cor / `PREVIEW_W`, `PREVIEW_H` | Tema visual e tamanho máximo das pré-visualizações |
| `cv2_to_ctk` | Redimensiona com `INTER_AREA`, converte BGR→RGB, monta `CTkImage` para o CustomTkinter |
| `ImageCard` | Cartão reutilizável com título, dimensões em px e área da imagem |
| `RGBtoHSVApp` | Janela principal: botões, cards original/HSV, status |
| `_open_image` / `_convert` / `_save` / `_clear` | Fluxo de carregar, converter, salvar e limpar |

---

## Observação

A pré-visualização da imagem HSV é uma **visualização dos três canais como se fossem “RGB”** para exibição; perceptualmente ela não representa a mesma aparência que veríamos se “pintássemos” o espaço HSV de volta para RGB — isso é esperado: o objetivo aqui é trabalhar com a **representação HSV** usada pelo OpenCV e exportá-la, não simular como o olho humano veria cada pixel reconvertido para tela.

---