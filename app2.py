"""
CLC Admin Scheduling Tool v8 (Ultimate Edition)
- Merged all features from v6 (Teacher View, CSV Export, Full Settings)
- Integrated new features: 15-min intervals, exactly early join times, order swapping
- Full dynamic Google Meet link binding
- Taiwan timezone handling and full timezone name display
- Highly readable and expanded formatting
"""

import streamlit as st
import json
import os
import copy
from datetime import datetime

st.set_page_config(
    page_title="CLC 口試排程管理", 
    page_icon="🎓",
    layout="centered", 
    initial_sidebar_state="collapsed"
)

# ══════════════════════════════════════════════════════
# SECRETS & CONSTANTS
# ══════════════════════════════════════════════════════
ADMIN_PW = st.secrets.get("admin_password", "CLC2026")
ADMIN_EMAIL = st.secrets.get("admin_email", "clc@ncku.edu.tw")

# ══════════════════════════════════════════════════════
# COUNTRY → TIMEZONE INFO (Fully Expanded for Readability)
# ══════════════════════════════════════════════════════
COUNTRY_INFO = {
    "台灣": {
        "abbr": "TST",
        "offset": 8,
        "group": "asia",
        "zh_name": "台灣標準時間 (Taiwan Standard Time)"
    },
    "日本": {
        "abbr": "JST",
        "offset": 9,
        "group": "asia",
        "zh_name": "日本標準時間 (Japan Standard Time)"
    },
    "越南": {
        "abbr": "ICT",
        "offset": 7,
        "group": "asia",
        "zh_name": "中南半島時間 (Indochina Time)"
    },
    "澳洲": {
        "abbr": "AEST",
        "offset": 10,
        "group": "asia",
        "zh_name": "澳洲東部標準時間 (Aus. Eastern Standard Time)"
    },
    "韓國": {
        "abbr": "KST",
        "offset": 9,
        "group": "asia",
        "zh_name": "韓國標準時間 (Korea Standard Time)"
    },
    "新加坡": {
        "abbr": "SGT",
        "offset": 8,
        "group": "asia",
        "zh_name": "新加坡標準時間 (Singapore Standard Time)"
    },
    "泰國": {
        "abbr": "ICT",
        "offset": 7,
        "group": "asia",
        "zh_name": "中南半島時間 (Indochina Time)"
    },
    "菲律賓": {
        "abbr": "PHT",
        "offset": 8,
        "group": "asia",
        "zh_name": "菲律賓標準時間 (Philippine Time)"
    },
    "馬來西亞": {
        "abbr": "MYT",
        "offset": 8,
        "group": "asia",
        "zh_name": "馬來西亞標準時間 (Malaysia Time)"
    },
    "印度": {
        "abbr": "IST",
        "offset": 5.5,
        "group": "india",
        "zh_name": "印度標準時間 (India Standard Time)"
    },
    "德國": {
        "abbr": "CEST",
        "offset": 2,
        "group": "eu",
        "zh_name": "中歐夏令時間 (Central European Summer Time)"
    },
    "瑞士": {
        "abbr": "CEST",
        "offset": 2,
        "group": "eu",
        "zh_name": "中歐夏令時間 (Central European Summer Time)"
    },
    "波蘭": {
        "abbr": "CEST",
        "offset": 2,
        "group": "eu",
        "zh_name": "中歐夏令時間 (Central European Summer Time)"
    },
    "法國": {
        "abbr": "CEST",
        "offset": 2,
        "group": "eu",
        "zh_name": "中歐夏令時間 (Central European Summer Time)"
    },
    "英國": {
        "abbr": "BST",
        "offset": 1,
        "group": "eu",
        "zh_name": "英國夏令時間 (British Summer Time)"
    },
    "義大利": {
        "abbr": "CEST",
        "offset": 2,
        "group": "eu",
        "zh_name": "中歐夏令時間 (Central European Summer Time)"
    },
    "西班牙": {
        "abbr": "CEST",
        "offset": 2,
        "group": "eu",
        "zh_name": "中歐夏令時間 (Central European Summer Time)"
    },
    "荷蘭": {
        "abbr": "CEST",
        "offset": 2,
        "group": "eu",
        "zh_name": "中歐夏令時間 (Central European Summer Time)"
    },
    "奧地利": {
        "abbr": "CEST",
        "offset": 2,
        "group": "eu",
        "zh_name": "中歐夏令時間 (Central European Summer Time)"
    },
    "瑞典": {
        "abbr": "CEST",
        "offset": 2,
        "group": "eu",
        "zh_name": "中歐夏令時間 (Central European Summer Time)"
    },
    "俄羅斯": {
        "abbr": "MSK",
        "offset": 3,
        "group": "eu",
        "zh_name": "莫斯科標準時間 (Moscow Standard Time)"
    },
    "土耳其": {
        "abbr": "TRT",
        "offset": 3,
        "group": "eu",
        "zh_name": "土耳其時間 (Turkey Time)"
    },
    "南非": {
        "abbr": "SAST",
        "offset": 2,
        "group": "eu",
        "zh_name": "南非標準時間 (South Africa Standard Time)"
    },
    "美國": {
        "abbr": "EDT",
        "offset": -4,
        "group": "us",
        "zh_name": "美東夏令時間 (Eastern Daylight Time)"
    },
    "加拿大": {
        "abbr": "EDT",
        "offset": -4,
        "group": "us",
        "zh_name": "美東夏令時間 (Eastern Daylight Time)"
    },
    "墨西哥": {
        "abbr": "CDT",
        "offset": -5,
        "group": "us",
        "zh_name": "北美中部夏令時間 (Central Daylight Time)"
    },
    "巴西": {
        "abbr": "BRT",
        "offset": -3,
        "group": "us",
        "zh_name": "巴西利亞時間 (Brasilia Time)"
    },
    "阿根廷": {
        "abbr": "ART",
        "offset": -3,
        "group": "us",
        "zh_name": "阿根廷時間 (Argentina Time)"
    },
}

# ══════════════════════════════════════════════════════
# DEFAULT DATA (Fully Expanded for Readability)
# ══════════════════════════════════════════════════════
DEFAULT_STUDENTS = [
    {
        "id": "S01",
        "name": "",
        "country": "日本"
    },
    {
        "id": "S02",
        "name": "",
        "country": "越南"
    },
    {
        "id": "S03",
        "name": "",
        "country": "日本"
    },
    {
        "id": "S04",
        "name": "",
        "country": "日本"
    },
    {
        "id": "S05",
        "name": "",
        "country": "日本"
    },
    {
        "id": "S06",
        "name": "",
        "country": "美國"
    },
    {
        "id": "S07",
        "name": "",
        "country": "越南"
    },
    {
        "id": "S08",
        "name": "",
        "country": "美國"
    },
    {
        "id": "S09",
        "name": "",
        "country": "印度"
    },
    {
        "id": "S10",
        "name": "",
        "country": "墨西哥"
    },
    {
        "id": "S11",
        "name": "",
        "country": "美國"
    },
    {
        "id": "S12",
        "name": "",
        "country": "瑞士"
    },
    {
        "id": "S13",
        "name": "",
        "country": "波蘭"
    },
    {
        "id": "S14",
        "name": "",
        "country": "德國"
    },
    {
        "id": "S15",
        "name": "",
        "country": "瑞士"
    },
    {
        "id": "S16",
        "name": "",
        "country": "台灣"
    },
    {
        "id": "S17",
        "name": "",
        "country": "巴西"
    },
    {
        "id": "S18",
        "name": "",
        "country": "澳洲"
    },
]

DEFAULT_CONFIG = {
    "dates": [
        {
            "en": "5/27 (Wed)",
            "zh": "5/27 星期三",
            "iso": "2026-05-27"
        },
        {
            "en": "5/28 (Thu)",
            "zh": "5/28 星期四",
            "iso": "2026-05-28"
        },
        {
            "en": "5/29 (Fri)",
            "zh": "5/29 星期五",
            "iso": "2026-05-29"
        },
    ],
    "teacher_slots": {
        "2026-05-27_08:10": "芝彤 / 碧眞",
        "2026-05-27_09:10": "芝彤 / 碧眞",
        "2026-05-27_13:10": "怡慧 / 正芬",
        "2026-05-27_14:10": "怡慧 / 正芬",
        "2026-05-28_08:10": "芝彤 / 碧眞",
        "2026-05-28_09:10": "芝彤 / 碧眞",
        "2026-05-28_10:10": "育諮 / 怡慧",
        "2026-05-28_11:10": "育諮 / 怡慧",
        "2026-05-28_13:10": "琡婷 / 育諮",
        "2026-05-28_14:10": "琡婷 / 育諮",
        "2026-05-29_15:10": "琡婷 / 育諮",
        "2026-05-29_16:10": "琡婷 / 妤靜",
    },
    "settings": {
        "max_per_slot": 3, # Updated to 3 per hour
        "admin_email": "clc@ncku.edu.tw",
        "meet_links": {},
        "registration_deadline": "",
    },
}

# ══════════════════════════════════════════════════════
# CSS
# ══════════════════════════════════════════════════════
st.markdown("""
<style>
    .bi {
        display: flex;
        flex-direction: column;
        line-height: 1.35;
    }
    .bi .zh {
        font-size: 0.92rem;
        color: var(--color-text-primary);
    }
    .bi .en {
        font-size: 0.75rem;
        color: var(--color-text-secondary);
    }
    .slot-am {
        background: #E1F5EE;
        border-left: 3px solid #1D9E75;
        padding: 8px 12px;
        border-radius: 0 8px 8px 0;
        margin-bottom: 8px;
    }
    .slot-pm {
        background: #E6F1FB;
        border-left: 3px solid #378ADD;
        padding: 8px 12px;
        border-radius: 0 8px 8px 0;
        margin-bottom: 8px;
    }
    .stu-row {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 6px 0;
        border-bottom: 0.5px solid var(--color-border-tertiary);
    }
    .stu-row:last-child {
        border-bottom: none;
    }
    .local-big {
        font-size: 1.1rem;
        font-weight: 600;
        color: var(--color-text-primary);
    }
    .tst-small {
        font-size: 0.72rem;
        color: var(--color-text-secondary);
    }
    .stat {
        background: var(--color-background-secondary);
        border-radius: var(--border-radius-md);
        padding: 0.625rem 0.75rem;
        text-align: center;
    }
    .sv {
        font-size: 20px;
        font-weight: 500;
    }
    .sl {
        font-size: 11px;
        color: var(--color-text-secondary);
        margin-top: 2px;
    }
    [data-testid="stSidebar"] {
        display: none;
    }
    .stButton button {
        border-radius: 8px !important;
    }
    footer {
        display: none !important;
    }
</style>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════
# FIREBASE & DATABASE UTILS
# ══════════════════════════════════════════════════════
@st.cache_resource(show_spinner=False)
def init_firebase():
    try:
        import firebase_admin
        from firebase_admin import credentials, db
        if not firebase_admin._apps:
            cred_dict = dict(st.secrets["firebase_credentials"])
            if "private_key" in cred_dict:
                cred_dict["private_key"] = cred_dict["private_key"].replace("\\n","\n")
            
            firebase_admin.initialize_app(
                credentials.Certificate(cred_dict),
                {"databaseURL": st.secrets["firebase_url"]}
            )
        return db, True
    except Exception as e:
        return None, False

_fb, FIREBASE_OK = init_firebase()
_LP = "/tmp/clc_local_db.json"

def _ll():
    """Load local JSON database fallback."""
    if os.path.exists(_LP):
        with open(_LP, "r") as f:
            return json.load(f)
    return {}

def _ls(d):
    """Save local JSON database fallback."""
    with open(_LP, "w") as f:
        json.dump(d, f)

def db_get(path):
    """Get single value from DB."""
    if FIREBASE_OK:
        return _fb.reference(path).get()
    
    data = _ll()
    for k in path.strip("/").split("/"):
        if isinstance(data, dict):
            data = data.get(k)
        else:
            return None
        
        if data is None:
            return None
            
    return data

def db_set(path, value):
    """Set single value in DB."""
    if FIREBASE_OK:
        _fb.reference(path).set(value)
    else:
        data = _ll()
        keys = path.strip("/").split("/")
        d = data
        for k in keys[:-1]:
            d = d.setdefault(k, {})
        d[keys[-1]] = value
        _ls(data)

def db_get_all(path):
    """Get all values under a path as dict."""
    if FIREBASE_OK:
        result = _fb.reference(path).get()
        return result if result else {}
        
    data = _ll()
    for k in path.strip("/").split("/"):
        if isinstance(data, dict):
            data = data.get(k)
        else:
            return {}
            
        if data is None:
            return {}
            
    return data if isinstance(data, dict) else {}

def db_delete(path):
    """Delete path from DB."""
    if FIREBASE_OK:
        _fb.reference(path).delete()
    else:
        data = _ll()
        keys = path.strip("/").split("/")
        d = data
        for k in keys[:-1]:
            if isinstance(d, dict) and k in d:
                d = d[k]
            else:
                return
        if isinstance(d, dict) and keys[-1] in d:
            del d[keys[-1]]
            _ls(data)

# ══════════════════════════════════════════════════════
# CONFIG & STATE MANAGEMENT
# ══════════════════════════════════════════════════════
def _fix(obj):
    """Clean up Firebase dictionary indices returned as objects."""
    if isinstance(obj, dict):
        if obj and all(k.isdigit() for k in obj.keys()):
            return [_fix(obj[str(i)]) for i in range(len(obj))]
        return {k: _fix(v) for k, v in obj.items()}
    return obj

def load_config():
    """Load config from DB, merge with defaults."""
    raw = db_get("config")
    if isinstance(raw, dict) and "dates" in raw:
        cfg = _fix(raw)
        for k, v in DEFAULT_CONFIG.items():
            if k not in cfg:
                cfg[k] = copy.deepcopy(v)
        return cfg
    return copy.deepcopy(DEFAULT_CONFIG)

def save_config(cfg):
    """Save config to DB and session state."""
    db_set("config", cfg)
    st.session_state.app_config = cfg

# Initialize session state variables
if "app_config" not in st.session_state:
    st.session_state.app_config = load_config()
_C = st.session_state.app_config

initial_states = {
    "screen": "landing",
    "pw_error": False
}

for k, v in initial_states.items():
    if k not in st.session_state:
        st.session_state[k] = v

def go(s):
    """Navigate to a different screen."""
    st.session_state.screen = s
    st.rerun()

def bi(zh, en):
    """Format bilingual text block."""
    return f'<div class="bi"><span class="zh">{zh}</span><span class="en">{en}</span></div>'

# ══════════════════════════════════════════════════════
# TIME & SCHEDULE CALCULATIONS (v7.1 Core Logic)
# ══════════════════════════════════════════════════════
def get_country_info(country_str):
    """Match country string against COUNTRY_INFO keys."""
    for key, info in COUNTRY_INFO.items():
        if key in (country_str or ""):
            return info
            
    # Default to Taiwan if no match is found
    return {
        "abbr": "TST",
        "offset": 8,
        "group": "asia",
        "zh_name": "台灣標準時間 (Taiwan Standard Time)"
    }

def calc_student_times(tst_slot_start, offset, order_idx):
    """
    精準計算 15 分鐘切割的時間與 20 分鐘前的上線時間
    - tst_slot_start: '08:10' 等等
    - offset: 該學生的時區偏移量 (e.g. 9 for Japan)
    - order_idx: 0, 1, 2 (代表該小時的第一、二、三位)
    """
    h, m = map(int, tst_slot_start.split(":"))
    base_min_tst = h * 60 + m
    
    # 每一位分配 15 分鐘
    iv_start_tst = base_min_tst + (order_idx * 15)
    iv_end_tst = iv_start_tst + 15
    
    # 提前 20 分鐘上線準備
    early_join_tst = iv_start_tst - 20

    def to_hhmm(m_total):
        # 處理跨夜情況
        hh, mm = divmod(m_total % 1440, 60)
        return f"{hh:02d}:{mm:02d}"

    def to_local_hhmm(m_tst):
        # 轉換為當地時間 (UTC+8 基準轉換)
        local_m = m_tst - 480 + int(offset * 60)
        return to_hhmm(local_m)

    return {
        "tst_iv": f"{to_hhmm(iv_start_tst)}-{to_hhmm(iv_end_tst)}",
        "tst_early": to_hhmm(early_join_tst),
        "local_iv": f"{to_local_hhmm(iv_start_tst)}-{to_local_hhmm(iv_end_tst)}",
        "local_early": to_local_hhmm(early_join_tst)
    }

def prefers_afternoon(offset):
    """True if morning TST 08:10 would be before 7:00 AM local (too early)."""
    local_min = 8 * 60 + 10 - 480 + int(offset * 60)
    return local_min < 7 * 60  # before 7AM local time

def get_slot_list():
    """Build sorted list of {di, tst, teachers, category} from config."""
    dates = _C["dates"]
    slots = []
    
    for k, teachers in _C.get("teacher_slots", {}).items():
        if not teachers or not teachers.strip():
            continue
            
        parts = k.split("_", 1)
        if len(parts) != 2:
            continue
            
        iso, tst = parts
        di = next((i for i, d in enumerate(dates) if d["iso"] == iso), None)
        
        if di is None:
            continue
            
        h = int(tst.split(":")[0])
        
        slots.append({
            "di": di,
            "tst": tst,
            "teachers": teachers.strip(),
            "category": "morning" if h < 12 else "afternoon",
            "iso": iso
        })
        
    return sorted(slots, key=lambda s: (s["di"], s["tst"]))

def auto_assign(students, max_per=3):
    """
    Auto-assign students to teacher slots based on timezone.
    Utilizes exact 15-minute intervals and tracks order_idx.
    """
    slots = get_slot_list()
    morning = [s for s in slots if s["category"] == "morning"]
    afternoon = [s for s in slots if s["category"] == "afternoon"]
    
    # Track remaining capacity for each slot
    m_slots = [{**s, "left": max_per} for s in morning]
    a_slots = [{**s, "left": max_per} for s in afternoon]

    # Categorize students by optimal time
    morning_students = []
    afternoon_students = []
    
    for stu in students:
        info = get_country_info(stu.get("country", ""))
        group = info["group"]
        
        if group == "india" or prefers_afternoon(info["offset"]):
            afternoon_students.append(stu)
        else:
            morning_students.append(stu)

    # Sort students so same country gets grouped together
    morning_students.sort(key=lambda s: (s.get("country", ""), s.get("id", "")))
    afternoon_students.sort(key=lambda s: (s.get("country", ""), s.get("id", "")))

    assignments = {}

    def assign_pool(pool_students, pool_slots):
        if not pool_slots:
            return
            
        idx = 0
        for stu in pool_students:
            # Find next available slot
            while idx < len(pool_slots) and pool_slots[idx]["left"] <= 0:
                idx += 1
                
            if idx >= len(pool_slots):
                break
                
            # Determine order inside the 1-hour block (0, 1, or 2)
            order_idx = max_per - pool_slots[idx]["left"]
            info = get_country_info(stu.get("country", ""))
            
            # Calculate precise times
            times = calc_student_times(pool_slots[idx]["tst"], info["offset"], order_idx)
            
            assignments[stu["id"]] = {
                "di": pool_slots[idx]["di"],
                "tst": pool_slots[idx]["tst"],
                "iso": pool_slots[idx]["iso"],
                "teachers": pool_slots[idx]["teachers"],
                "order_idx": order_idx,
                "local_iv": times["local_iv"],
                "local_early": times["local_early"],
                "tst_iv": times["tst_iv"],
                "tst_early": times["tst_early"],
                "tz_abbr": info["abbr"],
                "tz_name": info["zh_name"],
                "tz_offset": info["offset"],
                "group": info["group"],
            }
            
            pool_slots[idx]["left"] -= 1

    assign_pool(morning_students, m_slots)
    assign_pool(afternoon_students, a_slots)
    
    return assignments

def load_students_db():
    """Load students from Firebase or fallback to defaults."""
    raw = db_get_all("students_list")
    if raw:
        # Check if format is a dictionary of dictionaries
        if isinstance(list(raw.values())[0], dict):
            return list(raw.values())
        else:
            return DEFAULT_STUDENTS
            
    # Save defaults on first run
    for s in DEFAULT_STUDENTS:
        db_set(f"students_list/{s['id']}", s)
        
    return copy.deepcopy(DEFAULT_STUDENTS)

def load_assignments_db():
    """Load current assignments from Firebase."""
    return db_get_all("assignments") or {}

def recalculate_slot_times(sid, assignment, students_db):
    """手動拖曳/更改順序後，重新計算特定學生的精確時間"""
    stu = students_db.get(sid, {})
    info = get_country_info(stu.get("country", ""))
    
    times = calc_student_times(
        assignment["tst"], 
        info["offset"], 
        assignment["order_idx"]
    )
    
    # Update assignment dictionary with new exact times
    assignment["local_iv"] = times["local_iv"]
    assignment["local_early"] = times["local_early"]
    assignment["tst_iv"] = times["tst_iv"]
    assignment["tst_early"] = times["tst_early"]
    assignment["tz_abbr"] = info["abbr"]
    assignment["tz_name"] = info["zh_name"]
    assignment["tz_offset"] = info["offset"]
    assignment["group"] = info["group"]
    
    return assignment

# ══════════════════════════════════════════════════════
# LANDING SCREEN
# ══════════════════════════════════════════════════════
def screen_landing():
    st.markdown("### 🎓 CLC 口試排程系統")
    st.caption("Chinese Language Center · NCKU · 5/27–5/29, 2026")
    
    if not FIREBASE_OK:
        st.warning("⚠️ Demo mode — Firebase not configured.")
        
    st.divider()
    
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("**🧑‍🏫**")
        st.markdown(bi("老師", "Teacher"), unsafe_allow_html=True)
        st.caption("查看分配時段\nView your slots")
        if st.button("查看班表 →", key="go_t", use_container_width=True): 
            go("teacher_id")
            
    with c2:
        st.markdown("**🎓**")
        st.markdown(bi("學生", "Student"), unsafe_allow_html=True)
        st.caption("查看口試時間\nView your schedule")
        if st.button("查詢時間 →", key="go_s", use_container_width=True): 
            go("student_lookup")
            
    with c3:
        st.markdown("**🛡️**")
        st.markdown(bi("管理員", "Admin"), unsafe_allow_html=True)
        st.caption("排程與通知管理\nManage & notify")
        if st.button("管理後台 →", key="go_a", use_container_width=True): 
            go("admin_id")

# ══════════════════════════════════════════════════════
# TEACHER VIEW (From v6 - TST only, no local time)
# ══════════════════════════════════════════════════════
def screen_teacher_id():
    if st.button("← 返回", key="back_t"): 
        go("landing")
        
    st.markdown("### 🧑‍🏫 老師班表查詢")
    name = st.text_input("您的姓名", placeholder="e.g. 芝彤")
    
    if st.button("查看我的班表 →", type="primary", use_container_width=True):
        name = name.strip()
        if not name: 
            st.error("請輸入姓名")
            return
            
        st.session_state.teacher_name = name
        go("teacher_schedule")

def screen_teacher_schedule():
    name = st.session_state.get("teacher_name", "")
    if st.button("← 返回", key="back_ts"): 
        go("landing")
        
    st.markdown(f"### 🧑‍🏫 {name} 的口試班表")
    st.caption("以下時間均為台灣標準時間 (TST)")

    dates = _C["dates"]
    teacher_slots = _C.get("teacher_slots", {})
    assignments = load_assignments_db()
    students_db = {s["id"]: s for s in load_students_db()}

    my_slots = []
    for k, v in teacher_slots.items():
        if isinstance(v, str) and name in v:
            parts = k.split("_", 1)
            if len(parts) == 2:
                iso, tst = parts
                di = next((i for i, d in enumerate(dates) if d["iso"] == iso), None)
                if di is not None:
                    my_slots.append({
                        "iso": iso,
                        "tst": tst,
                        "teachers": v,
                        "di": di
                    })

    if not my_slots:
        st.warning(f"找不到「{name}」的排班資料。請確認姓名拼寫。")
        return

    my_slots.sort(key=lambda s: (s["di"], s["tst"]))

    # Group booked students by slot
    slot_students = {}
    for sid, asgn in assignments.items():
        key = f"{asgn.get('iso', '')}_{asgn.get('tst', '')}"
        slot_students.setdefault(key, []).append((sid, asgn))

    for slot in my_slots:
        di = slot["di"]
        tst = slot["tst"]
        iso = slot["iso"]
        d = dates[di]
        key = f"{iso}_{tst}"
        
        is_am = int(tst.split(":")[0]) < 12
        cls = "slot-am" if is_am else "slot-pm"
        
        group = "asia" if is_am else "eu"
        meet_url = _C.get("settings", {}).get("meet_links", {}).get(f"{iso}_{group}", "")

        with st.container(border=True):
            c1, c2 = st.columns([3, 1])
            with c1:
                st.markdown(f"""
                <div class="{cls}">
                    <div style="font-size:1.2rem;font-weight:600">🕐 {tst} TST</div>
                    <div style="font-size:.82rem;color:var(--color-text-secondary);margin-top:2px">{d["zh"]} {d["en"]}</div>
                </div>
                """, unsafe_allow_html=True)
                
                # Show assigned students (TST only on teacher's side)
                booked = slot_students.get(key, [])
                if booked:
                    # Sort them based on exact times (order_idx)
                    booked = sorted(booked, key=lambda x: x[1].get('order_idx', 0))
                    
                    for sid, asgn in booked:
                        stu = students_db.get(sid, {})
                        sname = stu.get("name", "") or f"#{sid}"
                        country = stu.get("country", "")
                        
                        # Fetch the precise TST intervals generated by v7 logic
                        tst_exact = asgn.get("tst_iv", "未定")
                        
                        st.markdown(f"""
                        <div style="font-size:.85rem;padding:6px 0;border-bottom:0.5px solid var(--color-border-tertiary)">
                            👤 <strong>{sname}</strong> &nbsp;
                            <span style="color:var(--color-text-secondary)">({country})</span> &nbsp;
                            <span style="color:#0F6E56">⏱️ {tst_exact}</span>
                        </div>
                        """, unsafe_allow_html=True)
                else:
                    st.caption("尚未分配學生")
                    
            with c2:
                if meet_url:
                    st.markdown(f"""
                    <a href="{meet_url}" target="_blank" style="display:flex;align-items:center;justify-content:center;gap:6px;background:#E8F5E9;color:#1B5E20;border:1px solid #81C784;border-radius:8px;padding:8px;text-decoration:none;font-size:.82rem;font-weight:500">
                        🎥 Join Meet
                    </a>
                    """, unsafe_allow_html=True)
                else:
                    st.caption("Meet 連結\n待設定")

# ══════════════════════════════════════════════════════
# STUDENT LOOKUP (read-only, local time primary)
# ══════════════════════════════════════════════════════
def screen_student_lookup():
    if st.button("← 返回", key="back_sl"): 
        go("landing")
        
    st.markdown("### 🎓 查詢口試時間 / Check your interview time")
    name = st.text_input("您的姓名 / Your name", placeholder="e.g. Tanaka Yuki")
    
    if st.button("查詢 / Look up", type="primary", use_container_width=True):
        name = name.strip()
        if not name: 
            st.error("請輸入姓名 / Please enter your name")
            return
            
        students = load_students_db()
        assignments = load_assignments_db()
        dates = _C["dates"]
        
        stu = next((s for s in students if s.get("name", "").strip() == name), None)
        
        if not stu:
            st.error("找不到此姓名的口試記錄。請確認姓名拼寫，或聯繫 CLC 工作人員。\nNo record found. Please check your name or contact CLC staff.")
            return
            
        sid = stu["id"]
        asgn = assignments.get(sid)
        
        if not asgn:
            st.info("您的口試時間尚未排定。請稍候或聯繫 CLC。\nYour interview has not been scheduled yet. Please wait or contact CLC.")
            return
            
        di = asgn["di"]
        iso = asgn.get("iso", "")
        d = dates[di] if di < len(dates) else {"zh": "?", "en": "?"}
        
        local_iv = asgn.get("local_iv", "")
        local_early = asgn.get("local_early", "")
        tz_name = asgn.get("tz_name", "")
        teachers = asgn.get("teachers", "")
        tst_iv = asgn.get("tst_iv", "")
        
        meet_url = _C.get("settings", {}).get("meet_links", {}).get(f"{iso}_{asgn.get('group', 'asia')}", "")

        # Display Information
        st.markdown(f"""
        <div style="background:#E1F5EE;border:1.5px solid #9FE1CB;border-radius:12px;padding:1.2rem 1.4rem;margin-bottom:1rem">
          <div style="font-size:.82rem;font-weight:500;color:#085041;margin-bottom:8px">✅ 口試時間已排定 / Interview scheduled</div>
          <div style="font-size:1.6rem;font-weight:700;color:#085041;line-height:1.2">{local_iv}</div>
          <div style="font-size:1rem;color:#0F6E56;margin-top:4px">({tz_name})</div>
          <div style="font-size:.88rem;color:#0F6E56;margin-top:8px">⏰ 請於 <strong>{local_early}</strong> 提前上線 / Join early at {local_early}</div>
          <div style="border-top:1px solid #9FE1CB;margin-top:10px;padding-top:10px;font-size:.8rem;color:#0F6E56">
            📅 {d['zh']} {d['en']} &nbsp;·&nbsp; 🕐 Taiwan time: {tst_iv} TST<br>
            {"👥 " + teachers if teachers else ""}
          </div>
        </div>
        """, unsafe_allow_html=True)

        if meet_url:
            st.markdown(f"""
            <a href="{meet_url}" target="_blank" style="display:flex;align-items:center;justify-content:center;gap:8px;background:#E8F5E9;color:#1B5E20;border:1.5px solid #81C784;border-radius:10px;padding:14px;text-decoration:none;font-size:1rem;font-weight:700;margin-bottom:1rem">
                🎥 Join Google Meet / 加入 Google Meet
            </a>
            """, unsafe_allow_html=True)
        else:
            st.info("Google Meet 連結將由 CLC 工作人員另行寄送。\nThe Google Meet link will be sent by CLC staff.")

        # Email generator for "Cannot attend"
        admin_email = _C.get("settings", {}).get("admin_email", "clc@ncku.edu.tw")
        import urllib.parse
        subject = urllib.parse.quote(f"口試時間更改申請 / Interview Time Change Request – {name}")
        body = urllib.parse.quote(
            f"Dear CLC,\n\nI am {name}. I am unable to attend my scheduled interview:\n"
            f"Date: {d['en']}\nTime (Taiwan): {tst_iv} TST\nMy local time: {local_iv}\n\n"
            f"Could you please arrange an alternative time?\n\nThank you."
        )
        
        st.markdown(f"""
        <div style="margin-top:.5rem">
            <a href="mailto:{admin_email}?subject={subject}&body={body}" 
               style="display:inline-flex;align-items:center;gap:6px;background:var(--color-background-secondary);color:var(--color-text-secondary);border:0.5px solid var(--color-border-secondary);border-radius:8px;padding:8px 16px;text-decoration:none;font-size:.82rem">
               ✉️ 此時間無法出席，申請更改 / Cannot attend – request a change
            </a>
        </div>
        """, unsafe_allow_html=True)

# ══════════════════════════════════════════════════════
# ADMIN LOGIN
# ══════════════════════════════════════════════════════
def screen_admin_id():
    if st.button("← 返回", key="back_aid"): 
        go("landing")
        
    st.markdown("### 🛡️ 管理員登入")
    pw = st.text_input("密碼", type="password")
    
    if st.session_state.pw_error: 
        st.error("❌ 密碼錯誤")
        
    if st.button("登入", type="primary", use_container_width=True):
        if pw == ADMIN_PW: 
            st.session_state.pw_error = False
            go("admin_dash")
        else: 
            st.session_state.pw_error = True
            st.rerun()

# ══════════════════════════════════════════════════════
# ADMIN DASHBOARD (Master Hub merging v6 and v7.1)
# ══════════════════════════════════════════════════════
def screen_admin_dash():
    if st.button("← 返回", key="back_ad"): 
        go("landing")
        
    st.markdown("### 🛡️ 管理員儀表板")

    students = load_students_db()
    assignments = load_assignments_db()
    dates = _C["dates"]
    student_map = {s["id"]: s for s in students}

    tab_stu, tab_sched, tab_email, tab_teacher, tab_cfg = st.tabs([
        "👥 學生名單", 
        "📅 排程與微調", 
        "📧 通知信件", 
        "👩‍🏫 老師排班", 
        "⚙️ 系統設定"
    ])

    # ==========================================
    # TAB 1: Student list (From v6 + Updates)
    # ==========================================
    with tab_stu:
        st.caption("填入學生姓名與國籍。輸入「台灣」會自動帶入 TST 台灣標準時間。")
        c_a, c_b = st.columns([3, 1])
        
        with c_a: 
            st.markdown(f"**共 {len(students)} 位學生**")
            
        with c_b:
            if st.button("＋ 新增", key="add_stu", use_container_width=True):
                new_id = f"S{len(students)+1:02d}"
                new_s = {"id": new_id, "name": "", "country": ""}
                db_set(f"students_list/{new_id}", new_s)
                st.rerun()

        for i, stu in enumerate(students):
            sid = stu["id"]
            info = get_country_info(stu.get("country", ""))
            
            c1, c2, c3, c4, c5 = st.columns([1, 2.5, 2, 0.7, 0.5])
            
            with c1: 
                st.markdown(f'<div style="padding-top:8px;font-size:.8rem;color:var(--color-text-secondary)">{sid}</div>', unsafe_allow_html=True)
                
            with c2:
                new_name = st.text_input("姓名", value=stu.get("name", ""), key=f"sn_{sid}", label_visibility="collapsed", placeholder="學生姓名")
                if new_name != stu.get("name", ""):
                    stu["name"] = new_name
                    db_set(f"students_list/{sid}/name", new_name)
                    
            with c3:
                new_country = st.text_input("國籍", value=stu.get("country", ""), key=f"sc_{sid}", label_visibility="collapsed", placeholder="國籍（如：台灣、日本）")
                if new_country != stu.get("country", ""):
                    stu["country"] = new_country
                    db_set(f"students_list/{sid}/country", new_country)
                    
            with c4:
                # Timezone badge rendering
                if info:
                    clr = {"asia": "#E1F5EE", "eu": "#E6F1FB", "us": "#FAEEDA", "india": "#FAEEDA"}.get(info["group"], "#F1EFE8")
                    tc = {"asia": "#085041", "eu": "#0C447C", "us": "#633806", "india": "#633806"}.get(info["group"], "#888")
                    st.markdown(f'<div style="background:{clr};color:{tc};padding:4px 6px;border-radius:4px;font-size:.72rem;text-align:center;margin-top:6px">{info["abbr"]}</div>', unsafe_allow_html=True)
                    
            with c5:
                # Delete button with confirmation
                ck = f"del_stu_{sid}"
                if st.session_state.get(ck):
                    if st.button("✓", key=f"conf_{sid}", help="確認刪除", use_container_width=True):
                        db_delete(f"students_list/{sid}")
                        db_delete(f"assignments/{sid}")
                        st.session_state.pop(ck, None)
                        st.rerun()
                else:
                    if st.button("🗑", key=f"del_{sid}", help="刪除此學生", use_container_width=True):
                        st.session_state[ck] = True
                        st.rerun()

        if st.button("💾 儲存名單", type="primary", use_container_width=True, key="save_stu"):
            for s in students: 
                db_set(f"students_list/{s['id']}", s)
            st.success("✅ 儲存成功！")

    # ==========================================
    # TAB 2: Scheduling & Manual Adjustment (The core of v7.1)
    # ==========================================
    with tab_sched:
        settings = _C.get("settings", {})
        max_per = int(settings.get("max_per_slot", 3))

        c1, c2 = st.columns([2, 1])
        with c1:
            st.markdown("💡 **自動排程 & 手動調整**")
            st.caption(f"依學生國籍時區自動分配。每時段上限 {max_per} 人。執行後可直接在下方更改學生順序與時段，所有設定均會即時同步！")
            
        with c2:
            if st.button("⚡ 執行自動排程", type="primary", use_container_width=True, key="run_assign_btn"):
                with st.spinner("智慧分配中..."):
                    new_assignments = auto_assign(students, max_per)
                    for sid, asgn in new_assignments.items(): 
                        db_set(f"assignments/{sid}", asgn)
                st.success(f"✅ 已分配 {len(new_assignments)} 位學生！")
                st.rerun()

        if not assignments:
            st.info("尚未執行排程。請點擊右上角「執行自動排程」按鈕開始。")
        else:
            slot_groups = {}
            unassigned = []
            
            for sid, asgn in assignments.items():
                k = f"{asgn['iso']}_{asgn['tst']}"
                slot_groups.setdefault(k, []).append((sid, asgn))
                
            assigned_ids = set(assignments.keys())
            for s in students:
                if s["id"] not in assigned_ids: 
                    unassigned.append(s)
            
            all_slots = get_slot_list()
            slot_options = [f"{s['iso']}_{s['tst']}" for s in all_slots]
            
            # Sort the keys correctly
            sorted_keys = sorted(slot_groups.keys(), key=lambda k: (
                next((d["iso"] for d in dates if d["iso"] == k.split("_")[0]), ""),
                k.split("_")[1] if "_" in k else ""
            ))
            
            for key in sorted_keys:
                parts = key.split("_")
                d_info = next((d for d in dates if d["iso"] == parts[0]), {})
                is_am = int(parts[1].split(":")[0]) < 12
                
                bg_class = "slot-am" if is_am else "slot-pm"
                teachers = _C.get("teacher_slots", {}).get(key, "—")
                
                st.markdown(f"""
                <div class="{bg_class}">
                    <strong>📅 {d_info.get("zh", "")} {parts[1]} TST </strong> 
                    &nbsp;(每小時至多 {max_per} 人，每人 15 分鐘) 
                    <span style="font-size:.78rem; float:right;">👥 {teachers}</span>
                </div>
                """, unsafe_allow_html=True)
                
                # Sort students inside the hour block by their exact order (1st, 2nd, 3rd)
                group_students = sorted(slot_groups[key], key=lambda x: x[1].get('order_idx', 0))
                
                for sid, asgn in group_students:
                    stu = student_map.get(sid, {})
                    
                    with st.container(border=True):
                        cols = st.columns([1.5, 3, 2, 2.5])
                        
                        # Name column
                        cols[0].markdown(f"👤 **{stu.get('name') or '(未命名)'}**")
                        
                        # Exact Local Time Column with Full Timezone Name
                        cols[1].markdown(f"""
                        ⏱️ **{asgn['local_iv']}** <br>
                        <span style='font-size:0.78rem;color:#378ADD'>({asgn['tz_name']})</span>
                        """, unsafe_allow_html=True)
                        
                        # Adjust Order Dropdown
                        current_order = asgn.get('order_idx', 0)
                        order_options = ["第 1 位 (00-15分)", "第 2 位 (15-30分)", "第 3 位 (30-45分)"]
                        
                        # Safety check if max_per is changed
                        if current_order >= len(order_options):
                            current_order = 0
                            
                        new_order = cols[2].selectbox(
                            "順序", 
                            order_options, 
                            index=current_order, 
                            key=f"ord_{sid}"
                        )
                        order_val = order_options.index(new_order)
                        
                        if order_val != asgn['order_idx']:
                            asgn['order_idx'] = order_val
                            asgn = recalculate_slot_times(sid, asgn, student_map)
                            db_set(f"assignments/{sid}", asgn)
                            st.rerun()
                        
                        # Move Slot Dropdown
                        try:
                            idx_slot = slot_options.index(key)
                        except ValueError:
                            idx_slot = 0
                            
                        new_slot_key = cols[3].selectbox(
                            "調換大時段", 
                            slot_options, 
                            index=idx_slot, 
                            key=f"slt_{sid}"
                        )
                        
                        if new_slot_key != key:
                            ns_parts = new_slot_key.split("_")
                            asgn['iso'] = ns_parts[0]
                            asgn['tst'] = ns_parts[1]
                            asgn['di'] = next((i for i, d in enumerate(dates) if d["iso"] == ns_parts[0]), 0)
                            asgn = recalculate_slot_times(sid, asgn, student_map)
                            db_set(f"assignments/{sid}", asgn)
                            st.rerun()

            if unassigned:
                st.warning(f"⚠️ {len(unassigned)} 位學生尚未分配：{', '.join(s.get('name','') or s['id'] for s in unassigned)}")

            # CSV EXPORT (Restored from v6)
            st.divider()
            import pandas as pd
            rows = []
            for sid, asgn in assignments.items():
                stu = student_map.get(sid, {})
                di = asgn["di"]
                d = dates[di] if di < len(dates) else {"zh": "?", "en": "?"}
                rows.append({
                    "ID": sid,
                    "姓名": stu.get("name", ""),
                    "國籍": stu.get("country", ""),
                    "日期 Date": f"{d['zh']} {d['en']}",
                    "台灣時間區段 TST Interval": asgn.get("tst_iv", ""),
                    "當地時間區段 Local Interval": asgn.get("local_iv", ""),
                    "完整當地時區": asgn.get("tz_name", ""),
                    "提前上線 Local Early Join": asgn.get("local_early", ""),
                    "老師 Teachers": asgn.get("teachers", "")
                })
                
            df = pd.DataFrame(rows)
            csv = df.to_csv(index=False, encoding="utf-8-sig")
            st.download_button(
                "📥 匯出完整排程表 (CSV)", 
                data=csv.encode("utf-8-sig"),
                file_name="clc_full_schedule.csv", 
                mime="text/csv", 
                use_container_width=True
            )

    # ==========================================
    # TAB 3: Auto-Generated Emails (Dynamic links + 15 min exact)
    # ==========================================
    with tab_email:
        st.caption("信件內文中的 Meet 連結、口試時間（精準至15分）及提前20分鐘上線時間皆已完全自動綁定連動。直接複製並貼到您的信箱即可。")
        
        if not assignments:
            st.info("請先在「排程與微調」tab 執行排程。")
        else:
            for sid, asgn in sorted(assignments.items()):
                stu = student_map.get(sid, {})
                d = dates[asgn["di"]]
                
                # Fetch exact meet link based on ISO date and Asia/EU group category
                meet_url = _C.get("settings", {}).get("meet_links", {}).get(f"{asgn['iso']}_{asgn.get('group', 'asia')}", "（尚未於設定中提供連結）")
                
                email_text = f"""Subject: 口試時間通知 / CLC Interview Schedule – {stu.get("name", "")}

Dear {stu.get("name", "")},

Your CLC oral placement interview has been officially scheduled. Please see the exact details below:

Date / 日期: {d['en']} ({d['zh']})
Your local time / 您的當地時間: {asgn['local_iv']} ({asgn['tz_name']})
Please join 20 minutes early at / 請提前 20 分鐘上線準備: {asgn['local_early']}

Google Meet link / 會議連結: {meet_url}

Taiwan Standard Time / 台灣時間 (for reference): {asgn['tst_iv']} TST

If you have any questions or cannot attend this time slot, please reply to this email immediately.
如果您有任何問題或是無法在此時段出席，請立即回覆此信件。

Best regards,
Chinese Language Center, NCKU"""

                with st.expander(f"✉️ {stu.get('name') or sid} - {asgn['local_iv']} ({asgn['tz_name']})", expanded=False):
                    st.text_area("信件內容", value=email_text, height=320, key=f"em_{sid}", label_visibility="collapsed")
                    st.caption("全選上方文字複製，貼入您的 Email 程式即可寄送。")

    # ==========================================
    # TAB 4: Teacher shift management (Restored from v6)
    # ==========================================
    with tab_teacher:
        st.caption("直接在欄位填入老師名字。留白代表該時段無老師 / 不開放預約。")
        
        if "cfg_draft" not in st.session_state:
            st.session_state.cfg_draft = copy.deepcopy(_C)
            
        draft = st.session_state.cfg_draft
        ts = draft.get("teacher_slots", {})
        dates_d = draft.get("dates", [])
        
        all_tst = sorted(set(k.split("_", 1)[1] for k in ts if "_" in k) |
                         {"08:10", "09:10", "10:10", "11:10", "13:10", "14:10", "15:10", "16:10"})

        hdr = st.columns([1] + [1.5] * len(dates_d))
        hdr[0].markdown('<div style="font-size:.75rem;color:var(--color-text-secondary)">大時段 TST</div>', unsafe_allow_html=True)
        
        for i, d in enumerate(dates_d):
            hdr[i+1].markdown(f'<div style="font-size:.75rem;font-weight:500;text-align:center">{d["zh"]}<br><span style="color:var(--color-text-secondary);font-weight:400">{d["en"]}</span></div>', unsafe_allow_html=True)

        for t in all_tst:
            is_am = int(t.split(":")[0]) < 12
            cols = st.columns([1] + [1.5] * len(dates_d))
            
            bg = "#E1F5EE" if is_am else "#E6F1FB"
            tc = "#085041" if is_am else "#0C447C"
            
            cols[0].markdown(f'<div style="font-size:.82rem;font-weight:500;color:{tc};background:{bg};padding:3px 7px;border-radius:4px">{t}</div>', unsafe_allow_html=True)
            
            for di, d in enumerate(dates_d):
                k = f"{d['iso']}_{t}"
                cur = ts.get(k, "")
                v = cols[di+1].text_input(f"ts_{di}_{t}", value=cur, label_visibility="collapsed", placeholder="老師1 / 老師2")
                ts[k] = v

        if st.button("💾 儲存排班表", type="primary", use_container_width=True, key="save_ts"):
            draft["teacher_slots"] = {k: v for k, v in ts.items() if v.strip()}
            save_config(draft)
            st.session_state.pop("cfg_draft", None)
            st.session_state.pop("app_config", None)
            st.success("✅ 排班已成功儲存並生效！")
            st.rerun()

    # ==========================================
    # TAB 5: System Settings & Meet Links (Merged)
    # ==========================================
    with tab_cfg:
        if "cfg_draft_set" not in st.session_state:
            st.session_state.cfg_draft_set = copy.deepcopy(_C)
            
        draft_set = st.session_state.cfg_draft_set
        s = draft_set.setdefault("settings", copy.deepcopy(DEFAULT_CONFIG["settings"]))

        st.markdown("#### ⚙️ 基本設定")
        with st.container(border=True):
            s["max_per_slot"] = st.number_input(
                "每小時時段最多容納學生數 (配合15分鐘切割，預設為3人)", 
                min_value=1, 
                value=int(s.get("max_per_slot", 3)), 
                step=1
            )
            s["admin_email"] = st.text_input(
                "管理員 Email (學生點擊「無法出席」時的預設收件人)", 
                value=s.get("admin_email", "clc@ncku.edu.tw")
            )

        st.markdown("#### 🎥 Google Meet 連結綁定")
        st.caption("在此填入各個時段對應的 Google Meet 網址，系統會自動將它帶入該時段所有學生的通知信件中。")
        
        if "meet_links" not in s: 
            s["meet_links"] = {}
            
        all_slots = get_slot_list()
        seen = set()
        
        for sl in all_slots:
            iso = sl["iso"]
            cat = sl["category"]
            group = "asia" if cat == "morning" else "eu"
            k = f"{iso}_{group}"
            
            if k not in seen:
                seen.add(k)
                di = sl["di"]
                d = _C["dates"][di]
                lbl = f"🔗 {d['zh']} {d['en']} — {'早上場 (亞太/美洲學生段)' if cat == 'morning' else '下午場 (歐洲/印度學生段)'}"
                url = s["meet_links"].get(k, "")
                
                new_url = st.text_input(
                    lbl, 
                    value=url, 
                    placeholder="https://meet.google.com/xxx-xxxx-xxx", 
                    key=f"meet_{k}"
                )
                s["meet_links"][k] = new_url.strip()

        st.markdown("#### 📅 考試日期設定")
        st.caption("如有需要更改考試的這三天日期，請於下方修正。")
        
        for i, d in enumerate(draft_set.get("dates", [])):
            c1, c2, c3 = st.columns(3)
            with c1: 
                d["zh"] = st.text_input("中文標籤 (ZH)", value=d.get("zh", ""), key=f"dz_{i}")
            with c2: 
                d["en"] = st.text_input("英文標籤 (EN)", value=d.get("en", ""), key=f"de_{i}")
            with c3: 
                d["iso"] = st.text_input("標準日期 (ISO)", value=d.get("iso", ""), key=f"di_{i}")

        if st.button("💾 儲存系統設定", type="primary", use_container_width=True, key="save_cfg"):
            save_config(draft_set)
            st.session_state.pop("cfg_draft_set", None)
            st.session_state.pop("app_config", None)
            st.success("✅ 設定已更新儲存！通知信內的所有 Meet 連結與設定已完全連動。")
            st.rerun()

# ══════════════════════════════════════════════════════
# ROUTER DISPATCHER
# ══════════════════════════════════════════════════════
ROUTES = {
    "landing": screen_landing,
    "teacher_id": screen_teacher_id,
    "teacher_schedule": screen_teacher_schedule,
    "student_lookup": screen_student_lookup,
    "admin_id": screen_admin_id,
    "admin_dash": screen_admin_dash,
}

# 執行目前的畫面路由
ROUTES.get(st.session_state.screen, screen_landing)()