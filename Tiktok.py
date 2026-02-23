import telebot
from telebot import types
import json
import os
import time
import requests
import threading
from datetime import datetime
import SignerPy
import re
import concurrent.futures

# Replace with your actual Telegram Bot Token
API_TOKEN = "8234146841:AAG5Hi0RTf1GRnntuIt9l5KGzVb1e2abPFk"

bot = telebot.TeleBot(API_TOKEN)
DATA_FILE = "users.json"
SESSIONS_FILE = r"session.txt"
WORKING_SESSIONS_FILE = r"session2.txt"  # file to save sessions that successfully joined

# --- Translations ---

TRANSLATIONS = {
    "English": {
        "welcome_msg": (
            "🎓 *Welcome to TikTok Service Bot!*\n\n"
            "This bot helps you with TikTok services automatically.\n\n"
            "🔹 *Features:*\n"
            "• 📋 Daily Check-in (2 points/day)\n"
            "• 🎁 Redeem Codes\n"
            "• 💰 Top Up Credits\n"
            "• 🔄 Exchange Points to Credits\n"
            "• 👥 Referral Program\n"
            "• 🎬 Tutorial Videos\n"
            "• 🚀 Run Service Application\n\n"
            "📌 *Rate:* 1 Credit = 1 Run\n"
            "📌 *Exchange:* 60 Points = 1 Credit\n\n"
            "Select your language below:"
        ),
        "main_menu_title": "🏠 *Main menu Dev Ramzi 21منتعاشرش *",
        "user_id": "👤 User ID:",
        "credits": "💰 Credits:",
        "points": "🎯 Points:",
        "select_option": "Select an option below:",
        "btn_run": "🚀 Run Service",
        "btn_profile": "👤 Profile",
        "btn_checkin": "📋 Check-in",
        "btn_exchange": "🔄 Exchange",
        "btn_topup": "💰 Top Up",
        "btn_redeem": "🎁 Redeem",
        "btn_referral": "👥 Referral",
        "btn_tutorial": "🎬 Tutorial",
        "btn_lang": "🌐 Language",
        "btn_back": "🔙 Back to Menu",
        "btn_group_comments": "💬 Group Comments",
        "checkin_success": "✅ Check-in successful! You earned 2 Points.",
        "checkin_fail": "You have already checked in today!",
        "exchange_success": "✅ Exchange successful! +1 Credit",
        "exchange_fail": "❌ Need 60 Points to exchange for 1 Credit.",
        "run_success": "✅ Service started for `{}` using 1 Credit!",
        "run_fail": "❌ Not enough Credits! (Need 1 Credit)",
        "run_started": "🚀 Running TikTok service... (Logic goes here)",
        "service_complete": "✅ Service completed for {} sessions.",
        "request_username": "✍️ *Please enter the TikTok Live Link (e.g. https://vm.tiktok.com/... or @username):*",
        "request_comment_text": "✍️ *Please enter the comment text to send to the live:*",
        "comments_started": "💬 Starting group comments for `{}` with {} sessions...",
        "comments_progress": "⏳ Progress: {}/{} comments sent successfully...",
        "comments_complete": "✅ Comments Completed! {} sessions successfully sent the comment.",
        "comments_no_sessions": "⚠️ No sessions found in database!",
        "error_room_id": "❌ Could not find a live stream from this link. Make sure the user is live!",
        "profile_title": "👤 *Your Profile*",
        "name": "📛 Name:",
        "language": "🌐 Language:",
        "stats_title": "📊 *Statistics:*",
        "total_runs": "• Total Runs:",
        "successful": "• Successful:",
        "success_rate": "• Success Rate:",
        "joined": "📅 Joined:",
        "topup_msg": "💎 *Top Up Credits*\n\n1 Credit = $1 USD\n\nTo top up, please contact the admin: @YourAdminUsername",
        "redeem_msg": "🎁 *Redeem Code*\n\nPlease send the code to redeem rewards.\n_(Coming soon)_",
        "referral_msg": "👥 *Referral Program*\n\nInvite friends and earn points!\nYour Link: ",
        "coming_soon": "\n\n_(Reward system coming soon)_",
        "tutorial_msg": "🎬 *Tutorial Videos*\n\nWatch how to use this bot here:\n[Watch Video](https://youtube.com)",
        "choose_lang": "🌐 *Select Language:*",
    },
    "Arabic": {
        "welcome_msg": (
            "*مرحبا بك في بوت منتعاشرش Dz21 it's whisper' تيك توك!*\n\n"
            "يساعدك هذا البوت في خدمات تيك توك تلقائيًا.\n\n"
            "🔹 *المميزات:*\n"
            "• 📋 تسجيل دخول يومي (2 نقطة/يوم)\n"
            "• 🎁 استرداد الأكواد\n"
            "• 💰 شحن الرصيد\n"
            "• 🔄 استبدال النقاط برصيد\n"
            "• 👥 برنامج الدعوات\n"
            "• 🎬 شروحات فيديو\n"
            "• 🚀 تشغيل الخدمة\n\n"
            "📌 *السعر:* 1 رصيد = 1 تشغيل\n"
            "📌 *التحويل:* 60 نقطة = 1 رصيد\n\n"
            "اختر لغتك في الأسفل:"
        ),
        "main_menu_title": "🏠 *القائمة الرئيسية*",
        "user_id": "👤 معرف المستخدم:",
        "credits": "💰 الرصيد:",
        "points": "🎯 النقاط:",
        "select_option": "اختر خياراً أدناه:",
        "btn_run": "🚀 تشغيل الخدمة",
        "btn_profile": "👤 الملف الشخصي",
        "btn_checkin": "📋 تسجيل يومي",
        "btn_exchange": "🔄 تحويل نقاط",
        "btn_topup": "💰 شحن رصيد",
        "btn_redeem": "🎁 استرداد كود",
        "btn_referral": "👥 الدعوات",
        "btn_tutorial": "🎬 الشرح",
        "btn_lang": "🌐 اللغة",
        "btn_back": "🔙 الرجوع للقائمة",
        "btn_group_comments": "💬 تعليقات جماعية",
        "checkin_success": "✅ تم تسجيل الدخول بنجاح! كسبت نقطتين.",
        "checkin_fail": "لقد قمت بتسجيل الدخول اليوم بالفعل!",
        "exchange_success": "✅ تم التحويل بنجاح! +1 رصيد",
        "exchange_fail": "❌ تحتاج 60 نقطة للتحويل إلى 1 رصيد.",
        "run_success": "✅ تم بدء الخدمة لـ `{}` بخصم 1 رصيد!",
        "run_fail": "❌ رصيد غير كاف! (تحتاج 1 رصيد)",
        "run_started": "🚀 جاري تشغيل خدمة تيك توك...",
        "service_complete": "✅ اكتملت الخدمة لـ {} سيشن.",
        "request_username": "✍️ *الرجاء إدخال رابط البث المباشر أو اسم المستخدم (مثال: https://vm.tiktok.com/... أو @username):*",
        "request_comment_text": "✍️ *الرجاء إدخال نص التعليق الذي تريد إرساله للبث:*",
        "comments_started": "💬 جاري بدء التعليقات الجماعية للحساب `{}` باستخدام {} سيشن...",
        "comments_progress": "⏳ التقدم: {}/{} تعليقات أرسلت بنجاح...",
        "comments_complete": "✅ اكتملت التعليقات! {} سيشن أرسلت التعليق بنجاح.",
        "comments_no_sessions": "⚠️ لا توجد سيشنات في قاعدة البيانات!",
        "error_room_id": "❌ لم يتم العثور على بث مباشر من هذا الرابط. تأكد أن المستخدم في بث مباشر!",
        "profile_title": "👤 *ملفك الشخصي*",
        "name": "📛 الاسم:",
        "language": "🌐 اللغة:",
        "stats_title": "📊 *الإحصائيات:*",
        "total_runs": "• إجمالي التشغيل:",
        "successful": "• ناجحة:",
        "success_rate": "• نسبة النجاح:",
        "joined": "📅 تاريخ الانضمام:",
        "topup_msg": "💎 *شحن الرصيد*\n\n1 رصيد = 1 دولار\n\nللشحن يرجى التواصل مع الأدمن: @YourAdminUsername",
        "redeem_msg": "🎁 *استرداد كود*\n\nيرجى إرسال الكود للحصول على المكافأة.\n_(قريباً)_",
        "referral_msg": "👥 *برنامج الدعوات*\n\nادعُ أصدقاءك واكسب نقاط!\nرابطك: ",
        "coming_soon": "\n\n_(نظام المكافآت قريباً)_",
        "tutorial_msg": "🎬 *شروحات فيديو*\n\nشاهد كيفية استخدام البوت هنا:\n[شاهد الفيديو](https://youtube.com)",
        "choose_lang": "🌐 *اختر اللغة:*",
    },
}


def get_text(lang, key):
    if not lang or lang not in TRANSLATIONS:
        lang = "English"
    return TRANSLATIONS[lang].get(key, key)


# --- Data Management ---


def load_data():
    if not os.path.exists(DATA_FILE):
        return {}
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except:
        return {}


def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)


def get_user_data(user_id, name="Unknown"):
    data = load_data()
    user_id = str(user_id)
    if user_id not in data:
        now = datetime.now().strftime("%Y-%m-%d")
        data[user_id] = {
            "credits": 0.0,
            "points": 0,
            "name": name,
            "language": None,  # None means they haven't selected yet
            "total_runs": 0,
            "successful_runs": 0,
            "joined_date": now,
            "last_checkin": "",
        }
        save_data(data)
    else:
        # Ensure new fields exist for old users
        modified = False
        if "name" not in data[user_id]:
            data[user_id]["name"] = name
            modified = True
        if "language" not in data[user_id]:
            data[user_id]["language"] = None
            modified = True
        if "total_runs" not in data[user_id]:
            data[user_id]["total_runs"] = 0
            modified = True
        if "successful_runs" not in data[user_id]:
            data[user_id]["successful_runs"] = 0
            modified = True
        if "joined_date" not in data[user_id]:
            data[user_id]["joined_date"] = datetime.now().strftime("%Y-%m-%d")
            modified = True
        if "last_checkin" not in data[user_id]:
            data[user_id]["last_checkin"] = ""
            modified = True

        if modified:
            save_data(data)

    return data[user_id]


def update_user_balance(user_id, credits=0.0, points=0, run_success=False):
    data = load_data()
    user_id = str(user_id)
    if user_id not in data:
        return None

    data[user_id]["credits"] += credits
    data[user_id]["points"] += points

    if run_success:
        data[user_id]["total_runs"] += 1
        data[user_id]["successful_runs"] += 1

    save_data(data)
    return data[user_id]


def set_user_language(user_id, lang):
    data = load_data()
    user_id = str(user_id)
    if user_id in data:
        data[user_id]["language"] = lang
        save_data(data)


def perform_checkin(user_id):
    data = load_data()
    user_id = str(user_id)
    if user_id not in data:
        return False, "User not found"

    today = datetime.now().strftime("%Y-%m-%d")
    last_checkin = data[user_id].get("last_checkin", "")

    if last_checkin == today:
        return False  # Already checked in

    data[user_id]["last_checkin"] = today
    data[user_id]["points"] += 2
    save_data(data)
    return True


# --- TikTok Service Logic ---


def _extract_username_from_target(raw_target, final_url=None):
    """
    Extracts TikTok username from user input or resolved URL.
    """
    candidates = [raw_target or "", final_url or ""]

    for candidate in candidates:
        match = re.search(r"tiktok\.com/@([A-Za-z0-9._]+)", candidate)
        if match:
            return match.group(1)

    cleaned = (raw_target or "").strip()
    if cleaned.startswith("@"):
        return cleaned[1:]
    if "tiktok.com" not in cleaned and not cleaned.startswith("http"):
        return cleaned

    return None


def get_live_ids(query):
    """
    Returns (room_id, anchor_id, username_guess) for the target live.
    """
    try:
        url = query
        username_guess = None
        # If input is just a username (e.g. "user123"), construct the live URL
        if "tiktok.com" not in query and not query.startswith("http"):
            if query.startswith("@"):
                query = query[1:]
            username_guess = query
            url = f"https://www.tiktok.com/@{query}/live"

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
            "Referer": "https://www.tiktok.com/",
            "Accept-Language": "en-US,en;q=0.9",
        }

        # Follow redirects to get the final URL (handles vm.tiktok.com etc)
        resp = requests.get(url, headers=headers, allow_redirects=True, timeout=10)
        final_url = resp.url
        html_content = resp.text or ""
        username_guess = username_guess or _extract_username_from_target(query, final_url)

        # Method 1: Check URL for room_id (common after redirect)
        room_id = None
        match = re.search(r"room_id=(\d+)", final_url)
        if match:
            room_id = match.group(1)

        # Method 2: Check HTML content for "roomId":"12345"
        if not room_id:
            for pattern in (
                r'"roomId":"(\d+)"',
                r'"room_id":"(\d+)"',
                r'"webcast_room_id":"(\d+)"',
                r'"roomId"\s*:\s*(\d+)',
                r'"room_id"\s*:\s*(\d+)',
            ):
                match = re.search(pattern, html_content)
                if match:
                    room_id = match.group(1)
                    break

        anchor_id = None
        for pattern in (
            r'"anchor_id":"(\d+)"',
            r'"anchorId":"(\d+)"',
            r'"ownerUserId":"(\d+)"',
            r'"owner_user_id":"(\d+)"',
            r'"owner_id":"(\d+)"',
        ):
            match = re.search(pattern, html_content)
            if match:
                anchor_id = match.group(1)
                break

        # Fallback: fetch profile page and extract userId
        if not anchor_id and username_guess:
            profile_url = f"https://www.tiktok.com/@{username_guess}"
            try:
                prof_resp = requests.get(profile_url, headers=headers, allow_redirects=True, timeout=8)
                prof_html = prof_resp.text or ""
                match = re.search(r'"userId"\s*:\s*"?(?P<id>\d+)"?', prof_html)
                if match:
                    anchor_id = match.group("id")
            except Exception:
                pass

        return room_id, anchor_id, username_guess
    except Exception as e:
        print(f"Error fetching Room ID: {e}")
        return None, None, None


def get_room_id(query):
    room_id, _, _ = get_live_ids(query)
    return room_id


def _normalize_session_id(raw_value):
    """
    Supports raw sessionid or cookie-like strings and extracts sessionid token.
    """
    if raw_value is None:
        return None

    text = str(raw_value).strip().strip('"').strip("'")
    if not text:
        return None

    match = re.search(r"(?:^|[;\s])sessionid=([^;\s]+)", text, re.IGNORECASE)
    if match:
        return match.group(1).strip()

    match = re.search(r"sessionid%3D([^;&\s]+)", text, re.IGNORECASE)
    if match:
        try:
            return requests.utils.unquote(match.group(1)).strip()
        except Exception:
            return match.group(1).strip()

    return text


def _dedupe_preserve_order(items):
    out = []
    seen = set()
    for item in items:
        if item and item not in seen:
            seen.add(item)
            out.append(item)
    return out


def load_sessions():
    if not os.path.exists(SESSIONS_FILE):
        return []

    try:
        with open(SESSIONS_FILE, "r", encoding="utf-8", errors="ignore") as f:
            raw_lines = f.read().splitlines()
        normalized = [_normalize_session_id(x) for x in raw_lines]
        return _dedupe_preserve_order([x for x in normalized if x])
    except Exception:
        return []


def save_working_sessions(sessions, filename=WORKING_SESSIONS_FILE):
    """
    Save the provided sessions (one per line) into filename.
    Deduplicates while preserving order.
    """
    try:
        to_save = _dedupe_preserve_order(sessions)
        with open(filename, "w", encoding="utf-8") as f:
            for s in to_save:
                f.write(f"{s}\n")
    except Exception:
        pass


# --- Structured API Client ---

JOIN_ENTER_ENDPOINTS = [
    "https://webcast22-normal-c-alisg.tiktokv.com/webcast/room/enter/",
    "https://webcast16-normal-c-alisg.tiktokv.com/webcast/room/enter/",
    "https://webcast.tiktokv.com/webcast/room/enter/",
]

JOIN_FALLBACK_CHAT_ENDPOINT = (
    "https://webcast22-normal-c-alisg.tiktokv.com/webcast/room/chat/"
)

# Build chat endpoints from enter endpoints plus fallback
CHAT_ENDPOINTS = [u.replace("/enter/", "/chat/") for u in JOIN_ENTER_ENDPOINTS] + [
    JOIN_FALLBACK_CHAT_ENDPOINT
]

JOIN_BASE_PARAMS = {
    "iid": "7603130401629112082",
    "device_id": "7594162635579426305",
    "ac": "wifi",
    "channel": "googleplay",
    "aid": "1233",
    "app_name": "musical_ly",
    "version_code": "280605",
    "version_name": "28.6.5",
    "device_platform": "android",
    "ab_version": "28.6.5",
    "ssmix": "a",
    "device_type": "RMX3263",
    "device_brand": "realme",
    "language": "ar",
    "app_language": "ar",
    "region": "EG",
    "os_api": "30",
    "os_version": "11",
    "openudid": "be80eb97170154c6",
    "manifest_version_code": "2022806050",
    "resolution": "720*1504",
    "dpi": "320",
    "update_version_code": "2022806050",
    "app_type": "normal",
    "sys_region": "EG",
    "mcc_mnc": "60202",
    "timezone_name": "Africa/Cairo",
    "carrier_region_v2": "602",
    "carrier_region": "EG",
    "os_api": "30",
    "timezone_offset": "7200",
    "build_number": "28.6.5",
    "host_abi": "arm64-v8a",
    "locale": "ar",
    "cdid": "75a251d4-56f0-4fda-aa2e-271789e85f6b",
    "webcast_sdk_version": "2770",
    "webcast_language": "ar",
    "webcast_locale": "ar_EG",
    "effect_sdk_version": "0.0.0",
    "current_network_quality_info": '{"tcp_rtt":71,"quic_rtt":71,"http_rtt":291,"downstream_throughput_kbps":1400,"quic_send_loss_rate":-1,"quic_receive_loss_rate":-1,"net_effective_connection_type":4,"video_download_speed":482}',
}


def get_join_params():
    """
    Generates fresh request params expected by TikTok webcast mobile endpoints.
    """
    now_ms = int(time.time() * 1000)
    params = JOIN_BASE_PARAMS.copy()
    params["_rticket"] = str(now_ms)
    params["ts"] = str(now_ms // 1000)
    return params


def get_headers(session_id=None):
    """
    Constructs mobile-style headers for webcast endpoints.
    """
    unix_time = str(int(time.time() * 1000))
    headers = {
        "User-Agent": "com.zhiliaoapp.musically/2022806050 (Linux; U; Android 11; ar_EG; RMX3263; Build/RP1A.201005.001; Cronet/TTNetVersion:d23bd114 2023-01-13 QuicVersion:5f23035d 2022-11-23)",
        "Accept-Encoding": "gzip, deflate",
        "Accept": "*/*",
        "Connection": "Keep-Alive",
        "sdk-version": "2",
        "multi_login": "1",
        "passport-sdk-version": "19",
        "x-ss-req-ticket": unix_time,
        "x-tt-multi-sids": "",
        "x-tt-trace-id": f"00-{unix_time}-{unix_time}-01",
        "x-bd-kmsv": "0",
        "x-vc-bdturing-sdk-version": "2.2.1.i18n",
        "x-tt-dm-status": "login=1;ct=1;rt=1",
        "content-type": "application/x-www-form-urlencoded; charset=UTF-8",
    }

    if session_id:
        headers["Cookie"] = f"sessionid={session_id}; sessionid_ss={session_id}"
        headers["x-tt-multi-sids"] = f"7577796083964888065%3A{session_id}"
        headers["x-device-trusted"] = "1"

    return headers


def _is_join_success(resp):
    """
    Interprets TikTok webcast response success for join-like calls.
    """
    if not (200 <= resp.status_code < 300):
        return False

    try:
        data = resp.json()
    except ValueError:
        return True

    status_code = data.get("status_code")
    if status_code in (0, None):
        return True

    return False


def send_join_request(session_id, room_id, anchor_id=""):
    """
    Sends a join-room request using sessionid-based mobile headers.

    Added retries and small backoff to improve chance of joining.
    """
    params = get_join_params()
    base_headers = get_headers(session_id)

    enter_payload = {
        "room_id": str(room_id),
        "anchor_id": str(anchor_id or ""),
        "client_start_timestamp_millisecond": str(int(time.time() * 1000)),
        "request_id": f"req_{int(time.time() * 1000)}",
    }

    # number of attempts per endpoint loop
    attempts = 2
    for attempt in range(attempts):
        for url in JOIN_ENTER_ENDPOINTS:
            try:
                req_headers = base_headers.copy()

                # Sign the request with SignerPy
                try:
                    sig = SignerPy.sign(params=params, payload=enter_payload, url=url)
                    if isinstance(sig, dict):
                        for key in ("x-argus", "x-gorgon", "x-khronos", "x-ladon"):
                            val = sig.get(key)
                            if val:
                                req_headers[key] = val
                except Exception:
                    pass

                resp = requests.post(
                    url, params=params, data=enter_payload, headers=req_headers, timeout=10
                )
                if _is_join_success(resp):
                    return True
            except requests.RequestException:
                pass

        # small jitter/backoff between attempts
        time.sleep(0.15 + (0.05 * attempt))

    return False


def send_comment_request(session_id, room_id, anchor_id, comment_text):
    """
    Sends a chat/comment request using sessionid-based mobile headers.

    Added retries and small backoff to improve comment success rate.
    """
    params = get_join_params()
    base_headers = get_headers(session_id)

    payload = {
        "room_id": str(room_id),
        "emotes_with_index": "",
        "anchor_id": str(anchor_id or ""),
        "is_ad": "0",
        "input_type": "0",
        "enter_source": "",
        "post_anyway": "0",
        "client_start_timestamp_millisecond": str(int(time.time() * 1000)),
        "content": comment_text,
        "enter_method": "live_cover",
        "enter_from_merge": "live_merge",
        "tag": "live_ad",
        "request_id": f"req_{int(time.time() * 1000)}",
    }

    attempts = 2
    for attempt in range(attempts):
        for url in CHAT_ENDPOINTS:
            try:
                req_headers = base_headers.copy()

                # Sign the request with SignerPy (adds x-argus/x-gorgon/x-khronos/x-ladon)
                try:
                    sig = SignerPy.sign(params=params, payload=payload, url=url)
                    if isinstance(sig, dict):
                        for key in ("x-argus", "x-gorgon", "x-khronos", "x-ladon"):
                            val = sig.get(key)
                            if val:
                                req_headers[key] = val
                except Exception:
                    pass

                resp = requests.post(
                    url, params=params, data=payload, headers=req_headers, timeout=10
                )
                if _is_join_success(resp):
                    return True
            except requests.RequestException:
                pass

        time.sleep(0.15 + (0.05 * attempt))

    return False


def run_service_thread(chat_id, username, lang, sessions, status_msg):
    try:
        room_id, anchor_id, resolved_username = get_live_ids(username)

        if not room_id:
            bot.edit_message_text(
                get_text(lang, "error_room_id"),
                chat_id=chat_id,
                message_id=status_msg.message_id,
                parse_mode="Markdown",
            )
            time.sleep(2)
            show_main_menu(chat_id, chat_id)
            return

        total_sessions = len(sessions)
        target_label = resolved_username or username
        anchor_line = f" | Anchor: `{anchor_id}`" if anchor_id else ""
        bot.edit_message_text(
            f"✅ Room ID found: `{room_id}`{anchor_line}\n🚀 Joining with {total_sessions} sessions...",
            chat_id=chat_id,
            message_id=status_msg.message_id,
            parse_mode="Markdown",
        )

        joined_sessions = []

        # Use as many workers as sessions (bounded) to ensure all sessions get attempted quickly
        max_workers = min(200, max(1, total_sessions))
        with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {
                executor.submit(send_join_request, session, room_id, anchor_id): session
                for session in sessions
            }

            for i, future in enumerate(concurrent.futures.as_completed(futures)):
                try:
                    is_success = future.result()
                except Exception:
                    is_success = False

                if is_success:
                    joined_sessions.append(futures[future])

                # Update UI every 5 completions or at the end
                if i % 5 == 0 or i == total_sessions - 1:
                    try:
                        progress = (i + 1) / total_sessions
                        bar_length = 10
                        filled_length = int(bar_length * progress)
                        bar = "█" * filled_length + "░" * (bar_length - filled_length)
                        percent = int(progress * 100)

                        status_text = (
                            f"⏳ *Service Running...*\n"
                            f"Target: `{target_label}`\n"
                            f"Progress: `{bar}` {percent}%\n"
                            f"Joined: {len(joined_sessions)}/{total_sessions}"
                        )

                        bot.edit_message_text(
                            chat_id=chat_id,
                            message_id=status_msg.message_id,
                            text=status_text,
                            parse_mode="Markdown",
                        )
                    except:
                        pass

        if not joined_sessions:
            bot.edit_message_text(
                "❌ No sessions could join this live.",
                chat_id=chat_id,
                message_id=status_msg.message_id,
            )
            time.sleep(2)
            show_main_menu(chat_id, chat_id, message_id=status_msg.message_id)
            return

        # Save working sessions to session2.txt
        try:
            save_working_sessions(joined_sessions, filename=WORKING_SESSIONS_FILE)
        except Exception:
            pass

        # Final Success Message
        bot.edit_message_text(
            get_text(lang, "service_complete").format(len(joined_sessions)),
            chat_id=chat_id,
            message_id=status_msg.message_id,
            parse_mode="Markdown",
        )
        time.sleep(1.5)

        # Show Main Menu AFTER completion
        user_id = chat_id
        show_main_menu(chat_id, user_id, message_id=status_msg.message_id)

    except Exception as e:
        print(f"Error in thread: {e}")


def comments_service_thread(chat_id, username, comment_text, lang, sessions, status_msg):
    """
    Improved comments flow:
    - Resolves live (room_id, anchor_id) from username / link (same method as run_service)
    - Attempts a join wave with all sessions, collects sessions that successfully join
    - Uses only the joined sessions to post comments (parallel)
    - Updates progress to the user during both phases
    """
    try:
        room_id, anchor_id, resolved_username = get_live_ids(username)

        if not room_id:
            bot.edit_message_text(
                get_text(lang, "error_room_id"),
                chat_id=chat_id,
                message_id=status_msg.message_id,
                parse_mode="Markdown",
            )
            time.sleep(2)
            show_main_menu(chat_id, chat_id)
            return

        total_sessions = len(sessions)
        target_label = resolved_username or username
        bot.edit_message_text(
            get_text(lang, "comments_started").format(target_label, total_sessions),
            chat_id=chat_id,
            message_id=status_msg.message_id,
            parse_mode="Markdown",
        )

        # Phase 1: Join wave (to check which sessions can join the live)
        joined_sessions = []
        join_workers = min(200, max(1, total_sessions))
        with concurrent.futures.ThreadPoolExecutor(max_workers=join_workers) as executor:
            join_futures = {
                executor.submit(send_join_request, session, room_id, anchor_id): session
                for session in sessions
            }

            for i, fut in enumerate(concurrent.futures.as_completed(join_futures)):
                try:
                    ok = fut.result()
                except Exception:
                    ok = False

                if ok:
                    joined_sessions.append(join_futures[fut])

                # Update join progress every few iterations
                if i % 5 == 0 or i == total_sessions - 1:
                    try:
                        bot.edit_message_text(
                            f"🔗 Checking sessions...\nJoined: {len(joined_sessions)}/{total_sessions}",
                            chat_id=chat_id,
                            message_id=status_msg.message_id,
                            parse_mode="Markdown",
                        )
                    except:
                        pass

        if not joined_sessions:
            # No sessions could join; notify and return
            bot.edit_message_text(
                "❌ No sessions could join this live. Cannot send comments.",
                chat_id=chat_id,
                message_id=status_msg.message_id,
                parse_mode="Markdown",
            )
            time.sleep(2)
            show_main_menu(chat_id, chat_id, message_id=status_msg.message_id)
            return

        # Save working sessions to session2.txt (those that joined)
        try:
            save_working_sessions(joined_sessions, filename=WORKING_SESSIONS_FILE)
        except Exception:
            pass

        # Phase 2: Send comments using joined sessions
        successful = []
        total_to_comment = len(joined_sessions)
        comment_workers = min(200, max(1, total_to_comment))
        with concurrent.futures.ThreadPoolExecutor(max_workers=comment_workers) as executor:
            comment_futures = {
                executor.submit(send_comment_request, session, room_id, anchor_id, comment_text): session
                for session in joined_sessions
            }

            for i, fut in enumerate(concurrent.futures.as_completed(comment_futures)):
                try:
                    ok = fut.result()
                except Exception:
                    ok = False

                if ok:
                    successful.append(comment_futures[fut])

                # Update comment progress periodically
                if i % 5 == 0 or i == total_to_comment - 1:
                    try:
                        bot.edit_message_text(
                            get_text(lang, "comments_progress").format(len(successful), total_to_comment),
                            chat_id=chat_id,
                            message_id=status_msg.message_id,
                            parse_mode="Markdown",
                        )
                    except:
                        pass

        # Final message
        bot.edit_message_text(
            get_text(lang, "comments_complete").format(len(successful)),
            chat_id=chat_id,
            message_id=status_msg.message_id,
            parse_mode="Markdown",
        )
        time.sleep(1.5)
        show_main_menu(chat_id, chat_id, message_id=status_msg.message_id)
    except Exception as e:
        print(f"Error in comments thread: {e}")


# --- Session validation / test helpers ---


def test_session_on_room(session_id, room_id, anchor_id="", comment_text=None, do_comment=False):
    """
    Try to use a single session to join room_id and (optionally) post a comment.
    Returns a dict:
      {
        "session": session_id,
        "joined": True/False,
        "commented": True/False/None,
        "error": "<optional error info>"
      }
    Uses existing send_join_request and send_comment_request functions.
    """
    result = {"session": session_id, "joined": False, "commented": None, "error": None}
    try:
        # Try join
        joined = send_join_request(session_id, room_id, anchor_id)
        result["joined"] = bool(joined)

        # If requested, try comment (attempt even if join returned False,
        # because some endpoints may accept chat even when join fails)
        if do_comment:
            try:
                commented = send_comment_request(session_id, room_id, anchor_id, comment_text)
                result["commented"] = bool(commented)
            except Exception as e:
                result["commented"] = False
                result["error"] = f"comment_error:{e}"
    except Exception as e:
        result["error"] = str(e)
    return result


def validate_sessions_on_room(sessions, room_id, anchor_id="", comment_text=None, do_comment=False, max_workers=12):
    """
    Validate many sessions in parallel against a specific room_id.
    Returns a list of result dicts (see test_session_on_room).
    """
    results = []
    if not sessions:
        return results

    with concurrent.futures.ThreadPoolExecutor(max_workers=min(max_workers, len(sessions))) as executor:
        future_map = {
            executor.submit(test_session_on_room, sess, room_id, anchor_id, comment_text, do_comment): sess
            for sess in sessions
        }
        for fut in concurrent.futures.as_completed(future_map):
            try:
                res = fut.result()
            except Exception as e:
                res = {"session": future_map[fut], "joined": False, "commented": None, "error": str(e)}
            results.append(res)

    return results


def find_live_and_validate(target, do_comment=False, comment_text=None, max_workers=12):
    """
    Convenience helper:
      - Calls get_live_ids(target) to resolve room_id and anchor_id.
      - If room found, runs validate_sessions_on_room on all sessions loaded from session.txt.
    Returns:
      (room_id, anchor_id, sessions_results) where sessions_results is the list returned by validate_sessions_on_room.
    If room not found returns (None, None, []).
    """
    room_id, anchor_id, username_guess = get_live_ids(target)
    if not room_id:
        return None, None, []

    sessions = load_sessions()
    if not sessions:
        return room_id, anchor_id, []

    results = validate_sessions_on_room(
        sessions, room_id, anchor_id=anchor_id or "", comment_text=comment_text, do_comment=do_comment, max_workers=max_workers
    )
    return room_id, anchor_id, results


def summarize_validation_results(results):
    """
    Simple summary helper returning counts:
    {
      "total": N,
      "joined": x,
      "commented": y,
      "failed": z
    }
    """
    total = len(results)
    joined = sum(1 for r in results if r.get("joined"))
    commented = sum(1 for r in results if r.get("commented"))
    failed = sum(1 for r in results if not r.get("joined") and not r.get("commented"))
    return {"total": total, "joined": joined, "commented": commented, "failed": failed}


# --- Keyboards ---


def language_keyboard():
    markup = types.InlineKeyboardMarkup(row_width=2)
    btn_en = types.InlineKeyboardButton("🇺🇸 English", callback_data="lang_English")
    btn_ar = types.InlineKeyboardButton("🇸🇦 العربية", callback_data="lang_Arabic")
    markup.add(btn_en, btn_ar)
    return markup


def main_menu_keyboard(lang):
    markup = types.InlineKeyboardMarkup(row_width=2)

    # Row 1: Run Service (Full Width)
    btn_run = types.InlineKeyboardButton(get_text(lang, "btn_run"), callback_data="run_service")
    markup.add(btn_run)

    # Row 2: Profile & Check-in
    btn_profile = types.InlineKeyboardButton(get_text(lang, "btn_profile"), callback_data="profile")
    btn_checkin = types.InlineKeyboardButton(get_text(lang, "btn_checkin"), callback_data="checkin")
    markup.add(btn_profile, btn_checkin)

    # Row 3: Top Up & Redeem
    btn_topup = types.InlineKeyboardButton(get_text(lang, "btn_topup"), callback_data="top_up")
    btn_redeem = types.InlineKeyboardButton(get_text(lang, "btn_redeem"), callback_data="redeem")
    markup.add(btn_topup, btn_redeem)

    # Row 4: Exchange & Referral
    btn_exchange = types.InlineKeyboardButton(get_text(lang, "btn_exchange"), callback_data="exchange")
    btn_referral = types.InlineKeyboardButton(get_text(lang, "btn_referral"), callback_data="referral")
    markup.add(btn_exchange, btn_referral)

    # Row 5: Tutorial & Language
    btn_tutorial = types.InlineKeyboardButton(get_text(lang, "btn_tutorial"), callback_data="tutorial")
    btn_lang = types.InlineKeyboardButton(get_text(lang, "btn_lang"), callback_data="change_lang")
    markup.add(btn_tutorial, btn_lang)

    # Row 6: Group Comments (new)
    btn_group_comments = types.InlineKeyboardButton(get_text(lang, "btn_group_comments"), callback_data="group_comments")
    markup.add(btn_group_comments)

    return markup


def back_button_keyboard(lang):
    markup = types.InlineKeyboardMarkup()
    btn_back = types.InlineKeyboardButton(get_text(lang, "btn_back"), callback_data="back_to_menu")
    markup.add(btn_back)
    return markup


# --- Handlers ---


@bot.message_handler(commands=["start"])
def send_welcome(message):
    user_id = message.from_user.id
    first_name = message.from_user.first_name
    last_name = message.from_user.last_name if message.from_user.last_name else ""
    full_name = f"{first_name} {last_name}".strip()

    user_data = get_user_data(user_id, name=full_name)

    # If language not selected, show language menu
    if not user_data.get("language"):
        # Show English welcome by default or generic
        text = get_text("English", "welcome_msg")
        bot.send_message(
            message.chat.id,
            text,
            reply_markup=language_keyboard(),
            parse_mode="Markdown",
        )
    else:
        # Show Main Menu
        show_main_menu(message.chat.id, user_id)


def show_main_menu(chat_id, user_id, message_id=None):
    user_data = get_user_data(user_id)
    lang = user_data.get("language", "English")

    text = (
        f"{get_text(lang, 'main_menu_title')}\n\n"
        f"{get_text(lang, 'user_id')} `{user_id}`\n"
        f"{get_text(lang, 'credits')} `{user_data['credits']:.1f}`\n"
        f"{get_text(lang, 'points')} `{user_data['points']}`\n\n"
        f"{get_text(lang, 'select_option')}"
    )

    if message_id:
        try:
            bot.edit_message_text(
                chat_id=chat_id,
                message_id=message_id,
                text=text,
                reply_markup=main_menu_keyboard(lang),
                parse_mode="Markdown",
            )
        except:
            pass
    else:
        bot.send_message(chat_id, text, reply_markup=main_menu_keyboard(lang), parse_mode="Markdown")


def process_run_service(message, original_msg=None):
    user_id = message.from_user.id
    username = message.text.strip()
    user_data = get_user_data(user_id)
    lang = user_data.get("language", "English")

    # Delete user's message to keep chat clean
    try:
        bot.delete_message(message.chat.id, message.message_id)
    except:
        pass

    # Basic Validation (optional)
    if not username:
        return  # Or ask again

    cost_credits = 1.0

    # Special Access for User ID 5129972694 or Username 'itsRabehX' (Free Forever)
    is_free_user = (str(user_id) == "5129972694" or message.from_user.username == "itsRabehX")

    if is_free_user or user_data["credits"] >= cost_credits:
        # Deduct credits ONLY if not the free user
        if not is_free_user:
            update_user_balance(user_id, credits=-cost_credits, run_success=True)
        else:
            # Still update stats but don't deduct credits
            update_user_balance(user_id, credits=0, run_success=True)

        # Show Success Messages
        service_msg = get_text(lang, "run_success").format(username)

        if original_msg:
            status_msg = bot.edit_message_text(
                service_msg,
                chat_id=original_msg.chat.id,
                message_id=original_msg.message_id,
                parse_mode="Markdown",
            )
        else:
            status_msg = bot.send_message(message.chat.id, service_msg, parse_mode="Markdown")

        # Load sessions and Start Thread
        sessions = load_sessions()
        if not sessions:
            bot.edit_message_text("⚠️ No sessions found in database!", chat_id=message.chat.id, message_id=status_msg.message_id)
            time.sleep(2)
            show_main_menu(message.chat.id, user_id, message_id=status_msg.message_id)
        else:
            threading.Thread(target=run_service_thread, args=(message.chat.id, username, lang, sessions, status_msg)).start()
    else:
        fail_msg = get_text(lang, "run_fail")
        if original_msg:
            bot.edit_message_text(fail_msg, chat_id=original_msg.chat.id, message_id=original_msg.message_id, parse_mode="Markdown")
            time.sleep(2)
            show_main_menu(message.chat.id, user_id, message_id=original_msg.message_id)
        else:
            bot.send_message(message.chat.id, fail_msg, parse_mode="Markdown")
            show_main_menu(message.chat.id, user_id)


def process_group_comments_step_comment(message, original_msg, username):
    """
    After username is provided, ask for comment text and then start comments.
    """
    user_id = message.from_user.id
    user_data = get_user_data(user_id)
    lang = user_data.get("language", "English")

    # Delete user's message to keep chat clean
    try:
        bot.delete_message(message.chat.id, message.message_id)
    except:
        pass

    comment_text = message.text.strip()
    if not comment_text:
        # nothing to do
        show_main_menu(message.chat.id, user_id, message_id=original_msg.message_id)
        return

    # Notify starting and start thread
    status_msg = bot.edit_message_text(
        get_text(lang, "comments_started").format(username, 0),
        chat_id=original_msg.chat.id,
        message_id=original_msg.message_id,
        parse_mode="Markdown",
    )

    sessions = load_sessions()
    if not sessions:
        bot.edit_message_text(get_text(lang, "comments_no_sessions"), chat_id=original_msg.chat.id, message_id=status_msg.message_id)
        time.sleep(2)
        show_main_menu(original_msg.chat.id, user_id, message_id=status_msg.message_id)
        return

    threading.Thread(
        target=comments_service_thread,
        args=(original_msg.chat.id, username, comment_text, lang, sessions, status_msg),
    ).start()


def process_group_comments_step_username(message, original_msg=None):
    """
    After pressing group_comments, this gets username then asks for comment text.
    """
    user_id = message.from_user.id
    user_data = get_user_data(user_id)
    lang = user_data.get("language", "English")

    username = message.text.strip()
    # Try to delete user's message
    try:
        bot.delete_message(message.chat.id, message.message_id)
    except:
        pass

    if not username:
        show_main_menu(message.chat.id, user_id, message_id=original_msg.message_id)
        return

    # Ask for comment text
    msg = bot.edit_message_text(
        chat_id=original_msg.chat.id,
        message_id=original_msg.message_id,
        text=get_text(lang, "request_comment_text"),
        reply_markup=back_button_keyboard(lang),
        parse_mode="Markdown",
    )
    bot.register_next_step_handler(msg, lambda m: process_group_comments_step_comment(m, msg, username))


@bot.callback_query_handler(func=lambda call: True)
def callback_query(call):
    user_id = call.from_user.id
    user_data = get_user_data(user_id)
    lang = user_data.get("language", "English")

    # Language Selection
    if call.data.startswith("lang_"):
        new_lang = call.data.split("_")[1]
        set_user_language(user_id, new_lang)
        try:
            bot.answer_callback_query(call.id, f"Language set to {new_lang}")
        except:
            pass
        show_main_menu(call.message.chat.id, user_id, call.message.message_id)
        return

    if call.data == "change_lang":
        text = get_text(lang, "choose_lang")
        try:
            bot.edit_message_text(
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                text=text,
                reply_markup=language_keyboard(),
                parse_mode="Markdown",
            )
        except:
            pass
        return

    if call.data == "back_to_menu":
        bot.clear_step_handler_by_chat_id(call.message.chat.id)
        show_main_menu(call.message.chat.id, user_id, call.message.message_id)

    elif call.data == "checkin":
        success = perform_checkin(user_id)
        if success:
            msg = get_text(lang, "checkin_success")
            try:
                bot.answer_callback_query(call.id, msg, show_alert=True)
            except:
                pass
            show_main_menu(call.message.chat.id, user_id, call.message.message_id)
        else:
            msg = get_text(lang, "checkin_fail")
            try:
                bot.answer_callback_query(call.id, msg, show_alert=True)
            except:
                pass

    elif call.data == "exchange":
        # 60 Points = 1 Credit
        if user_data["points"] >= 60:
            update_user_balance(user_id, points=-60, credits=1.0)
            msg = get_text(lang, "exchange_success")
            try:
                bot.answer_callback_query(call.id, msg, show_alert=True)
            except:
                pass
            show_main_menu(call.message.chat.id, user_id, call.message.message_id)
        else:
            msg = get_text(lang, "exchange_fail")
            try:
                bot.answer_callback_query(call.id, msg, show_alert=True)
            except:
                pass

    elif call.data == "profile":
        total = user_data.get("total_runs", 0)
        success = user_data.get("successful_runs", 0)
        rate = (success / total * 100) if total > 0 else 0.0

        text = (
            f"{get_text(lang, 'profile_title')}\n\n"
            f"{get_text(lang, 'user_id')} `{user_id}`\n"
            f"{get_text(lang, 'name')} {user_data.get('name', 'Unknown')}\n"
            f"{get_text(lang, 'language')} {lang}\n\n"
            f"{get_text(lang, 'credits')} `{user_data['credits']:.1f}`\n"
            f"{get_text(lang, 'points')} `{user_data['points']}`\n\n"
            f"{get_text(lang, 'stats_title')}\n"
            f"{get_text(lang, 'total_runs')} {total}\n"
            f"{get_text(lang, 'successful')} {success}\n"
            f"{get_text(lang, 'success_rate')} {rate:.1f}%\n\n"
            f"{get_text(lang, 'joined')} {user_data.get('joined_date', 'Unknown')}"
        )
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=text,
            reply_markup=back_button_keyboard(lang),
            parse_mode="Markdown",
        )

    elif call.data == "run_service":
        # Step 1: Check balance first
        cost_credits = 1.0

        # Check if user is free user (ID or Username)
        is_free_user = (str(user_id) == "5129972694" or call.from_user.username == "itsRabehX")

        if not is_free_user and user_data["credits"] < cost_credits:
            try:
                bot.answer_callback_query(call.id, get_text(lang, "run_fail"), show_alert=True)
            except:
                pass
            return

        # Step 2: Ask for Username
        msg = bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=get_text(lang, "request_username"),
            reply_markup=back_button_keyboard(lang),
            parse_mode="Markdown",
        )
        bot.register_next_step_handler(msg, lambda m: process_run_service(m, msg))

    elif call.data == "top_up":
        text = get_text(lang, "topup_msg")
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=text,
            reply_markup=back_button_keyboard(lang),
            parse_mode="Markdown",
        )

    elif call.data == "redeem":
        text = get_text(lang, "redeem_msg")
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=text,
            reply_markup=back_button_keyboard(lang),
            parse_mode="Markdown",
        )

    elif call.data == "referral":
        try:
            bot_username = bot.get_me().username
        except Exception:
            bot_username = ""
        text = (
            get_text(lang, "referral_msg")
            + f"`https://t.me/{bot_username}?start={user_id}`"
            + get_text(lang, "coming_soon")
        )
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=text,
            reply_markup=back_button_keyboard(lang),
            parse_mode="Markdown",
        )

    elif call.data == "tutorial":
        text = get_text(lang, "tutorial_msg")
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=text,
            reply_markup=back_button_keyboard(lang),
            parse_mode="Markdown",
        )

    elif call.data == "group_comments":
        # Ask for username/link first
        msg = bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=get_text(lang, "request_username"),
            reply_markup=back_button_keyboard(lang),
            parse_mode="Markdown",
        )
        bot.register_next_step_handler(msg, lambda m: process_group_comments_step_username(m, msg))


# --- Admin Commands ---
@bot.message_handler(commands=["add_credit"])
def add_credit(message):
    try:
        parts = message.text.split()
        target_id = parts[1]
        amount = float(parts[2])

        update_user_balance(target_id, credits=amount)
        bot.reply_to(message, f"✅ Added {amount} credits to user {target_id}.")
        try:
            bot.send_message(target_id, f"💰 You received {amount} Credits!")
        except:
            pass
    except:
        bot.reply_to(message, "Usage: /add_credit <user_id> <amount>")


@bot.message_handler(commands=["add_point"])
def add_point(message):
    try:
        parts = message.text.split()
        target_id = parts[1]
        amount = int(parts[2])

        update_user_balance(target_id, points=amount)
        bot.reply_to(message, f"✅ Added {amount} points to user {target_id}.")
        try:
            bot.send_message(target_id, f"🎯 You received {amount} Points!")
        except:
            pass
    except:
        bot.reply_to(message, "Usage: /add_point <user_id> <amount>")


print("Bot is running...")

# Set Menu Commands
bot.set_my_commands(
    [
        types.BotCommand("/start", "🏠 Main Menu"),
        types.BotCommand("/profile", "👤 My Profile"),
        types.BotCommand("/add_credit", "💰 Add Credit (Admin)"),
    ]
)

bot.remove_webhook()
bot.polling()