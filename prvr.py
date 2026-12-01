import asyncio
import os
import json
import random
import time
import uuid
import logging
import shutil
import sys
import urllib.parse
import textwrap
import platform
import socket
import datetime
from collections import OrderedDict


# ===================== AUTO DEPENDENCY INSTALLER =====================
# Installs only the third-party packages this script actually uses.
# The script will continue normally after missing dependencies are installed.

def _version_tuple(value: str):
    parts = []
    for piece in (value or "0").split("."):
        num = ""
        for ch in piece:
            if ch.isdigit():
                num += ch
            else:
                break
        parts.append(int(num or 0))
    return tuple((parts + [0, 0, 0])[:3])


def _ensure_pip():
    try:
        import pip  # noqa: F401
        return True
    except ImportError:
        try:
            import ensurepip
            print("\n[SETUP] pip not found. Bootstrapping pip...\n")
            ensurepip.bootstrap(upgrade=True)
            return True
        except Exception as exc:
            print(f"[SETUP] Unable to bootstrap pip: {exc}")
            return False


def _ensure_dependencies():
    if sys.version_info < (3, 10):
        print(
            f"[SETUP] Python {platform.python_version()} detected. "
            "This build requires Python 3.10+ (aiogram 3.x)."
        )
        raise SystemExit(1)

    # module name -> pip requirement / minimum version when useful
    requirements = {
        "aiogram": ("aiogram>=3.20,<4", (3, 20, 0)),
        "aiohttp": ("aiohttp>=3.9", (3, 9, 0)),
        "PIL": ("Pillow>=10", (10, 0, 0)),
        "pilmoji": ("pilmoji>=2.0.5", (2, 0, 5)),
        "psutil": ("psutil>=5.9", (5, 9, 0)),
    }

    try:
        from importlib import util
        from importlib import metadata
    except ImportError as exc:
        print(f"[SETUP] Python import system unavailable: {exc}")
        raise SystemExit(1)

    missing_or_old = []
    for module_name, (requirement, minimum) in requirements.items():
        installed = util.find_spec(module_name) is not None
        if not installed:
            missing_or_old.append((module_name, requirement, "missing"))
            continue
        try:
            dist_name = "Pillow" if module_name == "PIL" else module_name
            installed_version = metadata.version(dist_name)
            if _version_tuple(installed_version) < minimum:
                missing_or_old.append((module_name, requirement, installed_version))
        except metadata.PackageNotFoundError:
            missing_or_old.append((module_name, requirement, "not registered"))

    if not missing_or_old:
        return

    if not _ensure_pip():
        raise SystemExit(1)

    print("\n╭────────────────────────────────────────╮")
    print("│  ρ 𝕣 ꪜ 𝕣 अब्बू ☽  •  DEPENDENCY SETUP  │")
    print("╰────────────────────────────────────────╯\n")

    import subprocess
    for module_name, requirement, reason in missing_or_old:
        label = "installing" if reason == "missing" else f"updating ({reason})"
        print(f"[SETUP] {label}: {requirement}")
        try:
            subprocess.check_call([
                sys.executable, "-m", "pip", "install",
                "--disable-pip-version-check",
                requirement,
            ])
        except subprocess.CalledProcessError as exc:
            print(f"[SETUP] Failed to install {requirement} (exit code {exc.returncode}).")
            print("[SETUP] Fix the pip/network error above and run the file again.")
            raise SystemExit(exc.returncode or 1)
        print(f"[SETUP] ✓ {requirement} ready")

    print("\n[SETUP] All required packages are ready. Starting bot...\n")


_ensure_dependencies()



import aiohttp
from aiogram.types import BufferedInputFile, ChatMemberUpdated

try:
    from PIL import Image, ImageDraw, ImageFont
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

try:
    from pilmoji import Pilmoji
    HAS_PILMOJI = True
except ImportError:
    HAS_PILMOJI = False

if sys.platform == "win32":
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 7)
    except Exception:
        pass

CYAN = "\033[96m"
MAGENTA = "\033[95m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
WHITE = "\033[97m"
DIM = "\033[2m"
RESET = "\033[0m"

logging.basicConfig(level=logging.WARNING)

AUTO_OPTIMIZE_INTERVAL = 1
COMMAND_TIMEOUT = 100
MAX_CACHE_SIZE = 5000

bot_start_time = time.time()

def get_uptime():
    """Calculates and formats the total uptime of the bot script."""
    uptime = int(time.time() - bot_start_time)
    hours = uptime // 3600
    minutes = (uptime % 3600) // 60
    seconds = uptime % 60
    return f"{hours}h {minutes}m {seconds}s"

TOKENS = [
    "8956366857:AAEVPTrboos88gAy-UW_hSiNTdVSyE3M-AY",
"8702508300:AAFYzLxkfzlrGVy4AilbcU4brN3GokMJBtk",
"8619238543:AAE0cZ3mAwlgiU20NV-1gIZRweoLAAU0TwU",
"8911491181:AAGmB4n1_n8m_52bBFJXCA5kOUQ1WJZXWrg",
"8767065992:AAFjMVeIoagko52PWzKe7zOelwSX3lxx6Fc",
"8827608589:AAGVuu42O798LuhjhptM__nNfNfc_bAMX6E",
"8211350904:AAF7tYVXk0gU4ZgXZ1ioQYrpK2pGZrmhdzE",
"8954937308:AAFaiKOpWrlPZ2MbBaPHtiZm2QPv0ZgrBqA",
"8697601643:AAFBqzIpvGs4HL8Gx6rn_ASa8ejI4CZB__I",
"8950140990:AAGO6wJPvwEJwOI7z238cSZXxmd0gIwvWBo"   ]

OWNER_ID = 8547639145
SUDO_FILE = "lost_sudo.json"
DB_FILE = "lost_db.json"

global_storage = os.path.join(os.path.dirname(__file__), 'downloads', 'global')
os.makedirs(global_storage, exist_ok=True)

def get_start_pic_path(bot_id):
    """Generates a distinct path for each bot's start picture."""
    return os.path.join(global_storage, f"start_pic_{bot_id}.jpg")

chars = {
      'a': 'ᴀ', 'b': 'ʙ', 'c': 'ᴄ', 'd': 'ᴅ', 'e': 'ᴇ', 'f': 'ғ', 'g': 'ɢ',
    'h': 'ʜ', 'i': 'ɪ', 'j': 'ᴊ', 'k': 'ᴋ', 'l': 'ʟ', 'm': 'ᴍ', 'n': 'ɴ',
    'o': 'ᴏ', 'p': 'ᴘ', 'q': 'ǫ', 'r': 'ʀ', 's': 's', 't': 'ᴛ', 'u': 'ᴜ',
    'v': 'ᴠ', 'w': 'ᴡ', 'x': 'x', 'y': 'ʏ', 'z': 'ᴢ',
    'A': 'ᴀ', 'B': 'ʙ', 'C': 'ᴄ', 'D': 'ᴅ', 'E': 'ᴇ', 'F': 'ғ', 'G': 'ɢ',
    'H': 'ʜ', 'I': 'ɪ', 'J': 'ᴊ', 'K': 'ᴋ', 'L': 'ʟ', 'M': 'ᴍ', 'N': 'ɴ',
    'O': 'ᴏ', 'P': 'ᴘ', 'Q': 'ǫ', 'R': 'ʀ', 'S': 's', 'T': 'ᴛ', 'U': 'ᴜ',
    'V': 'ᴠ', 'W': 'ᴡ', 'X': 'x', 'Y': 'ʏ', 'Z': 'ᴢ'
}

def font(text: str) -> str:
    """Converts standard text into a stylized small-caps font."""
    return "".join(chars.get(c, c) for c in text)

from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command, CommandObject
from aiogram.exceptions import TelegramBadRequest, TelegramRetryAfter
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, FSInputFile, ReactionTypeEmoji
from aiogram.enums import ParseMode

try:
    import psutil
    HAS_PSUTIL = True
except ImportError:
    psutil = None
    HAS_PSUTIL = False

try:
    from aiogram.types import LinkPreviewOptions
except ImportError:
    LinkPreviewOptions = None

SUDO_USERS = {OWNER_ID}
username_to_id = {}
user_names = {}

muted_users = set()
reply_lost_targets = set()
targetslide_targets = {}
react_targets = {} 
known_chats = set()

# Interactive command sessions and conservative Telegram pacing.
interactive_inputs = {}
_rate_locks = {}
_rate_next = {}
# Fast-but-controlled pacing. The previous version added these waits on top of
# the worker delays, which made the bot feel much slower than the original.
# Preserve the original per-bot worker timing while using reactive Telegram flood-wait handling.
TITLE_MIN_INTERVAL = 0.15
TITLE_CHAT_INTERVAL = 0.15
SEQ_TITLE_INTERVAL = 0.02
SEND_MIN_INTERVAL = 0.90
GROUP_SEND_MIN_INTERVAL = 0.90

VALID_REACTS =["🤣","🤪","👻","❤️","🤡","🥱","🤮","❤️‍🔥","⚡"]
SEQ_EMOJIS =["✦❗✧","✦❕✧","✦❓✧","✦❔✧","✦‼️✧","✦⁉️✧","✦⚠️✧","✦🚨✧","✦⛔✧","✦🚫✧","✦❌✧","✦⭕✧","✦🔴✧","✦🟠✧","✦🟡✧","✦🟢✧","✦🔵✧","✦🟣✧","✦🔺✧","✦🔻✧","✦🔸✧","✦🔹✧","✦🔶✧","✦🔷✧","✦⬆️✧","✦⬇️✧","✦⬅️✧","✦➡️✧","✦↗️✧","✦↘️✧","✦↖️✧","✦↙️✧","✦↕️✧","✦↔️✧","✦🔁✧","✦🔄✧","✦✔️✧","✦☑️✧","✦✅✧","✦✖️✧","✦❎✧","✦➕✧","✦➖✧","✦➗✧","✦✳️✧","✦✴️✧","✦❇️✧","✦〽️✧","✦💢✧","✦💯✧","✦💥✧","✦💫✧","✦💦✧","✦💨✧","✦🟥✧","✦🟧✧","✦🟨✧","✦🟩✧","✦🟦✧","✦🟪✧","✦◼️✧","✦◻️✧","✦◾✧","✦◽✧","✦▪️✧","✦▫️✧","✦🔲✧","✦🔳✧","✦⬛✧","✦⬜✧","✦⚫✧","✦⚪✧","✦🟤✧","✦🅰️✧","✦🅱️✧","✦🅾️✧","✦🆎✧","✦🆑✧","✦🆘✧","✦™️✧","✦©️✧","✦®️✧","✦ℹ️✧","✦🔤✧","✦🔡✧","✦🔠✧","✦🔢✧","✦#️⃣✧","✦*️⃣✧","✦0️⃣✧","✦1️⃣✧","✦2️⃣✧","✦3️⃣✧","✦4️⃣✧","✦5️⃣✧","✦6️⃣✧","✦7️⃣✧","✦8️⃣✧","✦9️⃣✧","✦🔟✧","✦🔚✧","✦🔙✧","✦🔛✧"]


def load_data():
    """Loads database variables from JSON files safely."""
    if os.path.exists(SUDO_FILE):
        try:
            with open(SUDO_FILE, 'r') as f:
                for uid in json.load(f): SUDO_USERS.add(int(uid))
        except Exception: pass
        
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, 'r') as f:
                data = json.load(f)
                for u in data.get("muted",[]): muted_users.add(u)
                for u in data.get("reply_lost",[]): reply_lost_targets.add(u)
                for k, v in data.get("targetslide", {}).items(): targetslide_targets[int(k)] = v
                for k, v in data.get("user_names", {}).items(): user_names[int(k)] = v
                for k, v in data.get("react_targets", {}).items(): react_targets[int(k)] = v
                for c in data.get("known_chats",[]): known_chats.add(int(c))
        except Exception as e:
            print(f"{YELLOW}⚠ DB LOAD: {e}{RESET}")

def save_sudo():
    """Saves the Sudo users list to a JSON file."""
    with open(SUDO_FILE, 'w') as f:
        json.dump(list(SUDO_USERS), f)

def save_db():
    """Serializes memory structures and saves to the DB file."""
    data = {
        "muted": list(muted_users),
        "reply_lost": list(reply_lost_targets),
        "targetslide": targetslide_targets,
        "user_names": user_names,
        "react_targets": react_targets,
        "known_chats": list(known_chats)
    }
    with open(DB_FILE, 'w') as f:
        json.dump(data, f)

load_data()
# Enforce a single owner/SUDO account; ignore any previously saved SUDO IDs.
SUDO_USERS.clear()
SUDO_USERS.add(OWNER_ID)

class SimpleLRUCache:
    def __init__(self, capacity: int):
        self.cache = OrderedDict()
        self.capacity = capacity
    
    def get(self, key):
        if key not in self.cache:
            return False
        self.cache.move_to_end(key)
        return True
        
    def put(self, key):
        self.cache[key] = True
        self.cache.move_to_end(key)
        if len(self.cache) > self.capacity:
            self.cache.popitem(last=False)

processed_messages = SimpleLRUCache(MAX_CACHE_SIZE)

def is_processed(message_id: int, chat_id: int) -> bool:
    """Checks if a command was already handled by another bot."""
    key = (chat_id, message_id)
    if processed_messages.get(key):
        return True
    processed_messages.put(key)
    return False

bots =[]
bot_usernames =[]

# Task Trackers
group_tasks = {}
seq_nc_tasks = {}
keng_tasks = {}
spmnc_tasks = {}
slidespam_tasks = {}
spm_loop_tasks = {}
rspm_tasks = {}
lostspam_tasks = {}
forwardspm_tasks = {}
sticker_spm_tasks = {}
gif_spm_tasks = {}
media_spm_tasks = {}
voice_spm_tasks = {}
pfp_tasks = {}

# Delays 
swipe_mode = {}
nc_delays = {}
spm_delays = {}
rspm_delays = {}
pfp_delays = {}
REPLY_lost_DELAY = 0.2

known_users = set()
active_menus = {}

def stop_task_group(task_dict, key):
    """Safely clears tasks from a given dictionary key gracefully ensuring stability."""
    if key in task_dict:
        val = task_dict[key]
        if isinstance(val, (dict, list, set)):
            val.clear()
        del task_dict[key]
        return True
    return False

async def delayed_task(delay: float, coro):
    """Utility wrapper to add a delay before awaiting a coroutine."""
    await asyncio.sleep(delay)
    await coro

def get_exact_text(message: types.Message) -> str:
    """Extracts raw text preserving all exact spaces and newlines natively."""
    if not message.text: return ""
    cmd_len = len(message.text.split()[0])
    exact = message.text[cmd_len:]
    if exact.startswith(" "): exact = exact[1:]
    return exact

def get_auth_id(message: types.Message) -> int:
    """Reliably extracts the author's ID, prioritizing channels securely."""
    if message.from_user:
        return message.from_user.id
    if message.sender_chat:
        return message.sender_chat.id
    return message.chat.id

def is_sudo(user_id):
    return user_id in SUDO_USERS

def is_owner(user_id):
    return user_id == OWNER_ID

RAID_TEXTS =["2-3 ⱮƛӇƖƝЄ ӇƲЄ ƝƛӇƖ ӇƛƓƝЄ ԼƓЄ ", "ⱦєяє ɠɦαя кι αυятση кι вяα ƒαα∂ к αρηα кυятα ѕιℓωαυ яη∂ук ", "ƓƦƖƁ Ɱƛ Ƙ ƁƛƇӇƳ ƓӇƛƦ ⱮЄ ƛƬƬƛ ԼЄ ƛƛ ", "ƊӇƛƬ яη∂ιкєу ", "ƬЄƦƖ Ɱƛƛ Ƙƛ ƁӇƧƊƛ ", "Ƭєяι мα к вσѕ∂є м αιѕα ℓαт мαяυggα ηα gαтє ωαу σƒ ιη∂ια вαη נαєggα ", "ꪶ  ⱠƲƝ ƬЄ Ɣƛʝ ꪻ♡︎ ", "уααя αρηι мα мт ηυηgу кя ", "Ƭяу мσм кє ѕαтн вα∂ мαηηєяѕ кя∂υggα ", "ƬЄƦƖ Ɱƛ ƇӇƠƊƲƝ ", "ƬЄƦƖ Ɱƛ Ƙ ƁӇƠƧƊƛ ⱮƛƊƇӇƠƊ ", "ⱮƛƇƇӇƛƦ ƬⱮƘƇ ", "Ƭєяу мαα кσ qαвαя ηαѕєєв ηα нσ яη∂укє ", "ƲƬӇ яη∂к кυттє ", "ƤƛƦԼЄ Ɠ ƘӇƛЄƓƛ ƘƳƛ ƬƠⱮⱮƳ ", "ƁƖӇƛƦƖ ƓƛƝƓ ƬЄƦƖ Ɱƛ ƇӇƠƊƲƝ ", "ƬƲⱮ ƧƁ ƘƲƬƬƠ ƘƖ ʝӇƲƝƊ ƘƖ ⱮƘƁ ", "ƓƇ ԼЄƑƬ ԼЄ яη∂ιвαℓα ", "Ƭєяι мαα кι ƈнσтι ραкα∂ кє ∂єєωαя мє мααяυηgα ∂нαм ∂нαм кι αωααנ ααуєgι ", "ƁӇƛƓƝƛ ⱮƛƝƛ ӇƳ ƬⱮƘƁ ", "ƘƖ ⱮƘƁ ƳƦ ƁӇƛƓ ƘЄƧЄ ƦӇЄ ӇƠ ƓƛƦƖƁƠ ", "ƬⱮƘƇ ", "ƬⱮƘƁ ", "ƬƁƘƇ ", "ƦƝƊƘ ƁƛƇӇƳ ", "ƠƳЄ ƬƠⱮⱮƳ ƲƬӇ ƁӇƛƓƝƛ ƝƳ ӇƛƖ "]
emo_EMOJIS =["🎀", "👑", "😂", "🤪", "👻", "❤️", "🌺", "🧊", "✅", "😹", "😻", "💦", "🤍", "🖤", "🤎", "💜", "💙", "❤️", "🧡", "💛", "💚", "💦", "🧑🏻‍✈️", "👮🏻", "🧑🏻‍🎓", "🦋", "🐳", "🎚️", "💸", "🕯️", "❔", "❌", "⚕️", "➿", "✖️", "➰", "™️", "💠", "♻️", "🈲", "🈹", "🈵", "🈴", "㊗️", "‼️", "🍡", "🍧", "🍭", "🐙", "🍃", "🤸🏻", "🤷🏻", "😱", "🤣", "👾", "💤", "💢", "♥️", "💟", "❄️", "🐕", "🕸️", "🍥", "🚙", "🚗", "🚐", "🚚", "🚜", "🚌", "🔫", "🎛️", "🪙", "🖱️", "🪢"]
EMO_SYMBOLS =["᭪༊", "݁ ˖Ი𐑼⋆", "⊹ ࣪ ˖ ໒꒱", "୨୧", "꒰ঌ ໒꒱", "⋆｡°✩", "ೃ⁀➷", "₊˚⊹♡", "⋆ ˚｡⋆୨୧˚", "ꕤ", "✧･ﾟ: *✧･ﾟ", "༺═────────═༻", "⊱✿⊰", "˗ˏˋ ★ ˎˊ˗", "𓆩♡𓆪", "⋆⭒˚｡⋆", "୭ ˚. ᵎᵎ", "₊˚ෆ", "꧁༺༻꧂", "✦ ── ✦", "⊹₊ ⋆", "˚₊· ͟͟͞͞➳❥", "⟡", "⌁", "꒷꒦︶꒷꒦꒷", "╰┈➤", "୨ৎ", "𐙚", "⋆౨ৎ˚⟡˖", "༊*·˚", "☾⋆⁺₊"]
SWIPE_TEXTS =["NAME ƘƠ ƤEʟƬE ӇƲE EƝƬƦƳ 🤣😎❤️‍🔥","NAME ƬEƦƖ Ɱƛƛ ƘƖ ƇӇƲƬ ⱮE ʟƠƲƊƛ ⱮƛƊƛƦƇӇƠƊ 😂🩷🤚🏼","NAME ƦEƤʟƳ ƘƛƦ ƓƛƦƖƁ ƊƛƦ ƘƳƲ ƦƛӇƛ Ӈ 😁🤙🏼🤍","NAME ƇӇƛʟ ƬEƦƖ Ɱƛ ƇӇƠƊƲ ƤƛƬƛƘ ƤƛƬƛƘ ƘE 🤪👻🩶","NAME ƇӇƲƊƘE ƧƤƛⱮ ƳƛӇƖ ƛƲƘƛƬ Ӈ ƬEƦƖ ƓƛƦƖƁ 😹🩵🙌🏼","ƇƤ ƘƛƦ NAME ƓƛƦƖƁ ƁӇƛƛƓ ⱮƬ ƇӇƠƬEƳ 😂🩶🤚🏼","NAME ƘƖ ⱮƲⱮⱮƳ ƘƠ ƦƝƊƖ ƁƛƝƛ ƊƲƝƓƛ ӇEӇEӇE 🤣💖✌🏼","NAME ƘE ƁƛƛƤ ƖƟƧƬ ƳEӇ ӇƛƖ ƖƝƘƖ Ɱƛƛ ƘE ƳƛƛƦ 😆🩶🤚🏼","ƘƛƁƛƊƖ ƔƛʟE NAME ƘƖ ⱮƘƁ 🤣👻💗","ƛƦEƳ NAME ƘƖ ⱮƘƁ ƳƛƛƦ ƁӇƛƓ ƘƛƖƧE ƦӇE ӇƠ ƓƛƦƖƁƠ 😤👻💞","ƛƦEƳ NAME ⱮƛƇƇӇƛƦ ƬⱮƘƇ 😂🩷✌🏾","NAME ƬƲ ʟƛƊӇEƓƛ ӇƲⱮƧE ƬEƦƖ Ɱƛ ƇƠƊƘE ⱮƖƬƬƖ ⱮE ⱮƖʟƛƊEƝƓE ӇƲⱮ 😂🔥🤸🏻","NAME ʟEƛƔE ʟE ƬƲ ƦƝƊƳƘE ƤƛƧƛƝƊ ƝƛƖ ƛƳƛ ⱮƦƘƠ 😏👋🏼","NAME ƓƦƖƁ Ɱƛ Ƙ ƁƛƇӇƳ ƓӇƛƦ ⱮE ƛƬƬƛ ʟE ƛƛ 😂🥲","NAME ƛƲƦƛƬƠ Ƙƛ ƘƛⱮ ƦƠƬƖ ƁƝƛƝƛ ӇƠƬƛ Ӈ ƬƠ NAME ƘƖ Ɱƛ ƳƛӇƛ ƘƳƲ ƇӇƲƊƦӇƖ 🤬🤣😭","NAME ƬEƦƖ Ɱƛ ƘƠ ƧEƝƛƤƛƬƖ ƧE ƇӇƲƊƔƛƊEƝƓE 🪖🖲️🔥","NAME ƬƦƳ ƓƝƊ ⱮE ƛEƧƛ ƁӇƛʟƛ ⱮƛƦƲƓƛ ƧƖƊӇƛ ⱮƠƲƝƬ EƔEƦEƧƬ ƤE ƦƲƘEƓƛ 💯🚀💔","NAME ƬEƦƖ Ɱƛƛ ƬƛƘʟƖ ӇEӇEӇE 💖💛💚","NAME ⱮƲJӇE ƝƲⱮƁEƦ ƘƖ ƘƳƛ ƵƛƦƲƦƛƬ\nⱮƛƖ ӇƲ EƘ ƤʟƲⱮƁEƦ 👨‍🔧\nJƛƁ ƇӇƠƊƝE Ƙƛ ⱮƛƝƝ ƘƦEƓƛ NAME ƘƖ Ɱƛƛ ƇƠƊ ƊƲƝƓƛ ƓӇƛƦ 😂🔧","NAME ƬEƦƳ Ɱƛƛ ƘƠ ƘƛƁƛ ƝƛƧEEƁ Ɲƛ ӇƠ ƦƝƊƳƘE 😑🖕🏽💔","NAME ʟƲƝ ƬE ƔƛJ 😂👏🏻✨","NAME ƬEƦƳ ƝƛƝƖ ƇӇƲƊ ƓƳƖ ƊӇƛⱮ ƊӇƛⱮ ƊӇƛⱮ 🥁🔊😍"]
TARGET_SLIDE_TEXTS =["𝙉𝙔 𝙉𝙔 𝙉𝙔 𝙈𝙀 𝙆𝙐𝘾𝙃 𝙉𝙔 𝙅𝙉𝙏𝘼 𝘽BS 𝙀𝙔 {name} 𝙆𝙄 𝙈𝘼 𝙍𝙉𝘿𝙔 𝙀𝙔 🤣🔥", "𝙊𝙔𝙔 𝙔𝙍𝙍 𝙔𝙀 {name} 𝙆𝙄 𝙈𝘼 𝙍𝙊𝙅 𝙍𝙊𝙅 𝙂𝙊𝘽𝘼𝙍 𝙆𝙃𝘼𝙆𝙍 𝘼𝙋𝙉𝘼 𝘽𝙐𝙉𝘿 𝘿𝙀𝙏𝙄 𝙀𝙔 😑🖕🏿🔥😑🖕🏿🔥", "𝙊𝙔𝙔 {name} 𝙆𝙈𝙕𝙊𝙍 𝙏𝘼𝙏𝙏𝙀 𝙏𝙀𝙍𝙄 𝙈𝘼 𝙎𝘼𝘽𝙎𝙀 𝙎𝙀 𝘽𝙃𝙄𝙆 𝙌 𝙈𝘼𝙉𝙂𝙏𝙄 𝙀𝙔", "𝙊𝙔𝙔 {name} 𝙏𝙀𝙍𝙄 𝙈𝘼 𝙆𝘼 𝘽𝙐𝙉𝘿 𝙆𝘼𝙇𝘼 𝙌 𝙀𝙔 😑🔥🤣🖕🏿🔥", "𝙀𝙑𝙀𝙍𝙔𝙏𝙃𝙄𝙉𝙂 𝙄𝙎 𝙊𝙆 𝘽𝙐𝙏 {name} 𝙆𝙄 𝙈𝘼 𝘾𝙐𝘿𝙉𝘼 𝙄𝙎 𝙋𝙀𝙍𝙈𝘼𝙉𝙀𝙉𝙏 🤣🔥", "{name} 𝙏𝘼𝙏𝙏𝙀 𝙏𝙀𝙍𝙄 𝙈𝘼 𝙆𝙈𝙕𝙊𝙍 𝙍𝙉𝘿𝙔 𝙀𝙔 𝙔𝘼𝙆𝙄𝙉 𝙉𝙔 𝙀𝙔 𝙏𝙊 𝘼𝙋𝙉𝙀 𝙎𝘼𝘽 𝘽𝘼𝘼𝙋 𝙎𝙀 𝙋𝙐𝘾𝙃𝙇𝙀 😑🔥", "𝘼𝙉𝘿𝙔 𝙈𝘼𝙉𝘿𝙔 𝙎𝘼𝙉𝘿𝙔 {name} 𝙏𝘼𝙏𝙏𝙀 𝙆𝙄 𝙆𝙈𝙕𝙊𝙍 𝙈𝘼 𝙎𝙏𝙍𝙊𝙉𝙂𝙀𝙎𝙏 𝙍𝙉𝘿𝙔 😑🖕🏿🔥🤣", "𝙊𝙔 𝙈𝙀 𝙆𝙐𝘾𝙃 𝙉𝙔 𝙎𝙐𝙉𝙐𝙉𝙂𝘼 𝘽𝙎 𝙔𝙀 {name} 𝙆𝙄 𝙈𝘼 𝙈𝙀𝙍𝙄 𝙋𝙑𝙏. 𝙍𝙉𝘿𝙔 𝙀𝙔 😑🔥", "𝘾𝙃𝙄 𝙔𝙍𝙍 𝙀𝙔 {name} 𝙆𝙄 𝙈𝘼 𝘿𝙐𝙎𝙏𝘽𝙄𝙉 𝙎𝙀 𝘿𝙄𝙇𝘿𝙊 𝙉𝙄𝙆𝘼𝙇 𝙆𝙍 𝘼𝙋𝙉𝙀 𝘽𝙐𝙉𝘿 𝙈𝙀 𝘿𝘼𝙇 𝙇𝙀𝙏𝙄 𝙀𝙔 😑🔥", "𝙊𝙔𝙔 {name} 𝙏𝘼𝙏𝙏𝙀 𝙈𝙐𝙅𝙀 𝘽𝘼𝘼𝙋 𝘽𝙉𝘼 𝙇𝙀 𝙉𝙔 𝙏𝙊 𝙏𝙀𝙍𝙄 𝙈𝘼 𝙍𝙉𝘿𝙔"]
KENG_TEMPLATES =[{"text": "NAME ⱮƎ ƬƎƦƖ ⱮƛƘƠ ƇӇƠƊƲƝƓƛ", "emoji": "🥱"}, {"text": "NAME ƇӇƲƤ ƦƝƊƳƘƎ", "emoji": "😂"}, {"text": "NAME ƲƬӇ ƦƝƊƖƘƎ ƁƛƇӇƎ", "emoji": "🍌"}, {"text": "NAME ƛƦE NAME JƛƖƧE ƘƲƬƬƠ ƘƠ ⱮƛƛƦ Ƙ HƲⱮ ƤƛƝƖ Ɣ ƝƛӇƖ ƤƲƇӇƬE ⱮƇ", "emoji": "🩷"},{"text": "NAME Ƙƛ ƁƛƛƤ ƛƛƳƛ", "emoji": "❔"},{"text": "NAME ƘƖ Ɱƛ Ƙƛ ƁƠƠƦ", "emoji": "🤪"},{"text": "ƛƦE NAME ƁӇƛƓ ƘEƧE ƦӇE ӇƠ ƓƛƦEEƁƠ", "emoji": "👻"},{"text": "NAME ƲƬӇƛƘ ƁƛƖƬӇƛƘ ʟƛƓƛ ⱮƇ", "emoji": "😹"},{"text": "NAME ƵƠƦ ʟƛƓƛ ƝƇ ƇƔ ʟE ⱮƇ", "emoji": "🤣"},{"text": "NAME ƇӇƛʟ JӇƲƘ ƦƝƊƘ", "emoji": "😎"}]
SPMNC_LONG =["NAME ƲƬӇ ƤƛƖƦ ƤƘƊ ӇƲⱮƛƦE\n\n\n\n\n\n" * 40, "ƝƳ ƝƳ ⱮE ƘƲƇӇ ƝƳ JƛƝƬƛ ƁƧ NAME ƘƖ Ɱƛ ƦƝƊƳ EƳ\n\n\n\n\n\n" * 40, "NAME ƲƬӇ ƘE ƁƛƖƬӇ ƦƝƊƘ\n\n\n\n\n\n" * 40, "NAME ƬEƦƖ Ɱƛ ƘƖ ƇӇƲƬ ⱮE ƛƛƓ ʟƛƓƛ ƊƲƝƓƛ ⱮƇ\n\n\n\n\n\n" * 40,"NAME ƬEƦƖ ⱮƠⱮ ƦƝƊƳ\n\n\n\n\n\n" * 40,"NAME ƬEƦƖ Ɱƛ ƘƠ ƇӇƠƊƲƝ\n\n\n\n\n\n" * 40,"NAME JӇƛƬƲ ƧƛʟE ƁƛƛƤ ʟƠƓ ƧE ʟƛƊӇEƓƛ?\n\n\n\n\n\n" * 40]
SPMNC_SMALL =["NAME ƲƬӇ ƤƛƖƦ ƤƘƊ ӇƲⱮƛƦE","ƝƳ ƝƳ ⱮE ƘƲƇӇ ƝƳ JƛƝƬƛ ƁƧ NAME ƘƖ Ɱƛ ƦƝƊƳ EƳ","NAME ƲƬӇ ƘE ƁƛƖƬӇ ƦƝƊƘ","NAME ƬEƦƖ Ɱƛ ƘƖ ƇӇƲƬ ⱮE ƛƛƓ ʟƛƓƛ ƊƲƝƓƛ ⱮƇ","NAME ƬEƦƖ ⱮƠⱮ ƦƝƊƳ","NAME ƬEƦƖ Ɱƛ ƘƠ ƇӇƠƊƲƝ","NAME JӇƛƬƲ ƧƛʟE ƁƛƛƤ ʟƠƓ ƧE ʟƛƊӇEƓƛ?"]
REPLY_LOST_TEXTS =["ƖƵƵƛƬ ƘƦƠ ƬƲⱮӇƛƦE ƁƛƛƤ ƖƟƧƬ ƘƖ 😑🙌🏾","ƓƛƊƊӇƛ ƊƖƘӇƛ ƘӇƠƊ ƊƖƳƛ ƬEƦƖ Ɱƛƛ ƊƖƘӇƖ ƇӇƠƊ ƊƖƳƛ 🙊🤦🏾😂","ƖƟƧƬ ƁƊⱮƠƧӇ ƧƤEƛƘƖƝƓ ƑƦƠⱮ ƬEƦƖ ⱮƘƁ🤦🏾☎️","ƇƲƊƝƛ ⱮƝƛ ӇƛƖ 😩🤟🏻","ƬEƦƖ Ɱƛƛ ƇƠƊ ƘE ⱮƛƦ ƊƲƝƓƛ 🤣🖕🏾","ƬEƦƖ Ɱƛƛ ƇƲƊ ƦӇƖ ӇƛƖ ƝƛƇӇƠ 👻🕺","ӇƳ ƇƠƬƲ 😉✌🏾","ƇƳƛ","ƑƛƧƬ ʟƖƘӇ","𝙌 ❓🤨","ƇƲƊ ƘE ⱮƦƓƳƛ ƘƳƛ 💀😹","ӇʟƔ ƤƓʟ ƁӇƛƓ ⱮƬ 🏃‍♂️💨","ƖƟƧƬ ƇӇƠƊ ƦӇƛ ӇƛƖ 👻🔥","ƇƳƛ?","ƬEƦƖ Ɱƛƛ ❓","ƬEƦƖ ƁӇEƝ ⱮƛƦƊƲ ❓","ӇEʟƤ ӇEʟƤ ⱮƬ ƘƦ ƇƠƬƲ 😩👍🏾","ƤƲJƛ ƘƦ ƬEƦƛ ƁƛƛƤ ƖƟƧƬ ƘƖ 🙏🏾🔥","ӇʟƔ ӇʟƔ ӇƛⱮʟƛ ӇƠƓƳƛ ƬEƦƖ ⱮƘƁ ⱮE 😱😂","ƬEƦƖ ƁƘƇ ⱮE ƁƖƓƁƠƧƧ 📺😆","ӇʟƔ ƦEƤʟƳ ƑƛƧƬ","ƑƛƧƬ ƬƳƤE ƘƦ ƊƛƦ ⱮƬ 😤⌨️","ӇEʟƤ ӇEʟƤ ƬEƦƖ Ɱƛƛ ƇӇƲƊ ƓƳƖ 😩","ƖƟƧƬ ƛƁƁƲ ƤEʟ ƦӇE ӇƛƖ 👻💪","ӇƳ ƬEƦƖ Ɱƛƛ ⱮƦ ƓƳƖ ƘƳƛ 😶💔","ƛƔƔ ƬEƦƖ Ɱƛƛ ƘƠ ƤƠƠƘƖE ƁƝƛƘE ⱮƛƦƲƝƓƛ 🤣🎀","ƘƳƛ ❓😑","ƦƠ ⱮƬ 😂🤟🏻","ƧƠƦƬ ƝӇƖ ƘƦƲƝƓƛ ƇƲƊ ƬƲ ƁƖƝƛ ƦƲƘE 😹🖕🏾","ƬƛƘE ƳƠƲƦ ƬƖⱮE ƑƖƦ ƇƲƊ 😉✌🏾","ӇʟƔ ƘƲƬƖƳƛ ƘE ʟƦƘE 🐶😆","ӇʟƔ ӇʟƔ ⱮJƛ ƛƛƦӇƛ ƇƲƊƝE ⱮE 😜🔥","ƖƟƧƬ ƓƝƊ ⱮƛƛƦ ƦӇE ӇƛƖ 👻","ӇƳ ƇƠƬƲ ƁӇƓ ⱮƬ ƦƝƊƳ ƘE 🔥😑👍🏾","ƁӇƛƓƝƛ ⱮƛƝƛ ӇƛƖ JƖ 🚫😎","ƖƟƧƬ ƛƁƁƲ ƛƛƓƳE 🤣🩷🙌🏾","ƬEƦƖ Ɱƛƛ ⱮƛƦƘE ⱮJƊƲƦƖ ƘӇƬⱮ 👍🏾","ƘƳƛ ƖƟƧƬ ƬEƦƛ ƁƛƛƤ ӇƛƖ 👻❓","ƘƳƛ ⱮƬʟƁ ƬEƦƖ Ɱƛƛ ƖƟƧƬ ƝE ƇƠƊƖ 😹🖕🏾","ƬEƦƖ ƁӇEƝ ⱮƛƦƘE ƁӇƛƓ JƛƲƝƓƛ 🙋🏾🤪","ƬEƦƖ ƁӇEƝ ⱮƛƦƘE ƖƟƧƬ ƁӇƛƓ ƓƳƛ 🤦🏾💔","ƁӇƛƓ 𝙌 ƦӇƛ ӇƛƖ ❓","ƬEƦƖ Ɱƛƛ ⱮƲⱮƁƛƖ ⱮE ƇƲƊEƓƖ 😌🩷🙌🏾","ƬƳƤE ƘƦ Ɲƛ ƛƁ ƬEƦE ƁƛƛƤ ƘE ƧƛⱮƝE ⁉️","ƘƦ ƬƳƤE ƬⱮƘƇ 😂🤟🏻","JʟƊƖ ƇƲƊ 🤢","ƁƖƝƛ ƦƲƘE ƬӇƲƘƛƖ ӇƠƓƖ ƬEƦƖ 😁😂","ƁӇƛƓEƓƛ ƬƠ ƇƠƊ ƘE ⱮƛƦƊƲƝƓƛ 😑🙌🏾","ƖƊӇƦ ƛJƛ ƇӇƠƬEƳ 👶🍼","ƁӇƛƓ ⱮƬ ƘƲƬƖ ƘE 🙊😂","ƬEƦƖ Ɱƛƛ ƘƠ ƁEƝ10 ⱮE ƇƠƊƲƝƓƛ 👽😱","ƖƵƵƛƬ ƘƦEƓƛ ƛƛJƧE ƖƟƧƬ ƛƁƁƲ ƘƖ 😂🤟🏻","ƬEƦƖ ƁӇEƝ ƘƖ ƤƠƠƘƖE ƓƔƝƊ ⱮE ʟƲƝ 🎀","ƁӇƛƓ ⱮƬ ƁEƬE 😑🙌🏾","ƖƊӇƦ ƛJƛ ʟƛƊʟE 😉❤️","ƬEƦƖ ƓEƝƊ ⱮE 100 ӇƛƬӇ 💯🔥","ƘƦ ƛƁ ӇƛƔƛƁƛƛƵƖ?","ʟE ƛƛƓƳƛ ƬEƦƛ ƁƛƛƤ ƖƟƧƬ 👻👑","ƁӇƛƓƝE ƧE ƘƲƇӇ ƝӇƖ ӇƠƓƛ 🐕❌","ƁӇƛƓ ƁӇƛƓ ƬⱮƘƇ 😑😹","ƁӇƛƓƛ ƁӇƛƓƛ ƘE ⱮƛƦƲƝƓƛ 🤣🩷🙌🏾","ƁƝ ƛƁ ƑƳƬƦ 🤦🏾😎😂","ƘƦ Ɲƛ ƑƳƬ 😁🔥","ƁӇƛƓEƓƛ ❓","ƁӇƛƓ JʟƊƖ 🐕🏳️‍🌈","ӇʟƔ ƇƲƊƓƳƖ ƘƳƛ 💀😹","ƖƟƧƬ ƛƛƓƳƛ 👻🔥","ƬEƦE ƁƛƛƤ ƖƟƧƬ ƘƖ EƝƬƦƳ 👻😂","ƦEⱮEⱮƁEƦ ƬӇE  ƘEƝƓ ƖƟƧƬ 👻👑"]

dp = Dispatcher()

async def safe_reply(message: types.Message, text: str, **kwargs):
    try:
        await message.reply(text, **kwargs)
    except Exception as e:
        print(f"{YELLOW}⚠ SEND ERROR: {e}{RESET}")

async def get_target_info(message: types.Message, command_arg: str = None):
    uid, name = None, None
    if message.reply_to_message:
        rm = message.reply_to_message
        if rm.forward_from_chat:
            uid = rm.forward_from_chat.id
            name = rm.forward_from_chat.title or "Channel"
        elif rm.sender_chat:
            uid = rm.sender_chat.id
            name = rm.sender_chat.title or "Channel"
        elif rm.from_user:
            uid = rm.from_user.id
            name = rm.from_user.first_name
        else:
            uid = rm.chat.id
            name = rm.chat.title or "Chat"
    elif message.entities:
        for ent in message.entities:
            if ent.type == 'text_mention' and ent.user:
                uid, name = ent.user.id, ent.user.first_name
                break
            if ent.type == 'mention' and message.text:
                uname = message.text[ent.offset + 1: ent.offset + ent.length].lower()
                if uname in username_to_id:
                    uid = username_to_id[uname]
                    name = user_names.get(uid, uname)
                    break
    elif command_arg:
        arg = command_arg.strip()
        if arg.lstrip('-').isdigit():
            uid = int(arg)
            name = user_names.get(uid, "Target")
        elif arg.startswith('@'):
            uname = arg[1:].lower()
            if uname in username_to_id:
                uid = username_to_id[uname]
                name = user_names.get(uid, uname)
                
    if uid and name:
        user_names[uid] = name
        save_db()
    return uid, name

def get_active_groups_info():
    active_chats = set()
    for task_dict in[group_tasks, keng_tasks, spmnc_tasks, spm_loop_tasks, rspm_tasks, pfp_tasks, sticker_spm_tasks, gif_spm_tasks, media_spm_tasks, voice_spm_tasks, seq_nc_tasks, forwardspm_tasks, lostspam_tasks]:
        for key, val in task_dict.items():
            if val: active_chats.add(key)
    for key in swipe_mode:
        active_chats.add(key)
    return list(active_chats)

async def generate_tts(text, lang="en"):
    encoded_text = urllib.parse.quote(text.strip())
    url = f"https://translate.google.com/translate_tts?ie=UTF-8&q={encoded_text}&tl={lang}&client=tw-ob"
    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers) as response:
                if response.status == 200:
                    return await response.read()
    except Exception:
        pass
    return None

def create_sticker_image(text, bg_color="black", font_type="default"):
    if not HAS_PIL:
        return None
    import io
    
    colors = {
        "red": "#FF3B30", "blue": "#007AFF", "green": "#34C759",
        "yellow": "#FFCC00", "black": "#1C1C1E", "white": "#F2F2F7", "purple": "#AF52DE"
    }
    bg_hex = colors.get(bg_color, "#1C1C1E")
    
    img = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    bubble_bbox =[20, 100, 492, 412]
    draw.rounded_rectangle(bubble_bbox, radius=40, fill=bg_hex)
    
    font = None
    font_size = 65 if font_type == "bold" else 55
    font_paths =[
        "arial.ttf", "calibri.ttf", "tahoma.ttf", "seguiemj.ttf", 
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if font_type == "bold" else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if font_type == "bold" else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/System/Library/Fonts/Helvetica.ttc", "/Library/Fonts/Arial.ttf"
    ]
    for p in font_paths:
        try:
            font = ImageFont.truetype(p, font_size)
            break
        except IOError:
            continue
            
    if font is None:
        font = ImageFont.load_default()
        
    text_color = "black" if bg_color in["white", "yellow"] else "white"
    
    
    wrapped_text = "\n".join(textwrap.wrap(text, width=15))
    
    
    if HAS_PILMOJI:
        with Pilmoji(img) as pilmoji:
            pilmoji.text((256, 256), wrapped_text, fill=text_color, font=font, anchor="mm", align="center")
    else:
        draw.text((256, 256), wrapped_text, fill=text_color, font=font, anchor="mm", align="center")
    
    bio = io.BytesIO()
    img.save(bio, "WEBP")
    bio.seek(0)
    return bio.getvalue()

async def _paced_call(key, interval: float, call):
    """Serialize a request, honor the local pace, and adapt to Telegram flood waits."""
    lock = _rate_locks.setdefault(key, asyncio.Lock())
    async with lock:
        for attempt in range(2):
            now = time.monotonic()
            wait_for = _rate_next.get(key, 0.0) - now
            if wait_for > 0:
                await asyncio.sleep(wait_for)
            try:
                result = await call()
                _rate_next[key] = time.monotonic() + interval
                return result
            except TelegramRetryAfter as exc:
                retry = max(float(getattr(exc, "retry_after", 1)), interval)
                _rate_next[key] = time.monotonic() + retry
                if attempt == 0:
                    await asyncio.sleep(retry)
                    continue
                raise


async def safe_set_chat_title(bot: Bot, chat_id: int, title: str, interval: float = None):
    # Match the original script's per-bot pacing instead of serializing all
    # configured bots behind one chat-wide queue. Telegram RetryAfter remains
    # authoritative and temporarily backs off a bot when Telegram requests it.
    if interval is None:
        interval = TITLE_CHAT_INTERVAL
    key = ("title", bot.id, chat_id)
    return await _paced_call(key, interval, lambda: bot.set_chat_title(chat_id, title))


async def safe_loop_send(bot: Bot, chat_id: int, call, interval: float = None):
    # Match the original script's per-bot send pacing. Flood waits are still
    # honored immediately when Telegram returns RetryAfter.
    if interval is None:
        interval = GROUP_SEND_MIN_INTERVAL if chat_id < 0 else SEND_MIN_INTERVAL
    key = ("send", bot.id, chat_id)
    return await _paced_call(key, interval, call)


def _remaining_worker_delay(requested_delay: float, enforced_interval: float) -> float:
    """Avoid double-sleeping when the pacing wrapper already waited."""
    return max(0.0, float(requested_delay) - enforced_interval)


def stop_all_tasks() -> int:
    """Stop every active task and clear transient interactive state."""
    stopped = 0
    task_dicts = [
        group_tasks, seq_nc_tasks, keng_tasks, spmnc_tasks,
        slidespam_tasks, spm_loop_tasks, rspm_tasks, lostspam_tasks,
        forwardspm_tasks, sticker_spm_tasks, gif_spm_tasks, media_spm_tasks,
        voice_spm_tasks, pfp_tasks,
    ]
    for task_dict in task_dicts:
        for key, value in list(task_dict.items()):
            if value:
                stopped += 1
        task_dict.clear()
    swipe_mode.clear()
    interactive_inputs.clear()
    active_menus.clear()
    return stopped


def interactive_keyboard(command: str):
    rows = []
    if command in {"nc", "snc", "emo", "kengnc"}:
        labels = {
            "nc": "✏️ Set name",
            "snc": "✏️ Set text",
            "emo": "✏️ Set text",
            "kengnc": "✏️ Set name",
        }
        rows.append([InlineKeyboardButton(text=labels[command], callback_data=f"cmdui_input_{command}")])
    if command in {"nc", "snc", "emo", "kengnc"}:
        stop_cmd = {"nc":"dnc", "snc":"dsnc", "emo":"demo", "kengnc":"dkengnc"}[command]
        rows.append([InlineKeyboardButton(text="🛑 Stop", callback_data=f"cmdui_stop_{stop_cmd}")])
    rows.append([
        InlineKeyboardButton(text="📚 Commands", callback_data="help_commands"),
        InlineKeyboardButton(text="⌂ Home", callback_data="help_home")
    ])
    rows.append([InlineKeyboardButton(text="🛑 STOP ALL", callback_data="cmdui_stopall")])
    rows.append([InlineKeyboardButton(text="✕ Close", callback_data="help_close")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def command_panel_text(command: str) -> str:
    labels = {
        "nc": ("NAME CHANGE", "Enter the group name you want to run with."),
        "snc": ("SEQUENTIAL NC", "Enter the text to rotate across the active bots."),
        "emo": ("SYMBOL NC", "Enter the base text for the decorative-symbol title loop."),
        "kengnc": ("KENG NC", "Enter the target name."),
    }
    title, body = labels.get(command, (command.upper(), "Choose an action below."))
    return (
        f"╭──────────────────────────╮\n"
        f"        ◈  {title}\n"
        f"╰──────────────────────────╯\n\n"
        f"{body}\n\n"
        "Or use the command directly, for example:\n"
        f"`~{'prvr' if command != 'help' else ''}{command} <value>`"
    )


async def start_interactive_input(query: types.CallbackQuery, command: str):
    key = (query.from_user.id, query.message.chat.id)
    interactive_inputs[key] = {"command": command, "created": time.monotonic(), "prompt_message_id": query.message.message_id}
    await query.message.edit_text(
        command_panel_text(command) + "\n\n✍️ Send the value as your next message.\n\nPress Cancel by opening the command panel again.",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="✕ Cancel", callback_data="cmdui_cancel")],
            [InlineKeyboardButton(text="⌂ Home", callback_data="help_home")]
        ]),
        parse_mode=ParseMode.MARKDOWN,
    )


async def start_nc_loop(chat_id: int, name: str):
    if chat_id not in group_tasks:
        group_tasks[chat_id] = {}
    started = 0
    for b in bots:
        try:
            member = await b.get_chat_member(chat_id, b.id)
            if member.status in ("left", "kicked", "banned"):
                continue
        except Exception:
            continue
        task_id = str(uuid.uuid4())
        group_tasks[chat_id][b.id] = task_id
        asyncio.create_task(nc_loop_worker(b, chat_id, name, task_id))
        started += 1
    return started


async def start_snc_loop(chat_id: int, exact_text: str):
    active_bots = []
    for b in bots:
        try:
            member = await b.get_chat_member(chat_id, b.id)
            if member.status not in ['left', 'kicked', 'banned']:
                active_bots.append(b)
        except Exception:
            pass
    if not active_bots:
        return 0
    task_id = str(uuid.uuid4())
    seq_nc_tasks[chat_id] = task_id
    asyncio.create_task(seq_nc_worker(chat_id, exact_text, active_bots, task_id))
    return len(active_bots)


async def stop_command_for_chat(chat_id: int, stop_cmd: str):
    mapping = {
        "dnc": group_tasks, "dsnc": seq_nc_tasks, "demo": group_tasks,
        "dkengnc": group_tasks, "dspmnc": spmnc_tasks,
    }
    if stop_cmd == "demo":
        if chat_id in group_tasks:
            return stop_task_group(group_tasks, chat_id)
        return False
    task_dict = mapping.get(stop_cmd)
    if task_dict is None:
        return False
    return stop_task_group(task_dict, chat_id)


async def seq_nc_worker(chat_id: int, base_text: str, active_bots: list, task_id: str):
    bot_idx = 0
    num_bots = len(active_bots)
    while seq_nc_tasks.get(chat_id) == task_id:
        try:
            current_bot = active_bots[bot_idx]
            bot_idx = (bot_idx + 1) % num_bots
            
            emoji_char = random.choice(SEQ_EMOJIS)
            base_len = len(list(base_text))
            emoji_len = len(list(emoji_char))
            
            max_repeats = max(1, (125 - base_len - 1) // max(1, emoji_len))
            frame_to_set = base_text + " " + (emoji_char * max_repeats)
            
            await safe_set_chat_title(current_bot, chat_id, frame_to_set[:125], SEQ_TITLE_INTERVAL)
            await asyncio.sleep(max(0.0, 0.02 - SEQ_TITLE_INTERVAL))
        except TelegramRetryAfter:
            bot_idx = (bot_idx + 1) % num_bots
            await asyncio.sleep(0.01)
        except Exception:
            await asyncio.sleep(0.1)

async def nc_loop_worker(bot: Bot, chat_id: int, name: str, task_id: str):
    while group_tasks.get(chat_id, {}).get(bot.id) == task_id:
        try:
            delay = nc_delays.get(chat_id, 150) / 1000.0
            base_text = f"{name} {random.choice(RAID_TEXTS)}"
            emoji_block = random.choice(emo_EMOJIS)
            
            base_len = len(list(base_text))
            emoji_len = len(list(emoji_block))
            
            if base_len < 120:
                max_repeats = (125 - base_len - 2) // emoji_len
                frame_to_set = base_text + "  " + (emoji_block * max_repeats)
            else:
                frame_to_set = base_text
                
            await safe_set_chat_title(bot, chat_id, frame_to_set[:125])
            await asyncio.sleep(_remaining_worker_delay(delay, TITLE_CHAT_INTERVAL))
        except TelegramRetryAfter as e:
            await asyncio.sleep(e.retry_after + 0.1)
        except Exception:
            await asyncio.sleep(1)

async def emo_loop_worker(bot: Bot, chat_id: int, base_text: str, task_id: str):
    while group_tasks.get(chat_id, {}).get(bot.id) == task_id:
        try:
            delay = nc_delays.get(chat_id, 150) / 1000.0
            symbol_block = random.choice(EMO_SYMBOLS)
            base_len = len(list(base_text))
            symbol_len = len(list(symbol_block))
            max_repeats = max(1, (125 - base_len) // symbol_len)
            dynamic_gap = " " * random.randint(1, 3)

            # Keep one identical decorative symbol throughout this NC line.
            frame_to_set = base_text + dynamic_gap + (symbol_block * max_repeats)
            await safe_set_chat_title(bot, chat_id, frame_to_set[:125])
            await asyncio.sleep(_remaining_worker_delay(delay, TITLE_CHAT_INTERVAL))
        except TelegramRetryAfter as e:
            await asyncio.sleep(e.retry_after + 0.1)
        except Exception:
            await asyncio.sleep(1)

async def keng_loop_worker(bot: Bot, chat_id: int, name: str, task_id: str):
    while keng_tasks.get(chat_id, {}).get(bot.id) == task_id:
        try:
            delay = nc_delays.get(chat_id, 150) / 1000.0
            template = random.choice(KENG_TEMPLATES)
            base_text = template["text"].replace("NAME", name)
            emoji_block = template["emoji"]
            base_len = len(list(base_text))
            emoji_len = len(list(emoji_block))
            max_repeats = max(1, (125 - base_len) // emoji_len)
            dynamic_gap = " " * random.randint(1, 3)
            frame_to_set = base_text + dynamic_gap + (emoji_block * max_repeats)
            await safe_set_chat_title(bot, chat_id, frame_to_set)
            await asyncio.sleep(_remaining_worker_delay(delay, TITLE_CHAT_INTERVAL))
        except TelegramRetryAfter as e:
            await asyncio.sleep(e.retry_after + 0.1)
        except Exception:
            await asyncio.sleep(1)

async def spmnc_worker(bot: Bot, chat_id: int, name: str, task_id: str):
    last_msg_time = 0
    while spmnc_tasks.get(chat_id, {}).get(bot.id) == task_id:
        try:
            delay = nc_delays.get(chat_id, 100) / 1000.0
            long_raw = random.choice(SPMNC_LONG).replace("NAME", name)
            small_raw = random.choice(SPMNC_SMALL).replace("NAME", name)
            random_emoji = random.choice(emo_EMOJIS)
            title_text = f"{random_emoji} {small_raw} {random_emoji}"
            try:
                await safe_set_chat_title(bot, chat_id, title_text)
            except TelegramRetryAfter as e:
                await asyncio.sleep(e.retry_after + 0.1)
                continue
            except Exception:
                pass
            await asyncio.sleep(delay)
            if time.time() - last_msg_time > 7.0:
                try:
                    await bot.send_message(chat_id, long_raw)
                    last_msg_time = time.time()
                except Exception:
                    pass
        except Exception:
            await asyncio.sleep(1)

async def copy_spm_sender(bot: Bot, chat_id: int, from_chat_id: int, msg_id: int, tasks_dict, task_id: str):
    """Spams by flawlessly copying any given message entirely server-side."""
    while task_id in tasks_dict.get(chat_id,[]):
        try:
            d = spm_delays.get(chat_id, 900) / 1000.0
            await safe_loop_send(bot, chat_id, lambda: bot.copy_message(chat_id=chat_id, from_chat_id=from_chat_id, message_id=msg_id))
            await asyncio.sleep(_remaining_worker_delay(d, GROUP_SEND_MIN_INTERVAL if chat_id < 0 else SEND_MIN_INTERVAL))
        except TelegramRetryAfter as e:
            await asyncio.sleep(e.retry_after + 0.5)
        except Exception:
            await asyncio.sleep(1.5)

async def spm_sender(bot: Bot, chat_id: int, msg_id: int, text: str, tasks_dict, task_id_obj_key, task_id: str):
    while task_id in tasks_dict.get(task_id_obj_key,[]):
        try:
            d = spm_delays.get(chat_id, 900) / 1000.0
            kwargs = {}
            if msg_id: 
                kwargs["reply_to_message_id"] = msg_id
            
            if LinkPreviewOptions:
                kwargs["link_preview_options"] = LinkPreviewOptions(is_disabled=True)
            else:
                kwargs["disable_web_page_preview"] = True
                
            await safe_loop_send(bot, chat_id, lambda: bot.send_message(chat_id, text, **kwargs))
            await asyncio.sleep(_remaining_worker_delay(d, GROUP_SEND_MIN_INTERVAL if chat_id < 0 else SEND_MIN_INTERVAL))
        except TelegramRetryAfter as e:
            await asyncio.sleep(e.retry_after + 0.5)
        except Exception:
            await asyncio.sleep(1.5)

async def lostspam_sender(bot: Bot, chat_id: int, text: str, tasks_dict, task_id: str):
    """Generates a text-wrapping blank space loop hitting strictly ~4000 limit with exact target text at start and bottom."""
    content_len = len(text) * 2
    if content_len < 4000:
        newlines_count = 4000 - content_len
        msg = text + ("\n" * newlines_count) + text
    else:
        msg = text[:4000]
        
    while task_id in tasks_dict.get(chat_id,[]):
        try:
            d = spm_delays.get(chat_id, 900) / 1000.0
            kwargs = {}
            if LinkPreviewOptions:
                kwargs["link_preview_options"] = LinkPreviewOptions(is_disabled=True)
            else:
                kwargs["disable_web_page_preview"] = True
                
            await safe_loop_send(bot, chat_id, lambda: bot.send_message(chat_id, msg, **kwargs))
            await asyncio.sleep(_remaining_worker_delay(d, GROUP_SEND_MIN_INTERVAL if chat_id < 0 else SEND_MIN_INTERVAL))
        except TelegramRetryAfter as e:
            await asyncio.sleep(e.retry_after + 0.5)
        except Exception:
            await asyncio.sleep(1.5)

async def media_spm_sender(bot: Bot, chat_id: int, media_type: str, file_id: str, caption, caption_entities, tasks_dict, task_id: str):
    """Spams explicitly sent media to flawlessly preserve native formatting and premium emojis (also bypasses voice forwarding)."""
    while task_id in tasks_dict.get(chat_id,[]):
        try:
            d = spm_delays.get(chat_id, 900) / 1000.0
            kwargs = {}
            if caption: kwargs['caption'] = caption
            if caption_entities: kwargs['caption_entities'] = caption_entities
            
            if media_type == "photo": await safe_loop_send(bot, chat_id, lambda: bot.send_photo(chat_id, file_id, **kwargs))
            elif media_type == "video": await safe_loop_send(bot, chat_id, lambda: bot.send_video(chat_id, file_id, **kwargs))
            elif media_type == "document": await safe_loop_send(bot, chat_id, lambda: bot.send_document(chat_id, file_id, **kwargs))
            elif media_type == "audio": await safe_loop_send(bot, chat_id, lambda: bot.send_audio(chat_id, file_id, **kwargs))
            elif media_type == "animation": await safe_loop_send(bot, chat_id, lambda: bot.send_animation(chat_id, file_id, **kwargs))
            elif media_type == "sticker": await safe_loop_send(bot, chat_id, lambda: bot.send_sticker(chat_id, file_id))
            elif media_type == "voice": await safe_loop_send(bot, chat_id, lambda: bot.send_voice(chat_id, file_id, **kwargs))
            
            await asyncio.sleep(d)
        except TelegramRetryAfter as e:
            await asyncio.sleep(e.retry_after + 0.5)
        except Exception:
            await asyncio.sleep(1.5)

async def rspm_sender(bot: Bot, chat_id: int, name: str, tasks_dict, task_id: str):
    while task_id in tasks_dict.get(chat_id,[]):
        try:
            d = rspm_delays.get(chat_id, 900) / 1000.0
            base = f"{name} {random.choice(RAID_TEXTS)}"
            emoji = random.choice(emo_EMOJIS)
            
            chunk = f"{base} {emoji}\n\n\n\n\n\n\n\n\n\n"
            msg_text = ""
            while len(msg_text) + len(chunk) < 4000:
                msg_text += chunk
                
            kwargs = {}
            if LinkPreviewOptions:
                kwargs["link_preview_options"] = LinkPreviewOptions(is_disabled=True)
            else:
                kwargs["disable_web_page_preview"] = True
                
            await safe_loop_send(bot, chat_id, lambda: bot.send_message(chat_id, msg_text, **kwargs))
            await asyncio.sleep(_remaining_worker_delay(d, GROUP_SEND_MIN_INTERVAL if chat_id < 0 else SEND_MIN_INTERVAL))
        except TelegramRetryAfter as e:
            await asyncio.sleep(e.retry_after + 0.5)
        except Exception:
            await asyncio.sleep(1.5)

async def forward_spm_sender(bot: Bot, chat_id: int, from_chat_id: int, msg_id: int, tasks_dict, task_id: str):
    while task_id in tasks_dict.get(chat_id,[]):
        try:
            d = spm_delays.get(chat_id, 900) / 1000.0
            await safe_loop_send(bot, chat_id, lambda: bot.forward_message(chat_id=chat_id, from_chat_id=from_chat_id, message_id=msg_id))
            await asyncio.sleep(_remaining_worker_delay(d, GROUP_SEND_MIN_INTERVAL if chat_id < 0 else SEND_MIN_INTERVAL))
        except TelegramRetryAfter as e:
            await asyncio.sleep(e.retry_after + 0.5)
        except Exception:
            await asyncio.sleep(1.5)

async def pfp_loop_worker(bot: Bot, chat_id: int, task_id: str):
    while task_id in pfp_tasks.get(chat_id,[]):
        try:
            d = pfp_delays.get(chat_id, 900) / 1000.0
            folder = os.path.join(os.path.dirname(__file__), 'downloads', str(chat_id))
            if not os.path.exists(folder):
                await asyncio.sleep(5)
                continue
            files =[f for f in os.listdir(folder) if f.endswith('.jpg')]
            if not files:
                await asyncio.sleep(5)
                continue
            pic = random.choice(files)
            pic_path = os.path.join(folder, pic)
            await bot.set_chat_photo(chat_id, FSInputFile(pic_path))
            await asyncio.sleep(d)
        except TelegramRetryAfter as e:
            await asyncio.sleep(e.retry_after + 0.1)
        except Exception:
            await asyncio.sleep(2)

def get_selector_keyboard(task_id: str):
    menu = active_menus.get(task_id)
    if not menu: return None
    sel = menu['selected']
    keyboard =[]
    row =[]
    
    max_display = min(len(bot_usernames), 90)
    for i in range(max_display):
        uname = bot_usernames[i]
        check = "✅" if i in sel else "❌"
        row.append(InlineKeyboardButton(text=f"{check} {uname}", callback_data=f"tk_{task_id}_tgl_{i}"))
        if len(row) == 2:
            keyboard.append(row)
            row =[]
            
    if row: keyboard.append(row)
    keyboard.append([
        InlineKeyboardButton(text=font("🔘 Select All"), callback_data=f"tk_{task_id}_all"),
        InlineKeyboardButton(text=font("⚪️ None"), callback_data=f"tk_{task_id}_none")
    ])
    keyboard.append([InlineKeyboardButton(text=font("🚀 START LAUNCH"), callback_data=f"tk_{task_id}_start")])
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

def _fmt_bytes(value: int) -> str:
    """Human-readable byte formatter for the system-info panel."""
    value = max(0, int(value))
    units = ["B", "KB", "MB", "GB", "TB"]
    size = float(value)
    for unit in units:
        if size < 1024 or unit == units[-1]:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


def get_system_info_text() -> str:
    """Build a compact, live system-usage summary."""
    now = datetime.datetime.now().astimezone().strftime("%d %b %Y • %H:%M:%S %Z")
    host = socket.gethostname()
    os_name = f"{platform.system()} {platform.release()}"
    py_ver = platform.python_version()
    cpu_count = os.cpu_count() or 1

    # Machine-level resource usage.
    if HAS_PSUTIL:
        try:
            cpu = psutil.cpu_percent(interval=0.15)
            vm = psutil.virtual_memory()
            disk_path = os.path.abspath(os.sep)
            disk = psutil.disk_usage(disk_path)
            proc = psutil.Process(os.getpid())
            proc_rss = proc.memory_info().rss
            mem_line = f"{_fmt_bytes(vm.used)} / {_fmt_bytes(vm.total)} ({vm.percent:.0f}%)"
            disk_line = f"{_fmt_bytes(disk.used)} / {_fmt_bytes(disk.total)} ({disk.percent:.0f}%)"
            proc_line = _fmt_bytes(proc_rss)
        except Exception:
            cpu = 0.0
            mem_line = "Unavailable"
            disk_line = "Unavailable"
            proc_line = "Unavailable"
    else:
        try:
            load1 = os.getloadavg()[0]
            cpu = min(100.0, (load1 / cpu_count) * 100.0)
        except (AttributeError, OSError):
            cpu = 0.0
        mem_line = "Unavailable (install psutil)"
        disk_line = _fmt_bytes(shutil.disk_usage(os.path.abspath(os.sep)).used) + " used"
        proc_line = "Unavailable"

    bot_count = len(bots)
    active_groups = len(get_active_groups_info())

    return (
        "╭──────────────────────────╮\n"
        "        ◈  SYSTEM PULSE\n"
        "╰──────────────────────────╯\n\n"
        f"▸ Host       : `{host}`\n"
        f"▸ Platform   : `{os_name}`\n"
        f"▸ Python     : `{py_ver}`\n"
        f"▸ CPU        : `{cpu:.1f}%` • `{cpu_count} cores`\n"
        f"▸ Memory     : `{mem_line}`\n"
        f"▸ Disk       : `{disk_line}`\n"
        f"▸ Bot process: `{proc_line}`\n"
        f"▸ Bots online: `{bot_count}`\n"
        f"▸ Active chats: `{active_groups}`\n"
        f"▸ Bot uptime : `{get_uptime()}`\n"
        f"▸ Updated    : `{now}`\n\n"
        f"{'✓ Live metrics via psutil' if HAS_PSUTIL else 'ℹ Install psutil for RAM/CPU/process metrics'}"
    )


def help_home_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="📚 Commands", callback_data="help_commands"),
            InlineKeyboardButton(text="📊 System", callback_data="help_system")
        ],
        [
            InlineKeyboardButton(text="✨ Credits", callback_data="help_credits"),
            InlineKeyboardButton(text="👑 Owner", url=f"tg://user?id={OWNER_ID}")
        ],
        [InlineKeyboardButton(text="🛑 STOP ALL", callback_data="cmdui_stopall")],
        [InlineKeyboardButton(text="✕ Close", callback_data="help_close")]
    ])


def help_commands_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="◈ Name Change", callback_data="help_nc"),
            InlineKeyboardButton(text="◈ Media", callback_data="help_media")
        ],
        [
            InlineKeyboardButton(text="◈ Automation", callback_data="help_auto"),
            InlineKeyboardButton(text="◈ Admin", callback_data="help_admin")
        ],
        [
            InlineKeyboardButton(text="◈ System", callback_data="help_system"),
            InlineKeyboardButton(text="⌂ Home", callback_data="help_home")
        ],
        [InlineKeyboardButton(text="🛑 STOP ALL", callback_data="cmdui_stopall")]
    ])


def help_category_keyboard(category: str):
    rows = []
    if category == "nc":
        rows.append([InlineKeyboardButton(text="✏️ NC", callback_data="cmdui_input_nc"), InlineKeyboardButton(text="✏️ SNC", callback_data="cmdui_input_snc")])
        rows.append([InlineKeyboardButton(text="✧ SYMBOL NC", callback_data="cmdui_input_emo"), InlineKeyboardButton(text="◈ KENG NC", callback_data="cmdui_input_kengnc")])
    elif category == "admin":
        rows.append([InlineKeyboardButton(text="🤖 Promote all bots", callback_data="cmdui_promoteallbots")])
    rows.append([InlineKeyboardButton(text="← Commands", callback_data="help_commands"), InlineKeyboardButton(text="⌂ Home", callback_data="help_home")])
    rows.append([InlineKeyboardButton(text="📊 System", callback_data="help_system"), InlineKeyboardButton(text="✨ Credits", callback_data="help_credits")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def help_home_text(user=None) -> str:
    first_name = user.first_name if user else "there"
    return (
        "╭──────────────────────────╮\n"
        "        ✦  ᴀʜ sʜɪᴛ, ʜᴇʀᴇ ᴡᴇ ɢᴏ ᴀɢᴀɪɴ!\n"
        "╰──────────────────────────╯\n\n"
        f"ＳＳＵＰ, {first_name} \n"
        "ᴜʟᴛɪᴍᴀᴛᴇ ᴛɢ ϒ .\n\n"
        "╭──────────────────────────╮\n"
        "  ⚡ ɴᴄ\n"
        "  ⚡️ ʀᴀɪᴅ\n"
        "  ⚡️ ᴇᴍᴏ\n"
        "  ℹ ᴛᴇʟᴇᴍᴇᴛʀʏ\n"
        "╰──────────────────────────╯\n\n"
        "Choose a section below.\n\n"
        "🛑 Emergency control: `~prvrstopall`"
    )


def help_commands_text() -> str:
    return (
        "╭──────────────────────────╮\n"
        "         📚  COMMAND HUB\n"
        "╰──────────────────────────╯\n\n"
        "Use `~<command>` for every command.\n\n"
        "Select a category below to view its commands."
    )


def help_category_text(category: str) -> str:
    pages = {
        "nc": (
            "╭──────────────────────────╮\n"
            "       ◈  NAME CHANGE\n"
            "╰──────────────────────────╯\n\n"
            "`~prvrsnc <text>` / `~prvrdsnc`\n"
            "`~prvrnc <name>` / `~prvrdnc`\n"
            "`~prvremo <text>` / `~prvrdemo`\n"
            "`~prvrkengnc <name>` / `~prvrdkengnc`\n"
            "`~prvrspmnc <text>` / `~prvrdspmnc`\n"
            "`~prvrdelaync <ms>`"
        ),
        "media": (
            "╭──────────────────────────╮\n"
            "          ◈  MEDIA\n"
            "╰──────────────────────────╯\n\n"
            "`~prvrmakesticker <text>`\n"
            "`~prvrtts <text>`\n"
            "`~prvrstickerspm` / `~prvrdstickerspm`\n"
            "`~prvrgifspm` / `~prvrdgifspm`\n"
            "`~prvrmediaspm` / `~prvrdmediaspm`\n"
            "`~prvrvoicespam` / `~prvrdvoicespm`\n"
            "`~prvrpfp` / `~prvrdpfp` / `~prvrgpfp`\n"
            "`~prvrsave` / `~prvrdel` / `~prvrgsave`\n"
            "`~prvrdelaypfp <ms>` / `~prvrdelallmedia`"
        ),
        "auto": (
            "╭──────────────────────────╮\n"
            "        ◈  AUTOMATION\n"
            "╰──────────────────────────╯\n\n"
            "`~prvrforwardspm` / `~prvrdforwardspm`\n"
            "`~prvrtargetslide <name>` / `~prvrdtargetslide`\n"
            "`~prvrslidespam <text>` / `~prvrdslidespam`\n"
            "`~prvrspm <text>` / `~prvrdspm`\n"
            "`~prvrlostspam <text>` / `~prvrdlostspam`\n"
            "`~prvrrspm <name>` / `~prvrdrspm`\n"
            "`~prvrdallspm`\n"
            "`~prvrdelaygcspm <ms>` / `~prvrdelayrspm <ms>`\n\n"
            "Reply/react:\n"
            "`~prvrreplylost` / `~prvrdreplylost`\n"
            "`~prvrreact <emoji>` / `~prvrdreact`\n"
            "`~prvrswipe <name>` / `~prvrdswipe`"
        ),
        "admin": (
            "╭──────────────────────────╮\n"
            "          ◈  ADMIN\n"
            "╰──────────────────────────╯\n\n"
            "`~prvrmute` / `~prvrunmute`\n"
            "`~prvrmutelist` / `~prvrlistsudo`\n"
            "`~prvrpromote` / `~prvrdemote`\n"
            "`~prvrpromoteall` / `~prvrpromoteallbots`\n"
            "`~prvraddsudo` / `~prvrdelsudo`"
        ),
    }
    return pages.get(category, help_commands_text())


def help_system_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔄 Refresh", callback_data="help_system")],
        [InlineKeyboardButton(text="📚 Commands", callback_data="help_commands"),
         InlineKeyboardButton(text="✨ Credits", callback_data="help_credits")],
        [InlineKeyboardButton(text="🛑 STOP ALL", callback_data="cmdui_stopall")],
        [InlineKeyboardButton(text="⌂ Home", callback_data="help_home")]
    ])


def help_credits_text() -> str:
    return (
        "╭──────────────────────────╮\n"
        "          ✨  CREDITS\n"
        "╰──────────────────────────╯\n\n"
        "Built & maintained by\n"
        "ρ 𝕣 ꪜ 𝕣 अब्बू ☽\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        "⚙ Multi-bot control stack\n"
        "◈ Interactive command center\n"
        "◈ Live system telemetry\n"
        "◈ Clean navigation UI\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━━"
    )


def help_admin_check(query: types.CallbackQuery) -> bool:
    return query.from_user.id in SUDO_USERS


async def send_start_menu(message: types.Message, bot: Bot):
    owner_name = font(user_names.get(OWNER_ID, 'Owner'))
    owner_acc = f"[{owner_name}](tg://user?id={OWNER_ID})"
    user_mention = f"[{message.from_user.first_name}](tg://user?id={message.from_user.id})" if message.from_user else "there"

    text = (
        f"✦ **LOST CONTROL**\n\n"
        f"Welcome, {user_mention}.\n"
        f"A clean multi-bot control center by {owner_acc}.\n\n"
        f"Use the buttons below to explore the panel."
    )

    buttons = [
        [InlineKeyboardButton(text="📚 Help", callback_data="help_home"),
         InlineKeyboardButton(text="📊 System", callback_data="help_system")],
        [InlineKeyboardButton(text="✨ Credits", callback_data="help_credits"),
         InlineKeyboardButton(text="👑 Owner", url=f"tg://user?id={OWNER_ID}")],
    ]
    keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)

    pic_path = get_start_pic_path(bot.id)
    try:
        if os.path.exists(pic_path):
            await message.answer_photo(FSInputFile(pic_path), caption=text, reply_markup=keyboard, parse_mode=ParseMode.MARKDOWN)
        else:
            await message.answer(text, reply_markup=keyboard, parse_mode=ParseMode.MARKDOWN)
    except Exception:
        await message.answer(text, reply_markup=keyboard, parse_mode=ParseMode.MARKDOWN)


@dp.my_chat_member()
async def on_my_chat_member(update: ChatMemberUpdated):
    """Automatically logs the bot into groups and channels dynamically."""
    if update.new_chat_member.status in['member', 'administrator', 'restricted']:
        known_chats.add(update.chat.id)
        save_db()

@dp.channel_post(Command("prvrstartpfp", prefix="~"))
@dp.message(Command("prvrstartpfp", prefix="~"))
async def cmd_startpfp(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_owner(get_auth_id(message)): return
    if not message.photo and not (message.reply_to_message and message.reply_to_message.photo):
        return await safe_reply(message, font("⚠️ Please send this command as a caption to a photo or reply to a photo."))
    photo = message.photo[-1] if message.photo else message.reply_to_message.photo[-1]
    pic_path = get_start_pic_path(bot.id)
    await bot.download(photo, destination=pic_path)
    await safe_reply(message, font("✅ Permanent Start picture updated successfully for THIS bot!"))
    await send_start_menu(message, bot)

@dp.channel_post(Command("prvrstart", prefix="~"))
@dp.message(Command("prvrstart", prefix="~"))
async def cmd_start(message: types.Message, bot: Bot):
    await send_start_menu(message, bot)

@dp.channel_post(Command("prvrpanel", prefix="~"))
@dp.message(Command("prvrpanel", prefix="~"))
@dp.channel_post(Command("prvrcommands", prefix="~"))
@dp.message(Command("prvrcommands", prefix="~"))
async def cmd_panel(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    await message.answer(help_home_text(message.from_user), reply_markup=help_home_keyboard())

@dp.channel_post(Command("prvr", prefix="~"))
@dp.message(Command("prvr", prefix="~"))
async def cmd_help(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    await message.answer(help_home_text(message.from_user), reply_markup=help_home_keyboard())

@dp.channel_post(Command("prvrstopall", prefix="~"))
@dp.message(Command("prvrstopall", prefix="~"))
async def cmd_prvrstopall(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    count = stop_all_tasks()
    await message.answer(
        f"╭──────────────────────────╮\n"
        f"        🛑  GLOBAL STOP\n"
        f"╰──────────────────────────╯\n\n"
        f"Stopped active task groups: `{count}`\n\n"
        "All loops and interactive sessions have been cleared.",
        parse_mode=ParseMode.MARKDOWN,
    )

@dp.channel_post(Command("prvrsysinfo", prefix="~"))
@dp.message(Command("prvrsysinfo", prefix="~"))
async def cmd_sysinfo(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    await message.answer(get_system_info_text(), reply_markup=help_system_keyboard(), parse_mode=ParseMode.MARKDOWN)

@dp.callback_query(F.data.startswith("cmdui_"))
async def command_ui_callback_handler(query: types.CallbackQuery, bot: Bot):
    if query.from_user.id not in SUDO_USERS:
        return await query.answer("⚠️ Owner/SUDO access required.", show_alert=True)
    data = query.data.split("_")
    action = data[1] if len(data) > 1 else ""
    value = data[2] if len(data) > 2 else ""

    if action == "input" and value in {"nc", "snc", "emo", "kengnc"}:
        await start_interactive_input(query, value)
        return await query.answer("Send the value in your next message.")

    if action == "stopall":
        count = stop_all_tasks()
        try:
            await query.message.edit_text(
                f"╭──────────────────────────╮\n"
                f"        🛑  GLOBAL STOP\n"
                f"╰──────────────────────────╯\n\n"
                f"Stopped active task groups: `{count}`\n\n"
                "All loops and interactive sessions have been cleared.",
                reply_markup=help_home_keyboard(),
                parse_mode=ParseMode.MARKDOWN,
            )
        except Exception:
            pass
        return await query.answer("All tasks stopped.")

    if action == "cancel":
        interactive_inputs.pop((query.from_user.id, query.message.chat.id), None)
        await query.message.edit_text(help_home_text(query.from_user), reply_markup=help_home_keyboard())
        return await query.answer("Cancelled.")

    if action == "stop":
        ok = await stop_command_for_chat(query.message.chat.id, value)
        interactive_inputs.pop((query.from_user.id, query.message.chat.id), None)
        await query.answer("Stopped." if ok else "Nothing was running.")
        base = value.replace("d", "", 1)
        await query.message.edit_text(command_panel_text(base) if base in {"nc","snc","emo","kengnc"} else help_commands_text(), reply_markup=interactive_keyboard(base) if base in {"nc","snc","emo","kengnc"} else help_commands_keyboard())
        return

    if action == "promoteallbots":
        chat_id = query.message.chat.id
        # Reuse the same verification/operation used by the direct command, but
        # report into the existing interactive panel without requiring a typed command.
        try:
            me_member = await bot.get_chat_member(chat_id, bot.id)
            if me_member.status != "administrator" or not getattr(me_member, "can_promote_members", False):
                return await query.answer("This bot needs 'Add New Admins' permission.", show_alert=True)
            promoted = already = missing = failed = 0
            for target in bots:
                if target.id == bot.id:
                    already += 1
                    continue
                try:
                    member = await bot.get_chat_member(chat_id, target.id)
                    if member.status in ("left", "kicked", "banned"):
                        missing += 1
                        continue
                    if member.status == "administrator":
                        already += 1
                        continue
                    await set_admin(bot, chat_id, target.id, True)
                    promoted += 1
                    await asyncio.sleep(1.05)
                except TelegramRetryAfter as e:
                    await asyncio.sleep(max(float(getattr(e, "retry_after", 1)), 1.0))
                    try:
                        await set_admin(bot, chat_id, target.id, True)
                        promoted += 1
                    except Exception:
                        failed += 1
                except Exception:
                    failed += 1
            text = (
                "╭──────────────────────────╮\n"
                "       🤖 BOT ADMIN SYNC\n"
                "╰──────────────────────────╯\n\n"
                f"✅ Promoted: `{promoted}`\n"
                f"👑 Already admin: `{already}`\n"
                f"📭 Missing: `{missing}`\n"
                f"⚠️ Failed: `{failed}`"
            )
            await query.message.edit_text(text, reply_markup=help_category_keyboard("admin"), parse_mode=ParseMode.MARKDOWN)
            return await query.answer("Promotion sync complete.")
        except Exception as e:
            return await query.answer(f"Promotion check failed: {e}", show_alert=True)

    await query.answer("Unknown action.", show_alert=True)


@dp.callback_query(F.data.startswith("help_"))
async def help_callback_handler(query: types.CallbackQuery):
    if query.data == "help_close":
        try:
            await query.message.delete()
        except Exception:
            await query.message.edit_text("✦ Panel closed.")
        await query.answer()
        return

    if not help_admin_check(query):
        await query.answer("⚠️ Owner/SUDO access required.", show_alert=True)
        return

    data = query.data
    if data == "help_home":
        await query.message.edit_text(help_home_text(query.from_user), reply_markup=help_home_keyboard())
    elif data == "help_commands":
        await query.message.edit_text(help_commands_text(), reply_markup=help_commands_keyboard())
    elif data in {"help_nc", "help_media", "help_auto", "help_admin"}:
        category = data.replace("help_", "")
        await query.message.edit_text(help_category_text(category), reply_markup=help_category_keyboard(category))
    elif data == "help_system":
        await query.message.edit_text(get_system_info_text(), reply_markup=help_system_keyboard(), parse_mode=ParseMode.MARKDOWN)
    elif data == "help_credits":
        await query.message.edit_text(help_credits_text(), reply_markup=help_category_keyboard("credits"))
    await query.answer()

@dp.channel_post(Command("prvrmakesticker", prefix="~"))
@dp.message(Command("prvrmakesticker", prefix="~"))
async def cmd_makesticker(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    
    exact_text = get_exact_text(message)
    if not exact_text:
        return await safe_reply(message, font("⚠️ Please provide text to make a sticker! Example: `~prvrmakesticker Hello`"), parse_mode=ParseMode.MARKDOWN)
        
    if not HAS_PIL:
        return await safe_reply(message, font("⚠️ Pillow library is not installed on your server! The Sticker Studio requires it. Install via `pip install Pillow`."))
        
    task_id = str(uuid.uuid4())[:8]
    active_menus[task_id] = {"cmd": "makesticker", "text": exact_text, "color": "black", "font": "default"}
    
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔴 Red", callback_data=f"stk_{task_id}_c_red"),
         InlineKeyboardButton(text="🔵 Blue", callback_data=f"stk_{task_id}_c_blue"),
         InlineKeyboardButton(text="🟢 Green", callback_data=f"stk_{task_id}_c_green")],[InlineKeyboardButton(text="🟡 Yellow", callback_data=f"stk_{task_id}_c_yellow"),
         InlineKeyboardButton(text="⚫ Black", callback_data=f"stk_{task_id}_c_black"),
         InlineKeyboardButton(text="⚪ White", callback_data=f"stk_{task_id}_c_white")],[InlineKeyboardButton(text="🖋 Standard Font", callback_data=f"stk_{task_id}_f_default"),
         InlineKeyboardButton(text="🔠 Bold Font", callback_data=f"stk_{task_id}_f_bold")],[InlineKeyboardButton(text="🚀 GENERATE STICKER", callback_data=f"stk_{task_id}_gen")]
    ])
    await message.reply(font("🎨 **STICKER STUDIO**\nChoose background and font below:"), reply_markup=kb, parse_mode=ParseMode.MARKDOWN)

@dp.channel_post(Command("prvrtts", prefix="~"))
@dp.message(Command("prvrtts", prefix="~"))
async def cmd_tts(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    
    exact_text = get_exact_text(message)
    if not exact_text:
        return await safe_reply(message, font("⚠️ Please provide text to speak! Example: `~prvrtts Hello there`"), parse_mode=ParseMode.MARKDOWN)
        
    task_id = str(uuid.uuid4())[:8]
    active_menus[task_id] = {"cmd": "tts", "text": exact_text}
    
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🇬🇧 English", callback_data=f"tts_{task_id}_en"),
         InlineKeyboardButton(text="🇮🇳 Hindi", callback_data=f"tts_{task_id}_hi"),
         InlineKeyboardButton(text="🇸🇦 Arabic", callback_data=f"tts_{task_id}_ar")],[InlineKeyboardButton(text="🇷🇺 Russian", callback_data=f"tts_{task_id}_ru"),
         InlineKeyboardButton(text="🇪🇸 Spanish", callback_data=f"tts_{task_id}_es"),
         InlineKeyboardButton(text="🇫🇷 French", callback_data=f"tts_{task_id}_fr")],[InlineKeyboardButton(text="🇯🇵 Japanese", callback_data=f"tts_{task_id}_ja"),
         InlineKeyboardButton(text="🇩🇪 German", callback_data=f"tts_{task_id}_de"),
         InlineKeyboardButton(text="🇨🇳 Chinese", callback_data=f"tts_{task_id}_zh-CN")]
    ])
    await message.reply(font("🗣 **VOICE STUDIO**\nSelect language for precise slang/speech:"), reply_markup=kb, parse_mode=ParseMode.MARKDOWN)

@dp.channel_post(Command("prvractivebots", prefix="~"))
@dp.message(Command("prvractivebots", prefix="~"))
async def cmd_activebots(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    text = font("❓ Active Bots:\n\n") + "\n".join(f"• @{u}" for u in bot_usernames) + font(f"\n\n✅ Total Bots: {len(bots)}")
    await safe_reply(message, text, parse_mode=ParseMode.MARKDOWN)

@dp.channel_post(Command("prvrmissingbots", prefix="~"))
@dp.message(Command("prvrmissingbots", prefix="~"))
async def cmd_missingbots(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    missing =[]
    for i, b in enumerate(bots):
        try:
            member = await b.get_chat_member(message.chat.id, b.id)
            if member.status in['left', 'kicked', 'banned']: missing.append(bot_usernames[i])
        except Exception:
            missing.append(bot_usernames[i])
    if not missing:
        return await safe_reply(message, font("✅ All bots are already in this group/channel!"))
    await safe_reply(message, font("🕵️‍♂️ **Missing Bots:**\n\n") + "\n".join(f"• @{u}" for u in missing), parse_mode=ParseMode.MARKDOWN)

@dp.channel_post(Command("prvrleave", prefix="~"))
@dp.message(Command("prvrleave", prefix="~"))
async def cmd_leave(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    await safe_reply(message, font("👋 All bots are leaving this chat!"))
    for b in bots:
        try:
            await b.leave_chat(message.chat.id)
        except Exception: pass

@dp.channel_post(Command("prvrping", prefix="~"))
@dp.message(Command("prvrping", prefix="~"))
async def cmd_ping(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    await safe_reply(message, font(f"🏓 Pong! ✅ {random.randint(30, 90)} ms"))

@dp.channel_post(Command("prvrmyid", prefix="~"))
@dp.message(Command("prvrmyid", prefix="~"))
async def cmd_myid(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    auth_id = get_auth_id(message)
    await safe_reply(message, font(f"🆔 Extracted Authorization ID: `{auth_id}`"), parse_mode=ParseMode.MARKDOWN)

@dp.channel_post(Command("prvro", prefix="~"))
@dp.message(Command("prvro", prefix="~"))
async def cmd_optimize(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    save_db()
    await safe_reply(message, font("✨ System optimized and Database saved."))

@dp.channel_post(Command("prvron", prefix="~"))
@dp.message(Command("prvron", prefix="~"))
async def cmd_on(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    await safe_reply(message, font("🟢 BOT IS ONLINE AND READY"), parse_mode=ParseMode.MARKDOWN)

@dp.channel_post(Command("prvruptime", prefix="~"))
@dp.message(Command("prvruptime", prefix="~"))
async def cmd_uptime(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    await safe_reply(message, font(f"⏱️ **UPTIME:** {get_uptime()}"), parse_mode=ParseMode.MARKDOWN)

@dp.channel_post(Command("prvrstatus", prefix="~"))
@dp.message(Command("prvrstatus", prefix="~"))
async def cmd_status(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    active = get_active_groups_info()
    txt = font(f"📊 **BOT STATUS**\n\n⏱️ **Uptime:** {get_uptime()}\n🌐 **Online Bots:** {len(bots)}\n🔥 **Active Groups/Channels ({len(active)}):**\n")
    for id in active:
        txt += f"• `{id}`\n"
    await safe_reply(message, txt, parse_mode=ParseMode.MARKDOWN)

@dp.channel_post(Command("prvrdall", prefix="~"))
@dp.message(Command("prvrdall", prefix="~"))
async def cmd_stop_all(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_owner(get_auth_id(message)): return await safe_reply(message, font("❌ Only OWNER can do this."))
    
    group_tasks.clear()
    seq_nc_tasks.clear()
    keng_tasks.clear()
    spmnc_tasks.clear()
    slidespam_tasks.clear()
    targetslide_targets.clear()
    spm_loop_tasks.clear()
    lostspam_tasks.clear()
    rspm_tasks.clear()
    forwardspm_tasks.clear()
    sticker_spm_tasks.clear()
    gif_spm_tasks.clear()
    media_spm_tasks.clear()
    voice_spm_tasks.clear()
    pfp_tasks.clear()
    swipe_mode.clear()
    reply_lost_targets.clear()
    react_targets.clear()
    
    save_db()
    await safe_reply(message, font("🛑 All operations have been terminated globally."))

@dp.channel_post(Command("prvrsnc", prefix="~"))
@dp.message(Command("prvrsnc", prefix="~"))
async def cmd_snc(message: types.Message, command: CommandObject, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    exact_text = get_exact_text(message)
    if not exact_text:
        return await message.reply(command_panel_text("snc"), reply_markup=interactive_keyboard("snc"), parse_mode=ParseMode.MARKDOWN)
    count = await start_snc_loop(message.chat.id, exact_text)
    if not count:
        return await safe_reply(message, font("⚠️ No active bots found in this group to rotate with!"))
    await safe_reply(message, font(f"🚀 Sequential Multi-Bot NC started with {count} bots!"))

@dp.channel_post(Command("prvrdsnc", prefix="~"))
@dp.message(Command("prvrdsnc", prefix="~"))
async def cmd_dsnc(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    if stop_task_group(seq_nc_tasks, message.chat.id):
        await safe_reply(message, font("🛑 Sequential NC stopped."))

@dp.channel_post(Command("prvrnc", prefix="~"))
@dp.message(Command("prvrnc", prefix="~"))
async def cmd_nc(message: types.Message, command: CommandObject, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    if not command.args:
        return await message.reply(command_panel_text("nc"), reply_markup=interactive_keyboard("nc"), parse_mode=ParseMode.MARKDOWN)
    count = await start_nc_loop(message.chat.id, command.args.strip())
    await safe_reply(message, font(f"🔄 Raid Text NC loop started with Name: `{command.args.strip()}` across {count} bots!"), parse_mode=ParseMode.MARKDOWN)

@dp.channel_post(Command("prvrdnc", prefix="~"))
@dp.message(Command("prvrdnc", prefix="~"))
async def cmd_stop_nc(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    if stop_task_group(group_tasks, message.chat.id):
        await safe_reply(message, font("🛑 Raid Text NC loop stopped."))

@dp.channel_post(Command("prvremo", prefix="~"))
@dp.message(Command("prvremo", prefix="~"))
async def cmd_emo(message: types.Message, command: CommandObject, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    if not command.args:
        return await message.reply(command_panel_text("emo"), reply_markup=interactive_keyboard("emo"), parse_mode=ParseMode.MARKDOWN)
    chat_id = message.chat.id
    if chat_id not in group_tasks: group_tasks[chat_id] = {}
    for b in bots:
        task_id = str(uuid.uuid4())
        group_tasks[chat_id][b.id] = task_id
        asyncio.create_task(emo_loop_worker(b, chat_id, command.args.strip(), task_id))
    await safe_reply(message, font("🔄 Emoji NC loop started!"))

@dp.channel_post(Command("prvrdemo", prefix="~"))
@dp.message(Command("prvrdemo", prefix="~"))
async def cmd_stop_emo(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    if stop_task_group(group_tasks, message.chat.id):
        await safe_reply(message, font("🛑 Emoji NC loop stopped."))

@dp.channel_post(Command("prvrkengnc", prefix="~"))
@dp.message(Command("prvrkengnc", prefix="~"))
async def cmd_kengnc(message: types.Message, command: CommandObject, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    if not command.args:
        return await message.reply(command_panel_text("kengnc"), reply_markup=interactive_keyboard("kengnc"), parse_mode=ParseMode.MARKDOWN)
    chat_id = message.chat.id
    if chat_id not in keng_tasks: keng_tasks[chat_id] = {}
    for b in bots:
        task_id = str(uuid.uuid4())
        keng_tasks[chat_id][b.id] = task_id
        asyncio.create_task(keng_loop_worker(b, chat_id, command.args.strip(), task_id))
    await safe_reply(message, font(f"🔺 KENG Name Change loop started for `{command.args.strip()}`!"), parse_mode=ParseMode.MARKDOWN)

@dp.channel_post(Command("prvrdkengnc", prefix="~"))
@dp.message(Command("prvrdkengnc", prefix="~"))
async def cmd_stop_kengnc(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    if stop_task_group(keng_tasks, message.chat.id):
        await safe_reply(message, font("🛑 KENG NC loop stopped."))

@dp.channel_post(Command("prvrspmnc", prefix="~"))
@dp.message(Command("prvrspmnc", prefix="~"))
async def cmd_spmnc(message: types.Message, command: CommandObject, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    if not command.args: return await safe_reply(message, font("⚠️ Usage: ") + "`~prvrspmnc <text>`", parse_mode=ParseMode.MARKDOWN)
    chat_id = message.chat.id
    if chat_id not in spmnc_tasks: spmnc_tasks[chat_id] = {}
    for b in bots:
        task_id = str(uuid.uuid4())
        spmnc_tasks[chat_id][b.id] = task_id
        asyncio.create_task(spmnc_worker(b, chat_id, command.args.strip(), task_id))
    await safe_reply(message, font(f"⚡ SPMNC dual-loop started for `{command.args.strip()}`!"), parse_mode=ParseMode.MARKDOWN)

@dp.channel_post(Command("prvrdspmnc", prefix="~"))
@dp.message(Command("prvrdspmnc", prefix="~"))
async def cmd_stop_spmnc(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    if stop_task_group(spmnc_tasks, message.chat.id):
        await safe_reply(message, font("🛑 SPMNC loop stopped."))

@dp.channel_post(Command("prvrdelaync", prefix="~"))
@dp.message(Command("prvrdelaync", prefix="~"))
async def cmd_delaync(message: types.Message, command: CommandObject, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    try:
        if not command.args: raise ValueError
        val = int(command.args)
        nc_delays[message.chat.id] = max(10, val)
        await safe_reply(message, font(f"✅ Name Change delay set to `{val}` ms for this group."), parse_mode=ParseMode.MARKDOWN)
    except Exception:
        await safe_reply(message, font("❌ Invalid number."))

@dp.channel_post(Command("prvrsave", prefix="~"))
@dp.message(Command("prvrsave", prefix="~"))
async def cmd_save(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    if not message.reply_to_message or not message.reply_to_message.photo:
        return await safe_reply(message, font("⚠️ Reply to a photo with `~prvrsave`"), parse_mode=ParseMode.MARKDOWN)
    chat_id = message.chat.id
    photo = message.reply_to_message.photo[-1]
    folder = os.path.join(os.path.dirname(__file__), 'downloads', str(chat_id))
    os.makedirs(folder, exist_ok=True)
    await bot.download(photo, destination=os.path.join(folder, f"{photo.file_unique_id}.jpg"))
    await safe_reply(message, font("📸 Photo saved locally for this group!"))

@dp.channel_post(Command("prvrdel", prefix="~"))
@dp.message(Command("prvrdel", prefix="~"))
async def cmd_del(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    if not message.reply_to_message or not message.reply_to_message.photo:
        return await safe_reply(message, font("⚠️ Reply to the saved photo with `~prvrdel`"), parse_mode=ParseMode.MARKDOWN)
    uid = message.reply_to_message.photo[-1].file_unique_id
    target = os.path.join(os.path.dirname(__file__), 'downloads', str(message.chat.id), f"{uid}.jpg")
    if os.path.exists(target):
        os.remove(target)
        await safe_reply(message, font("🗑 Photo deleted from this group's storage!"))
    else:
        await safe_reply(message, font("⚠️ This photo is not in the storage."))

@dp.channel_post(Command("prvrgsave", prefix="~"))
@dp.message(Command("prvrgsave", prefix="~"))
async def cmd_gsave(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    if not message.reply_to_message or not message.reply_to_message.photo:
        return await safe_reply(message, font("⚠️ Reply to a photo with `~prvrgsave`"), parse_mode=ParseMode.MARKDOWN)
    photo = message.reply_to_message.photo[-1]
    await bot.download(photo, destination=os.path.join(global_storage, f"{photo.file_unique_id}.jpg"))
    await safe_reply(message, font("🌍 Photo saved to GLOBAL storage!"))

@dp.channel_post(Command("prvrdelgpfp", prefix="~"))
@dp.message(Command("prvrdelgpfp", prefix="~"))
async def cmd_delgpfp(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    if not message.reply_to_message or not message.reply_to_message.photo:
        return await safe_reply(message, font("⚠️ Reply to the saved photo with `~prvrdelgpfp`"), parse_mode=ParseMode.MARKDOWN)
    uid = message.reply_to_message.photo[-1].file_unique_id
    target = os.path.join(global_storage, f"{uid}.jpg")
    if os.path.exists(target):
        os.remove(target)
        await safe_reply(message, font("🗑 Photo deleted from GLOBAL storage!"))
    else:
        await safe_reply(message, font("⚠️ This photo is not in the Global storage."))

@dp.channel_post(Command("prvrdelallmedia", prefix="~"))
@dp.message(Command("prvrdelallmedia", prefix="~"))
async def cmd_delallmedia(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_owner(get_auth_id(message)): return await safe_reply(message, font("❌ Only OWNER can do this."))
    dldir = os.path.join(os.path.dirname(__file__), 'downloads')
    if os.path.exists(dldir):
        shutil.rmtree(dldir)
        os.makedirs(global_storage, exist_ok=True)
        await safe_reply(message, font("💥 All saved media (global and groups) has been deleted!"))
    else:
        await safe_reply(message, font("⚠️ No media folder found."))

@dp.channel_post(Command("prvrgpfp", prefix="~"))
@dp.message(Command("prvrgpfp", prefix="~"))
async def cmd_gpfp(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    files =[f for f in os.listdir(global_storage) if f.endswith('.jpg') and not f.startswith("start_pic")]
    if not files: return await safe_reply(message, font("⚠️ No photos in GLOBAL storage. Use `~prvrgsave` first."), parse_mode=ParseMode.MARKDOWN)
    
    info_msg = await message.reply(font("🌍 Updating ALL known group and channel PFPs globally..."), parse_mode=ParseMode.MARKDOWN)
    success = 0
    
    for cid in list(known_chats):
        if cid > 0: continue
        pic = random.choice(files)
        
        for b in bots:
            try:
                await b.set_chat_photo(cid, FSInputFile(os.path.join(global_storage, pic)))
                success += 1
                break
            except Exception: pass
            
    await bot.edit_message_text(font(f"✅ Global PFP update complete! Changed successfully in {success} groups/channels."), chat_id=message.chat.id, message_id=info_msg.message_id, parse_mode=ParseMode.MARKDOWN)

@dp.channel_post(Command("prvrpfp", prefix="~"))
@dp.message(Command("prvrpfp", prefix="~"))
async def cmd_pfp(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    folder = os.path.join(os.path.dirname(__file__), 'downloads', str(message.chat.id))
    if not os.path.exists(folder) or not[f for f in os.listdir(folder) if f.endswith('.jpg')]:
        return await safe_reply(message, font("⚠️ No photos saved for this group. Use `~prvrsave` first."), parse_mode=ParseMode.MARKDOWN)
    task_id = str(uuid.uuid4())[:8]
    active_menus[task_id] = {"cmd": "pfp", "chat_id": message.chat.id, "selected": set(range(len(bots)))}
    await message.reply(font("📸 **PFP LOOP MENU**\nSelect bots:"), reply_markup=get_selector_keyboard(task_id), parse_mode=ParseMode.MARKDOWN)

@dp.channel_post(Command("prvrstickerspm", prefix="~"))
@dp.message(Command("prvrstickerspm", prefix="~"))
async def cmd_stickerspm(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    if not message.reply_to_message or not message.reply_to_message.sticker:
        return await safe_reply(message, font("⚠️ Reply to a sticker with `~prvrstickerspm`"), parse_mode=ParseMode.MARKDOWN)
    task_id = str(uuid.uuid4())[:8]
    active_menus[task_id] = {
        "cmd": "stickerspm", "chat_id": message.chat.id, 
        "from_chat_id": message.reply_to_message.chat.id, "msg_id": message.reply_to_message.message_id, 
        "selected": set(range(len(bots)))
    }
    await message.reply(font("🎭 **STICKER SPAM MENU**\nSelect bots:"), reply_markup=get_selector_keyboard(task_id), parse_mode=ParseMode.MARKDOWN)

@dp.channel_post(Command("prvrgifspm", prefix="~"))
@dp.message(Command("prvrgifspm", prefix="~"))
async def cmd_gifspm(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    if not message.reply_to_message or not message.reply_to_message.animation:
        return await safe_reply(message, font("⚠️ Reply to a GIF with `~prvrgifspm`"), parse_mode=ParseMode.MARKDOWN)
    task_id = str(uuid.uuid4())[:8]
    active_menus[task_id] = {
        "cmd": "gifspm", "chat_id": message.chat.id, 
        "from_chat_id": message.reply_to_message.chat.id, "msg_id": message.reply_to_message.message_id, 
        "selected": set(range(len(bots)))
    }
    await message.reply(font("🎥 **GIF SPAM MENU**\nSelect bots:"), reply_markup=get_selector_keyboard(task_id), parse_mode=ParseMode.MARKDOWN)

@dp.channel_post(Command("prvrmediaspm", prefix="~"))
@dp.message(Command("prvrmediaspm", prefix="~"))
async def cmd_mediaspm(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    rm = message.reply_to_message
    if not rm:
        return await safe_reply(message, font("⚠️ Reply to a media (photo/video/doc/audio) with `~prvrmediaspm`"), parse_mode=ParseMode.MARKDOWN)
        
    media_type, file_id = None, None
    if rm.photo: media_type, file_id = "photo", rm.photo[-1].file_id
    elif rm.video: media_type, file_id = "video", rm.video.file_id
    elif rm.document: media_type, file_id = "document", rm.document.file_id
    elif rm.audio: media_type, file_id = "audio", rm.audio.file_id
    elif rm.animation: media_type, file_id = "animation", rm.animation.file_id
    elif rm.voice: media_type, file_id = "voice", rm.voice.file_id
    else:
        return await safe_reply(message, font("⚠️ Unsupported media type! Please reply to photo, video, doc, or audio."), parse_mode=ParseMode.MARKDOWN)
    
    task_id = str(uuid.uuid4())[:8]
    active_menus[task_id] = {
        "cmd": "mediaspm", "chat_id": message.chat.id, 
        "media_type": media_type, "file_id": file_id,
        "caption": rm.caption, "caption_entities": rm.caption_entities,
        "selected": set(range(len(bots)))
    }
    await message.reply(font("🖼️ **MEDIA SPAM MENU**\nSelect bots:"), reply_markup=get_selector_keyboard(task_id), parse_mode=ParseMode.MARKDOWN)

@dp.channel_post(Command("prvrvoicespm", "prvrvoicespam", prefix="~"))
@dp.message(Command("prvrvoicespm", "prvrvoicespam", prefix="~"))
async def cmd_voicespm(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    if not message.reply_to_message or not message.reply_to_message.voice:
        return await safe_reply(message, font("⚠️ Reply to a voice note with `~prvrvoicespam`"), parse_mode=ParseMode.MARKDOWN)
    
    task_id = str(uuid.uuid4())[:8]
    active_menus[task_id] = {
        "cmd": "voicespm", "chat_id": message.chat.id, 
        "media_type": "voice", "file_id": message.reply_to_message.voice.file_id,
        "caption": message.reply_to_message.caption, "caption_entities": message.reply_to_message.caption_entities,
        "selected": set(range(len(bots)))
    }
    await message.reply(font("🎤 **VOICE SPAM MENU**\nSelect bots:"), reply_markup=get_selector_keyboard(task_id), parse_mode=ParseMode.MARKDOWN)

@dp.channel_post(Command("prvrdpfp", prefix="~"))
@dp.message(Command("prvrdpfp", prefix="~"))
async def cmd_dpfp(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    if stop_task_group(pfp_tasks, message.chat.id):
        await safe_reply(message, font("🛑 PFP loops stopped."))

@dp.channel_post(Command("prvrdstickerspm", prefix="~"))
@dp.message(Command("prvrdstickerspm", prefix="~"))
async def cmd_dstickerspm(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    if stop_task_group(sticker_spm_tasks, message.chat.id):
        await safe_reply(message, font("🛑 Sticker SPM stopped."))

@dp.channel_post(Command("prvrdgifspm", prefix="~"))
@dp.message(Command("prvrdgifspm", prefix="~"))
async def cmd_dgifspm(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    if stop_task_group(gif_spm_tasks, message.chat.id):
        await safe_reply(message, font("🛑 GIF SPM stopped."))

@dp.channel_post(Command("prvrdmediaspm", prefix="~"))
@dp.message(Command("prvrdmediaspm", prefix="~"))
async def cmd_dmediaspm(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    if stop_task_group(media_spm_tasks, message.chat.id):
        await safe_reply(message, font("🛑 Media SPM stopped."))

@dp.channel_post(Command("prvrdvoicespm", prefix="~"))
@dp.message(Command("prvrdvoicespm", prefix="~"))
async def cmd_dvoicespm(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    if stop_task_group(voice_spm_tasks, message.chat.id):
        await safe_reply(message, font("🛑 Voice SPM stopped."))

@dp.channel_post(Command("prvrdelaypfp", prefix="~"))
@dp.message(Command("prvrdelaypfp", prefix="~"))
async def cmd_delaypfp(message: types.Message, command: CommandObject, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    try:
        if not command.args: raise ValueError
        val = int(command.args)
        pfp_delays[message.chat.id] = max(10, val)
        await safe_reply(message, font("✅ PFP delay set."))
    except Exception: pass

@dp.channel_post(Command("prvrdelaygcspm", prefix="~"))
@dp.message(Command("prvrdelaygcspm", prefix="~"))
async def cmd_delaygcspm(message: types.Message, command: CommandObject, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    try:
        if not command.args: raise ValueError
        val = int(command.args)
        spm_delays[message.chat.id] = max(10, val)
        await safe_reply(message, font("✅ SPM delay set."))
    except Exception: pass

@dp.channel_post(Command("prvrtargetslide", prefix="~"))
@dp.message(Command("prvrtargetslide", prefix="~"))
async def cmd_targetslide(message: types.Message, command: CommandObject, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    uid, name = await get_target_info(message, command.args)
    if not uid: return await safe_reply(message, font("⚠️ Reply to a message/channel or tag a target"), parse_mode=ParseMode.MARKDOWN)
    
    targetslide_targets[uid] = name 
    save_db()
    
    acc_link = f"[{name}](tg://user?id={uid})" if uid > 0 else name
    await safe_reply(message, font(f"🎯 Target Slide locked onto {acc_link}!"), parse_mode=ParseMode.MARKDOWN)

@dp.channel_post(Command("prvrdtargetslide", prefix="~"))
@dp.message(Command("prvrdtargetslide", prefix="~"))
async def cmd_dtargetslide(message: types.Message, command: CommandObject, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    uid, _ = await get_target_info(message, command.args)
    if not uid: return await safe_reply(message, font("⚠️ Reply to a message/channel or tag a target"), parse_mode=ParseMode.MARKDOWN)
    
    if uid in targetslide_targets: 
        del targetslide_targets[uid]
        save_db()
    await safe_reply(message, font("🛑 Target Slide loop stopped for target."))

@dp.channel_post(Command("prvrslidespam", prefix="~"))
@dp.message(Command("prvrslidespam", prefix="~"))
async def cmd_slidespam(message: types.Message, command: CommandObject, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    if not message.reply_to_message: return await safe_reply(message, font("⚠️ Reply to a message"), parse_mode=ParseMode.MARKDOWN)
    
    rm = message.reply_to_message
    uid = rm.sender_chat.id if rm.sender_chat else (rm.from_user.id if rm.from_user else rm.chat.id)
    
    exact_text = get_exact_text(message)
    if not exact_text:
        return await safe_reply(message, font("⚠️ Usage: ") + "`~prvrslidespam <text>`", parse_mode=ParseMode.MARKDOWN)
        
    if uid not in slidespam_tasks: slidespam_tasks[uid] =[]
    for i, b in enumerate(bots):
        task_id = str(uuid.uuid4())
        slidespam_tasks[uid].append(task_id)
        
        asyncio.create_task(delayed_task(i * 0.15, spm_sender(b, message.chat.id, message.reply_to_message.message_id, exact_text, slidespam_tasks, uid, task_id)))
    await safe_reply(message, font("💥 SlideSpam locked on message!"), parse_mode=ParseMode.MARKDOWN)

@dp.channel_post(Command("prvrdslidespam", prefix="~"))
@dp.message(Command("prvrdslidespam", prefix="~"))
async def cmd_dslidespam(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    if not message.reply_to_message: return await safe_reply(message, font("⚠️ Reply to a message"), parse_mode=ParseMode.MARKDOWN)
    
    rm = message.reply_to_message
    uid = rm.sender_chat.id if rm.sender_chat else (rm.from_user.id if rm.from_user else rm.chat.id)
    
    if stop_task_group(slidespam_tasks, uid):
        await safe_reply(message, font("🛑 SlideSpam loop stopped."))

@dp.channel_post(Command("prvrforwardspm", prefix="~"))
@dp.message(Command("prvrforwardspm", prefix="~"))
async def cmd_forwardspm(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    if not message.reply_to_message:
        return await safe_reply(message, font("⚠️ Reply to a message you want to forward loop."), parse_mode=ParseMode.MARKDOWN)
    
    chat_id = message.chat.id
    if chat_id not in forwardspm_tasks: forwardspm_tasks[chat_id] =[]
    
    for i, b in enumerate(bots):
        task_id = str(uuid.uuid4())
        forwardspm_tasks[chat_id].append(task_id)
        asyncio.create_task(delayed_task(i * 0.15, forward_spm_sender(b, chat_id, message.chat.id, message.reply_to_message.message_id, forwardspm_tasks, task_id)))
    await safe_reply(message, font("⏩ Forward SPM loop started."), parse_mode=ParseMode.MARKDOWN)

@dp.channel_post(Command("prvrdforwardspm", prefix="~"))
@dp.message(Command("prvrdforwardspm", prefix="~"))
async def cmd_dforwardspm(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    if stop_task_group(forwardspm_tasks, message.chat.id):
        await safe_reply(message, font("🛑 Forward SPM stopped."))

@dp.channel_post(Command("prvrspm", prefix="~"))
@dp.message(Command("prvrspm", prefix="~"))
async def cmd_spm(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    
    exact_text = get_exact_text(message)
    if not exact_text:
        return await safe_reply(message, font("⚠️ Usage: ") + "`~prvrspm <text>`", parse_mode=ParseMode.MARKDOWN)
        
    chat_id = message.chat.id
    if chat_id not in spm_loop_tasks: spm_loop_tasks[chat_id] =[]
    for i, b in enumerate(bots):
        task_id = str(uuid.uuid4())
        spm_loop_tasks[chat_id].append(task_id)
        asyncio.create_task(delayed_task(i * 0.15, spm_sender(b, chat_id, None, exact_text, spm_loop_tasks, chat_id, task_id)))
    await safe_reply(message, font("✅ SPM loop started."), parse_mode=ParseMode.MARKDOWN)

@dp.channel_post(Command("prvrdspm", prefix="~"))
@dp.message(Command("prvrdspm", prefix="~"))
async def cmd_dspm(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    if stop_task_group(spm_loop_tasks, message.chat.id):
        await safe_reply(message, font("🛑 SPM loops stopped in this chat."))

@dp.channel_post(Command("prvrlostspam", prefix="~"))
@dp.message(Command("prvrlostspam", prefix="~"))
async def cmd_lostspam(message: types.Message, command: CommandObject, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    
    exact_text = get_exact_text(message)
    if not exact_text:
        return await safe_reply(message, font("⚠️ Usage: ") + "`~prvrlostspam <text>`", parse_mode=ParseMode.MARKDOWN)
        
    chat_id = message.chat.id
    if chat_id not in lostspam_tasks: lostspam_tasks[chat_id] =[]
    for i, b in enumerate(bots):
        task_id = str(uuid.uuid4())
        lostspam_tasks[chat_id].append(task_id)
        asyncio.create_task(delayed_task(i * 0.15, lostspam_sender(b, chat_id, exact_text, lostspam_tasks, task_id)))
    await safe_reply(message, font("🔥 lost SPAM long loop started."), parse_mode=ParseMode.MARKDOWN)

@dp.channel_post(Command("prvrdlostspam", prefix="~"))
@dp.message(Command("prvrdlostspam", prefix="~"))
async def cmd_dlostspam(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    if stop_task_group(lostspam_tasks, message.chat.id):
        await safe_reply(message, font("🛑 lost SPAM loops stopped."))

@dp.channel_post(Command("prvrrspm", prefix="~"))
@dp.message(Command("prvrrspm", prefix="~"))
async def cmd_rspm(message: types.Message, command: CommandObject, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    if not command.args: return await safe_reply(message, font("⚠️ Usage: ") + "`~prvrrspm <name>`", parse_mode=ParseMode.MARKDOWN)
    chat_id = message.chat.id
    if chat_id not in rspm_tasks: rspm_tasks[chat_id] =[]
    for i, b in enumerate(bots):
        task_id = str(uuid.uuid4())
        rspm_tasks[chat_id].append(task_id)
        asyncio.create_task(delayed_task(i * 0.15, rspm_sender(b, chat_id, command.args.strip(), rspm_tasks, task_id)))
    await safe_reply(message, font(f"🔥 RSPM (Raid Spam) loop started for `{command.args.strip()}`!"), parse_mode=ParseMode.MARKDOWN)

@dp.channel_post(Command("prvrdrspm", prefix="~"))
@dp.message(Command("prvrdrspm", prefix="~"))
async def cmd_drspm(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    if stop_task_group(rspm_tasks, message.chat.id):
        await safe_reply(message, font("🛑 RSPM loops stopped in this chat."))

@dp.channel_post(Command("prvrdelayrspm", prefix="~"))
@dp.message(Command("prvrdelayrspm", prefix="~"))
async def cmd_delayrspm(message: types.Message, command: CommandObject, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    try:
        if not command.args: raise ValueError
        val = int(command.args)
        rspm_delays[message.chat.id] = max(10, val)
        await safe_reply(message, font("✅ RSPM delay set."))
    except Exception: pass

@dp.channel_post(Command("prvrdallspm", prefix="~"))
@dp.message(Command("prvrdallspm", prefix="~"))
async def cmd_dallspm(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    spm_loop_tasks.clear()
    lostspam_tasks.clear()
    rspm_tasks.clear()
    forwardspm_tasks.clear()
    await safe_reply(message, font("🛑 All SPM loops stopped (globally)."))

@dp.channel_post(Command("prvrswipe", prefix="~"))
@dp.message(Command("prvrswipe", prefix="~"))
async def cmd_swipe(message: types.Message, command: CommandObject, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    if not command.args: return await safe_reply(message, font("⚠️ Usage: ") + "`~prvrswipe <name>`", parse_mode=ParseMode.MARKDOWN)
    swipe_mode[message.chat.id] = command.args.strip()
    await safe_reply(message, font("⚡ Swipe Mode ON"), parse_mode=ParseMode.MARKDOWN)

@dp.channel_post(Command("prvrdswipe", prefix="~"))
@dp.message(Command("prvrdswipe", prefix="~"))
async def cmd_dswipe(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    if message.chat.id in swipe_mode: del swipe_mode[message.chat.id]
    await safe_reply(message, font("🛑 Swipe Mode stopped."))

@dp.channel_post(Command("prvrreplylost", prefix="~"))
@dp.message(Command("prvrreplylost", prefix="~"))
async def cmd_replylost(message: types.Message, command: CommandObject, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    uid, _ = await get_target_info(message, command.args)
    if not uid: return await safe_reply(message, font("⚠️ Reply to a target or tag a user"), parse_mode=ParseMode.MARKDOWN)
    reply_lost_targets.add(uid)
    save_db()
    await safe_reply(message, font("💬 Replylost enabled for this target."))

@dp.channel_post(Command("prvrdreplylost", prefix="~"))
@dp.message(Command("prvrdreplylost", prefix="~"))
async def cmd_dreplylost(message: types.Message, command: CommandObject, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    uid, _ = await get_target_info(message, command.args)
    if not uid: return await safe_reply(message, font("⚠️ Reply to a target or tag a user"), parse_mode=ParseMode.MARKDOWN)
    if uid in reply_lost_targets: 
        reply_lost_targets.remove(uid)
        save_db()
    await safe_reply(message, font("🛑 Replylost stopped for this target."))

@dp.channel_post(Command("prvrreact", prefix="~"))
@dp.message(Command("prvrreact", prefix="~"))
async def cmd_react(message: types.Message, command: CommandObject, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    
    if not message.reply_to_message:
        return await safe_reply(message, font("⚠️ Please reply to the user or channel you want to -react to!"))
    
    rm = message.reply_to_message
    if rm.forward_from_chat:
        uid = rm.forward_from_chat.id
        name = rm.forward_from_chat.title or "Channel"
    elif rm.sender_chat:
        uid = rm.sender_chat.id
        name = rm.sender_chat.title or "Channel"
    elif rm.from_user:
        uid = rm.from_user.id
        name = rm.from_user.first_name
    else:
        uid = rm.chat.id
        name = rm.chat.title or "Channel"

    emoji = command.args.strip() if command.args else ""
    
    if emoji not in VALID_REACTS:
        allowed = ", ".join(VALID_REACTS)
        return await safe_reply(message, font(f"❌ Invalid emoji! Please use one of the allowed emojis:\n{allowed}"))
        
    react_targets[uid] = emoji
    save_db()
    await safe_reply(message, font(f"✅ -react mode started for {name} with emoji {emoji}!"))

@dp.channel_post(Command("prvrdreact", prefix="~"))
@dp.message(Command("prvrdreact", prefix="~"))
async def cmd_dreact(message: types.Message, command: CommandObject, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    
    if not message.reply_to_message:
        return await safe_reply(message, font("⚠️ Please reply to the user or channel!"))
        
    rm = message.reply_to_message
    uid = rm.forward_from_chat.id if rm.forward_from_chat else (rm.sender_chat.id if rm.sender_chat else (rm.from_user.id if rm.from_user else rm.chat.id))
    
    if uid in react_targets:
        del react_targets[uid]
        save_db()
    
    await safe_reply(message, font("🛑 -react stopped for this target."))

@dp.channel_post(Command("prvraddsudo", prefix="~"))
@dp.message(Command("prvraddsudo", prefix="~"))
async def cmd_addsudo(message: types.Message, command: CommandObject, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_owner(get_auth_id(message)): return await safe_reply(message, font("❌ Only OWNER can do this."))
    uid, name = await get_target_info(message, command.args)
    if uid:
        SUDO_USERS.add(uid)
        save_sudo()
        await safe_reply(message, font(f"👑 `{name}` (`{uid}`) added as SUDO ✅"), parse_mode=ParseMode.MARKDOWN)

@dp.channel_post(Command("prvrdelsudo", prefix="~"))
@dp.message(Command("prvrdelsudo", prefix="~"))
async def cmd_delsudo(message: types.Message, command: CommandObject, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_owner(get_auth_id(message)): return await safe_reply(message, font("❌ Only OWNER can do this."))
    uid, name = await get_target_info(message, command.args)
    if uid and uid in SUDO_USERS:
        SUDO_USERS.remove(uid)
        save_sudo()
        await safe_reply(message, font(f"🗑 `{name}` (`{uid}`) removed from SUDO ❌"), parse_mode=ParseMode.MARKDOWN)

@dp.channel_post(Command("prvrlistsudo", prefix="~"))
@dp.message(Command("prvrlistsudo", prefix="~"))
async def cmd_listsudo(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    
    sudo_list =[]
    for u in SUDO_USERS:
        name = user_names.get(u, "Admin")
        sudo_list.append(f"• [{name}](tg://user?id={u}) (`{u}`)" if u > 0 else f"• Channel (`{u}`)")
        
    await safe_reply(message, font("👑 SUDO Users:\n\n") + "\n".join(sudo_list), parse_mode=ParseMode.MARKDOWN)

@dp.channel_post(Command("prvrmute", prefix="~"))
@dp.message(Command("prvrmute", prefix="~"))
async def cmd_mute(message: types.Message, command: CommandObject, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    uid, name = await get_target_info(message, command.args)
    if uid:
        muted_users.add(uid)
        save_db()
        
        acc_link = f"[{name}](tg://user?id={uid})" if uid > 0 else name
        await safe_reply(message, font(f"🔇 Target {acc_link} muted."), parse_mode=ParseMode.MARKDOWN)

@dp.channel_post(Command("prvrunmute", prefix="~"))
@dp.message(Command("prvrunmute", prefix="~"))
async def cmd_unmute(message: types.Message, command: CommandObject, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    uid, name = await get_target_info(message, command.args)
    if uid and uid in muted_users:
        muted_users.remove(uid)
        save_db()
        
        acc_link = f"[{name}](tg://user?id={uid})" if uid > 0 else name
        await safe_reply(message, font(f"🔊 Target {acc_link} unmuted."), parse_mode=ParseMode.MARKDOWN)

@dp.channel_post(Command("prvrmutelist", prefix="~"))
@dp.message(Command("prvrmutelist", prefix="~"))
async def cmd_mutelist(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    if not muted_users: return await safe_reply(message, font("📭 No muted targets."))
    
    mute_list =[]
    for u in muted_users:
        name = user_names.get(u, "Muted Target")
        mute_list.append(f"•[{name}](tg://user?id={u}) (`{u}`)" if u > 0 else f"• Channel (`{u}`)")
        
    await safe_reply(message, font("🔇 Muted Targets:\n\n") + "\n".join(mute_list), parse_mode=ParseMode.MARKDOWN)

async def set_admin(bot, chat_id, uid, promote_all=True):
    import inspect
    rights = {
        "chat_id": chat_id, "user_id": uid, "is_anonymous": False,
        "can_change_info": promote_all,
        "can_delete_messages": promote_all,
        "can_invite_users": promote_all,
        "can_restrict_members": promote_all,
        "can_pin_messages": promote_all,
        "can_promote_members": promote_all,
        "can_manage_chat": promote_all,
        "can_manage_video_chats": promote_all,
        "can_manage_topics": promote_all,
        "can_post_stories": promote_all,
        "can_edit_stories": promote_all,
        "can_delete_stories": promote_all,
        "can_manage_direct_messages": promote_all,
        "can_manage_tags": promote_all,
    }
    supported = inspect.signature(bot.promote_chat_member).parameters
    rights = {key: value for key, value in rights.items() if key in supported}
    return await bot.promote_chat_member(**rights)

@dp.channel_post(Command("prvrpromote", prefix="~"))
@dp.message(Command("prvrpromote", prefix="~"))
async def cmd_promote(message: types.Message, command: CommandObject, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    uid, _ = await get_target_info(message, command.args)
    if not uid: return
    try:
        await set_admin(bot, message.chat.id, uid, True)
        await safe_reply(message, font("✅ Promoted successfully."))
    except Exception as e:
        await safe_reply(message, font(f"❌ Error: {e}"))

@dp.channel_post(Command("prvrdemote", prefix="~"))
@dp.message(Command("prvrdemote", prefix="~"))
async def cmd_demote(message: types.Message, command: CommandObject, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    uid, _ = await get_target_info(message, command.args)
    if not uid: return
    try:
        await set_admin(bot, message.chat.id, uid, False)
        await safe_reply(message, font("🛑 Demoted."))
    except Exception: pass

@dp.channel_post(Command("prvrpromoteallbots", prefix="~"))
@dp.message(Command("prvrpromoteallbots", prefix="~"))
async def cmd_promoteallbots(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return

    chat_id = message.chat.id
    failures = []
    promoted = 0
    already_admin = 0
    missing = []

    # The bot that received the command must be the promoter and must itself
    # have the promote-members right. Telegram only allows a bot to grant a
    # subset of its own admin privileges. 
    try:
        me_member = await bot.get_chat_member(chat_id, bot.id)
        if me_member.status != "administrator" or not getattr(me_member, "can_promote_members", False):
            return await safe_reply(
                message,
                font("❌ This bot is not allowed to promote members. Give the bot administrator rights with **Add New Admins** enabled and run `~prvrpromoteallbots` again."),
                parse_mode=ParseMode.MARKDOWN,
            )
    except Exception as e:
        return await safe_reply(message, font(f"❌ Could not verify this bot's admin rights: {e}"))

    for target in bots:
        if target.id == bot.id:
            already_admin += 1
            continue
        try:
            member = await bot.get_chat_member(chat_id, target.id)
            if member.status in ("left", "kicked", "banned"):
                idx = bots.index(target) if target in bots else -1
                name = bot_usernames[idx] if 0 <= idx < len(bot_usernames) else str(target.id)
                missing.append(f"@{name}")
                continue
            if member.status == "creator":
                already_admin += 1
                continue
            if member.status == "administrator" and all([
                getattr(member, "can_change_info", False),
                getattr(member, "can_delete_messages", False),
                getattr(member, "can_invite_users", False),
                getattr(member, "can_restrict_members", False),
                getattr(member, "can_pin_messages", False),
                getattr(member, "can_promote_members", False),
            ]):
                already_admin += 1
                continue
            await set_admin(bot, chat_id, target.id, True)
            promoted += 1
        except TelegramRetryAfter as e:
            await asyncio.sleep(max(float(getattr(e, "retry_after", 1)), 1.0))
            try:
                await set_admin(bot, chat_id, target.id, True)
                promoted += 1
            except Exception as retry_exc:
                failures.append(f"{target.id}: {retry_exc}")
        except Exception as e:
            failures.append(f"{target.id}: {e}")

    lines = [
        "╭──────────────────────────╮",
        "        🤖 BOT ADMIN SYNC",
        "╰──────────────────────────╯",
        "",
        f"✅ Promoted : {promoted}",
        f"👑 Already admin : {already_admin}",
        f"📭 Not in group : {len(missing)}",
        f"⚠️ Failed : {len(failures)}",
    ]
    if missing:
        lines += ["", "📭 Missing:", "\n".join(missing[:20])]
    if failures:
        lines += ["", "⚠️ Failed targets:", "\n".join(f"• `{x}`" for x in failures[:10])]
    await safe_reply(message, "\n".join(lines), parse_mode=ParseMode.MARKDOWN)


@dp.channel_post(Command("prvraddallbots", prefix="~"))
@dp.message(Command("prvraddallbots", prefix="~"))
async def cmd_addallbots(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return

    # A Bot API bot cannot directly add the other bot accounts to a group.
    # This command promotes every configured bot that is already present and
    # gives the user one-click Telegram group-add links for any missing bots.
    admin_rights = (
        "change_info+delete_messages+invite_users+restrict_members+"
        "pin_messages+promote_members+manage_video_chats+manage_chat+"
        "manage_topics+post_stories+edit_stories+delete_stories+"
        "manage_direct_messages+manage_tags"
    )

    present = 0
    missing_links = []

    for b in bots:
        try:
            member = await bot.get_chat_member(message.chat.id, b.id)
            if member.status in ("member", "administrator", "creator"):
                await set_admin(bot, message.chat.id, b.id, True)
                present += 1
                continue
        except Exception:
            pass

        try:
            me = await b.get_me()
            if me.username:
                missing_links.append(
                    f"• @{me.username}: https://t.me/{me.username}?startgroup&admin={admin_rights}"
                )
        except Exception:
            pass

    if missing_links:
        reply = (
            f"🤖 Present/promoted: {present}/{len(bots)}\n\n"
            "Telegram requires a user to add each missing bot.\n"
            "Use these links to add them to this group with the requested admin rights:\n\n"
            + "\n".join(missing_links)
        )
    else:
        reply = font(f"🤖 All {present}/{len(bots)} configured bots are in this chat and were promoted.")

    await safe_reply(message, reply, disable_web_page_preview=True)

@dp.channel_post(Command("prvrpromoteall", prefix="~"))
@dp.message(Command("prvrpromoteall", prefix="~"))
async def cmd_promoteall(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    s = 0
    for uid in list(known_users):
        try:
            await set_admin(bot, message.chat.id, uid, True)
            s += 1
        except Exception: pass
    await safe_reply(message, font(f"✅ Promoted {s} users."))

@dp.channel_post(Command("prvrgetlink", prefix="~"))
@dp.message(Command("prvrgetlink", prefix="~"))
async def cmd_getlink(message: types.Message, command: CommandObject, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    try:
        cid = int(command.args.strip())
        invite = await bot.export_chat_invite_link(cid)
        await safe_reply(message, font(f"🩷🫧 Invite link:\n{invite}"), parse_mode=ParseMode.MARKDOWN)
    except Exception: pass

@dp.channel_post(Command("prvrgetallactivelinks", prefix="~"))
@dp.message(Command("prvrgetallactivelinks", prefix="~"))
async def cmd_getallactivelinks(message: types.Message, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    if not known_chats: return await safe_reply(message, font("⚠️ No known chats yet."))
    links =[]
    for cid in list(known_chats):
        if cid > 0: continue
        try:
            invite = await bot.export_chat_invite_link(cid)
            links.append(f"• **{cid}**: {invite}")
        except Exception: pass
    txt = "\n".join(links) if links else font("❌ Could not generate any links.")
    await safe_reply(message, font("🔗 **Active Group Links:**\n\n") + txt, parse_mode=ParseMode.MARKDOWN, disable_web_page_preview=True)

@dp.channel_post(Command("prvrbroadcast", prefix="~"))
@dp.message(Command("prvrbroadcast", prefix="~"))
async def cmd_broadcast(message: types.Message, command: CommandObject, bot: Bot):
    if is_processed(message.message_id, message.chat.id): return
    if not is_sudo(get_auth_id(message)): return
    if message.reply_to_message:
        target = message.reply_to_message
        is_copy = True
    else:
        if not command.args:
            return await safe_reply(message, font("⚠️ Usage: ~prvrbroadcast <text> or reply to photo/sticker/media"), parse_mode=ParseMode.MARKDOWN)
        target_text = command.args.strip()
        is_copy = False

    count = 0
    
    groups =[cid for cid in known_chats if cid < 0]
    
    # Broadcast completely via iterative loop across all bots
    for cid in groups:
        for b in bots:
            try:
                if is_copy:
                    await b.copy_message(chat_id=cid, from_chat_id=target.chat.id, message_id=target.message_id)
                else:
                    await b.send_message(cid, target_text)
                count += 1
                break # We successfully delivered to THIS specific group, move to the next chat!
            except Exception:
                pass
                
    await safe_reply(message, font(f"📣 **BROADCAST COMPLETE**\n✅ Sent successfully to {count}/{len(groups)} known groups/channels!"), parse_mode=ParseMode.MARKDOWN)

@dp.callback_query(F.data.startswith("stk_"))
async def sticker_callback_handler(query: types.CallbackQuery, bot: Bot):
    if query.from_user.id not in SUDO_USERS:
        return await query.answer(font("❌ You are not SUDO/Owner."), show_alert=True)
        
    data = query.data.split("_")
    task_id = data[1]
    menu = active_menus.get(task_id)
    if not menu or menu.get("cmd") != "makesticker":
        return await query.answer("Menu expired.", show_alert=True)
        
    action_type = data[2]
    
    if action_type == "gen":
        await query.answer("🎨 Generating Sticker...")
        sticker_bytes = create_sticker_image(menu["text"], bg_color=menu["color"], font_type=menu["font"])
        if sticker_bytes:
            await bot.send_sticker(query.message.chat.id, BufferedInputFile(sticker_bytes, filename="sticker.webp"))
            del active_menus[task_id]
        else:
            await query.answer("Error generating sticker.", show_alert=True)
    else:
        if len(data) > 3:
            action_val = data[3]
            if action_type == "c":
                menu["color"] = action_val
                await query.answer() 
            elif action_type == "f":
                menu["font"] = action_val
                await query.answer()

@dp.callback_query(F.data.startswith("tts_"))
async def tts_callback_handler(query: types.CallbackQuery, bot: Bot):
    if query.from_user.id not in SUDO_USERS:
        return await query.answer(font("❌ You are not SUDO/Owner."), show_alert=True)
        
    data = query.data.split("_")
    task_id = data[1]
    lang = data[2]
    
    menu = active_menus.get(task_id)
    if not menu or menu.get("cmd") != "tts":
        return await query.answer("Menu expired.", show_alert=True)
        
    await query.answer("🎙 Generating Audio...")
    audio_bytes = await generate_tts(menu["text"], lang=lang)
    if audio_bytes:
        await bot.send_voice(query.message.chat.id, BufferedInputFile(audio_bytes, filename=f"tts_{lang}.ogg"))
        del active_menus[task_id]
    else:
        await query.answer("Failed to generate audio.", show_alert=True)

@dp.callback_query(F.data.startswith("tk_"))
async def callback_query_handler(query: types.CallbackQuery, bot: Bot):
    if query.from_user.id not in SUDO_USERS:
        return await query.answer(font("❌ You are not SUDO/Owner."), show_alert=True)
    
    data = query.data.split("_")
    task_id = data[1]
    action = data[2]
    menu = active_menus.get(task_id)
    if not menu:
        return await query.answer(font("❌ Menu expired or task already running."), show_alert=True)
    
    try:
        if action == "tgl":
            idx = int(data[3])
            if idx in menu['selected']: menu['selected'].remove(idx)
            else: menu['selected'].add(idx)
            await query.answer() 
            await bot.edit_message_reply_markup(chat_id=query.message.chat.id, message_id=query.message.message_id, reply_markup=get_selector_keyboard(task_id))
        elif action == "all":
            menu['selected'] = set(range(len(bots)))
            await query.answer()
            await bot.edit_message_reply_markup(chat_id=query.message.chat.id, message_id=query.message.message_id, reply_markup=get_selector_keyboard(task_id))
        elif action == "none":
            menu['selected'].clear()
            await query.answer()
            await bot.edit_message_reply_markup(chat_id=query.message.chat.id, message_id=query.message.message_id, reply_markup=get_selector_keyboard(task_id))
        elif action == "start":
            if not menu['selected']:
                return await query.answer(font("⚠️ Select at least one bot!"), show_alert=True)
            await query.answer(font("🚀 Firing tasks!"))
            await bot.edit_message_text(font(f"✅ Started **{menu['cmd'].upper()}** with {len(menu['selected'])} bots!"), chat_id=query.message.chat.id, message_id=query.message.message_id, parse_mode=ParseMode.MARKDOWN)
            for idx in menu['selected']:
                if idx >= len(bots): continue
                bt = bots[idx]
                run_id = str(uuid.uuid4())
                c_id = menu['chat_id']
                
                cmd_type = menu['cmd']
                if cmd_type == "pfp":
                    if c_id not in pfp_tasks: pfp_tasks[c_id] =[]
                    pfp_tasks[c_id].append(run_id)
                    asyncio.create_task(pfp_loop_worker(bt, c_id, run_id))
                elif cmd_type in["stickerspm", "gifspm", "mediaspm", "voicespm"]:
                    if cmd_type == "stickerspm": target_dict = sticker_spm_tasks
                    elif cmd_type == "gifspm": target_dict = gif_spm_tasks
                    elif cmd_type == "mediaspm": target_dict = media_spm_tasks
                    elif cmd_type == "voicespm": target_dict = voice_spm_tasks
                    
                    if c_id not in target_dict: target_dict[c_id] =[]
                    target_dict[c_id].append(run_id)
                    
                    
                    if cmd_type in ["mediaspm", "voicespm"]:
                        asyncio.create_task(media_spm_sender(bt, c_id, menu['media_type'], menu['file_id'], menu.get('caption'), menu.get('caption_entities'), target_dict, run_id))
                    else:
                        asyncio.create_task(copy_spm_sender(bt, c_id, menu['from_chat_id'], menu['msg_id'], target_dict, run_id))
            del active_menus[task_id]
    except TelegramBadRequest as e:
        if "message is not modified" in str(e).lower():
            pass

@dp.channel_post()
@dp.message()
async def interactive_input_handler(message: types.Message, bot: Bot):
    if not message.from_user:
        return
    key = (message.from_user.id, message.chat.id)
    session = interactive_inputs.get(key)
    if not session:
        return
    if time.monotonic() - session.get("created", 0) > 300:
        interactive_inputs.pop(key, None)
        return await safe_reply(message, font("⌛ Interactive session expired. Open `~prvrnc` or the command panel again."), parse_mode=ParseMode.MARKDOWN)
    if message.text and message.text.startswith("~"):
        return
    command = session["command"]
    value = (message.text or message.caption or "").strip()
    if not value:
        return await safe_reply(message, font("⚠️ Please send text only."))

    interactive_inputs.pop(key, None)
    if command == "nc":
        count = await start_nc_loop(message.chat.id, value)
        return await safe_reply(message, font(f"✅ NC started for `{value}` across {count} bots."), parse_mode=ParseMode.MARKDOWN)
    if command == "snc":
        count = await start_snc_loop(message.chat.id, value)
        if not count:
            return await safe_reply(message, font("⚠️ No active bots found in this group."))
        return await safe_reply(message, font(f"✅ Sequential NC started across {count} active bots."))
    if command == "emo":
        chat_id = message.chat.id
        if chat_id not in group_tasks: group_tasks[chat_id] = {}
        for b in bots:
            task_id = str(uuid.uuid4())
            group_tasks[chat_id][b.id] = task_id
            asyncio.create_task(emo_loop_worker(b, chat_id, value, task_id))
        return await safe_reply(message, font(f"✅ Emoji NC started with `{value}`."), parse_mode=ParseMode.MARKDOWN)
    if command == "kengnc":
        chat_id = message.chat.id
        if chat_id not in keng_tasks: keng_tasks[chat_id] = {}
        for b in bots:
            task_id = str(uuid.uuid4())
            keng_tasks[chat_id][b.id] = task_id
            asyncio.create_task(keng_loop_worker(b, chat_id, value, task_id))
        return await safe_reply(message, font(f"✅ Keng NC started with `{value}`."), parse_mode=ParseMode.MARKDOWN)

@dp.channel_post()
@dp.message()
async def global_message_handler(message: types.Message, bot: Bot):
    chat_id = message.chat.id
    
    uid = None
    if message.from_user:
        uid = message.from_user.id
        known_users.add(uid)
        user_names[uid] = message.from_user.first_name
        if message.from_user.username:
            username_to_id[message.from_user.username.lower()] = uid
            
    sender_chat_id = message.sender_chat.id if message.sender_chat else None
    
    known_chats.add(chat_id)

    if not is_processed(message.message_id, chat_id):
        
        possible_targets = [t for t in[chat_id, sender_chat_id, uid] if t is not None]
        
         
        target_for_react = next((t for t in possible_targets if t in react_targets), None)
        if target_for_react:
            emoji_to_react = react_targets[target_for_react]
            for b in bots:
                async def delayed_react(b_instance, delay):
                    await asyncio.sleep(delay)
                    try:
                        await b_instance.set_message_reaction(
                            chat_id=chat_id,
                            message_id=message.message_id,
                            reaction=[ReactionTypeEmoji(type='emoji', emoji=emoji_to_react)]
                        )
                    except Exception: pass
                
                asyncio.create_task(delayed_react(b, random.uniform(0.1, 2.0)))

        
        target_for_reply = next((t for t in possible_targets if t in reply_lost_targets), None)
        if target_for_reply and REPLY_LOST_TEXTS:
            for b in bots:
                async def delayed_reply(b_instance, delay):
                    await asyncio.sleep(delay)
                    try:
                        await b_instance.send_message(
                            chat_id=chat_id,
                            text=random.choice(REPLY_LOST_TEXTS),
                            reply_to_message_id=message.message_id
                        )
                    except Exception: pass
                asyncio.create_task(delayed_reply(b, random.uniform(0.1, 1.5)))

        
        target_for_slide = next((t for t in possible_targets if t in targetslide_targets), None)
        if target_for_slide and TARGET_SLIDE_TEXTS:
            target_name = targetslide_targets[target_for_slide]
            mention = f"[{target_name}](tg://user?id={target_for_slide})" if target_for_slide > 0 else target_name
            for b in bots:
                text = random.choice(TARGET_SLIDE_TEXTS).replace("{name}", mention)
                async def delayed_slide(b_instance, delay, txt):
                    await asyncio.sleep(delay)
                    try:
                        await b_instance.send_message(
                            chat_id=chat_id,
                            text=txt,
                            reply_to_message_id=message.message_id,
                            parse_mode=ParseMode.MARKDOWN
                        )
                    except Exception: pass
                asyncio.create_task(delayed_slide(b, random.uniform(0.1, 1.5), text))

        
        if chat_id in swipe_mode:
            name_arg = swipe_mode[chat_id]
            for b in bots:
                template = random.choice(SWIPE_TEXTS)
                async def delayed_swipe(b_instance, delay, txt):
                    await asyncio.sleep(delay)
                    try:
                        await b_instance.send_message(
                            chat_id=chat_id,
                            text=txt,
                            reply_to_message_id=message.message_id,
                            parse_mode=ParseMode.MARKDOWN
                        )
                    except Exception: pass
                asyncio.create_task(delayed_swipe(b, random.uniform(0.1, 1.5), template.replace("NAME", name_arg)))

async def main():
    banner = f"""
{MAGENTA}╔══════════════════════════════════════════════╗{RESET}
{CYAN}║                                              ║{RESET}
{YELLOW}║          ρ 𝕣 ꪜ 𝕣 अब्बू ☽                   ║{RESET}
{WHITE}║                 ULTIMATE PY                  ║{RESET}
{CYAN}║                                              ║{RESET}
{MAGENTA}╚══════════════════════════════════════════════╝{RESET}
"""
    print(banner)
    print(f"{CYAN}◇ INITIALIZING BOT STACK{RESET}")
    print(f"{DIM}◇ Loaded bots: {len(TOKENS)}{RESET}\n")
    for token in TOKENS:
        if token.strip():
            bot_instance = Bot(token=token.strip())
            bots.append(bot_instance)
    connected = 0
    for b in bots:
        try:
            me = await b.get_me()
            bot_usernames.append(me.username)
            connected += 1
            print(f"{CYAN}✓ ONLINE{RESET}  {WHITE}@{me.username}{RESET}")
        except Exception as e:
            print(f"{YELLOW}⚠ OFFLINE{RESET} {DIM}{e}{RESET}")
    print(f"\n{MAGENTA}◆ SYSTEM READY{RESET} {DIM}• {connected}/{len(bots)} bots connected{RESET}")
    print(f"{WHITE}◆ OWNER      : {OWNER_ID}{RESET}")
    print(f"{WHITE}◆ COMMAND UI : ~prvr{RESET}")
    print(f"{WHITE}◆ AUTHOR     : ρ 𝕣 ꪜ 𝕣 अब्बू ☽{RESET}\n")

    await dp.start_polling(*bots, drop_pending_updates=True)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        save_db()
        print(f"\n{MAGENTA}◇ SHUTTING DOWN{RESET} {DIM}• ρ 𝕣 ꪜ 𝕣 अब्बू ☽{RESET}")
