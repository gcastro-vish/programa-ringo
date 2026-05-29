# Programa Ringo

Sistema de finanças para alunos (Python + tkinter). Usa apenas a biblioteca padrão.

## Requisitos

- [uv](https://docs.astral.sh/uv/)

## Instalação

```bash
uv sync
```

## Executar

```bash
uv run main.py
```

O arquivo `dados.json` é criado automaticamente na primeira execução, na mesma pasta do programa (ou do `.exe`).

## Gerar executável

O PyInstaller gera um binário **para o sistema em que você roda o build**:

| Onde você faz o build | Arquivo gerado |
|----------------------|----------------|
| Linux (seu PC atual) | `dist/programa-ringo` (executável Linux, **não** é `.exe`) |
| Windows | `dist/programa-ringo.exe` |

### Opção A — Windows (recomendado para `.exe`)

Num PC com Windows, na pasta do projeto:

```bat
build-windows.bat
```

Ou manualmente:

```bat
uv sync --group dev
uv run pyinstaller programa-ringo.spec --noconfirm
```

### Opção B — GitHub Actions (build no Windows na nuvem)

1. Envie o projeto para um repositório no GitHub
2. Aba **Actions** → workflow **Build Windows EXE** → **Run workflow**
3. Baixe o artefato `programa-ringo-windows` (contém `programa-ringo.exe`)

### Linux (só para rodar no Linux)

```bash
uv sync --group dev
uv run pyinstaller programa-ringo.spec --noconfirm
# resultado: dist/programa-ringo
```

**Dados:** saldos e histórico ficam em `dados.json` **ao lado do executável**, não dentro do `.exe`. Copie os dois juntos para outra máquina.
