# ZED LINK 1.0 BETA [RU]

Автор: maksytkapng / ZedWave, 2026.

## Что нужно

- **Windows:** готовый `ZedLink.exe` — ничего дополнительно ставить не нужно.
- **Запуск из исходников (Windows и Linux):** Python 3.10+ и пакет `cryptography`.
- **Сборка exe:** PyInstaller (он уже есть в `requirements.txt`).

## Windows — как запустить

1. Скачай `ZedLink-1.0-BETA-win64.zip` из раздела **Releases**, распакуй в удобную папку.
2. Запусти `ZedLink.exe`. Если Windows Firewall спросит про доступ к сети — разреши для частной сети.

Если хочешь запустить из исходников, открой в папке проекта терминал:

```bat
python -m pip install -r requirements.txt
python zedlink.py
```

Собрать свой exe: запусти `SB.bat`. Он только для Windows; сам установит `cryptography` и `PyInstaller`, затем соберёт `dist\ZedLink.exe`.

## Linux — как запустить

Готового exe для Linux нет, `SB.bat` здесь не работает. Нужен Python 3.10+. В терминале из папки проекта:

```bash
python3 -m pip install -r requirements.txt
python3 zedlink.py
```

Основная и проверенная версия — Windows. В Linux программа запускается из исходников, но возможны мелкие отличия (например, отмена ожидания клавишей `Q` пока только для Windows).

## Как пользоваться

- **Чат:** на одном компьютере выбери `Чат → Хост`, на втором — `Чат → Клиент` и введи IP хоста. Хост показывает свой IP у себя в окне.
- **Файлы:** выбери `Проводник → Хост` или `Клиент`, подключись по IP. В строке ввода:
  - `/get` — попросить файл у собеседника;
  - `/to` — предложить свой файл без его запроса.
- Получатель подтверждает передачу `Y` или `N`.
- Порт по умолчанию `5000`, меняется в настройках. Компьютеры должны быть в одной локальной сети.
- Полный список команд — в `Помощь` или по `/help`.

© 2026 ZedWave. Все права защищены.

==================================================================================================================================================================================

# ZED LINK 1.0 BETA [EN]

Author: maksytkapng / ZedWave, 2026.

## What you need

- **Windows:** ready `ZedLink.exe` — no additional installation required.
- **Running from source (Windows and Linux):** Python 3.10+ and the `cryptography` package.
- **Building an exe:** PyInstaller (it’s already included in `requirements.txt`).

## Windows — how to launch

1. Download `ZedLink-1.0-BETA-win64.zip` from the **Releases** section, unpack it into a convenient folder.
2. Run `ZedLink.exe`. If Windows Firewall asks about network access, allow it for the private network.

If you want to run it from the source code, open the terminal in the project folder:

```bat
python -m pip install -r requirements.txt
python zedlink.py
```

Build your own exe: run `SB.bat`. It’s only for Windows; it will install `cryptography` and `PyInstaller` itself, then build `dist\ZedLink.exe`.

## Linux — how to run

There’s no ready‑made exe for Linux; `SB.bat` doesn’t work here. You need Python 3.10+. In the terminal, from the project folder:

```bash
python3 -m pip install -r requirements.txt
python3 zedlink.py
```

The main and tested version is Windows. On Linux, the program runs from source, but there may be minor differences (for example, canceling the wait with the 'Q` key is currently only for Windows).

## How to use

- **Chat:** on one computer, select `Chat → Host`, on the second — `Chat → Client' and enter the IP of the host. The host shows its IP in its window.
- **Files:** choose `Explorer → Host` or `Client', connect via IP. In the input line:
 - `/get` — request a file from the interlocutor;
 - `/to` — offer your own file without requesting it.
- The recipient confirms the transfer with `Y` or `N`.
- The default port is `5000`, it can be changed in the settings. Computers must be on the same local network.
- The full list of commands is in `Help` or via `/help`.

© 2026 ZedWave. All rights reserved.
