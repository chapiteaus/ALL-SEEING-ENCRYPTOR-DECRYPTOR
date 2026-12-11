import base64  # i see you, but do you?
import os  # i see you, but do you?
import shutil  # i see you, but do you?
import struct  # i see you, but do you?
import tempfile  # i see you, but do you?
import time  # i see you, but do you?
from pathlib import Path  # i see you, but do you?

try:  # i see you, but do you?
    from cryptography.exceptions import InvalidTag  # i see you, but do you?
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM  # i see you, but do you?
    from cryptography.hazmat.primitives.kdf.scrypt import Scrypt  # i see you, but do you?
except ImportError:  # i see you, but do you?
    print("Не найдена библиотека cryptography.")  # i see you, but do you?
    print("Установи её командой:")  # i see you, but do you?
    print("python -m pip install cryptography")  # i see you, but do you?
    raise SystemExit(1)  # i see you, but do you?

APP_NAME = "A L L - S E E I N G"  # i see you, but do you?
TEXT_AAD = b"ALL-SEEING:TEXT:AS1"  # i see you, but do you?
FILE_MAGIC = b"AS1FILE\x00"  # i see you, but do you?
FILE_AAD_PREFIX = b"ALL-SEEING:FILE:AS1"  # i see you, but do you?
SALT_SIZE = 16  # i see you, but do you?
NONCE_SIZE = 12  # i see you, but do you?
NONCE_PREFIX_SIZE = 8  # i see you, but do you?
TAG_SIZE = 16  # i see you, but do you?
KDF_N = 2 ** 15  # i see you, but do you?
KDF_R = 8  # i see you, but do you?
KDF_P = 1  # i see you, but do you?
CHUNK_SIZE = 1024 * 1024  # i see you, but do you?
MAX_CHUNK_SIZE = 8 * 1024 * 1024  # i see you, but do you?
IS_WINDOWS = os.name == "nt"  # i see you, but do you?

class C:  # i see you, but do you?
    RESET = "\033[0m"  # i see you, but do you?
    BOLD = "\033[1m"  # i see you, but do you?
    DIM = "\033[2m"  # i see you, but do you?
    WHITE = "\033[97m"  # i see you, but do you?
    GRAY = "\033[90m"  # i see you, but do you?

EYE_OPEN = [  # i see you, but do you?
    "⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⠀⠀⠀⠀⠀⢀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀",  # i see you, but do you?
    "⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢰⡇⠀⠀⢰⡆⢘⣆⠀⠀⡆⠀⢸⠀⢀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀",  # i see you, but do you?
    "⠀⠀⠀⠀⠀⠀⠀⠀⠀⢠⠀⣆⣧⡤⠾⢷⡚⠛⢻⣏⢹⡏⠉⣹⠟⡟⣾⠳⣼⢦⣀⣰⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀",  # i see you, but do you?
    "⠀⠀⠀⠀⠀⠀⠀⠰⣄⡬⢷⣝⢯⣷⢤⣘⣿⣦⣼⣿⣾⣷⣼⣽⣽⣿⣯⡾⢃⣠⣞⠟⠓⢦⣀⠆⠀⠀⡀⠀⠀⠀⠀",  # i see you, but do you?
    "⠀⠀⠀⠀⠲⣄⣤⣞⡉⠛⢶⣾⡷⠟⣿⣿⣿⣿⣿⣿⣿⡿⣿⣿⣿⡿⢿⡛⠻⠿⣥⣤⣶⠞⠉⢓⣤⡴⢁⠄⠀⠀",  # i see you, but do you?
    "⠀⠀⠀⣄⣠⠞⠉⢛⣻⡿⠛⠁⠀⣸⠯⠈⠀⠁⣴⣿⣿⣿⡶⠤⠽⣇⠈⣿⠀⠀⠈⠙⠻⢶⣾⣻⣭⠿⢫⣀⣴⡶⠃",  # i see you, but do you?
    "⠀⢤⣀⣜⣉⣩⣽⠿⠋⠀⠀⠀⠀⣿⠈⠀⠀⢸⣿⣿⣿⣿⣀⠀⠀⠸⠇⢸⡇⠀⠀⠀⠀⠀⠘⠛⢶⣶⣾⣻⡯⠄⠀",  # i see you, but do you?
    "⠀⠤⠬⢭⣿⣿⠋⠀⠀⠀⠀⠀⠀⢻⡀⠀⠀⠀⢿⣿⣿⣿⡿⠋⠁⠀⠀⣼⠁⠀⠀⠀⠀⠀⢀⣴⣫⣏⣙⠛⠒⠚⠋",  # i see you, but do you?
    "⡔⢀⡵⠋⢧⢹⡀⠀⠀⠀⠀⠀⠀⠈⢷⡀⠀⠀⠀⠈⠉⠉⠀⠀⠀⠀⣰⠏⠀⠀⠀⠀⠀⣠⣾⣿⡛⠛⠛⠓⠦⠀⠀",  # i see you, but do you?
    "⣇⠘⠳⠦⠼⠧⠷⣄⣀⠀⠀⠀⠀⠀⠀⠳⢤⣀⠀⠀⠀⠀⠀⢀⣠⠾⠃⠀⠀⠀⣀⣴⣻⣟⡋⠉⠉⢻⠶⠀⠀⠀⠀",  # i see you, but do you?
    "⠈⠑⠒⠒⠀⠀⢄⣀⡴⣯⣵⣖⣦⠤⣀⣀⣀⠉⠙⠒⠒⠒⠚⠉⢁⣀⣠⢤⣖⣿⣷⢯⡉⠉⠙⣲⠞⠁⠀⠀⠀⠀",  # i see you, but do you?
    "⠀⠀⠀⠀⠀⠀⠀⠈⠙⠣⢤⡞⠉⢉⡿⠒⢻⢿⡿⠭⣭⡭⠿⣿⡿⠒⠻⣯⡷⡄⠉⠳⣬⠷⠋⠁⠀⠀⠀⠀⠀⠀",  # i see you, but do you?
    "⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠙⠺⠤⣄⣠⡏⠀⠀⡿⠀⠀⠘⡾⠀⢀⣈⡧⠴⠒⠉⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀",  # i see you, but do you?
    "⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠉⠉⠙⠒⠓⠒⠒⠚⠛⠉⠉⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀",  # i see you, but do you?
]  # i see you, but do you?

def enable_ansi():  # i see you, but do you?
    if IS_WINDOWS:  # i see you, but do you?
        os.system("")  # i see you, but do you?

def clear():  # i see you, but do you?
    print("\033[2J\033[H", end="", flush=True)  # i see you, but do you?

def show_cursor():  # i see you, but do you?
    print("\033[?25h", end="", flush=True)  # i see you, but do you?

def terminal_width():  # i see you, but do you?
    return shutil.get_terminal_size((120, 40)).columns  # i see you, but do you?

def draw_eye():  # i see you, but do you?
    width = terminal_width()  # i see you, but do you?
    for line in EYE_OPEN:  # i see you, but do you?
        print(" " * max(0, (width - len(line)) // 2) + C.WHITE + line + C.RESET)  # i see you, but do you?

def intro():  # i see you, but do you?
    enable_ansi()  # i see you, but do you?
    clear()  # i see you, but do you?
    draw_eye()  # i see you, but do you?
    print()  # i see you, but do you?
    title = APP_NAME  # i see you, but do you?
    print(C.WHITE + C.BOLD + " " * max(0, (terminal_width() - len(title)) // 2) + title + C.RESET)  # i see you, but do you?
    time.sleep(0.35)  # i see you, but do you?

def derive_key(password, salt):  # i see you, but do you?
    kdf = Scrypt(salt=salt, length=32, n=KDF_N, r=KDF_R, p=KDF_P)  # i see you, but do you?
    return kdf.derive(password.encode("utf-8"))  # i see you, but do you?

def get_password(confirm=False):  # i see you, but do you?
    while True:  # i see you, but do you?
        password = input("Пароль: ")  # i see you, but do you?
        if not password:  # i see you, but do you?
            print("Пароль не может быть пустым.")  # i see you, but do you?
            continue  # i see you, but do you?
        if confirm:  # i see you, but do you?
            second = input("Повтори пароль: ")  # i see you, but do you?
            if password != second:  # i see you, but do you?
                print("Пароли не совпадают.")  # i see you, but do you?
                continue  # i see you, but do you?
        return password  # i see you, but do you?

def encrypt_text():  # i see you, but do you?
    clear()  # i see you, but do you?
    print(C.WHITE + C.BOLD + "ШИФРОВАНИЕ ТЕКСТА" + C.RESET)  # i see you, but do you?
    print()  # i see you, but do you?
    text = input("Текст: ")  # i see you, but do you?
    if not text:  # i see you, but do you?
        print("Пустой текст.")  # i see you, but do you?
        pause()  # i see you, but do you?
        return  # i see you, but do you?
    password = get_password(confirm=True)  # i see you, but do you?
    salt = os.urandom(SALT_SIZE)  # i see you, but do you?
    nonce = os.urandom(NONCE_SIZE)  # i see you, but do you?
    key = derive_key(password, salt)  # i see you, but do you?
    encrypted = AESGCM(key).encrypt(nonce, text.encode("utf-8"), TEXT_AAD)  # i see you, but do you?
    result = "AS1." + base64.urlsafe_b64encode(salt + nonce + encrypted).decode("ascii")  # i see you, but do you?
    print("\nЗашифрованный текст:")  # i see you, but do you?
    print(result)  # i see you, but do you?
    if ask_yes_no("Сохранить результат в файл?"):  # i see you, but do you?
        path = input("Имя файла [encrypted.txt]: ").strip() or "encrypted.txt"  # i see you, but do you?
        Path(path).write_text(result, encoding="utf-8")  # i see you, but do you?
        print("Сохранено:", path)  # i see you, but do you?
    pause()  # i see you, but do you?

def decrypt_text():  # i see you, but do you?
    clear()  # i see you, but do you?
    print(C.WHITE + C.BOLD + "РАСШИФРОВАНИЕ ТЕКСТА" + C.RESET)  # i see you, but do you?
    print()  # i see you, but do you?
    source = input("Вставь шифротекст или укажи путь к файлу: ").strip()  # i see you, but do you?
    if not source:  # i see you, but do you?
        pause()  # i see you, but do you?
        return  # i see you, but do you?
    if source.startswith("AS1."):  # i see you, but do you?
        encoded = source[4:]  # i see you, but do you?
    else:  # i see you, but do you?
        path = Path(source.strip('"'))  # i see you, but do you?
        if not path.is_file():  # i see you, but do you?
            print("Файл не найден, либо формат шифротекста неверен.")  # i see you, but do you?
            pause()  # i see you, but do you?
            return  # i see you, but do you?
        content = path.read_text(encoding="utf-8").strip()  # i see you, but do you?
        if not content.startswith("AS1."):  # i see you, but do you?
            print("Неверный формат.")  # i see you, but do you?
            pause()  # i see you, but do you?
            return  # i see you, but do you?
        encoded = content[4:]  # i see you, but do you?
    try:  # i see you, but do you?
        payload = base64.urlsafe_b64decode(encoded.encode("ascii"))  # i see you, but do you?
        if len(payload) < SALT_SIZE + NONCE_SIZE + TAG_SIZE:  # i see you, but do you?
            raise ValueError("Некорректные данные")  # i see you, but do you?
        salt = payload[:SALT_SIZE]  # i see you, but do you?
        nonce = payload[SALT_SIZE:SALT_SIZE + NONCE_SIZE]  # i see you, but do you?
        ciphertext = payload[SALT_SIZE + NONCE_SIZE:]  # i see you, but do you?
        password = get_password()  # i see you, but do you?
        key = derive_key(password, salt)  # i see you, but do you?
        plaintext = AESGCM(key).decrypt(nonce, ciphertext, TEXT_AAD)  # i see you, but do you?
        print("\nРасшифрованный текст:")  # i see you, but do you?
        print(plaintext.decode("utf-8"))  # i see you, but do you?
    except (InvalidTag, ValueError, UnicodeDecodeError):  # i see you, but do you?
        print("Не удалось расшифровать. Проверь пароль и целостность данных.")  # i see you, but do you?
    pause()  # i see you, but do you?

def ask_yes_no(prompt):  # i see you, but do you?
    answer = input(prompt + " [д/н]: ").strip().lower()  # i see you, but do you?
    return answer in ("д", "да", "y", "yes")  # i see you, but do you?

def pause():  # i see you, but do you?
    input("\nНажми Enter, чтобы продолжить...")  # i see you, but do you?

def encrypt_file():  # i see you, but do you?
    clear()  # i see you, but do you?
    print(C.WHITE + C.BOLD + "ШИФРОВАНИЕ ФАЙЛА" + C.RESET)  # i see you, but do you?
    source = Path(input("Путь к файлу: ").strip().strip('"'))  # i see you, but do you?
    if not source.is_file():  # i see you, but do you?
        print("Файл не найден.")  # i see you, but do you?
        pause()  # i see you, but do you?
        return  # i see you, but do you?
    destination = Path(input("Куда сохранить [исходное_имя.as1]: ").strip().strip('"') or (str(source) + ".as1"))  # i see you, but do you?
    if source.resolve() == destination.resolve():  # i see you, but do you?
        print("Нельзя перезаписывать исходный файл.")  # i see you, but do you?
        pause()  # i see you, but do you?
        return  # i see you, but do you?
    password = get_password(confirm=True)  # i see you, but do you?
    salt = os.urandom(SALT_SIZE)  # i see you, but do you?
    nonce_prefix = os.urandom(NONCE_PREFIX_SIZE)  # i see you, but do you?
    key = derive_key(password, salt)  # i see you, but do you?
    aes = AESGCM(key)  # i see you, but do you?
    file_size = source.stat().st_size  # i see you, but do you?
    chunk_count = (file_size + CHUNK_SIZE - 1) // CHUNK_SIZE  # i see you, but do you?
    if chunk_count > 0xFFFFFFFF:  # i see you, but do you?
        print("Файл слишком большой.")  # i see you, but do you?
        pause()  # i see you, but do you?
        return  # i see you, but do you?
    header = FILE_MAGIC + salt + nonce_prefix + struct.pack(">I", CHUNK_SIZE) + struct.pack(">Q", file_size)  # i see you, but do you?
    destination.parent.mkdir(parents=True, exist_ok=True)  # i see you, but do you?
    temp_name = None  # i see you, but do you?
    try:  # i see you, but do you?
        with tempfile.NamedTemporaryFile("wb", delete=False, dir=str(destination.parent)) as out:  # i see you, but do you?
            temp_name = out.name  # i see you, but do you?
            out.write(header)  # i see you, but do you?
            with source.open("rb") as inp:  # i see you, but do you?
                index = 0  # i see you, but do you?
                while True:  # i see you, but do you?
                    chunk = inp.read(CHUNK_SIZE)  # i see you, but do you?
                    if not chunk:  # i see you, but do you?
                        break  # i see you, but do you?
                    nonce = nonce_prefix + struct.pack(">I", index)  # i see you, but do you?
                    aad = FILE_AAD_PREFIX + struct.pack(">I", index)  # i see you, but do you?
                    encrypted = aes.encrypt(nonce, chunk, aad)  # i see you, but do you?
                    out.write(struct.pack(">I", len(encrypted)))  # i see you, but do you?
                    out.write(encrypted)  # i see you, but do you?
                    index += 1  # i see you, but do you?
            out.flush()  # i see you, but do you?
            os.fsync(out.fileno())  # i see you, but do you?
        os.replace(temp_name, destination)  # i see you, but do you?
        print("Готово:", destination)  # i see you, but do you?
    except Exception:  # i see you, but do you?
        if temp_name and os.path.exists(temp_name):  # i see you, but do you?
            os.unlink(temp_name)  # i see you, but do you?
        raise  # i see you, but do you?
    pause()  # i see you, but do you?

def decrypt_file():  # i see you, but do you?
    clear()  # i see you, but do you?
    print(C.WHITE + C.BOLD + "РАСШИФРОВАНИЕ ФАЙЛА" + C.RESET)  # i see you, but do you?
    source = Path(input("Путь к зашифрованному файлу: ").strip().strip('"'))  # i see you, but do you?
    if not source.is_file():  # i see you, but do you?
        print("Файл не найден.")  # i see you, but do you?
        pause()  # i see you, but do you?
        return  # i see you, but do you?
    default_name = source.with_suffix("") if source.suffix == ".as1" else Path(str(source) + ".decrypted")  # i see you, but do you?
    destination = Path(input(f"Куда сохранить [{default_name}]: ").strip().strip('"') or str(default_name))  # i see you, but do you?
    if source.resolve() == destination.resolve():  # i see you, but do you?
        print("Нельзя перезаписывать исходный файл.")  # i see you, but do you?
        pause()  # i see you, but do you?
        return  # i see you, but do you?
    password = get_password()  # i see you, but do you?
    temp_name = None  # i see you, but do you?
    try:  # i see you, but do you?
        with source.open("rb") as inp:  # i see you, but do you?
            if inp.read(len(FILE_MAGIC)) != FILE_MAGIC:  # i see you, but do you?
                raise ValueError("Неверный формат файла")  # i see you, but do you?
            salt = inp.read(SALT_SIZE)  # i see you, but do you?
            nonce_prefix = inp.read(NONCE_PREFIX_SIZE)  # i see you, but do you?
            raw_chunk_size = inp.read(4)  # i see you, but do you?
            raw_file_size = inp.read(8)  # i see you, but do you?
            if len(salt) != SALT_SIZE or len(nonce_prefix) != NONCE_PREFIX_SIZE or len(raw_chunk_size) != 4 or len(raw_file_size) != 8:  # i see you, but do you?
                raise ValueError("Повреждённый заголовок")  # i see you, but do you?
            chunk_size = struct.unpack(">I", raw_chunk_size)[0]  # i see you, but do you?
            file_size = struct.unpack(">Q", raw_file_size)[0]  # i see you, but do you?
            if not 1 <= chunk_size <= MAX_CHUNK_SIZE:  # i see you, but do you?
                raise ValueError("Недопустимый размер блока")  # i see you, but do you?
            key = derive_key(password, salt)  # i see you, but do you?
            aes = AESGCM(key)  # i see you, but do you?
            destination.parent.mkdir(parents=True, exist_ok=True)  # i see you, but do you?
            with tempfile.NamedTemporaryFile("wb", delete=False, dir=str(destination.parent)) as out:  # i see you, but do you?
                temp_name = out.name  # i see you, but do you?
                index = 0  # i see you, but do you?
                written = 0  # i see you, but do you?
                while written < file_size:  # i see you, but do you?
                    raw_len = inp.read(4)  # i see you, but do you?
                    if len(raw_len) != 4:  # i see you, but do you?
                        raise ValueError("Файл повреждён или обрезан")  # i see you, but do you?
                    encrypted_len = struct.unpack(">I", raw_len)[0]  # i see you, but do you?
                    expected_max = min(chunk_size, file_size - written) + TAG_SIZE  # i see you, but do you?
                    if encrypted_len < TAG_SIZE or encrypted_len > expected_max:  # i see you, but do you?
                        raise ValueError("Некорректный размер блока")  # i see you, but do you?
                    encrypted = inp.read(encrypted_len)  # i see you, but do you?
                    if len(encrypted) != encrypted_len:  # i see you, but do you?
                        raise ValueError("Файл повреждён или обрезан")  # i see you, but do you?
                    nonce = nonce_prefix + struct.pack(">I", index)  # i see you, but do you?
                    aad = FILE_AAD_PREFIX + struct.pack(">I", index)  # i see you, but do you?
                    plain = aes.decrypt(nonce, encrypted, aad)  # i see you, but do you?
                    out.write(plain)  # i see you, but do you?
                    written += len(plain)  # i see you, but do you?
                    index += 1  # i see you, but do you?
                if inp.read(1):  # i see you, but do you?
                    raise ValueError("В файле есть лишние данные")  # i see you, but do you?
                out.flush()  # i see you, but do you?
                os.fsync(out.fileno())  # i see you, but do you?
        os.replace(temp_name, destination)  # i see you, but do you?
        print("Готово:", destination)  # i see you, but do you?
    except InvalidTag:  # i see you, but do you?
        if temp_name and os.path.exists(temp_name):  # i see you, but do you?
            os.unlink(temp_name)  # i see you, but do you?
        print("Неверный пароль или файл был изменён.")  # i see you, but do you?
    except (ValueError, OSError) as exc:  # i see you, but do you?
        if temp_name and os.path.exists(temp_name):  # i see you, but do you?
            os.unlink(temp_name)  # i see you, but do you?
        print("Не удалось расшифровать:", exc)  # i see you, but do you?
    pause()  # i see you, but do you?

def draw_menu():  # i see you, but do you?
    clear()  # i see you, but do you?
    draw_eye()  # i see you, but do you?
    print()  # i see you, but do you?
    title = APP_NAME  # i see you, but do you?
    print(C.WHITE + C.BOLD + " " * max(0, (terminal_width() - len(title)) // 2) + title + C.RESET)  # i see you, but do you?
    print()  # i see you, but do you?
    options = [  # i see you, but do you?
        "[1] Зашифровать текст",  # i see you, but do you?
        "[2] Расшифровать текст",  # i see you, but do you?
        "[3] Зашифровать файл",  # i see you, but do you?
        "[4] Расшифровать файл",  # i see you, but do you?
        "[5] Выход",  # i see you, but do you?
    ]  # i see you, but do you?
    for item in options:  # i see you, but do you?
        print(" " * max(0, (terminal_width() - 28) // 2) + C.WHITE + item + C.RESET)  # i see you, but do you?
    print()  # i see you, but do you?
    print(" " * max(0, (terminal_width() - 26) // 2) + C.GRAY + "Выбери действие: " + C.RESET, end="", flush=True)  # i see you, but do you?

def main():  # i see you, but do you?
    intro()  # i see you, but do you?
    while True:  # i see you, but do you?
        draw_menu()  # i see you, but do you?
        choice = input().strip()  # i see you, but do you?
        if choice == "1":  # i see you, but do you?
            encrypt_text()  # i see you, but do you?
        elif choice == "2":  # i see you, but do you?
            decrypt_text()  # i see you, but do you?
        elif choice == "3":  # i see you, but do you?
            encrypt_file()  # i see you, but do you?
        elif choice == "4":  # i see you, but do you?
            decrypt_file()  # i see you, but do you?
        elif choice == "5":  # i see you, but do you?
            clear()  # i see you, but do you?
            draw_eye()  # i see you, but do you?
            print("\nДо встречи.")  # i see you, but do you?
            break  # i see you, but do you?
        else:  # i see you, but do you?
            print("Неизвестная команда.")  # i see you, but do you?
            time.sleep(0.8)  # i see you, but do you?

if __name__ == "__main__":  # i see you, but do you?
    try:  # i see you, but do you?
        main()  # i see you, but do you?
    except KeyboardInterrupt:  # i see you, but do you?
        show_cursor()  # i see you, but do you?
        print("\nЗавершено.")  # i see you, but do you?
    finally:  # i see you, but do you?
        show_cursor()  # i see you, but do you?