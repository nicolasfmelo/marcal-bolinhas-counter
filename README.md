# marcal-bolinhas-counter 🔵

Conta as bolinhas (dots) nos campos de senha de screenshots usando visão computacional com OpenCV.

---

## 📸 Caso de uso que originou o projeto

Estava olhando essa tela de "Cadastre sua senha" e me perguntei: **quantas bolinhas tem nos campos de senha?**

![password screen](password_screen.png)

**Resultado da análise:**

| Campo            | Bolinhas |
|------------------|----------|
| Senha            | **12**   |
| Confirme a senha | **12**   |
| **Total**        | **24**   |

---

## 🧠 Como funciona

```
Screenshot
    │
    ▼
Canny Edge Detection
(detecta bordas dos campos de input)
    │
    ▼
Filtragem por proporção + brilho
(apenas campos largos e brancos passam)
    │
    ▼
Threshold invertido por campo
(pixels escuros → máscara binária)
    │
    ▼
Detecção de contornos
(cada bolinha = um contorno ~8x9px, área 20-500px²)
    │
    ▼
Contagem + anotação visual
```

### Detalhes técnicos

1. **Detecção de campos** — `cv2.Canny` encontra os contornos de retângulos com aspect ratio > 4, largura > 50% da imagem e brilho médio interno > 247 (campos brancos).
2. **Isolamento das bolinhas** — threshold binário invertido em `< 100` de intensidade dentro de cada campo.
3. **Contagem** — cada contorno com área entre 20–500 px² e proporção entre 0.4–2.5 é uma bolinha.

---

## 🚀 Setup com UV

```bash
# Clone o repo
git clone https://github.com/nicolasfmelo/marcal-bolinhas-counter.git
cd marcal-bolinhas-counter

# UV instala tudo automaticamente no primeiro run
uv run main.py <caminho_para_screenshot>
```

> O UV cria o virtualenv e instala as dependências do `pyproject.toml` automaticamente. Zero setup manual.

---

## 📦 Dependências

```toml
# pyproject.toml
dependencies = [
    "opencv-python-headless",
    "numpy",
    "pillow",
]
```

---

## 🖥️ Uso

```bash
# Contar bolinhas
uv run main.py screenshot.png

# Contar + salvar imagem anotada
uv run main.py screenshot.png --output debug.png
```

### Saída esperada

```
Found 2 password field(s):

  field_1: 12 dot(s)
  field_2: 12 dot(s)

  Total dots: 24
```

---

## 🐛 Limitações

- Funciona melhor com screenshots de alta resolução e fundo branco nos campos
- Campos com estilo muito diferente (ex: fundo escuro, dots coloridos) podem precisar de ajuste no threshold
- Ícones e texto dentro dos campos podem ser confundidos com bolinhas se tiverem forma circular
