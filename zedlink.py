# ============================================================
#  ZEDLINK 1.0 BETA
#  ZedWave · Автор maksytkapng
# ============================================================

import socket, threading, json, os, sys, subprocess, time, secrets, ssl, hashlib, base64, textwrap
import platform, shutil, webbrowser, datetime
from cryptography import x509
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID

# ============================================================
# [1] НАСТРОЙКИ
# ============================================================

VERSION = "1.0 BETA"
DEFAULT_PORT = 5000
DEFAULT_COLOR = "208"
DEFAULT_LANG = "ru"
ALIVE_INTERVAL = 60        
MAX_PEERS = 9              
GITHUB_URL = "https://github.com/maksytkapng"

BANNER = r"""
█████ █████ █████        █     █████ █   █ █   █
   ██ █     █    █       █       █   ██  █ █  █
  ██  ████  █    █       █       █   █ █ █ █ █
 ██   █     █    █       █       █   █  ██ █  █
█████ █████ █████        █████ █████ █   █ █   █
""" + (
    "\n  VERSION APP: " + VERSION +
    "\n  POWERED by maksytkapng\n\n"
)

def config_dir():
    base = os.environ.get("APPDATA") or os.path.expanduser("~")
    path = os.path.join(base, "ZedLink")
    os.makedirs(path, exist_ok=True)
    return path

CONFIG_FILE = os.path.join(config_dir(), "config.json")
DEVICE_KEY_FILE = os.path.join(config_dir(), "device_key.pem")
DEVICE_CERT_FILE = os.path.join(config_dir(), "device_cert.pem")
DEVICES_FILE = os.path.join(config_dir(), "devices.json")

if getattr(sys, "frozen", False):
    APP_DIR = os.path.dirname(sys.executable)
else:
    APP_DIR = os.path.dirname(os.path.abspath(__file__))
RECEIVED_DIR = os.path.join(APP_DIR, "received")
LOGS_FILE = os.path.join(APP_DIR, "logs.txt")
WORKSHOP_DIR = os.path.join(APP_DIR, "workshop")
MAX_WIDGET_ROWS = 11
MAX_WIDGET_COLS = 27
MAX_WIDGET_FRAMES = 60
MAX_WIDGET_FILE_SIZE = 512 * 1024

# ============================================================
# [2] ЯЗЫКИ
# ============================================================

CUR_LANG = DEFAULT_LANG
CFG = {}

LANGS = {
    "ru": {
        "menu_explore":  "Проводник",
        "menu_chat":     "Чат",
        "menu_terminal": "Терминал",
        "menu_github":   "GitHub проекта",
        "menu_settings": "Настройки",
        "menu_about":    "Справка",
        "menu_commands": "Помощь",
        "menu_exit":     "Выход",
        "menu_title":    "МЕНЮ",
        "select":        "Выберите пункт: ",

        "spec_cpu":   "CPU: {val}",
        "spec_ram":   "ОЗУ: {val} ГБ",
        "spec_gpu":   "Видео: {val}",
        "spec_os":    "ОС: {val}",
        "spec_disk":  "Диск: свободно {val} ГБ",
        "spec_none":  "---",

        "exp_title":     "--- ПРОВОДНИК ---",
        "exp_host":      "Хост",
        "exp_client":    "Клиент",
        "back":          "Назад",

        "your_ip":       "Ваш IP: {ip}  Порт: {port}",
        "waiting_q":     "Ожидание подключения... Q — отмена ожидания",
        "connected":     "Подключился: {addr}",
        "cancel":        "[Отмена]",
        "port_busy":     "[Ошибка] Не удалось занять порт {port}: {e}",
        "enter_ip":      "IP хоста (Enter — отмена): ",
        "connecting_q":  "Подключаюсь... Q — отмена",
        "conn_fail":     "[Ошибка] Не удалось подключиться. Проверьте IP, порт и брандмауэр.",
        "closed":        "Соединение закрыто.",
        "bye":           "До скорых встреч!",
        "no_item":       "Попробуйте снова.",
        "press_enter":   "Нажмите Enter, чтобы вернуться в меню...",

        "device_connect_prompt": "{status} [{code}] хочет подключиться к [YOU] [{own}]. Принять? (Y/N)",
        "device_client_prompt": "Вы подключаетесь к [NEW] [{code}]. Это нужный компьютер? (Y/N)",
        "device_denied": "[Отказ] Подключение устройства [{code}] отклонено.",
        "device_denied_remote": "[Отказ] Хост отклонил подключение.",
        "device_added": "[Доверенное устройство] [{code}] добавлено.",
        "device_bad_signature": "[Ошибка] Не удалось подтвердить подлинность устройства.",
        "device_host_failed": "[Ошибка] Не удалось подтвердить подлинность хоста. Возможна подмена.",
        "device_confirm_bad": "Введите Y — да или N — нет: ",
        "tls_failed": "[Ошибка] Не удалось установить защищённое соединение.",
        "device_code_title": "--- КОД УСТРОЙСТВА ---",
        "device_code_help": "Этот код можно сообщать другим. Он не является паролем:\n  доступ подтверждается ключом устройства и вашим Y/N.",
        "device_list_title": "--- ПОДКЛЮЧЁННЫЕ УСТРОЙСТВА ---",
        "device_self_line": "[YOU] [{code}] — этот компьютер",
        "device_list_empty": "Других устройств пока нет.",
        "device_manage_title": "--- УСТРОЙСТВО [{code}] ---",
        "device_trust_on": "Сделать доверенным",
        "device_trust_off": "Снять доверие",
        "device_delete": "Удалить из списка",
        "device_deleted": "Устройство [{code}] удалено из списка.",
        "device_trust_changed_on": "Устройство [{code}] теперь доверенное.",
        "device_trust_changed_off": "Доверие к устройству [{code}] снято.",
        "device_trust_confirm": "Изменить доверие для [{code}]? (Y/N): ",
        "device_delete_confirm": "Удалить устройство [{code}] из списка? (Y/N): ",

        "hello_peer":    "Код собеседника: {code}",
        "code_assigned": "Ваш код устройства: {code}",

        "get_only_app":  "Запрос файлов работает только в Проводнике (сеанс 1-на-1).",
        "to_only_app":   "Команда /to работает только в Проводнике (сеанс 1-на-1).",

        "pick_file_prompt": "[Запрос файла] Введите полный путь к файлу (Enter — отмена): ",
        "offer_file_prompt": "[Отправка файла] Введите полный путь к файлу (Enter — отмена): ",
        "accept_file_prompt": "Принять файл «{name}» ({size} байт)? (Y — да, N — нет): ",
        "accept_file_bad": "Введите Y — принять файл или N — отклонить: ",
        "file_declined":   "[Файл] Вы отклонили приём файла.",
        "file_rejected":   "[Ответ] Собеседник отказался принимать файл.",
        "incoming":        "[Файл] Принимаем {name} ({size} байт)...",
        "req_sent":        "Запрос отправлен. Ожидайте ответа собеседника...",
        "xfer_cancelled":  "[Передача отменена]",
        "xfer_cancel_peer": "[Передача отменена] Собеседник отменил отправку файла.",
        "saving":          "Сохраняем {path}...",
        "saved":           "[Готово] Файл сохранён.",
        "sending":         "Отправлено",
        "bytes":           "байт",
        "sent_done":       "[Готово] Файл передан.",
        "confirm_send":    "Отправить \"{name}\"? (Y — да, Enter/N — отмена): ",
        "not_found":       "Файл не найден, попробуйте снова (Enter — отмена): ",
        "peer":            "Собеседник",
        "conn_lost":       "[Соединение разорвано]",

        "set_title":      "--- НАСТРОЙКИ ---",
        "set_color":      "Цвет интерфейса (сейчас: {val})",
        "set_port":       "Порт (сейчас: {val})",
        "set_lang":       "Язык интерфейса (сейчас: {val})",
        "set_connects":   "Логи подключений",
        "set_device":     "Код устройства — {code}",
        "set_widget":     "Виджет",
        "set_device_info": "Об устройстве",
        "set_term":       "Открыть второй терминал ZEDLINK",
        "color_prompt":   "Код цвета (red, #ff8c00, 208, off): ",
        "color_bad":      "Некорректный код. Примеры: red | #ff8c00 | 208 | off",
        "color_ok":       "Цвет применён — действует до закрытия программы.",
        "port_prompt":    "Новый порт [{val}]: ",
        "port_saved":     "Порт сохранён.",
        "port_bad":       "Порт — число от 1024 до 65535.",
        "lang_ok":        "Язык интерфейса переключён.",

        "con_title":    "--- ПОДКЛЮЧЕНИЯ ---",
        "con_live":     "Сейчас подключены:",
        "con_nobody":   "(-)",
        "who_line":     "  {n}. {code} ({ip})",
        "con_log":      "Лог подключений",
        "con_log_empty": "(-)",
        "con_devices":  "Подключённые устройства",
        "widget_title": "--- ВИДЖЕТ ---",
        "widget_none": "В папке workshop пока нет виджетов.",
        "widget_only_one": "[Ошибка] Можно включить только один виджет. Сначала отключите текущий.",
        "device_info_title": "--- ОБ УСТРОЙСТВЕ ---",

        "kick_usage": "Использование: /kick <код устройства>",
        "kick_no":    "Устройства с таким кодом нет в комнате.",
        "kick_self":  "Вы не можете отключить себя.",
        "kicked_title": "ZED LINK",
        "kicked_box": "Вас отключил хост {code}",
        "sys_kicked": "[Система] {code} отключён хостом.",

        "max_inst":     "Достигнуто максимальное количество: 2",
        "term_spawned": "Запущен новый терминал ZEDLINK.",
        "term_fail":    "Не удалось открыть новый терминал.",
        "open_folder_fail": "Не удалось открыть папку автоматически.",

        "chat_room_title": "--- ЧАТ (комната) ---",
        "chat_host_hint":  "Комната открыта. Мест: до {n} собеседников. /exit — закрыть комнату.",
        "chat_client_hint": "Вы в комнате. /exit — выйти из чата.",
        "chat_your_code": "Ваш код: {code}",
        "chat_join":    "[Система] {code} вошёл в чат.",
        "chat_leave":   "[Система] {code} покинул чат.",
        "chat_full":    "Комната заполнена (max: 10).",
        "chat_code_busy": "Устройство [{code}] уже находится в комнате.",

        "term_title": "ZED LINK powered by maksytkapng",
        "term_bye":   "Выход из терминала.",
        "term_no_slash": "Это терминал Windows: Выход — exit.",

        "chat_empty":    "(нет сообщений)",
        "chat_cleared":  "История чата очищена.",
        "local_tag":     "[Локально]",

        "cmd_line":  "Команды: /get /to /show /clear /color <код> /who /kick <код> /terminal /help /exit",
        "h_get":      "  /get          — запросить файл у собеседника",
        "h_to":       "  /to           — предложить файл собеседнику без его запроса",
        "h_show":     "  /show         — показать историю чата",
        "h_clear":    "  /clear        — очистить историю чата",
        "h_color":    "  /color <код>  — цвет интерфейса: red, green, 208, #ff8c00, off",
        "h_who":      "  /who          — кто сейчас подключён",
        "h_kick":     "  /kick <код> — отключить участника",
        "h_terminal": "  /terminal     — открыть дополнительный терминал ZEDLINK",
        "h_exit":     "  /exit         — разорвать связь и выйти в главное меню",

        "about": """
  ZEDLINK — краткое сведение
  --------------------------
  Совместная работа двух и более компьютеров в локальной сети:
  чат-комната до 10 человек, передача файлов
  и локальный терминал-полигон. Дополнения в виде виджетов
  разрабатывается отдельно.

  Разработчик : ZedWave
  Автор       : maksytkapng
  Версия      : """ + VERSION + """

  Правовая информация
  -------------------
  (c) 2026 ZedWave. Все права защищены.
  Программа предоставляется, без каких-либо
  гарантий. Разрешено свободное использование и копирование
  в личных целях при сохранении указания автора.
  ZedWave не несёт ответственности за использование
  программы в целях, нарушающих законодательство.
""",
        "commands": """
  ПОМОЩЬ — все команды взаимодействия
  -----------------------------------
  В сеансах: 

  /get — запросить файл у собеседника (только в Проводнике; в чате подскажет, что файлы там не работают)
  /to — предложить файл собеседнику без его запроса (только в Проводнике)
  /show — показать историю чата
  /clear — очистить историю чата локально
  /color <код> — цвет интерфейса: red, green, 208, #ff8c00, off
  /who — кто сейчас подключён (код устройства и IP)
  /kick <код> — отключить участника (только хост комнаты)
  /terminal — открыть ещё один терминал ZED LINK (максимум 2)
  /cancel — отменить текущую передачу файла и вернуться к переписке
  /exit — разорвать связь и выйти в главное меню (работает из любого состояния)
  /help — краткая справка по командам прямо в сеансе
  
  В терминале-полигоне:

  обычные команды Windows — без слеша (dir, ipconfig и так далее)
  cd <путь> — смена папки (обрабатывает сам ZED LINK)
  cls — очистить экран
  exit — выход из полигона
""",
    },
    "en": {
        "menu_explore":  "Explorer",
        "menu_chat":     "Chat",
        "menu_terminal": "Terminal",
        "menu_github":   "Project GitHub",
        "menu_settings": "Settings",
        "menu_about":    "About",
        "menu_commands": "Help",
        "menu_exit":     "Exit",
        "menu_title":    "MENU",
        "select":        "Choose an item: ",

        "spec_cpu":   "CPU: {val}",
        "spec_ram":   "RAM: {val} GB",
        "spec_gpu":   "GPU: {val}",
        "spec_os":    "OS: {val}",
        "spec_disk":  "Disk: {val} GB free",
        "spec_none":  "unknown",

        "exp_title":     "--- EXPLORER ---",
        "exp_host":      "Host",
        "exp_client":    "Client",
        "back":          "Back",

        "your_ip":       "Your IP: {ip}  Port: {port}",
        "waiting_q":     "Waiting for connection... Q — cancel waiting",
        "connected":     "Connected: {addr}",
        "cancel":        "[Cancel]",
        "port_busy":     "[Error] Could not bind port {port}: {e}",
        "enter_ip":      "Host IP (Enter — cancel): ",
        "connecting_q":  "Connecting... Q — cancel",
        "conn_fail":     "[Error] Could not connect. Check the IP, port and firewall.",
        "closed":        "Connection closed.",
        "bye":           "Goodbye!",
        "no_item":       "No such item.",
        "press_enter":   "Press Enter to return to the menu...",

        "device_connect_prompt": "{status} [{code}] wants to connect to [YOU] [{own}]. Accept? (Y/N)",
        "device_client_prompt": "You are connecting to [NEW] [{code}]. Is this the right computer? (Y/N)",
        "device_denied": "[Denied] Connection from device [{code}] was declined.",
        "device_denied_remote": "[Denied] The host declined the connection.",
        "device_added": "[Trusted device] [{code}] added.",
        "device_bad_signature": "[Error] Could not verify the device's identity.",
        "device_host_failed": "[Error] Could not verify the host. It may be an impostor.",
        "device_confirm_bad": "Type Y for yes or N for no: ",
        "tls_failed": "[Error] Could not establish a secure connection.",
        "device_code_title": "--- DEVICE CODE ---",
        "device_code_help": "This code may be shared. It is not a password:\n  access is confirmed by the device key and your Y/N.",
        "device_list_title": "--- CONNECTED DEVICES ---",
        "device_self_line": "[YOU] [{code}] — this computer",
        "device_list_empty": "No other devices yet.",
        "device_manage_title": "--- DEVICE [{code}] ---",
        "device_trust_on": "Trust this device",
        "device_trust_off": "Remove trust",
        "device_delete": "Delete from list",
        "device_deleted": "Device [{code}] was removed from the list.",
        "device_trust_changed_on": "Device [{code}] is now trusted.",
        "device_trust_changed_off": "Trust in device [{code}] was removed.",
        "device_trust_confirm": "Change trust for [{code}]? (Y/N): ",
        "device_delete_confirm": "Delete device [{code}] from the list? (Y/N): ",

        "hello_peer":    "Peer device code: {code}",
        "code_assigned": "Your device code: {code}",

        "get_only_app":  "File requests work only in the Explorer (1-to-1 session).",
        "to_only_app":   "The /to command works only in the Explorer (1-to-1 session).",

        "pick_file_prompt": "[File request] Enter the full file path (Enter — cancel): ",
        "offer_file_prompt": "[Send file] Enter the full file path (Enter — cancel): ",
        "accept_file_prompt": "Accept file \"{name}\" ({size} bytes)? (Y — yes, N — no): ",
        "accept_file_bad": "Type Y to accept the file or N to decline: ",
        "file_declined":   "[File] You declined the incoming file.",
        "file_rejected":   "[Reply] The peer declined to receive the file.",
        "incoming":        "[File] Receiving {name} ({size} bytes)...",
        "req_sent":        "Request sent. Waiting for the peer's response...",
        "xfer_cancelled":  "[Transfer cancelled] Back to the chat.",
        "xfer_cancel_peer": "[Transfer cancelled] The peer called off the file transfer.",
        "saving":          "Saving {path}...",
        "saved":           "[Done] File saved. Opening the folder...",
        "sending":         "Sent",
        "bytes":           "bytes",
        "sent_done":       "[Done] File transferred.",
        "confirm_send":    "Send \"{name}\"? (Y — yes, Enter/N — cancel): ",
        "not_found":       "File not found, try again (Enter — cancel): ",
        "peer":            "Peer",
        "conn_lost":       "[Connection lost]",

        "set_title":      "--- SETTINGS ---",
        "set_color":      "Interface color (current: {val})",
        "set_port":       "Port (current: {val})",
        "set_lang":       "Interface language (current: {val})",
        "set_connects":   "Connections (live list and log)",
        "set_device":     "Device code — {code}",
        "set_widget":     "Widget",
        "set_device_info": "About this device",
        "set_term":       "Open a second ZEDLINK terminal (limit: 2)",
        "color_prompt":   "Color code (red, #ff8c00, 208, off): ",
        "color_bad":      "Unknown code. Examples: red | #ff8c00 | 208 | off",
        "color_ok":       "Color applied — active until the program is closed.",
        "port_prompt":    "New port [{val}]: ",
        "port_saved":     "Port saved. Takes effect from the next launch.",
        "port_bad":       "Port must be a number from 1024 to 65535.",
        "lang_ok":        "Interface language switched.",

        "con_title":    "--- CONNECTIONS ---",
        "con_live":     "Currently connected:",
        "con_nobody":   "(nobody right now)",
        "who_line":     "  {n}. {code} ({ip})",
        "con_log":      "Connection log",
        "con_log_empty": "(log is empty)",
        "con_devices":  "Connected devices",
        "widget_title": "--- WIDGET ---",
        "widget_none": "No widgets in the workshop folder yet.",
        "widget_only_one": "[Error] Only one widget can be enabled. Turn off the current one first.",
        "device_info_title": "--- ABOUT THIS DEVICE ---",

        "kick_usage": "Usage: /kick <device code>",
        "kick_no":    "No device with that code in the room.",
        "kick_self":  "You cannot kick yourself.",
        "kicked_title": "ZED LINK",
        "kicked_box": "You were kicked by the host {code}",
        "sys_kicked": "[System] {code} was kicked by the host.",

        "max_inst":     "Maximum count reached: 2",
        "term_spawned": "A new ZEDLINK terminal has been launched.",
        "term_fail":    "Could not open a new terminal.",
        "open_folder_fail": "Could not open the folder automatically.",

        "chat_room_title": "--- CHAT (room) ---",
        "chat_host_hint":  "Room is open. Up to {n} peers. /exit — close the room.",
        "chat_client_hint": "You are in the room. /exit — leave the chat.",
        "chat_your_code": "Your code: {code}",
        "chat_join":    "[System] {code} joined the chat.",
        "chat_leave":   "[System] {code} left the chat.",
        "chat_full":    "The room is full (max 10).",
        "chat_code_busy": "Device [{code}] is already in the room.",

        "term_title": "ZED LINK powered by maksytkapng",
        "term_bye":   "Leaving the terminal.",
        "term_no_slash": "This is a Windows terminal: commands without a slash. Exit — exit.",

        "chat_empty":    "(no messages)",
        "chat_cleared":  "Chat history cleared.",
        "local_tag":     "[Local]",

        "cmd_line":  "Commands: /get /to /show /clear /color <code> /who /kick <code> /terminal /help /exit",
        "h_get":      "  /get          — request a file from the peer",
        "h_to":       "  /to           — offer a file to the peer without a request",
        "h_show":     "  /show         — show the chat history",
        "h_clear":    "  /clear        — clear the chat history (locally)",
        "h_color":    "  /color <code> — interface color: red, green, 208, #ff8c00, off",
        "h_who":      "  /who          — who is currently connected",
        "h_kick":     "  /kick <code> — remove a member (room host only)",
        "h_terminal": "  /terminal     — open another ZEDLINK terminal (max 2)",
        "h_exit":     "  /exit         — hang up and return to the main menu",

        "about": """
  ZEDLINK — overview
  ------------------
  Joint work of two or more computers on a local network:
  a chat room for up to 10 people, file transfer
  and a local terminal shell. Add-ons in the form of widgets 
  are developed separately.

  Developer : ZedWave
  Author    : maksytkapng
  Version   : """ + VERSION + """

  Legal notice
  ------------
  (c) 2026 ZedWave. All rights reserved.
  The software is provided, without any warranty.
  Free personal use and copying is allowed provided
  the author is credited. ZedWave is not liable for any
  use of the program that violates the law.
""",
        "commands": """
  HELP — all interaction commands
  -------------------------------
  In sessions:

  /get — request a file from the interlocutor (only in File Explorer; in the chat, it will indicate that files don’t work there)
  /to — offer a file to the peer without a request (only in File Explorer)
  /show — show the chat history
  /clear — clear the chat history locally
  /color <code> — interface color: red, green, 208, #ff8c00, off
  /who — who is currently connected (device code and IP)
  /kick <code> — disconnect a participant (room host only)
  /terminal — open another ZED LINK terminal (maximum 2)
  /cancel — cancel the current file transfer and return to the conversation
  /exit — break the connection and go to the main menu (works from any state)
  /help — brief help on commands directly in the session
 
  In the terminal‑poligon:

  regular Windows commands — without a slash (dir, ipconfig, etc.)
  cd <path> — change the folder (handled by ZED LINK itself)
  cls — clear the screen
  exit — exit the poligon
""",
    },
}

def tr(key, **kw):
    text = LANGS[CUR_LANG].get(key, key)
    return text.format(**kw) if kw else text

# ============================================================
# [3] ЦВЕТА
# ============================================================

RESET = "\033[0m"

NAMED = {
    "black": 30, "red": 31, "green": 32, "yellow": 33,
    "blue": 34, "magenta": 35, "cyan": 36, "white": 37,
}

def hex_to_ansi(hexcode):
    h = hexcode.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6:
        return None
    try:
        r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    except ValueError:
        return None
    return "\033[38;2;{r};{g};{b}m".format(r=r, g=g, b=b)

def parse_color(text):
    text = text.strip().lower()
    if text in ("off", "none"):
        return ""
    if text.startswith("#"):
        return hex_to_ansi(text)
    if text.isdigit():
        code = int(text)
        if 30 <= code <= 37 or 90 <= code <= 97:
            return "\033[{c}m".format(c=code)
        if 0 <= code <= 255:
            return "\033[38;5;{c}m".format(c=code)
        return None
    if text in NAMED:
        return "\033[{c}m".format(c=NAMED[text])
    return None

# ============================================================
# [4] КОНФИГ И ЛОГ
# ============================================================

log_lock = threading.Lock()

def load_config():
    if os.path.isfile(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict):
                data.pop("login", None)
                data.pop("known_logins", None)
                return data
        except (json.JSONDecodeError, OSError):
            pass
    return {"port": DEFAULT_PORT, "lang": DEFAULT_LANG}

def save_config(cfg):
    data = {k: v for k, v in cfg.items() if k != "color"}
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f)

def ensure_logs_file():
    try:
        with log_lock:
            with open(LOGS_FILE, "a", encoding="utf-8"):
                pass
    except OSError:
        pass

def load_logs():
    try:
        with log_lock:
            with open(LOGS_FILE, "r", encoding="utf-8", errors="replace") as f:
                return [line for line in f.read().splitlines() if line.strip()]
    except OSError:
        return []

def add_log(ip, code, kind):
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = "{ts} | {ip} | {code} | {k}".format(ts=ts, ip=ip, code=code, k=kind)
    with log_lock:
        with open(LOGS_FILE, "a", encoding="utf-8") as f:
            f.write(line + "\n")

# ============================================================
# [4.1] УСТРОЙСТВА
# ============================================================

DEVICE_CODE_PATTERN = "XXYXXXYX"
DEVICE_PREFIX_NEW = "[NEW]"
DEVICE_PREFIX_TRUST = "[TRUST]"
DEVICE_PREFIX_SELF = "[YOU]"

_identity_lock = threading.Lock()
_device_identity = None
devices_lock = threading.Lock()

def _b64e(data):
    return base64.b64encode(data).decode("ascii")

def _b64d(text):
    try:
        return base64.b64decode(str(text).encode("ascii"), validate=True)
    except (ValueError, UnicodeEncodeError):
        return None

def device_code_from_public(public_der):
    digest = hashlib.sha256(public_der).digest()
    chars = []
    for i, kind in enumerate(DEVICE_CODE_PATTERN):
        if kind == "X":
            chars.append(chr(ord("0") + digest[i] % 10))
        else:
            chars.append(chr(ord("A") + digest[i] % 26))
    return "#" + "".join(chars)

def device_fingerprint(public_der):
    return hashlib.sha256(public_der).hexdigest()

def normalize_device_code(text):
    code = str(text).strip().upper()
    if code and not code.startswith("#"):
        code = "#" + code
    return code

def _widget_label(value, fallback):
    if isinstance(value, str):
        value = value.strip()
        if 0 < len(value) <= 60 and all(ch.isprintable() for ch in value):
            return value
    return fallback

def load_widgets():
    widgets = []
    try:
        os.makedirs(WORKSHOP_DIR, exist_ok=True)
        names = sorted(os.listdir(WORKSHOP_DIR))
    except OSError:
        return widgets
    seen = set()
    for filename in names:
        if not filename.lower().endswith(".json"):
            continue
        path = os.path.join(WORKSHOP_DIR, filename)
        try:
            if not os.path.isfile(path) or os.path.getsize(path) > MAX_WIDGET_FILE_SIZE:
                continue
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, json.JSONDecodeError, UnicodeDecodeError):
            continue
        if not isinstance(data, dict) or data.get("type") not in (None, "frames"):
            continue
        widget_id = data.get("id")
        if (
            not isinstance(widget_id, str)
            or not (1 <= len(widget_id) <= 32)
            or not all(ch.isascii() and (ch.isalnum() or ch in "_-") for ch in widget_id)
            or widget_id in seen
        ):
            continue
        frames = data.get("frames")
        if not isinstance(frames, list) or not (1 <= len(frames) <= MAX_WIDGET_FRAMES):
            continue
        clean_frames = []
        valid = True
        frame_height = None
        frame_width = None
        for frame in frames:
            if not isinstance(frame, list) or not (1 <= len(frame) <= MAX_WIDGET_ROWS):
                valid = False
                break
            if frame_height is None:
                frame_height = len(frame)
                frame_width = max(len(line) for line in frame if isinstance(line, str)) if all(isinstance(line, str) for line in frame) else 0
            if len(frame) != frame_height or not (1 <= frame_width <= MAX_WIDGET_COLS):
                valid = False
                break
            clean_frame = []
            for line in frame:
                if not isinstance(line, str) or len(line) > MAX_WIDGET_COLS or len(line) > frame_width:
                    valid = False
                    break
                if not line.strip() or not all(ch.isprintable() for ch in line):
                    valid = False
                    break
                clean_frame.append(line.ljust(frame_width))
            if not valid:
                break
            clean_frames.append(clean_frame)
        if not valid:
            continue
        try:
            interval_ms = int(data.get("interval_ms", 140))
        except (TypeError, ValueError):
            interval_ms = 140
        interval_ms = max(40, min(5000, interval_ms))
        name = _widget_label(data.get("name"), widget_id)
        name_en = _widget_label(data.get("name_en"), name)
        seen.add(widget_id)
        widgets.append({
            "id": widget_id,
            "name": name,
            "name_en": name_en,
            "frames": clean_frames,
            "interval_ms": interval_ms,
            "source": filename,
        })
    return widgets

def get_active_widget(cfg):
    active = cfg.get("widget")
    if not active:
        return None
    for widget in load_widgets():
        if widget["id"] == active:
            return widget
    return None

def _public_der_from_key(key):
    return key.public_key().public_bytes(
        serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo
    )

def _build_device_certificate(key, code):
    now = datetime.datetime.now(datetime.timezone.utc)
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "ZEDLINK " + code)])
    return (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - datetime.timedelta(days=1))
        .not_valid_after(now + datetime.timedelta(days=3650))
        .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
        .add_extension(
            x509.KeyUsage(
                digital_signature=True, content_commitment=False, key_encipherment=False,
                data_encipherment=False, key_agreement=False, key_cert_sign=False,
                crl_sign=False, encipher_only=False, decipher_only=False,
            ),
            critical=True,
        )
        .add_extension(
            x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH, ExtendedKeyUsageOID.CLIENT_AUTH]),
            critical=False,
        )
        .sign(key, hashes.SHA256())
    )

def _load_device_key():
    try:
        with open(DEVICE_KEY_FILE, "rb") as f:
            key = serialization.load_pem_private_key(f.read(), password=None)
        if not isinstance(key, ec.EllipticCurvePrivateKey):
            return None
        _public_der_from_key(key)
        return key
    except (OSError, ValueError, TypeError):
        return None

def _load_device_cert_public():
    try:
        with open(DEVICE_CERT_FILE, "rb") as f:
            cert = x509.load_pem_x509_certificate(f.read())
        return cert.public_key().public_bytes(
            serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo
        )
    except (OSError, ValueError, TypeError):
        return None

def get_device_identity():
    global _device_identity
    if _device_identity is not None:
        return _device_identity
    with _identity_lock:
        if _device_identity is not None:
            return _device_identity
        os.makedirs(config_dir(), exist_ok=True)
        key = _load_device_key()
        new_key = key is None
        if new_key:
            key = ec.generate_private_key(ec.SECP256R1())
        public_der = _public_der_from_key(key)
        code = device_code_from_public(public_der)
        if _load_device_cert_public() != public_der:
            cert = _build_device_certificate(key, code)
            cert_pem = cert.public_bytes(serialization.Encoding.PEM)
            with open(DEVICE_CERT_FILE, "wb") as f:
                f.write(cert_pem)
        if new_key:
            key_pem = key.private_bytes(
                serialization.Encoding.PEM,
                serialization.PrivateFormat.PKCS8,
                serialization.NoEncryption(),
            )
            fd = os.open(DEVICE_KEY_FILE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
            with os.fdopen(fd, "wb") as f:
                f.write(key_pem)
        _device_identity = {
            "key": key,
            "public_der": public_der,
            "fingerprint": device_fingerprint(public_der),
            "code": code,
        }
        return _device_identity

def _load_devices_unlocked():
    try:
        with open(DEVICES_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict) and isinstance(data.get("devices"), dict):
            return data
    except (OSError, json.JSONDecodeError, UnicodeDecodeError):
        pass
    return {"devices": {}}

def _save_devices_unlocked(data):
    tmp = DEVICES_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, DEVICES_FILE)

def get_known_device(public_der):
    fingerprint = device_fingerprint(public_der)
    with devices_lock:
        data = _load_devices_unlocked()
        record = data["devices"].get(fingerprint)
        return dict(record) if isinstance(record, dict) else None

def remember_device(public_der, code, trusted=None):
    fingerprint = device_fingerprint(public_der)
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with devices_lock:
        data = _load_devices_unlocked()
        record = data["devices"].get(fingerprint)
        was_trusted = bool(record and record.get("trusted"))
        if not isinstance(record, dict):
            record = {}
        record["public_key"] = _b64e(public_der)
        record["code"] = code
        record.setdefault("first_seen", now)
        record["last_seen"] = now
        if trusted is not None:
            record["trusted"] = bool(trusted)
        else:
            record.setdefault("trusted", False)
        data["devices"][fingerprint] = record
        _save_devices_unlocked(data)
        return was_trusted, bool(record["trusted"])

def list_devices():
    with devices_lock:
        data = _load_devices_unlocked()
        rows = [(fingerprint, dict(record)) for fingerprint, record in data["devices"].items()]
    return sorted(rows, key=lambda item: item[1].get("code", ""))

def set_device_trusted(fingerprint, trusted):
    with devices_lock:
        data = _load_devices_unlocked()
        record = data["devices"].get(fingerprint)
        if not isinstance(record, dict):
            return False
        record["trusted"] = bool(trusted)
        _save_devices_unlocked(data)
        return True

def delete_device(fingerprint):
    with devices_lock:
        data = _load_devices_unlocked()
        if fingerprint not in data["devices"]:
            return False
        del data["devices"][fingerprint]
        _save_devices_unlocked(data)
        return True

ACTIVE = []
active_lock = threading.Lock()

def mark_online(ip, code):
    with active_lock:
        for e in ACTIVE:
            if e["ip"] == ip and e["code"] == code:
                return
        ACTIVE.append({"ip": ip, "code": code})

def mark_offline(ip=None, code=None):
    with active_lock:
        ACTIVE[:] = [e for e in ACTIVE
                     if not ((ip and e["ip"] == ip) or (code and e["code"] == code))]

def active_list():
    with active_lock:
        return list(ACTIVE)

# ============================================================
# [5] СЛУЖЕБНЫЕ ФУНКЦИИ
# ============================================================

def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")

def detect_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()

def open_folder(path):
    try:
        if sys.platform == "win32":
            os.startfile(path)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", path])
        else:
            subprocess.Popen(["xdg-open", path])
    except OSError:
        print(tr("open_folder_fail"))

def q_pressed():
    if os.name != "nt":
        return False
    try:
        import msvcrt
        while msvcrt.kbhit():
            ch = msvcrt.getwch()
            if ch.lower() == "q":
                return True
    except Exception:
        return False
    return False

INSTANCE_PORTS = [59990, 59991]
lock_sock = None

def try_bind(port):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.bind(("127.0.0.1", port))
        return s
    except OSError:
        s.close()
        return None

def acquire_instance():
    global lock_sock
    for p in INSTANCE_PORTS:
        s = try_bind(p)
        if s:
            lock_sock = s
            return True
    return False

def free_slots():
    return sum(1 for p in INSTANCE_PORTS if try_bind(p))

def spawn_zedlink():
    if free_slots() <= 0:
        print(tr("max_inst"))
        time.sleep(1.5)
        return
    if getattr(sys, "frozen", False):
        cmd = [sys.executable]
    else:
        cmd = [sys.executable, os.path.abspath(sys.argv[0])]
    try:
        if os.name == "nt":
            subprocess.Popen(cmd, creationflags=subprocess.CREATE_NEW_CONSOLE)
        else:
            subprocess.Popen(cmd)
        print(tr("term_spawned"))
    except OSError:
        print(tr("term_fail"))
    time.sleep(1.2)

def launch_terminal_window():
    if getattr(sys, "frozen", False):
        cmd = [sys.executable, "--terminal"]
    else:
        cmd = [sys.executable, os.path.abspath(sys.argv[0]), "--terminal"]
    try:
        if os.name == "nt":
            subprocess.Popen(cmd, creationflags=subprocess.CREATE_NEW_CONSOLE)
        else:
            subprocess.Popen(cmd)
    except OSError:
        print(tr("term_fail"))
    time.sleep(0.5)

def run_terminal(cfg):
    clear_screen()
    print(paint_cfg(cfg, tr("term_title") + "\n"))
    while True:
        cwd = os.getcwd()
        try:
            s = input("{cwd}> ".format(cwd=cwd)).strip()
        except KeyboardInterrupt:
            print()
            continue
        if not s:
            continue
        if s.lower() in ("exit", "quit", "/exit"):
            print(tr("term_bye"))
            time.sleep(0.8)
            return
        if s.startswith("/"):
            print(tr("term_no_slash"))
            continue
        if s.lower() == "cls":
            clear_screen()
            continue
        if s.lower().startswith("cd"):
            target = s[2:].strip()
            try:
                if target:
                    os.chdir(os.path.expandvars(os.path.expanduser(target)))
                else:
                    print(cwd)
            except OSError as e:
                print(e)
            continue
        try:
            enc = "cp866" if os.name == "nt" else None
            r = subprocess.run(s, shell=True, capture_output=True,
                               text=True, errors="replace", encoding=enc)
            if r.stdout:
                print(r.stdout, end="")
            if r.stderr:
                print(r.stderr, end="")
        except Exception as e:
            print("Ошибка:", e)


class ExitToMenu(Exception):
    pass

# ============================================================
# [6] ХАРАКТЕРИСТИКИ ПК
# ============================================================

SPECS = None

def _wmic(args):
    try:
        r = subprocess.run(["wmic"] + args, capture_output=True,
                           text=True, errors="replace", timeout=6)
        lines = [l.strip() for l in r.stdout.splitlines() if l.strip()]
        return lines[1] if len(lines) > 1 else ""
    except Exception:
        return ""

def get_specs():
    global SPECS
    if SPECS is None:
        cpu = _wmic(["cpu", "get", "name"]) or tr("spec_none")
        ram_raw = _wmic(["computersystem", "get", "TotalPhysicalMemory"])
        try:
            ram = "{v}".format(v=round(int(ram_raw) / 1024**3, 1))
        except (ValueError, TypeError):
            ram = tr("spec_none")
        gpu = _wmic(["path", "win32_VideoController", "get", "name"]) or tr("spec_none")
        os_name = "{s} {r}".format(s=platform.system(), r=platform.release())
        try:
            disk = "{v}".format(v=round(shutil.disk_usage(os.path.abspath(os.sep)).free / 1024**3, 1))
        except OSError:
            disk = tr("spec_none")
        SPECS = [
            tr("spec_cpu", val=cpu),
            tr("spec_ram", val=ram),
            tr("spec_gpu", val=gpu),
            tr("spec_os", val=os_name),
            tr("spec_disk", val=disk),
        ]
    return SPECS

# ============================================================
# [7] ЧАТ-КОМНАТА
# ============================================================

CHAT = []
chat_lock = threading.Lock()
CURRENT_SESSION = None

def send_json(sock, obj):
    sock.sendall((json.dumps(obj, ensure_ascii=False) + "\n").encode("utf-8"))

def session_add(text):
    with chat_lock:
        CHAT.append(text)

def session_show():
    with chat_lock:
        print("\n".join(CHAT) if CHAT else tr("chat_empty"))

def session_clear():
    with chat_lock:
        CHAT.clear()
    print(tr("chat_cleared"))

def session_commands(s, session):
    if s == "/exit":
        session.close()
        raise ExitToMenu
    if s == "/get":
        if hasattr(session, "request_file"):
            session.request_file()
        else:
            print(tr("get_only_app"))
        return True
    if s == "/to":
        if hasattr(session, "offer_file"):
            session.offer_file()
        else:
            print(tr("to_only_app"))
        return True
    if s == "/kick":
        print(tr("kick_usage"))
        return True
    if s.startswith("/kick "):
        code = normalize_device_code(s[6:].strip())
        if not code:
            print(tr("kick_usage"))
        elif hasattr(session, "kick"):
            if not session.kick(code):
                print(tr("kick_no"))
        else:
            print(tr("kick_no"))
        return True
    if s == "/who":
        rows = active_list()
        if rows:
            for i, e in enumerate(rows, 1):
                print(tr("who_line", n=i, code=e["code"], ip=e["ip"]))
        else:
            print(tr("con_nobody"))
        return True
    if s == "/help":
        for key in ("h_get", "h_to", "h_show", "h_clear", "h_color",
                    "h_who", "h_kick", "h_terminal", "h_exit"):
            print(tr(key))
    elif s == "/terminal":
        spawn_zedlink()
    elif s.startswith("/color"):
        arg = s[6:].strip()
        code = parse_color(arg) if arg else None
        if code is None:
            print(tr("color_bad"))
        else:
            CFG["color"] = arg.lower() if arg else DEFAULT_COLOR
            print(paint_cfg(CFG, tr("color_ok")))
    elif s == "/show":
        session_show()
    elif s == "/clear":
        session_clear()
    else:
        return False
    return True

def chat_session_input(session, my_code):
    print(paint_cfg(CFG, tr("chat_your_code", code=my_code)))
    print(paint_cfg(CFG, session.hint))
    while True:
        if getattr(session, "closed", False) or getattr(session, "closing", False):
            raise ExitToMenu
        try:
            s = input("> ").strip()
        except (KeyboardInterrupt, EOFError):
            session.close()
            raise ExitToMenu
        if session_commands(s, session):
            continue
        if hasattr(session, "handle_approval_input") and session.handle_approval_input(s):
            continue
        if s:
            session.send_text(s)

class ChatRoom:
    def __init__(self, cfg):
        self.cfg = cfg
        self.my_code = get_device_identity()["code"]
        self.clients = {}
        self.closing = False
        self.lock = threading.Lock()
        self._approval_lock = threading.Lock()
        self._approvals = []
        self.hint = tr("chat_host_hint", n=MAX_PEERS)

    def ask_approval(self, prompt):
        request = {"prompt": prompt, "event": threading.Event(), "result": False}
        with self._approval_lock:
            first = not self._approvals
            self._approvals.append(request)
        if first:
            print("\n" + paint_cfg(self.cfg, prompt) + "\n", end="", flush=True)
        request["event"].wait()
        return request["result"]

    def handle_approval_input(self, text):
        choice = text.strip().upper()
        with self._approval_lock:
            if not self._approvals:
                return False
            if choice not in ("Y", "N"):
                prompt = self._approvals[0]["prompt"]
                valid = False
                next_prompt = None
            else:
                valid = True
                request = self._approvals.pop(0)
                request["result"] = choice == "Y"
                request["event"].set()
                next_prompt = self._approvals[0]["prompt"] if self._approvals else None
        if not valid:
            print(paint_cfg(self.cfg, tr("device_confirm_bad")))
            print(paint_cfg(self.cfg, prompt), end="", flush=True)
        elif next_prompt:
            print("\n" + paint_cfg(self.cfg, next_prompt) + "\n", end="", flush=True)
        return True

    def _cancel_approvals(self):
        with self._approval_lock:
            pending = self._approvals
            self._approvals = []
        for request in pending:
            request["result"] = False
            request["event"].set()

    def send_text(self, text):
        text = str(text)
        session_add("[{c}] {m}".format(c=self.my_code, m=text))
        self.broadcast({"t": "msg", "code": self.my_code, "text": text})

    def broadcast(self, obj):
        with self.lock:
            targets = list(self.clients.keys())
        dead = []
        for conn in targets:
            try:
                send_json(conn, obj)
            except OSError:
                dead.append(conn)
        for conn in dead:
            self.drop(conn, silent=True)

    def drop(self, conn, silent=False):
        with self.lock:
            info = self.clients.pop(conn, None)
        try:
            conn.close()
        except OSError:
            pass
        if not info:
            return
        mark_offline(code=info["code"])
        line = tr("chat_leave", code=info["code"])
        session_add(line)
        print("\n{ln}\n> ".format(ln=paint_cfg(self.cfg, line)), end="", flush=True)
        if not silent:
            self.broadcast({"t": "sys", "text": line})

    def kick(self, code):
        code = normalize_device_code(code)
        if code == self.my_code:
            print(tr("kick_self"))
            return True
        with self.lock:
            target = None
            for conn, info in self.clients.items():
                if info["code"] == code:
                    target = conn
                    break
        if target is None:
            return False
        try:
            send_json(target, {"t": "kick", "by": self.my_code})
        except OSError:
            pass
        time.sleep(0.3)
        self.drop(target, silent=True)
        line = tr("sys_kicked", code=code)
        session_add(line)
        print("\n{ln}\n> ".format(ln=paint_cfg(self.cfg, line)), end="", flush=True)
        self.broadcast({"t": "sys", "text": line})
        return True

    def client_thread(self, conn, addr):
        try:
            try:
                conn = wrap_tls_server(conn)
            except (ssl.SSLError, OSError):
                try:
                    conn.close()
                except OSError:
                    pass
                return
            rfile = conn.makefile("rb")
            peer = host_authenticate(conn, rfile, self.cfg, approver=self.ask_approval)
            if not peer:
                conn.close()
                return
            code = peer["code"]
            with self.lock:
                self.clients[conn] = {"rfile": rfile, "code": code}
            mark_online(addr[0], code)
            send_json(conn, {"t": "welcome", "code": code, "host": self.my_code})
            add_log(addr[0], code, "Чат")
            join_line = tr("chat_join", code=code)
            session_add(join_line)
            print("\n{ln}\n> ".format(ln=paint_cfg(self.cfg, join_line)), end="", flush=True)
            self.broadcast({"t": "sys", "text": join_line})
            while not self.closing:
                line = rfile.readline()
                if not line:
                    break
                try:
                    obj = json.loads(line.decode("utf-8"))
                except (json.JSONDecodeError, UnicodeDecodeError):
                    continue
                if obj.get("t") == "msg":
                    text = str(obj.get("text", ""))[:2000]
                    out = "[{c}] {m}".format(c=code, m=text)
                    session_add(out)
                    print("\n{ln}\n> ".format(ln=paint_cfg(self.cfg, out)), end="", flush=True)
                    self.broadcast({"t": "msg", "code": code, "text": text})
                elif obj.get("t") == "bye":
                    break
        except OSError:
            pass
        except Exception as e:
            print("\n[Ошибка сеанса] {t}: {e}".format(t=type(e).__name__, e=e))
        finally:
            self.drop(conn)

    def acceptor(self, server):
        while not self.closing:
            try:
                conn, addr = server.accept()
            except OSError:
                break
            with self.lock:
                pass_flag = len(self.clients) < MAX_PEERS
            if not pass_flag:
                print("\n{ln}\n> ".format(ln=paint_cfg(self.cfg, tr("chat_full"))), end="", flush=True)
                try:
                    conn.close()
                except OSError:
                    pass
                continue
            threading.Thread(target=self.client_thread, args=(conn, addr), daemon=True).start()

    def close(self):
        self.closing = True
        self._cancel_approvals()
        with self.lock:
            conns = list(self.clients.keys())
        for conn in conns:
            try:
                send_json(conn, {"t": "bye"})
            except OSError:
                pass
            try:
                conn.close()
            except OSError:
                pass
        self.clients.clear()

    def run(self):
        clear_screen()
        get_tls_server_context()
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            server.bind(("", self.cfg["port"]))
            server.listen(MAX_PEERS)
        except OSError as e:
            print(tr("port_busy", port=self.cfg["port"], e=e))
            time.sleep(1.5)
            return
        global CURRENT_SESSION
        CURRENT_SESSION = self
        threading.Thread(target=self.acceptor, args=(server,), daemon=True).start()
        try:
            print(tr("your_ip", ip=detect_ip(), port=self.cfg["port"]))
            chat_session_input(self, self.my_code)
        except ExitToMenu:
            pass
        except KeyboardInterrupt:
            print("\n" + tr("cancel"))
        except Exception as e:
            print("\n[Ошибка сеанса] {t}: {e}".format(t=type(e).__name__, e=e))
            input("\n" + tr("press_enter"))
        finally:
            self.close()
            CURRENT_SESSION = None
            server.close()
        print("\n" + tr("closed"))
        time.sleep(1.2)

def chat_client(cfg):
    clear_screen()
    ip = input(tr("enter_ip")).strip()
    if not ip:
        return
    sock, cancelled = wait_connect(ip, cfg["port"])
    if sock is None:
        print("\n" + (tr("cancel") if cancelled else tr("conn_fail")))
        time.sleep(1.0)
        return
    try:
        sock = wrap_tls_client(sock)
    except (ssl.SSLError, OSError):
        print(tr("tls_failed"))
        time.sleep(1.0)
        return
    global CURRENT_SESSION

    class ClientSession:
        def __init__(self):
            self.hint = tr("chat_client_hint")
            self.closed = False

        def close(self):
            self.closed = True
            try:
                send_json(sock, {"t": "bye"})
            except OSError:
                pass
            try:
                sock.close()
            except OSError:
                pass

        def send_text(self, text):
            send_json(sock, {"t": "msg", "text": str(text)})
            session_add("[{c}] {m}".format(c=my_code, m=text))

    session = ClientSession()
    CURRENT_SESSION = session
    try:
        rfile = sock.makefile("rb")
        peer = client_authenticate(sock, rfile, cfg)
        if not peer:
            return
        line = rfile.readline()
        if not line:
            return
        try:
            obj = json.loads(line.decode("utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            return
        if obj.get("t") != "welcome":
            if obj.get("reason") == "code_busy":
                print(paint_cfg(cfg, tr("chat_code_busy", code=get_device_identity()["code"])))
            return
        my_code = str(obj.get("code", get_device_identity()["code"]))
        host_code = str(obj.get("host", peer["code"]))
        if host_code != peer["code"] or my_code != get_device_identity()["code"]:
            print(paint_cfg(cfg, tr("device_host_failed")))
            return
        mark_online(ip, host_code)
        print(paint_cfg(cfg, tr("code_assigned", code=my_code)))

        def reader():
            try:
                while True:
                    try:
                        line = rfile.readline()
                    except OSError:
                        line = b""
                    if not line:
                        session.closed = True
                        print("\n" + paint_cfg(cfg, tr("conn_lost")) + "\n" + tr("press_enter"), end="", flush=True)
                        try:
                            sock.close()
                        except OSError:
                            pass
                        return
                    try:
                        obj = json.loads(line.decode("utf-8"))
                    except (json.JSONDecodeError, UnicodeDecodeError):
                        continue
                    if obj.get("t") in ("msg", "sys"):
                        out = "[{c}] {m}".format(c=obj.get("code", tr("peer")), m=obj.get("text", ""))
                        if obj.get("t") == "sys":
                            out = obj.get("text", "")
                        session_add(out)
                        print("\n{ln}\n> ".format(ln=paint_cfg(cfg, out)), end="", flush=True)
                    elif obj.get("t") == "kick":
                        msg = tr("kicked_box", code=str(obj.get("by", "")))
                        print("\n" + paint_cfg(cfg, msg) + "\n")
                        try:
                            import ctypes
                            ctypes.windll.user32.MessageBoxW(
                                None, msg, tr("kicked_title"), 0x10)
                        except Exception:
                            pass
                        session.closed = True
                        try:
                            sock.close()
                        except OSError:
                            pass
                        return
            except Exception as e:
                session.closed = True
                print("\n[Ошибка сеанса] {t}: {e}".format(t=type(e).__name__, e=e))

        threading.Thread(target=reader, daemon=True).start()
        chat_session_input(session, my_code)
    except ExitToMenu:
        pass
    except KeyboardInterrupt:
        print("\n" + tr("cancel"))
    except Exception as e:
        print("\n[Ошибка сеанса] {t}: {e}".format(t=type(e).__name__, e=e))
        input("\n" + tr("press_enter"))
    finally:
        mark_offline(ip=ip)
        session.close()
        CURRENT_SESSION = None
        print("\n" + tr("closed"))
        time.sleep(1.2)

# ============================================================
# [8] APP
# ============================================================

class App:
    def __init__(self, sock, rfile, cfg):
        self.sock = sock
        self.rfile = rfile
        self.cfg = cfg          # ВАЖНО: без этого любое исходящее
        self.lock = chat_lock   # сообщение падало вместе с соединением
        self.state = "chat"
        self.pending = None
        self.file_to_send = None
        self.peer_code = ""
        self.my_code = get_device_identity()["code"]
        self.closing = False
        self._offer_event = threading.Event()
        self._offer_result = None
        os.makedirs(RECEIVED_DIR, exist_ok=True)
        threading.Thread(target=self.alive_watch, daemon=True).start()

    def send_text(self, text):
        send_json(self.sock, {"t": "msg", "text": str(text)})
        session_add("[{c}] {m}".format(c=self.my_code, m=text))

    def request_file(self):
        if self.state != "chat":
            return
        try:
            send_json(self.sock, {"t": "req"})
        except OSError:
            return
        self.state = "wait_file_offer"
        print(self.paint(tr("req_sent")) + "\n> ", end="", flush=True)

    def offer_file(self):
        if self.state != "chat":
            return
        self.state = "pick_file"
        print("\n" + self.paint(tr("offer_file_prompt")), end="", flush=True)

    def paint(self, text):
        color = parse_color(CFG.get("color", DEFAULT_COLOR)) or ""
        return (color + text + RESET) if color else text

    def redraw(self):
        clear_screen()
        print(paint_cfg(CFG, BANNER))
        print(paint_cfg(CFG, tr("cmd_line")))

    def read_exact(self, size):
        data = b""
        while len(data) < size:
            chunk = self.rfile.read(min(65536, size - len(data)))
            if not chunk:
                raise ConnectionError("connection lost")
            data += chunk
        return data

    def _finish_offer(self, result):
        self._offer_result = result
        self._offer_event.set()

    def close(self):
        self.closing = True
        self._finish_offer("disconnect")
        try:
            self.sock.close()
        except OSError:
            pass

    def save_file(self):
        name, size = self.pending
        safe = "".join(c for c in os.path.basename(name) if c.isalnum() or c in "._- ()") or "file"
        path = os.path.join(RECEIVED_DIR, safe)
        print(self.paint(tr("saving", path=path)), flush=True)
        with open(path, "wb") as f:
            f.write(self.read_exact(size))
        self.pending = None
        print(self.paint(tr("saved")))
        time.sleep(0.3)
        open_folder(RECEIVED_DIR)
        self.state = "chat"
        print("\n> ", end="", flush=True)

    def send_file(self, path):
        name = os.path.basename(path)
        size = os.path.getsize(path)
        self._offer_result = None
        self._offer_event.clear()
        self.state = "wait_file_accept"
        try:
            send_json(self.sock, {"t": "offer", "name": name, "size": size})
        except OSError:
            self.state = "chat"
            raise
        self._offer_event.wait()
        result = self._offer_result
        if self.state == "wait_file_accept":
            self.state = "chat"
        if result == "reject":
            print("\n" + self.paint(tr("file_rejected")) + "\n> ", end="", flush=True)
            return
        if result == "cancel":
            print("\n" + self.paint(tr("xfer_cancel_peer")) + "\n> ", end="", flush=True)
            return
        if result != "accept":
            return
        send_json(self.sock, {"t": "begin", "name": name, "size": size})
        sent = 0
        with open(path, "rb") as f:
            while True:
                chunk = f.read(65536)
                if not chunk:
                    break
                self.sock.sendall(chunk)
                sent += len(chunk)
                print("\r{p} {s}/{t} {b}".format(p=self.paint(tr("sending")),
                      s=sent, t=size, b=tr("bytes")), end="", flush=True)
        send_json(self.sock, {"t": "sent"})
        print("\n" + self.paint(tr("sent_done")) + "\n> ", end="", flush=True)
        self.state = "chat"

    def alive_watch(self):
        # ТИХАЯ проверка связи: пингует в фоне, на экран ничего
        # не печатает, ввод не перебивает и соединение не рвёт.
        while not self.closing:
            time.sleep(ALIVE_INTERVAL)
            if self.closing:
                return
            try:
                send_json(self.sock, {"t": "ping"})
            except OSError:
                return

    def reader(self):
        while True:
            try:
                line = self.rfile.readline()
            except OSError:
                line = b""
            if not line:
                if self.closing:
                    return
                self.state = "dead"
                self._finish_offer("disconnect")
                print("\n" + self.paint(tr("conn_lost")) + "\n" + tr("press_enter"), end="", flush=True)
                return
            try:
                obj = json.loads(line.decode("utf-8"))
            except (json.JSONDecodeError, UnicodeDecodeError):
                continue
            t = obj.get("t")
            if t == "msg":
                out = "[{c}] {m}".format(c=self.peer_code or tr("peer"), m=obj["text"])
                session_add(out)
                print("\n{ln}\n> ".format(ln=self.paint(out)), end="", flush=True)
            elif t == "ping":
                # Тихий ответ — без вопросов на экране.
                try:
                    send_json(self.sock, {"t": "pong"})
                except OSError:
                    return
            elif t == "file_accept":
                if self.state == "wait_file_accept":
                    self._finish_offer("accept")
            elif t == "file_reject":
                if self.state == "wait_file_accept":
                    self._finish_offer("reject")
            elif t == "req":
                self.state = "pick_file"
                print("\n" + self.paint(tr("pick_file_prompt")), end="", flush=True)
            elif t == "xfer_cancel":
                if self.state == "wait_file_accept":
                    self._finish_offer("cancel")
                else:
                    self.state = "chat"
                    self.pending = None
                    print("\n" + self.paint(tr("xfer_cancel_peer")) + "\n> ", end="", flush=True)
            elif t == "offer":
                if self.state not in ("chat", "wait_file_offer"):
                    try:
                        send_json(self.sock, {"t": "file_reject"})
                    except OSError:
                        return
                    continue
                try:
                    name = str(obj["name"])
                    size = int(obj["size"])
                    if size < 0:
                        raise ValueError
                except (KeyError, TypeError, ValueError):
                    try:
                        send_json(self.sock, {"t": "file_reject"})
                    except OSError:
                        return
                    continue
                self.pending = (name, size)
                self.state = "confirm_receive"
                print("\n" + self.paint(tr("accept_file_prompt", name=name, size=size)), end="", flush=True)
            elif t == "begin":
                if self.state != "waiting_file" or self.pending != (obj.get("name"), obj.get("size")):
                    self.state = "chat"
                    self.pending = None
                    try:
                        send_json(self.sock, {"t": "xfer_cancel"})
                    except OSError:
                        return
                    continue
                print("\n" + self.paint(tr("incoming", name=obj["name"], size=obj["size"])), flush=True)
                self.save_file()
            elif t == "sent":
                self.state = "chat"
                print("\n" + self.paint(tr("sent_done")) + "\n> ", end="", flush=True)

    def cancel_transfer(self):
        self.state = "chat"
        self.pending = None
        try:
            send_json(self.sock, {"t": "xfer_cancel"})
        except OSError:
            pass
        print(self.paint(tr("xfer_cancelled")))

    def loop(self):
        self.redraw()
        while True:
            s = input("> ").strip()
            low = s.lower()
            # Слеш-команды работают в ЛЮБОМ состоянии сеанса.
            if low == "/exit":
                if self.state in ("pick_file", "confirm", "wait_file_offer",
                                  "confirm_receive", "waiting_file"):
                    self.cancel_transfer()
                session_commands(s, self)
                continue
            if low == "/cancel":
                if self.state in ("pick_file", "confirm", "wait_file_offer",
                                  "confirm_receive", "waiting_file"):
                    self.cancel_transfer()
                else:
                    print(self.paint(tr("cancel")) + "\n> ", end="", flush=True)
                continue
            if low == "/show":
                session_show()
                print("> ", end="", flush=True)
                continue
            if low == "/help":
                session_commands("/help", self)
                print("> ", end="", flush=True)
                continue
            if self.state == "dead":
                raise ExitToMenu
            if self.state == "confirm_receive":
                choice = s.upper()
                if choice == "Y":
                    self.state = "waiting_file"
                    send_json(self.sock, {"t": "file_accept"})
                elif choice == "N":
                    self.state = "chat"
                    self.pending = None
                    send_json(self.sock, {"t": "file_reject"})
                    print(self.paint(tr("file_declined")), flush=True)
                else:
                    print(self.paint(tr("accept_file_bad")), end="", flush=True)
                continue
            if self.state in ("waiting_file", "wait_file_offer"):
                continue
            if self.state == "pick_file":
                if not s:
                    self.cancel_transfer()
                    continue
                if os.path.isfile(s):
                    self.file_to_send = s
                    self.state = "confirm"
                    print(tr("confirm_send", name=os.path.basename(s)), end="", flush=True)
                else:
                    print(tr("not_found"), end="", flush=True)
                continue
            if self.state == "confirm":
                if s.upper() == "Y":
                    self.send_file(self.file_to_send)
                else:
                    self.cancel_transfer()
                continue
            if not session_commands(s, self):
                if s:
                    self.send_text(s)

# ============================================================
# [9] ЭКРАНЫ
# ============================================================

def paint_cfg(cfg, text):
    color = parse_color(cfg.get("color", DEFAULT_COLOR)) or ""
    return (color + text + RESET) if color else text

def menu_line(num, text):
    return "  [ {n} ]  {t}".format(n=num, t=text)

MAIN_MARGIN = "  "
MAIN_WIDTH = 60
MAIN_SIDE_WIDTH = 29
MAIN_GAP = 2
MAIN_WIDGET_ROWS = 14
MAIN_WIDGET_COLS = 27
_console_lock = threading.Lock()

def get_console_cursor_pos():
    if os.name != "nt":
        return None
    import ctypes

    class COORD(ctypes.Structure):
        _fields_ = [("X", ctypes.c_short), ("Y", ctypes.c_short)]

    class SMALL_RECT(ctypes.Structure):
        _fields_ = [
            ("Left", ctypes.c_short), ("Top", ctypes.c_short),
            ("Right", ctypes.c_short), ("Bottom", ctypes.c_short),
        ]

    class CONSOLE_SCREEN_BUFFER_INFO(ctypes.Structure):
        _fields_ = [
            ("dwSize", COORD), ("dwCursorPosition", COORD),
            ("wAttributes", ctypes.c_ushort), ("srWindow", SMALL_RECT),
            ("dwMaximumWindowSize", COORD),
        ]

    kernel32 = ctypes.windll.kernel32
    kernel32.GetStdHandle.argtypes = [ctypes.c_int]
    kernel32.GetStdHandle.restype = ctypes.c_void_p
    handle = kernel32.GetStdHandle(-11)
    if not handle or handle == ctypes.c_void_p(-1).value:
        return None
    info = CONSOLE_SCREEN_BUFFER_INFO()
    kernel32.GetConsoleScreenBufferInfo.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    if not kernel32.GetConsoleScreenBufferInfo(handle, ctypes.byref(info)):
        return None
    return info.dwCursorPosition.X, info.dwCursorPosition.Y

def set_console_cursor_pos(x, y):
    if os.name != "nt":
        return False
    import ctypes

    class COORD(ctypes.Structure):
        _fields_ = [("X", ctypes.c_short), ("Y", ctypes.c_short)]

    kernel32 = ctypes.windll.kernel32
    kernel32.GetStdHandle.argtypes = [ctypes.c_int]
    kernel32.GetStdHandle.restype = ctypes.c_void_p
    handle = kernel32.GetStdHandle(-11)
    if not handle or handle == ctypes.c_void_p(-1).value:
        return False
    kernel32.SetConsoleCursorPosition.argtypes = [ctypes.c_void_p, COORD]
    kernel32.SetConsoleCursorPosition.restype = ctypes.c_int
    return bool(kernel32.SetConsoleCursorPosition(handle, COORD(int(x), int(y))))

def position_prompt_cursor(layout):
    sys.stdout.flush()
    pos = get_console_cursor_pos()
    if pos is not None:
        _, cursor_y = pos
        start_row = cursor_y - len(layout["lines"])
        layout["start_row"] = start_row if start_row >= 0 else None
        layout["console_api"] = True
        target_row = cursor_y - (len(layout["lines"]) - layout["prompt_row"])
        if target_row >= 0 and set_console_cursor_pos(layout["prompt_col"], target_row):
            return
    layout["start_row"] = None
    layout["console_api"] = False
    # Fallback for terminals without the Windows console API: after print()
    # the cursor is two lines below the prompt input row.
    sys.stdout.write("\033[2A\r\033[{}G".format(layout["prompt_col"] + 1))
    sys.stdout.flush()

def corner_box(lines, width, align="left", pad=1):
    inner = width - 2
    room = inner - 2 * pad
    out = ["┌" + " " * inner + "┐"]
    for line in lines:
        text = str(line)
        if len(text) > room:
            text = text[:room]
        if align == "center":
            body = text.center(room)
        else:
            body = text.ljust(room)
        out.append(" " + " " * pad + body + " " * pad + " ")
    out.append("└" + " " * inner + "┘")
    return out

def widget_inner_lines(widget, frame_index=0):
    lines = [" " * MAIN_WIDGET_COLS for _ in range(MAIN_WIDGET_ROWS)]
    if widget:
        frames = widget["frames"]
        frame = frames[frame_index % len(frames)]
        top = (MAIN_WIDGET_ROWS - len(frame)) // 2
        for i, line in enumerate(frame):
            lines[top + i] = line.center(MAIN_WIDGET_COLS)
    else:
        lines[MAIN_WIDGET_ROWS // 2] = "X".center(MAIN_WIDGET_COLS)
    return lines

def draw_main_menu(cfg):
    clear_screen()
    widget = get_active_widget(cfg)
    lines = [MAIN_MARGIN + line.rstrip() for line in BANNER.strip("\n").splitlines()[:5]]
    lines.append("")
    lines += [MAIN_MARGIN + line for line in corner_box(
        ["VERSION APP: " + VERSION, "POWERED by maksytkapng"], MAIN_WIDTH, pad=1
    )]
    main_top = len(lines)
    menu_items = [
        menu_line(1, tr("menu_explore")),
        menu_line(2, tr("menu_chat")),
        menu_line(3, tr("menu_terminal")),
        menu_line(4, tr("menu_github")),
        menu_line(5, tr("menu_settings")),
        menu_line(6, tr("menu_about")),
        menu_line(7, tr("menu_commands")),
        menu_line(0, tr("menu_exit")),
    ]
    title_box = corner_box([tr("menu_title")], MAIN_SIDE_WIDTH, pad=1)
    menu_box = corner_box(menu_items, MAIN_SIDE_WIDTH, pad=0)
    prompt_text = tr("select")
    prompt_box = corner_box([prompt_text], MAIN_SIDE_WIDTH, pad=1)
    left_column = title_box + menu_box + prompt_box
    right_inner = widget_inner_lines(widget, 0)
    right_box = corner_box(right_inner, MAIN_SIDE_WIDTH, align="center", pad=0)
    for left, right in zip(left_column, right_box):
        lines.append(MAIN_MARGIN + left + " " * MAIN_GAP + right)
    prompt_row = main_top + len(title_box) + len(menu_box) + 1
    prompt_col = len(MAIN_MARGIN) + 1 + 1 + len(prompt_text)
    widget_row = main_top + 1
    widget_col = len(MAIN_MARGIN) + MAIN_SIDE_WIDTH + MAIN_GAP
    layout = {
        "cfg": cfg, "widget": widget, "widget_row": widget_row,
        "widget_col": widget_col, "prompt_row": prompt_row,
        "prompt_col": prompt_col, "lines": [line.rstrip() for line in lines],
    }
    print(paint_cfg(cfg, "\n".join(layout["lines"])))
    if sys.stdout.isatty():
        position_prompt_cursor(layout)
    return layout

def _animate_main_widget(stop_event, layout):
    widget = layout["widget"]
    cfg = layout["cfg"]
    frames = widget["frames"]
    interval = widget["interval_ms"] / 1000.0
    index = 0
    while not stop_event.wait(interval):
        index = (index + 1) % len(frames)
        rows = corner_box(widget_inner_lines(widget, index), MAIN_SIDE_WIDTH, align="center", pad=0)[1:-1]
        with _console_lock:
            if layout.get("console_api") and layout.get("start_row") is not None:
                saved = get_console_cursor_pos()
                for offset, row in enumerate(rows):
                    set_console_cursor_pos(
                        layout["widget_col"], layout["start_row"] + layout["widget_row"] + offset
                    )
                    sys.stdout.write(paint_cfg(cfg, row))
                sys.stdout.flush()
                if saved is not None:
                    set_console_cursor_pos(*saved)
            else:
                sys.stdout.write("\033[s")
                for offset, row in enumerate(rows):
                    sys.stdout.write("\033[{};{}H".format(
                        layout["widget_row"] + offset + 1, layout["widget_col"] + 1
                    ))
                    sys.stdout.write(paint_cfg(cfg, row))
                sys.stdout.write("\033[u")
                sys.stdout.flush()

def read_main_menu_choice(layout):
    stop_event = threading.Event()
    thread = None
    if layout.get("widget") and sys.stdout.isatty():
        thread = threading.Thread(target=_animate_main_widget, args=(stop_event, layout), daemon=True)
        thread.start()
    try:
        return input("")
    finally:
        stop_event.set()
        if thread is not None:
            thread.join(timeout=1.0)

def draw_boxed_menu(cfg, title, items, prompt_text=None, width=MAIN_WIDTH):
    clear_screen()
    lines = [MAIN_MARGIN + line.rstrip() for line in BANNER.strip("\n").splitlines()[:5]]
    lines.append("")
    lines += [MAIN_MARGIN + line for line in corner_box(
        ["VERSION APP: " + VERSION, "POWERED by maksytkapng"], MAIN_WIDTH, pad=1
    )]
    title_box = corner_box([title.strip().strip("-").strip()], width, pad=1)
    lines += [MAIN_MARGIN + line for line in title_box]
    clean_items = []
    for item in items:
        text = str(item)
        if text.lstrip().startswith("["):
            text = text.lstrip()
        clean_items.append(text)
    menu_box = corner_box(clean_items, width, pad=1)
    lines += [MAIN_MARGIN + line for line in menu_box]
    prompt_raw = tr("select") if prompt_text is None else prompt_text
    prompt_width = max(MAIN_SIDE_WIDTH, len(prompt_raw.rstrip()) + 4)
    prompt_box = corner_box([prompt_raw.rstrip()], prompt_width, pad=1)
    prompt_row = len(lines) + 1
    prompt_col = len(MAIN_MARGIN) + 2 + len(prompt_raw)
    lines += [MAIN_MARGIN + line for line in prompt_box]
    layout = {
        "cfg": cfg, "widget": None, "prompt_row": prompt_row,
        "prompt_col": prompt_col, "lines": [line.rstrip() for line in lines],
    }
    print(paint_cfg(cfg, "\n".join(layout["lines"])))
    if sys.stdout.isatty():
        position_prompt_cursor(layout)
    return layout

def draw_explorer(cfg):
    return draw_boxed_menu(cfg, tr("exp_title"), [
        menu_line(1, tr("exp_host")),
        menu_line(2, tr("exp_client")),
        menu_line(0, tr("back")),
    ])

def draw_settings(cfg):
    lang_name = {"ru": "русский", "en": "english"}[cfg.get("lang", DEFAULT_LANG)]
    return draw_boxed_menu(cfg, tr("set_title"), [
        menu_line(1, tr("set_color", val=cfg.get("color", DEFAULT_COLOR))),
        menu_line(2, tr("set_port", val=cfg.get("port", DEFAULT_PORT))),
        menu_line(3, tr("set_lang", val=lang_name)),
        menu_line(4, tr("set_connects")),
        menu_line(5, tr("set_device", code=get_device_identity()["code"])),
        menu_line(6, tr("set_widget")),
        menu_line(7, tr("set_device_info")),
        menu_line(8, tr("set_term")),
        menu_line(0, tr("back")),
    ])

def connections_screen(cfg):
    while True:
        clear_screen()
        rows = active_list()
        logs = load_logs()
        items = ["  " + tr("con_live")]
        if rows:
            for i, e in enumerate(rows, 1):
                items.append("  " + tr("who_line", n=i, code=e["code"], ip=e["ip"]).lstrip())
        else:
            items.append("  " + tr("con_nobody"))
        items.append("")
        items.append(menu_line(1, tr("con_log")))
        items.append(menu_line(2, tr("con_devices")))
        items.append(menu_line(0, tr("back")))
        layout = draw_boxed_menu(cfg, tr("con_title"), items)
        ch = read_main_menu_choice(layout).strip()
        if ch == "1":
            print("\n".join(logs[-20:]) if logs else tr("con_log_empty"))
            input("\n" + tr("press_enter"))
        elif ch == "2":
            devices_screen(cfg)
        elif ch in ("0", ""):
            return

def device_code_screen(cfg):
    identity = get_device_identity()
    items = [
        "",
        "  " + tr("device_self_line", code=identity["code"]),
        "",
    ]
    items += ["  " + line for line in tr("device_code_help").splitlines()]
    layout = draw_boxed_menu(cfg, tr("device_code_title"), items, prompt_text=tr("press_enter"))
    read_main_menu_choice(layout)

def device_manage_screen(cfg, fingerprint):
    while True:
        rows = list_devices()
        record = next((rec for fp, rec in rows if fp == fingerprint), None)
        if record is None:
            return
        code = record.get("code", "?")
        trusted = bool(record.get("trusted"))
        status = DEVICE_PREFIX_TRUST if trusted else DEVICE_PREFIX_NEW
        items = [
            "",
            "  {s} [{c}]".format(s=status, c=code),
            "",
            menu_line(1, tr("device_trust_off") if trusted else tr("device_trust_on")),
            menu_line(2, tr("device_delete")),
            menu_line(0, tr("back")),
        ]
        layout = draw_boxed_menu(cfg, tr("device_manage_title", code=code), items)
        ch = read_main_menu_choice(layout).strip()
        if ch == "1":
            if ask_yes_no_console(tr("device_trust_confirm", code=code)):
                set_device_trusted(fingerprint, not trusted)
                print(tr("device_trust_changed_off" if trusted else "device_trust_changed_on", code=code))
                time.sleep(1.2)
        elif ch == "2":
            if ask_yes_no_console(tr("device_delete_confirm", code=code)):
                delete_device(fingerprint)
                print(tr("device_deleted", code=code))
                time.sleep(1.2)
                return
        elif ch in ("0", ""):
            return

def devices_screen(cfg):
    identity = get_device_identity()
    while True:
        rows = list_devices()
        items = ["", "  " + tr("device_self_line", code=identity["code"])]
        if rows:
            items.append("")
            for i, (_, record) in enumerate(rows, 1):
                status = DEVICE_PREFIX_TRUST if record.get("trusted") else DEVICE_PREFIX_NEW
                items.append(menu_line(i, "{s} [{c}]".format(s=status, c=record.get("code", "?"))))
        else:
            items += ["", "  " + tr("device_list_empty")]
        items += ["", menu_line(0, tr("back"))]
        layout = draw_boxed_menu(cfg, tr("device_list_title"), items)
        ch = read_main_menu_choice(layout).strip()
        if ch in ("0", ""):
            return
        if ch.isdigit():
            index = int(ch) - 1
            if 0 <= index < len(rows):
                device_manage_screen(cfg, rows[index][0])

def widget_settings_screen(cfg):
    while True:
        widgets = load_widgets()
        active = cfg.get("widget")
        if active and not any(item["id"] == active for item in widgets):
            cfg["widget"] = ""
            save_config(cfg)
        items = []
        if widgets:
            for i, item in enumerate(widgets, 1):
                name = item["name_en"] if CUR_LANG == "en" else item["name"]
                state = "ON" if cfg.get("widget") == item["id"] else "OFF"
                items.append(menu_line(i, "{n}  [{s}]".format(n=name, s=state)))
        else:
            items.append("  " + tr("widget_none"))
        items += ["", menu_line(0, tr("back"))]
        layout = draw_boxed_menu(cfg, tr("widget_title"), items)
        ch = read_main_menu_choice(layout).strip()
        if ch in ("0", ""):
            return
        if ch.isdigit():
            index = int(ch) - 1
            if 0 <= index < len(widgets):
                item = widgets[index]
                if cfg.get("widget") == item["id"]:
                    cfg["widget"] = ""
                    save_config(cfg)
                elif cfg.get("widget"):
                    print(tr("widget_only_one"))
                    time.sleep(1.5)
                else:
                    cfg["widget"] = item["id"]
                    save_config(cfg)

def device_info_screen(cfg):
    specs = get_specs()
    width = max(MAIN_WIDTH, max(len(line) for line in specs) + 4)
    layout = draw_boxed_menu(
        cfg, tr("device_info_title"), ["  " + spec for spec in specs],
        prompt_text=tr("press_enter"), width=width,
    )
    read_main_menu_choice(layout)

def format_info_lines(text, width):
    raw = text.strip("\n").splitlines()
    if len(raw) >= 2 and raw[1].strip() and set(raw[1].strip()) <= set("-=_"):
        raw = raw[2:]
    body = textwrap.dedent("\n".join(raw)).strip("\n")
    lines = []
    for line in body.splitlines():
        line = line.rstrip()
        if not line:
            lines.append("")
            continue
        wrapped = textwrap.wrap(
            line, width=max(10, width), break_long_words=True,
            break_on_hyphens=False, replace_whitespace=False, drop_whitespace=True,
        )
        lines.extend(wrapped or [""])
    return lines

def draw_info_screen(cfg, title, text):
    columns = shutil.get_terminal_size((100, 30)).columns
    width = max(MAIN_WIDTH, min(columns - 2, 110))
    body = format_info_lines(text, width - 4)
    layout = draw_boxed_menu(cfg, title, body, prompt_text=tr("press_enter"), width=width)
    read_main_menu_choice(layout)

def menu_about(cfg):
    draw_info_screen(cfg, tr("menu_about"), tr("about"))

def menu_commands(cfg):
    draw_info_screen(cfg, tr("menu_commands"), tr("commands"))

def menu_settings(cfg):
    while True:
        layout = draw_settings(cfg)
        ch = read_main_menu_choice(layout).strip()
        if ch == "1":
            arg = input(tr("color_prompt")).strip()
            code = parse_color(arg)
            if code is None:
                print(tr("color_bad"))
                time.sleep(1.2)
            else:
                CFG["color"] = arg.lower() if arg else DEFAULT_COLOR
                print(tr("color_ok"))
                time.sleep(1.2)
        elif ch == "2":
            arg = input(tr("port_prompt", val=cfg.get("port", DEFAULT_PORT))).strip()
            if arg.isdigit() and 1024 <= int(arg) <= 65535:
                cfg["port"] = int(arg)
                save_config(cfg)
                print(tr("port_saved"))
                time.sleep(1.2)
            elif arg:
                print(tr("port_bad"))
                time.sleep(1.2)
        elif ch == "3":
            arg = input("ru / en: ").strip().lower()
            if arg in LANGS:
                global CUR_LANG
                CUR_LANG = arg
                cfg["lang"] = arg
                save_config(cfg)
                print(tr("lang_ok"))
                time.sleep(1.0)
            else:
                print("ru / en")
                time.sleep(1.0)
        elif ch == "4":
            connections_screen(cfg)
        elif ch == "5":
            device_code_screen(cfg)
        elif ch == "6":
            widget_settings_screen(cfg)
        elif ch == "7":
            device_info_screen(cfg)
        elif ch == "8":
            spawn_zedlink()
        elif ch in ("0", ""):
            return

# ============================================================
# [10] ЗАПУСК
# ============================================================

_tls_lock = threading.Lock()
_tls_server_context = None
_tls_client_context = None

def get_tls_server_context():
    global _tls_server_context
    if _tls_server_context is not None:
        return _tls_server_context
    get_device_identity()
    with _tls_lock:
        if _tls_server_context is None:
            ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            ctx.minimum_version = ssl.TLSVersion.TLSv1_3
            ctx.load_cert_chain(certfile=DEVICE_CERT_FILE, keyfile=DEVICE_KEY_FILE)
            _tls_server_context = ctx
    return _tls_server_context

def get_tls_client_context():
    global _tls_client_context
    if _tls_client_context is not None:
        return _tls_client_context
    with _tls_lock:
        if _tls_client_context is None:
            ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
            ctx.minimum_version = ssl.TLSVersion.TLSv1_3
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
            _tls_client_context = ctx
    return _tls_client_context

def wrap_tls_server(conn):
    ctx = get_tls_server_context()
    conn.settimeout(15)
    try:
        secured = ctx.wrap_socket(conn, server_side=True)
    except (ssl.SSLError, OSError):
        try:
            conn.close()
        except OSError:
            pass
        raise
    secured.settimeout(None)
    return secured

def wrap_tls_client(sock):
    ctx = get_tls_client_context()
    sock.settimeout(15)
    try:
        secured = ctx.wrap_socket(sock)
    except (ssl.SSLError, OSError):
        try:
            sock.close()
        except OSError:
            pass
        raise
    secured.settimeout(None)
    return secured

def peer_cert_public_key(sock):
    der = sock.getpeercert(binary_form=True)
    if not der:
        return None
    try:
        cert = x509.load_der_x509_certificate(der)
        return cert.public_key().public_bytes(
            serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo
        )
    except ValueError:
        return None

def read_json_message(rfile):
    try:
        line = rfile.readline()
    except OSError:
        return None
    if not line:
        return None
    try:
        obj = json.loads(line.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return None
    return obj if isinstance(obj, dict) else None

def client_auth_payload(server_nonce, client_nonce, server_pub, client_pub, server_code, client_code):
    return (
        b"ZEDLINK-CLIENT-AUTH-v1\0" + server_nonce + client_nonce
        + server_pub + client_pub
        + server_code.encode("ascii") + b"\0" + client_code.encode("ascii")
    )

def ask_yes_no_console(prompt):
    while True:
        try:
            answer = input("\n" + prompt + "\n> ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            return False
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        print(tr("device_confirm_bad"))

def host_authenticate(conn, rfile, cfg, approver=None):
    if approver is None:
        approver = ask_yes_no_console
    identity = get_device_identity()
    server_nonce = secrets.token_bytes(32)
    try:
        send_json(conn, {
            "t": "auth",
            "pub": _b64e(identity["public_der"]),
            "nonce": _b64e(server_nonce),
            "code": identity["code"],
        })
        obj = read_json_message(rfile)
        if not obj or obj.get("t") != "auth_client":
            return False
        client_pub = _b64d(obj.get("pub", ""))
        client_nonce = _b64d(obj.get("nonce", ""))
        signature = _b64d(obj.get("sig", ""))
        client_code = str(obj.get("code", ""))
        if not client_pub or not client_nonce or not signature:
            return False
        if len(client_nonce) != 32 or client_code != device_code_from_public(client_pub):
            return False
        payload = client_auth_payload(
            server_nonce, client_nonce, identity["public_der"], client_pub,
            identity["code"], client_code,
        )
        public_key = serialization.load_der_public_key(client_pub)
        public_key.verify(signature, payload, ec.ECDSA(hashes.SHA256()))
    except (OSError, ValueError, TypeError, InvalidSignature, AttributeError):
        try:
            send_json(conn, {"t": "auth_deny"})
        except OSError:
            pass
        print(paint_cfg(cfg, tr("device_bad_signature")))
        return False
    was_trusted, _ = remember_device(client_pub, client_code)
    status = DEVICE_PREFIX_TRUST if was_trusted else DEVICE_PREFIX_NEW
    prompt = tr("device_connect_prompt", status=status, code=client_code, own=identity["code"])
    try:
        accepted = bool(approver(prompt))
    except Exception:
        accepted = False
    if accepted:
        remember_device(client_pub, client_code, trusted=True)
        if not was_trusted:
            print(paint_cfg(cfg, tr("device_added", code=client_code)))
        try:
            send_json(conn, {"t": "auth_ok"})
        except OSError:
            return False
        return {"code": client_code, "public_key": client_pub}
    try:
        send_json(conn, {"t": "auth_deny"})
    except OSError:
        pass
    print(paint_cfg(cfg, tr("device_denied", code=client_code)))
    return False

def client_authenticate(sock, rfile, cfg):
    identity = get_device_identity()
    try:
        obj = read_json_message(rfile)
        if not obj or obj.get("t") != "auth":
            return False
        server_pub = _b64d(obj.get("pub", ""))
        server_nonce = _b64d(obj.get("nonce", ""))
        server_code = str(obj.get("code", ""))
        if not server_pub or not server_nonce or len(server_nonce) != 32:
            return False
        if server_code != device_code_from_public(server_pub):
            return False
        if peer_cert_public_key(sock) != server_pub:
            print(paint_cfg(cfg, tr("device_host_failed")))
            return False
        record = get_known_device(server_pub)
        was_trusted = bool(record and record.get("trusted"))
        if not was_trusted:
            prompt = tr("device_client_prompt", code=server_code)
            if not ask_yes_no_console(prompt):
                return False
        client_nonce = secrets.token_bytes(32)
        payload = client_auth_payload(
            server_nonce, client_nonce, server_pub, identity["public_der"],
            server_code, identity["code"],
        )
        signature = identity["key"].sign(payload, ec.ECDSA(hashes.SHA256()))
        send_json(sock, {
            "t": "auth_client",
            "pub": _b64e(identity["public_der"]),
            "code": identity["code"],
            "nonce": _b64e(client_nonce),
            "sig": _b64e(signature),
        })
        reply = read_json_message(rfile)
        if not reply:
            return False
        if reply.get("t") == "auth_ok":
            remember_device(server_pub, server_code, trusted=True)
            return {"code": server_code, "public_key": server_pub}
        if reply.get("t") == "auth_deny":
            print(paint_cfg(cfg, tr("device_denied_remote")))
        return False
    except (OSError, ValueError, TypeError, InvalidSignature, AttributeError):
        print(paint_cfg(cfg, tr("device_host_failed")))
        return False

def wait_accept(server_sock):
    result = {}

    def accepter():
        try:
            conn, addr = server_sock.accept()
            result["conn"] = conn
            result["addr"] = addr
        except OSError:
            pass

    t = threading.Thread(target=accepter, daemon=True)
    t.start()
    print(tr("waiting_q"))
    while t.is_alive():
        if q_pressed():
            return None, None
        time.sleep(0.1)
    return result.get("conn"), result.get("addr")

def wait_connect(ip, port):
    result = {}

    def connector():
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(15)          # тайм-аут только на попытку подключения
        try:
            s.connect((ip, port))
            s.settimeout(None)    # ВАЖНО: дальше сокет без тайм-аута
            result["sock"] = s
        except OSError:
            try:
                s.close()
            except OSError:
                pass

    t = threading.Thread(target=connector, daemon=True)
    t.start()
    print(tr("connecting_q"))
    while t.is_alive():
        if q_pressed():
            return None, True
        time.sleep(0.1)
    return result.get("sock"), False

def run_host(cfg):
    clear_screen()
    get_tls_server_context()
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        server.bind(("", cfg["port"]))
        server.listen(1)
        print(tr("your_ip", ip=detect_ip(), port=cfg["port"]))
        conn, addr = wait_accept(server)
        if conn is None:
            print("\n" + tr("cancel"))
            time.sleep(1.0)
            return
        print(tr("connected", addr=addr[0]))
        try:
            conn = wrap_tls_server(conn)
        except (ssl.SSLError, OSError):
            print(tr("tls_failed"))
            time.sleep(1.0)
            return
        rfile = conn.makefile("rb")
        peer = host_authenticate(conn, rfile, cfg)
        if peer:
            peer_code = peer["code"]
            add_log(addr[0], peer_code, "Проводник")
            mark_online(addr[0], peer_code)
            print(tr("hello_peer", code=peer_code))
            global CURRENT_SESSION
            app = App(conn, rfile, cfg)
            app.peer_code = peer_code
            CURRENT_SESSION = app
            try:
                threading.Thread(target=app.reader, daemon=True).start()
                app.loop()
            except ExitToMenu:
                pass
            except KeyboardInterrupt:
                app.close()
                print("\n" + tr("cancel"))
            except OSError:
                app.close()
            except Exception as e:
                app.close()
                print("\n[Ошибка сеанса] {t}: {e}".format(t=type(e).__name__, e=e))
                input("\n" + tr("press_enter"))
            CURRENT_SESSION = None
            mark_offline(ip=addr[0])
            print("\n" + tr("closed"))
            time.sleep(1.2)
        else:
            conn.close()
            time.sleep(0.8)
    except OSError as e:
        print("\n" + tr("port_busy", port=cfg["port"], e=e))
        time.sleep(1.5)
    except Exception as e:
        print("\n[Ошибка сеанса] {t}: {e}".format(t=type(e).__name__, e=e))
        input("\n" + tr("press_enter"))
    finally:
        server.close()

def run_client(cfg):
    clear_screen()
    ip = input(tr("enter_ip")).strip()
    if not ip:
        return
    sock, cancelled = wait_connect(ip, cfg["port"])
    if sock is None:
        print("\n" + (tr("cancel") if cancelled else tr("conn_fail")))
        time.sleep(1.0)
        return
    try:
        print(tr("connected", addr=ip))
        try:
            sock = wrap_tls_client(sock)
        except (ssl.SSLError, OSError):
            print(tr("tls_failed"))
            return
        rfile = sock.makefile("rb")
        peer = client_authenticate(sock, rfile, cfg)
        if peer:
            peer_code = peer["code"]
            mark_online(ip, peer_code)
            print(tr("hello_peer", code=peer_code))
            global CURRENT_SESSION
            app = App(sock, rfile, cfg)
            app.peer_code = peer_code
            CURRENT_SESSION = app
            try:
                threading.Thread(target=app.reader, daemon=True).start()
                app.loop()
            except ExitToMenu:
                pass
            except KeyboardInterrupt:
                app.close()
                print("\n" + tr("cancel"))
            except OSError:
                app.close()
            except Exception as e:
                app.close()
                print("\n[Ошибка сеанса] {t}: {e}".format(t=type(e).__name__, e=e))
                input("\n" + tr("press_enter"))
            CURRENT_SESSION = None
            print("\n" + tr("closed"))
            time.sleep(1.2)
        else:
            sock.close()
    except Exception as e:
        print("\n[Ошибка сеанса] {t}: {e}".format(t=type(e).__name__, e=e))
        input("\n" + tr("press_enter"))
    finally:
        mark_offline(ip=ip)
        try:
            sock.close()
        except OSError:
            pass

def main():
    global CUR_LANG, CFG
    CFG = load_config()
    CFG.setdefault("color", DEFAULT_COLOR)
    CFG.setdefault("lang", DEFAULT_LANG)
    CFG.setdefault("widget", "")
    CUR_LANG = CFG["lang"]
    ensure_logs_file()
    get_device_identity()
    os.makedirs(WORKSHOP_DIR, exist_ok=True)
    if "--terminal" in sys.argv:
        run_terminal(CFG)
        return
    if not acquire_instance():
        print(tr("max_inst"))
        time.sleep(2.5)
        return
    while True:
        layout = draw_main_menu(CFG)
        ch = read_main_menu_choice(layout).strip()
        if ch == "1":
            while True:
                layout_explorer = draw_explorer(CFG)
                e = read_main_menu_choice(layout_explorer).strip()
                if e == "1":
                    run_host(CFG)
                    break
                elif e == "2":
                    run_client(CFG)
                    break
                elif e in ("0", ""):
                    break
                else:
                    print(tr("no_item"))
                    time.sleep(0.8)
        elif ch == "2":
            while True:
                chat_layout = draw_boxed_menu(CFG, tr("chat_room_title"), [
                    menu_line(1, tr("exp_host")),
                    menu_line(2, tr("exp_client")),
                    menu_line(0, tr("back")),
                ])
                e = read_main_menu_choice(chat_layout).strip()
                if e == "1":
                    ChatRoom(CFG).run()
                    break
                elif e == "2":
                    chat_client(CFG)
                    break
                elif e in ("0", ""):
                    break
                else:
                    print(tr("no_item"))
                    time.sleep(0.8)
        elif ch == "3":
            launch_terminal_window()
        elif ch == "4":
            webbrowser.open(GITHUB_URL)
        elif ch == "5":
            menu_settings(CFG)
        elif ch == "6":
            menu_about(CFG)
        elif ch == "7":
            menu_commands(CFG)
        elif ch == "0":
            clear_screen()
            print(tr("bye"))
            break
        else:
            print(tr("no_item"))
            time.sleep(0.8)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nExit.")
    except Exception as e:
        print("\n[Ошибка программы] {t}: {e}".format(t=type(e).__name__, e=e))
        try:
            input("\nНажмите Enter, чтобы закрыть окно...")
        except Exception:
            pass
