"""
CLC Admin Scheduling Tool v6
New paradigm: Admin assigns students → system calculates local times → admin sends notifications
Students do NOT self-register; admin manages everything
"""

import streamlit as st
import json, os, copy
from datetime import datetime

st.set_page_config(page_title="CLC 口試排程管理", page_icon="🎓",
                   layout="centered", initial_sidebar_state="collapsed")

ADMIN_PW = st.secrets.get("admin_password", "CLC2026")
ADMIN_EMAIL = st.secrets.get("admin_email", "clc@ncku.edu.tw")

# ══════════════════════════════════════════════════════
# COUNTRY → TIMEZONE INFO
# ══════════════════════════════════════════════════════
COUNTRY_INFO = {
    "日本":  {"abbr":"JST",  "offset":9,   "group":"asia"},
    "越南":  {"abbr":"ICT",  "offset":7,   "group":"asia"},
    "澳洲":  {"abbr":"AEST", "offset":10,  "group":"asia"},
    "韓國":  {"abbr":"KST",  "offset":9,   "group":"asia"},
    "新加坡":{"abbr":"SGT",  "offset":8,   "group":"asia"},
    "泰國":  {"abbr":"ICT",  "offset":7,   "group":"asia"},
    "菲律賓":{"abbr":"PHT",  "offset":8,   "group":"asia"},
    "馬來西亞":{"abbr":"MYT","offset":8,   "group":"asia"},
    "印度":  {"abbr":"IST",  "offset":5.5, "group":"india"}, # special: morning too early
    "德國":  {"abbr":"CEST", "offset":2,   "group":"eu"},
    "瑞士":  {"abbr":"CEST", "offset":2,   "group":"eu"},
    "波蘭":  {"abbr":"CEST", "offset":2,   "group":"eu"},
    "法國":  {"abbr":"CEST", "offset":2,   "group":"eu"},
    "英國":  {"abbr":"BST",  "offset":1,   "group":"eu"},
    "義大利":{"abbr":"CEST", "offset":2,   "group":"eu"},
    "西班牙":{"abbr":"CEST", "offset":2,   "group":"eu"},
    "荷蘭":  {"abbr":"CEST", "offset":2,   "group":"eu"},
    "奧地利":{"abbr":"CEST", "offset":2,   "group":"eu"},
    "瑞典":  {"abbr":"CEST", "offset":2,   "group":"eu"},
    "俄羅斯":{"abbr":"MSK",  "offset":3,   "group":"eu"},
    "土耳其":{"abbr":"TRT",  "offset":3,   "group":"eu"},
    "南非":  {"abbr":"SAST", "offset":2,   "group":"eu"},
    "美國":  {"abbr":"EDT",  "offset":-4,  "group":"us"},
    "加拿大":{"abbr":"EDT",  "offset":-4,  "group":"us"},
    "墨西哥":{"abbr":"CDT",  "offset":-5,  "group":"us"},
    "巴西":  {"abbr":"BRT",  "offset":-3,  "group":"us"},
    "阿根廷":{"abbr":"ART",  "offset":-3,  "group":"us"},
}

# 18 pre-loaded students
DEFAULT_STUDENTS = [
    {"id":"S01","name":"","country":"日本"},
    {"id":"S02","name":"","country":"越南"},
    {"id":"S03","name":"","country":"日本"},
    {"id":"S04","name":"","country":"日本"},
    {"id":"S05","name":"","country":"日本"},
    {"id":"S06","name":"","country":"美國"},
    {"id":"S07","name":"","country":"越南"},
    {"id":"S08","name":"","country":"美國"},
    {"id":"S09","name":"","country":"印度"},
    {"id":"S10","name":"","country":"墨西哥"},
    {"id":"S11","name":"","country":"美國"},
    {"id":"S12","name":"","country":"瑞士"},
    {"id":"S13","name":"","country":"波蘭"},
    {"id":"S14","name":"","country":"德國"},
    {"id":"S15","name":"","country":"瑞士"},
    {"id":"S16","name":"","country":"瑞士"},
    {"id":"S17","name":"","country":"巴西"},
    {"id":"S18","name":"","country":"澳洲"},
]

DEFAULT_CONFIG = {
    "dates": [
        {"en":"5/27 (Wed)","zh":"5/27 星期三","iso":"2025-05-27"},
        {"en":"5/28 (Thu)","zh":"5/28 星期四","iso":"2025-05-28"},
        {"en":"5/29 (Fri)","zh":"5/29 星期五","iso":"2025-05-29"},
    ],
    "teacher_slots": {
        "2025-05-27_08:10": "芝彤 / 碧眞",
        "2025-05-27_09:10": "芝彤 / 碧眞",
        "2025-05-27_13:10": "怡慧 / 正芬",
        "2025-05-27_14:10": "怡慧 / 正芬",
        "2025-05-28_08:10": "芝彤 / 碧眞",
        "2025-05-28_09:10": "芝彤 / 碧眞",
        "2025-05-28_10:10": "育諾 / 怡慧",
        "2025-05-28_11:10": "育諾 / 怡慧",
        "2025-05-28_13:10": "琁婷 / 育諾",
        "2025-05-28_14:10": "琁婷 / 育諾",
        "2025-05-29_15:10": "琁婷 / 育諾",
        "2025-05-29_16:10": "琁婷 / 好靜",
    },
    "settings": {
        "max_per_slot": 2,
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
.bi{display:flex;flex-direction:column;line-height:1.35}
.bi .zh{font-size:.92rem;color:var(--color-text-primary)}
.bi .en{font-size:.75rem;color:var(--color-text-secondary)}
.slot-am{background:#E1F5EE;border-left:3px solid #1D9E75;padding:8px 12px;border-radius:0 8px 8px 0;margin-bottom:8px}
.slot-pm{background:#E6F1FB;border-left:3px solid #378ADD;padding:8px 12px;border-radius:0 8px 8px 0;margin-bottom:8px}
.stu-row{display:flex;align-items:center;justify-content:space-between;padding:6px 0;border-bottom:0.5px solid var(--color-border-tertiary)}
.stu-row:last-child{border-bottom:none}
.local-big{font-size:1.1rem;font-weight:600;color:var(--color-text-primary)}
.tst-small{font-size:.72rem;color:var(--color-text-secondary)}
.stat{background:var(--color-background-secondary);border-radius:var(--border-radius-md);padding:.625rem .75rem;text-align:center}
.sv{font-size:20px;font-weight:500}.sl{font-size:11px;color:var(--color-text-secondary);margin-top:2px}
[data-testid="stSidebar"]{display:none}
.stButton button{border-radius:8px!important}
footer{display:none!important}
</style>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════
# FIREBASE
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
            firebase_admin.initialize_app(credentials.Certificate(cred_dict),
                                           {"databaseURL": st.secrets["firebase_url"]})
        return db, True
    except: return None, False

_fb, FIREBASE_OK = init_firebase()
_LP = "/tmp/clc_local_db.json"

def _ll():
    if os.path.exists(_LP):
        with open(_LP) as f: return json.load(f)
    return {}
def _ls(d):
    with open(_LP,"w") as f: json.dump(d,f)

def db_get(path):
    if FIREBASE_OK: return _fb.reference(path).get()
    data=_ll()
    for k in path.strip("/").split("/"):
        data=data.get(k) if isinstance(data,dict) else None
        if data is None: return None
    return data

def db_set(path, value):
    if FIREBASE_OK: _fb.reference(path).set(value)
    else:
        data=_ll(); keys=path.strip("/").split("/"); d=data
        for k in keys[:-1]: d=d.setdefault(k,{})
        d[keys[-1]]=value; _ls(data)

def db_get_all(path):
    if FIREBASE_OK: return _fb.reference(path).get() or {}
    data=_ll()
    for k in path.strip("/").split("/"):
        data=data.get(k) if isinstance(data,dict) else None
        if data is None: return {}
    return data if isinstance(data,dict) else {}

def db_delete(path):
    if FIREBASE_OK: _fb.reference(path).delete()
    else:
        data=_ll(); keys=path.strip("/").split("/"); d=data
        for k in keys[:-1]:
            if isinstance(d,dict) and k in d: d=d[k]
            else: return
        if isinstance(d,dict) and keys[-1] in d:
            del d[keys[-1]]; _ls(data)

# ══════════════════════════════════════════════════════
# CONFIG
# ══════════════════════════════════════════════════════
def _fix(obj):
    if isinstance(obj,dict):
        if obj and all(k.isdigit() for k in obj.keys()):
            return [_fix(obj[str(i)]) for i in range(len(obj))]
        return {k:_fix(v) for k,v in obj.items()}
    return obj

def load_config():
    raw = db_get("config")
    if isinstance(raw,dict) and "dates" in raw:
        cfg = _fix(raw)
        for k,v in DEFAULT_CONFIG.items():
            if k not in cfg: cfg[k] = copy.deepcopy(v)
        return cfg
    return copy.deepcopy(DEFAULT_CONFIG)

def save_config(cfg):
    db_set("config", cfg); st.session_state.app_config = cfg

if "app_config" not in st.session_state:
    st.session_state.app_config = load_config()
_C = st.session_state.app_config

# ══════════════════════════════════════════════════════
# HELPERS
# ══════════════════════════════════════════════════════
for k,v in {"screen":"landing","pw_error":False}.items():
    if k not in st.session_state: st.session_state[k]=v

def go(s): st.session_state.screen=s; st.rerun()
def bi(zh,en): return f'<div class="bi"><span class="zh">{zh}</span><span class="en">{en}</span></div>'

def get_country_info(country_str):
    """Match country string against COUNTRY_INFO keys."""
    for key, info in COUNTRY_INFO.items():
        if key in (country_str or ""):
            return info
    return {"abbr":"TST","offset":8,"group":"asia"}

def tst_to_local(tst, offset, abbr):
    """Convert TST (UTC+8) to local time string."""
    try: h,m = map(int, tst.split(":"))
    except: return tst, tst, False
    local_min = (h*60+m) - 480 + int(offset*60)
    early_min = local_min - 20
    def fmt(t):
        prev=t<0; nxt=t>=1440; m2=t%1440; hh,mm=divmod(m2,60)
        return f"{'Prev. night ' if prev else 'Next day ' if nxt else ''}{abbr} {hh:02d}:{mm:02d}", prev
    ls,prev = fmt(local_min); es,_ = fmt(early_min)
    return ls, es, prev

def prefers_afternoon(offset):
    """True if morning TST 08:10 would be before 7:00 AM local (too early)."""
    local_min = 8*60+10 - 480 + int(offset*60)
    return local_min < 7*60  # before 7AM

def get_slot_list():
    """Build sorted list of {di, tst, teachers, category} from config."""
    dates = _C["dates"]
    slots = []
    for k, teachers in _C.get("teacher_slots",{}).items():
        if not teachers or not teachers.strip(): continue
        parts = k.split("_", 1)
        if len(parts)!=2: continue
        iso, tst = parts
        di = next((i for i,d in enumerate(dates) if d["iso"]==iso), None)
        if di is None: continue
        h = int(tst.split(":")[0])
        slots.append({"di":di,"tst":tst,"teachers":teachers.strip(),
                       "category":"morning" if h<12 else "afternoon",
                       "iso":iso})
    return sorted(slots, key=lambda s:(s["di"],s["tst"]))

def auto_assign(students, max_per=2):
    """
    Auto-assign students to teacher slots based on timezone.
    - Asia + Americas → morning slots
    - Europe + India (prefers_afternoon) → afternoon slots
    Returns: {student_id: {di, tst, iso, teachers, local_str, early_str}}
    """
    slots = get_slot_list()
    morning = [s for s in slots if s["category"]=="morning"]
    afternoon = [s for s in slots if s["category"]=="afternoon"]
    # Track remaining capacity
    m_slots = [{**s,"left":max_per} for s in morning]
    a_slots = [{**s,"left":max_per} for s in afternoon]

    # Categorize students
    morning_students, afternoon_students = [], []
    for stu in students:
        info = get_country_info(stu.get("country",""))
        group = info["group"]
        if group == "india" or prefers_afternoon(info["offset"]):
            afternoon_students.append(stu)
        else:
            morning_students.append(stu)

    # Sort: same country together → adjacent slots
    morning_students.sort(key=lambda s:(s.get("country",""),s.get("id","")))
    afternoon_students.sort(key=lambda s:(s.get("country",""),s.get("id","")))

    assignments = {}

    def assign_pool(students, pool):
        if not pool: return
        idx = 0
        for stu in students:
            while idx < len(pool) and pool[idx]["left"] <= 0:
                idx += 1
            if idx >= len(pool): break
            info = get_country_info(stu.get("country",""))
            ls, es, _ = tst_to_local(pool[idx]["tst"], info["offset"], info["abbr"])
            assignments[stu["id"]] = {
                "di":       pool[idx]["di"],
                "tst":      pool[idx]["tst"],
                "iso":      pool[idx]["iso"],
                "teachers": pool[idx]["teachers"],
                "local_str":ls, "early_str":es,
                "tz_abbr":  info["abbr"],
                "tz_offset":info["offset"],
                "group":    info["group"],
            }
            pool[idx]["left"] -= 1

    assign_pool(morning_students, m_slots)
    assign_pool(afternoon_students, a_slots)
    return assignments

def load_students_db():
    raw = db_get_all("students_list")
    if raw:
        return list(raw.values()) if isinstance(list(raw.values())[0],dict) else DEFAULT_STUDENTS
    # First time: save defaults
    for s in DEFAULT_STUDENTS:
        db_set(f"students_list/{s['id']}", s)
    return copy.deepcopy(DEFAULT_STUDENTS)

def load_assignments_db():
    return db_get_all("assignments") or {}

# ══════════════════════════════════════════════════════
# LANDING
# ══════════════════════════════════════════════════════
def screen_landing():
    st.markdown("### 🎓 CLC 口試排程系統")
    st.caption("Chinese Language Center · NCKU · 5/27–5/29, 2025")
    if not FIREBASE_OK:
        st.warning("⚠️ Demo mode — Firebase not configured.")
    st.divider()
    c1,c2,c3=st.columns(3)
    with c1:
        st.markdown("**🧑‍🏫**"); st.markdown(bi("老師","Teacher"),unsafe_allow_html=True)
        st.caption("查看分配時段\nView your slots")
        if st.button("查看班表 →",key="go_t",use_container_width=True): go("teacher_id")
    with c2:
        st.markdown("**🎓**"); st.markdown(bi("學生","Student"),unsafe_allow_html=True)
        st.caption("查看口試時間\nView your schedule")
        if st.button("查詢時間 →",key="go_s",use_container_width=True): go("student_lookup")
    with c3:
        st.markdown("**🛡️**"); st.markdown(bi("管理員","Admin"),unsafe_allow_html=True)
        st.caption("排程與通知管理\nManage & notify")
        if st.button("管理後台 →",key="go_a",use_container_width=True): go("admin_id")

# ══════════════════════════════════════════════════════
# TEACHER VIEW (TST only, no local time)
# ══════════════════════════════════════════════════════
def screen_teacher_id():
    if st.button("← 返回",key="back_t"): go("landing")
    st.markdown("### 🧑‍🏫 老師班表查詢")
    name = st.text_input("您的姓名",placeholder="e.g. 芝彤")
    if st.button("查看我的班表 →",type="primary",use_container_width=True):
        name = name.strip()
        if not name: st.error("請輸入姓名"); return
        st.session_state.teacher_name=name; go("teacher_schedule")

def screen_teacher_schedule():
    name = st.session_state.get("teacher_name","")
    if st.button("← 返回",key="back_ts"): go("landing")
    st.markdown(f"### 🧑‍🏫 {name} 的口試班表")
    st.caption("以下時間均為台灣標準時間 (TST)")

    dates = _C["dates"]
    teacher_slots = _C.get("teacher_slots",{})
    assignments = load_assignments_db()
    students_db = {s["id"]:s for s in load_students_db()}

    my_slots = []
    for k,v in teacher_slots.items():
        if isinstance(v,str) and name in v:
            parts = k.split("_",1)
            if len(parts)==2:
                iso,tst = parts
                di = next((i for i,d in enumerate(dates) if d["iso"]==iso),None)
                if di is not None:
                    my_slots.append({"iso":iso,"tst":tst,"teachers":v,"di":di})

    if not my_slots:
        st.warning(f"找不到「{name}」的排班資料。請確認姓名拼寫。"); return

    my_slots.sort(key=lambda s:(s["di"],s["tst"]))

    # Group booked students by slot
    slot_students = {}
    for sid,asgn in assignments.items():
        key=f"{asgn.get('iso','')}_{asgn.get('tst','')}"
        slot_students.setdefault(key,[]).append((sid,asgn))

    for slot in my_slots:
        di=slot["di"]; tst=slot["tst"]; iso=slot["iso"]
        d=dates[di]; key=f"{iso}_{tst}"
        is_am=int(tst.split(":")[0])<12
        cls="slot-am" if is_am else "slot-pm"
        meet_url=_C.get("settings",{}).get("meet_links",{}).get(f"{iso}_{'asia' if is_am else 'eu'}","")

        with st.container(border=True):
            c1,c2=st.columns([3,1])
            with c1:
                st.markdown(f'<div class="{cls}"><div style="font-size:1.2rem;font-weight:600">🕐 {tst} TST</div><div style="font-size:.82rem;color:var(--color-text-secondary);margin-top:2px">{d["zh"]} {d["en"]}</div></div>',unsafe_allow_html=True)
                # Show assigned students (TST only on teacher's side)
                booked = slot_students.get(key,[])
                if booked:
                    for sid,asgn in booked:
                        stu = students_db.get(sid,{})
                        sname = stu.get("name","") or f"#{sid}"
                        country = stu.get("country","")
                        st.markdown(f'<div style="font-size:.82rem;padding:3px 0;border-bottom:0.5px solid var(--color-border-tertiary)">👤 <strong>{sname}</strong> &nbsp;<span style="color:var(--color-text-secondary)">{country}</span></div>',unsafe_allow_html=True)
                else:
                    st.caption("尚未分配學生")
            with c2:
                if meet_url:
                    st.markdown(f'<a href="{meet_url}" target="_blank" style="display:flex;align-items:center;justify-content:center;gap:6px;background:#E8F5E9;color:#1B5E20;border:1px solid #81C784;border-radius:8px;padding:8px;text-decoration:none;font-size:.82rem;font-weight:500">🎥 Join Meet</a>',unsafe_allow_html=True)
                else:
                    st.caption("Meet 連結\n待設定")

# ══════════════════════════════════════════════════════
# STUDENT LOOKUP (read-only, local time primary)
# ══════════════════════════════════════════════════════
def screen_student_lookup():
    if st.button("← 返回",key="back_sl"): go("landing")
    st.markdown("### 🎓 查詢口試時間 / Check your interview time")
    name = st.text_input("您的姓名 / Your name",placeholder="e.g. Tanaka Yuki")
    if st.button("查詢 / Look up",type="primary",use_container_width=True):
        name = name.strip()
        if not name: st.error("請輸入姓名 / Please enter your name"); return
        # Find by name in student list
        students = load_students_db()
        assignments = load_assignments_db()
        dates = _C["dates"]
        stu = next((s for s in students if s.get("name","").strip()==name),None)
        if not stu:
            st.error("找不到此姓名的口試記錄。請確認姓名拼寫，或聯繫 CLC 工作人員。\nNo record found. Please check your name or contact CLC staff.")
            return
        sid = stu["id"]
        asgn = assignments.get(sid)
        if not asgn:
            st.info("您的口試時間尚未排定。請稍候或聯繫 CLC。\nYour interview has not been scheduled yet. Please wait or contact CLC.")
            return
        di=asgn["di"]; tst=asgn["tst"]; iso=asgn.get("iso","")
        d=dates[di] if di<len(dates) else {"zh":"?","en":"?"}
        local_str=asgn.get("local_str",""); early_str=asgn.get("early_str",""); abbr=asgn.get("tz_abbr","")
        teachers=asgn.get("teachers","")
        meet_url=_C.get("settings",{}).get("meet_links",{}).get(f"{iso}_{asgn.get('group','asia')}","")

        # Display: local time BIG, TST secondary
        st.markdown(f"""
        <div style="background:#E1F5EE;border:1.5px solid #9FE1CB;border-radius:12px;padding:1.2rem 1.4rem;margin-bottom:1rem">
          <div style="font-size:.82rem;font-weight:500;color:#085041;margin-bottom:8px">✅ 口試時間已排定 / Interview scheduled</div>
          <div style="font-size:1.6rem;font-weight:700;color:#085041;line-height:1.2">{local_str}</div>
          <div style="font-size:.88rem;color:#0F6E56;margin-top:4px">⏰ 請於 <strong>{early_str}</strong> 提前上線 / Join early at {early_str}</div>
          <div style="border-top:1px solid #9FE1CB;margin-top:10px;padding-top:10px;font-size:.8rem;color:#0F6E56">
            📅 {d['zh']} {d['en']} &nbsp;·&nbsp; 🕐 Taiwan time: {tst} TST<br>
            {"👥 "+teachers if teachers else ""}
          </div>
        </div>""",unsafe_allow_html=True)

        if meet_url:
            st.markdown(f'<a href="{meet_url}" target="_blank" style="display:flex;align-items:center;justify-content:center;gap:8px;background:#E8F5E9;color:#1B5E20;border:1.5px solid #81C784;border-radius:10px;padding:14px;text-decoration:none;font-size:1rem;font-weight:700;margin-bottom:1rem">🎥 Join Google Meet / 加入 Google Meet</a>',unsafe_allow_html=True)
        else:
            st.info("Google Meet 連結將由 CLC 工作人員另行寄送。\nThe Google Meet link will be sent by CLC staff.")

        # Can't make it button
        admin_email = _C.get("settings",{}).get("admin_email","clc@ncku.edu.tw")
        import urllib.parse
        subject = urllib.parse.quote(f"口試時間更改申請 / Interview Time Change Request – {name}")
        body = urllib.parse.quote(
            f"Dear CLC,\n\nI am {name}. I am unable to attend my scheduled interview:\n"
            f"Date: {d['en']}\nTime (Taiwan): {tst} TST\nMy local time: {local_str}\n\n"
            f"Could you please arrange an alternative time?\n\nThank you."
        )
        st.markdown(
            f'<div style="margin-top:.5rem">'
            f'<a href="mailto:{admin_email}?subject={subject}&body={body}" '
            f'style="display:inline-flex;align-items:center;gap:6px;background:var(--color-background-secondary);'
            f'color:var(--color-text-secondary);border:0.5px solid var(--color-border-secondary);'
            f'border-radius:8px;padding:8px 16px;text-decoration:none;font-size:.82rem">'
            f'✉️ 此時間無法出席，申請更改 / Cannot attend – request a change'
            f'</a></div>',
            unsafe_allow_html=True
        )

# ══════════════════════════════════════════════════════
# ADMIN ID
# ══════════════════════════════════════════════════════
def screen_admin_id():
    if st.button("← 返回",key="back_aid"): go("landing")
    st.markdown("### 🛡️ 管理員登入")
    pw = st.text_input("密碼",type="password")
    if st.session_state.pw_error: st.error("❌ 密碼錯誤")
    if st.button("登入",type="primary",use_container_width=True):
        if pw==ADMIN_PW: st.session_state.pw_error=False; go("admin_dash")
        else: st.session_state.pw_error=True; st.rerun()

# ══════════════════════════════════════════════════════
# ADMIN DASHBOARD
# ══════════════════════════════════════════════════════
def screen_admin_dash():
    if st.button("← 返回",key="back_ad"): go("landing")
    st.markdown("### 🛡️ 管理員儀表板")

    students = load_students_db()
    assignments = load_assignments_db()
    dates = _C["dates"]

    tab_stu, tab_sched, tab_email, tab_teacher, tab_cfg = st.tabs([
        "👥 學生名單", "📅 自動排程", "📧 通知信件", "👩‍🏫 老師排班", "⚙️ 設定"
    ])

    # ══════════════════════════════════════
    # TAB 1: Student list
    # ══════════════════════════════════════
    with tab_stu:
        st.caption("填入學生姓名與國籍。國籍用於自動計算時區與分配場次。")
        c_a, c_b = st.columns([3,1])
        with c_a: st.markdown(f"**共 {len(students)} 位學生**")
        with c_b:
            if st.button("＋ 新增",key="add_stu",use_container_width=True):
                new_id = f"S{len(students)+1:02d}"
                new_s = {"id":new_id,"name":"","country":""}
                db_set(f"students_list/{new_id}",new_s)
                st.rerun()

        for i,stu in enumerate(students):
            sid=stu["id"]; info=get_country_info(stu.get("country",""))
            c1,c2,c3,c4,c5=st.columns([1,2.5,2,0.7,0.5])
            with c1: st.markdown(f'<div style="padding-top:8px;font-size:.8rem;color:var(--color-text-secondary)">{sid}</div>',unsafe_allow_html=True)
            with c2:
                new_name=st.text_input("姓名",value=stu.get("name",""),key=f"sn_{sid}",
                                        label_visibility="collapsed",placeholder="學生姓名")
                if new_name != stu.get("name",""):
                    stu["name"]=new_name; db_set(f"students_list/{sid}/name",new_name)
            with c3:
                new_country=st.text_input("國籍",value=stu.get("country",""),key=f"sc_{sid}",
                                           label_visibility="collapsed",placeholder="國籍（如：日本）")
                if new_country != stu.get("country",""):
                    stu["country"]=new_country; db_set(f"students_list/{sid}/country",new_country)
            with c4:
                # Timezone badge
                if info and info["abbr"]!="TST":
                    clr={"asia":"#E1F5EE","eu":"#E6F1FB","us":"#FAEEDA","india":"#FAEEDA"}.get(info["group"],"#F1EFE8")
                    tc={"asia":"#085041","eu":"#0C447C","us":"#633806","india":"#633806"}.get(info["group"],"#888")
                    st.markdown(f'<div style="background:{clr};color:{tc};padding:4px 6px;border-radius:4px;font-size:.72rem;text-align:center;margin-top:6px">{info["abbr"]}</div>',unsafe_allow_html=True)
            with c5:
                # Delete button — confirm on second click
                ck = f"del_stu_{sid}"
                if st.session_state.get(ck):
                    if st.button("✓",key=f"conf_{sid}",help="確認刪除",use_container_width=True):
                        db_delete(f"students_list/{sid}")
                        db_delete(f"assignments/{sid}")
                        st.session_state.pop(ck,None)
                        st.rerun()
                else:
                    if st.button("🗑",key=f"del_{sid}",help="刪除此學生",use_container_width=True):
                        st.session_state[ck]=True
                        st.rerun()

        if st.button("💾 儲存名單",type="primary",use_container_width=True,key="save_stu"):
            for s in students: db_set(f"students_list/{s['id']}",s)
            st.success("✅ 儲存成功！")

    # ══════════════════════════════════════
    # TAB 2: Auto-schedule
    # ══════════════════════════════════════
    with tab_sched:
        settings = _C.get("settings",{})
        max_per = int(settings.get("max_per_slot",2))

        c1,c2=st.columns([2,1])
        with c1:
            st.markdown("**自動排程 Auto-assign**")
            st.caption(f"依學生國籍時區自動分配到老師可用時段。每時段上限 {max_per} 人（可在⚙️設定修改）。")
        with c2:
            if st.button("⚡ 執行自動排程",type="primary",use_container_width=True,key="run_assign"):
                with st.spinner("分配中..."):
                    new_assignments = auto_assign(students, max_per)
                    # Save to Firebase
                    for sid,asgn in new_assignments.items():
                        db_set(f"assignments/{sid}",asgn)
                    # Load fresh
                    assignments = load_assignments_db()
                st.success(f"✅ 已分配 {len(new_assignments)} 位學生！")
                st.rerun()

        if not assignments:
            st.info("尚未執行排程。點擊「執行自動排程」按鈕開始。")
        else:
            # Show assignment table grouped by slot
            import pandas as pd
            student_map = {s["id"]:s for s in students}
            slot_groups = {}
            unassigned = []
            for sid,asgn in assignments.items():
                key=f"{asgn.get('iso','')}_{asgn.get('tst','')}"
                slot_groups.setdefault(key,[]).append((sid,asgn))
            assigned_ids = set(assignments.keys())
            for s in students:
                if s["id"] not in assigned_ids: unassigned.append(s)

            # Sort slot groups
            sorted_keys = sorted(slot_groups.keys(), key=lambda k:(
                next((d["iso"] for d in dates if d["iso"]==k.split("_")[0]),""),
                k.split("_")[1] if "_" in k else ""
            ))

            for key in sorted_keys:
                parts = key.split("_",1)
                iso = parts[0]; tst = parts[1] if len(parts)>1 else ""
                di = next((i for i,d in enumerate(dates) if d["iso"]==iso),0)
                d = dates[di] if di<len(dates) else {"zh":"?","en":"?"}
                teachers = _C.get("teacher_slots",{}).get(key,"—")
                is_am = int(tst.split(":")[0])<12 if tst else True
                cls = "slot-am" if is_am else "slot-pm"

                st.markdown(f'<div class="{cls}"><strong>{d["zh"]} {d["en"]} &nbsp;·&nbsp; {tst} TST</strong>&nbsp;<span style="font-size:.78rem">👥 {teachers}</span></div>',unsafe_allow_html=True)

                for sid,asgn in slot_groups[key]:
                    stu = student_map.get(sid,{})
                    sname = stu.get("name","") or f"#{sid}"
                    country = stu.get("country","")
                    local_str = asgn.get("local_str",""); abbr = asgn.get("tz_abbr","")
                    early_str = asgn.get("early_str","")

                    c1,c2,c3=st.columns([2,2.5,1.5])
                    with c1:
                        new_name=st.text_input("n",value=sname,key=f"asgn_name_{sid}",label_visibility="collapsed",placeholder="姓名")
                        if new_name!=sname and new_name:
                            db_set(f"students_list/{sid}/name",new_name)
                    with c2:
                        # Local time (primary)
                        st.markdown(f'<div style="padding-top:6px"><div class="local-big">{local_str}</div><div class="tst-small">⏰ Early: {early_str}</div></div>',unsafe_allow_html=True)
                    with c3:
                        # Manual reassign
                        all_slot_keys = [f"{d['iso']}_{t}" for d in dates
                                         for t,tc in _C.get("teacher_slots",{}).items()
                                         if tc and d["iso"] in t]
                        slot_options = ["目前槽位"] + [k for k in sorted(
                            [f"{s['di']}_{s['tst']}" for s in get_slot_list()]) if True]
                        if st.button("🔀 移動",key=f"move_{sid}",use_container_width=True,help="手動更改時段"):
                            st.session_state[f"show_move_{sid}"] = True

                        if st.session_state.get(f"show_move_{sid}"):
                            all_slots = get_slot_list()
                            opts = [f"{dates[s['di']]['zh']} {s['tst']} | {s['teachers']}" for s in all_slots]
                            sel = st.selectbox("選時段",opts,key=f"sel_move_{sid}",label_visibility="collapsed")
                            if st.button("確定移動",key=f"confirm_move_{sid}",use_container_width=True):
                                sel_slot = all_slots[opts.index(sel)]
                                info = get_country_info(country)
                                ls,es,_ = tst_to_local(sel_slot["tst"],info["offset"],info["abbr"])
                                new_asgn = {**asgn,"di":sel_slot["di"],"tst":sel_slot["tst"],
                                            "iso":sel_slot["iso"],"teachers":sel_slot["teachers"],
                                            "local_str":ls,"early_str":es}
                                db_set(f"assignments/{sid}",new_asgn)
                                st.session_state[f"show_move_{sid}"]=False
                                st.rerun()

                st.markdown('<div style="height:4px"></div>',unsafe_allow_html=True)

            if unassigned:
                st.warning(f"⚠️ {len(unassigned)} 位學生尚未分配：{', '.join(s.get('name','') or s['id'] for s in unassigned)}")

            # CSV export
            st.divider()
            rows=[]
            for sid,asgn in assignments.items():
                stu=student_map.get(sid,{}); di=asgn["di"]
                d=dates[di] if di<len(dates) else {"zh":"?","en":"?"}
                rows.append({"ID":sid,"姓名":stu.get("name",""),"國籍":stu.get("country",""),
                              "日期 Date":f"{d['zh']} {d['en']}","台灣時間 TST":asgn.get("tst",""),
                              "當地時間 Local":asgn.get("local_str",""),"提前上線 Early":asgn.get("early_str",""),
                              "老師 Teachers":asgn.get("teachers","")})
            df=pd.DataFrame(rows)
            csv=df.to_csv(index=False,encoding="utf-8-sig")
            st.download_button("📥 匯出排程 CSV",data=csv.encode("utf-8-sig"),
                               file_name="clc_schedule.csv",mime="text/csv",use_container_width=True)

    # ══════════════════════════════════════
    # TAB 3: Email templates
    # ══════════════════════════════════════
    with tab_email:
        st.caption("點選學生即可複製通知信內文，直接貼入 Email 寄送。")
        if not assignments:
            st.info("請先在「自動排程」tab 執行排程。")
        else:
            student_map={s["id"]:s for s in students}
            for sid,asgn in sorted(assignments.items()):
                stu=student_map.get(sid,{}); sname=stu.get("name","") or f"#{sid}"
                country=stu.get("country",""); di=asgn["di"]
                d=dates[di] if di<len(dates) else {"zh":"?","en":"?"}
                tst=asgn.get("tst",""); local_str=asgn.get("local_str",""); early_str=asgn.get("early_str","")
                teachers=asgn.get("teachers",""); abbr=asgn.get("tz_abbr","")
                admin_mail=_C.get("settings",{}).get("admin_email","clc@ncku.edu.tw")
                meet_url=_C.get("settings",{}).get("meet_links",{}).get(
                    f"{asgn.get('iso','')}_{asgn.get('group','asia')}","（待提供 / to be provided）")

                email_text=f"""Subject: 口試時間通知 / CLC Interview Schedule – {sname}

Dear {sname},

Your CLC oral placement interview has been scheduled. Please see your interview time below.

Date / 日期: {d['en']} ({d['zh']})
Your local time / 您的當地時間: {local_str} ({abbr})
Please join 20 minutes early at / 請提前 20 分鐘上線: {early_str}
Taiwan Standard Time / 台灣時間 (for reference): {tst} TST

Google Meet link / 會議連結: {meet_url}

If you are unable to attend at this time, please reply to this email as soon as possible.
如您無法在上述時間參加，請盡快回覆此信件。

Best regards,
Chinese Language Center (CLC), NCKU
{admin_mail}"""

                with st.expander(f"✉️ {sname} — {local_str} ({country})",expanded=False):
                    st.text_area("",value=email_text,height=280,key=f"email_{sid}",label_visibility="collapsed")
                    st.caption("全選上方文字複製，貼入 Email 程式即可寄送。")

    # ══════════════════════════════════════
    # TAB 4: Teacher slot management
    # ══════════════════════════════════════
    with tab_teacher:
        st.caption("直接在欄位填入老師名字。空白 = 無老師/不開放。")
        if "cfg_draft" not in st.session_state:
            st.session_state.cfg_draft=copy.deepcopy(_C)
        draft=st.session_state.cfg_draft
        ts=draft.get("teacher_slots",{}); dates_d=draft.get("dates",[])
        all_tst=sorted(set(k.split("_",1)[1] for k in ts if "_" in k) |
                       {"08:10","09:10","10:10","11:10","13:10","14:10","15:10","16:10"})

        hdr=st.columns([1]+[1.5]*len(dates_d))
        hdr[0].markdown('<div style="font-size:.75rem;color:var(--color-text-secondary)">時段 TST</div>',unsafe_allow_html=True)
        for i,d in enumerate(dates_d):
            hdr[i+1].markdown(f'<div style="font-size:.75rem;font-weight:500;text-align:center">{d["zh"]}<br><span style="color:var(--color-text-secondary);font-weight:400">{d["en"]}</span></div>',unsafe_allow_html=True)

        for t in all_tst:
            is_am=int(t.split(":")[0])<12
            cols=st.columns([1]+[1.5]*len(dates_d))
            bg="#E1F5EE" if is_am else "#E6F1FB"; tc="#085041" if is_am else "#0C447C"
            cols[0].markdown(f'<div style="font-size:.82rem;font-weight:500;color:{tc};background:{bg};padding:3px 7px;border-radius:4px">{t}</div>',unsafe_allow_html=True)
            for di,d in enumerate(dates_d):
                k=f"{d['iso']}_{t}"
                cur=ts.get(k,"")
                v=cols[di+1].text_input(f"ts_{di}_{t}",value=cur,label_visibility="collapsed",placeholder="老師1 / 老師2")
                ts[k]=v

        if st.button("💾 儲存排班",type="primary",use_container_width=True,key="save_ts"):
            draft["teacher_slots"]={k:v for k,v in ts.items() if v.strip()}
            save_config(draft); st.session_state.pop("cfg_draft",None); st.session_state.pop("app_config",None)
            st.success("✅ 排班已儲存！"); st.rerun()

    # ══════════════════════════════════════
    # TAB 5: Settings
    # ══════════════════════════════════════
    with tab_cfg:
        if "cfg_draft" not in st.session_state:
            st.session_state.cfg_draft=copy.deepcopy(_C)
        draft=st.session_state.cfg_draft
        s=draft.setdefault("settings",copy.deepcopy(DEFAULT_CONFIG["settings"]))

        st.markdown("#### 基本設定")
        with st.container(border=True):
            s["max_per_slot"]=st.number_input("每時段最多學生數",min_value=1,value=int(s.get("max_per_slot",2)),step=1)
            s["admin_email"]=st.text_input("管理員 Email（學生「無法出席」信件收件人）",value=s.get("admin_email","clc@ncku.edu.tw"))

        st.markdown("#### 🎥 Google Meet 連結")
        if "meet_links" not in s: s["meet_links"]={}
        all_slots=get_slot_list()
        # Unique iso+category combinations
        seen=set()
        for sl in all_slots:
            iso=sl["iso"]; cat=sl["category"]
            group="asia" if cat=="morning" else "eu"
            k=f"{iso}_{group}"
            if k not in seen:
                seen.add(k)
                di=sl["di"]; d=_C["dates"][di]
                lbl=f"{d['zh']} {d['en']} {'早上場' if cat=='morning' else '下午場'}"
                url=s["meet_links"].get(k,"")
                new_url=st.text_input(lbl,value=url,placeholder="https://meet.google.com/xxx",key=f"meet_{k}")
                s["meet_links"][k]=new_url.strip()

        st.markdown("#### 📅 考試日期")
        for i,d in enumerate(draft.get("dates",[])):
            c1,c2,c3=st.columns(3)
            with c1: d["zh"]=st.text_input("ZH",value=d.get("zh",""),key=f"dz_{i}",label_visibility="collapsed")
            with c2: d["en"]=st.text_input("EN",value=d.get("en",""),key=f"de_{i}",label_visibility="collapsed")
            with c3: d["iso"]=st.text_input("ISO",value=d.get("iso",""),key=f"di_{i}",label_visibility="collapsed")

        if st.button("💾 儲存設定",type="primary",use_container_width=True,key="save_cfg"):
            save_config(draft); st.session_state.pop("cfg_draft",None); st.session_state.pop("app_config",None)
            st.success("✅ 設定已儲存！"); st.rerun()

# ══════════════════════════════════════════════════════
# ROUTER
# ══════════════════════════════════════════════════════
ROUTES={
    "landing":screen_landing,
    "teacher_id":screen_teacher_id,
    "teacher_schedule":screen_teacher_schedule,
    "student_lookup":screen_student_lookup,
    "admin_id":screen_admin_id,
    "admin_dash":screen_admin_dash,
}
ROUTES.get(st.session_state.screen,screen_landing)()
