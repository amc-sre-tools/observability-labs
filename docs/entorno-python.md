# Preparar Python y el entorno virtual

Cada laboratorio se ejecuta dentro de un **entorno virtual**: una carpeta `.venv` con su propio Python y sus librerías, aislada del Python del sistema. Así las versiones de un laboratorio no chocan con las de otro ni con las de tus herramientas.

## Dos formas de crear el entorno

| | `python -m venv` + `pip` | `uv` |
| --- | --- | --- |
| Qué es | Herramientas que vienen con Python | Gestor de proyectos y paquetes de Astral, escrito en Rust |
| Instalación | Ya viene con Python 3.10 o superior | Se instala una vez (ver abajo) |
| Velocidad | Normal | Mucho más rápida al instalar paquetes |
| Versión de Python | Usa la que tengas instalada | Puede descargar e instalar la versión que pida el proyecto |
| Cuándo usarla | Equipos sin permisos para instalar herramientas nuevas, o si prefieres lo estándar | Si quieres rapidez y que el entorno se arme con un solo comando |

Las dos crean la misma carpeta `.venv` y se activan igual; elige una y úsala en todo el laboratorio.

## Comando de Python por sistema operativo

| Sistema | Comando | Nota |
| --- | --- | --- |
| Windows | `py` | El lanzador de Python para Windows; `py -3.12` elige una versión concreta |
| Linux | `python3` | En muchas distribuciones `python` no existe o es Python 2 |
| macOS | `python3` | Instala Python desde python.org o con Homebrew (`brew install python`) |

## Opción A: `python -m venv` y `pip`

### Windows (PowerShell)

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Si PowerShell no deja ejecutar el script de activación, permite los scripts locales una sola vez para tu usuario:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

En la consola clásica (cmd) la activación es `.venv\Scripts\activate.bat`.

### Linux y macOS (bash o zsh)

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

En Debian o Ubuntu, si falla la creación del entorno, instala el módulo: `sudo apt install python3-venv`.

## Opción B: `uv`

### Instalar uv (una sola vez)

```powershell
# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

```bash
# Linux y macOS
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### Crear el entorno e instalar

```bash
uv venv                               # crea .venv (descarga Python si hace falta)
uv pip install -r requirements.txt    # instala las dependencias en .venv
```

Activa el entorno igual que en la opción A (`.venv\Scripts\Activate.ps1` en Windows, `source .venv/bin/activate` en Linux y macOS), o ejecuta sin activar con `uv run`, que usa `.venv` automáticamente:

```bash
uv run python verificar_servicios.py
```

## Variables de entorno

| Sistema | Definir una variable para la sesión |
| --- | --- |
| Windows (PowerShell) | `$env:OTEL_SERVICE_NAME = "verificador-oracle"` |
| Windows (cmd) | `set OTEL_SERVICE_NAME=verificador-oracle` |
| Linux y macOS | `export OTEL_SERVICE_NAME="verificador-oracle"` |

Los nombres de las variables de cada laboratorio están en su `.env.example`. Los valores reales nunca se guardan en el repositorio.

## Salir del entorno

```bash
deactivate
```
