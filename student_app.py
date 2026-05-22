"""
CLC Student Portal v5 - Read-only schedule lookup
Students check their assigned time (in LOCAL time, prominently)
"Can't make it" → pre-filled email to admin
"""

import streamlit as st
import os, urllib.parse

st.set_page_config(page_title="CLC 口試時間查詢", page_icon="🎓",
                   layout="centered", initial_sidebar_state="collapsed")

# ══════════════════════════════════════════════════════
# CSS
# ══════════════════════════════════════════════════════
st.markdown("""
<style>
[data-testid="stSidebar"]{display:none}
[data-testid="stDecoration"]{display:none}
footer{display:none!important}
.clc-hdr{background:#e6f1fb;border-bottom:1px solid #b5d4f4;padding:.875rem 1.25rem .75rem;margin:-1rem -1rem 1.5rem;display:flex;align-items:center;gap:12px}
.clc-logo{font-size:1.8rem}
.clc-title{font-size:1rem;font-weight:600;color:#0c447c}
.clc-sub{font-size:.75rem;color:#378add;margin-top:1px}
.time-card{background:#e1f5ee;border:1.5px solid #9fe1cb;border-radius:12px;padding:1.25rem 1.4rem;margin-bottom:1rem}
.time-local{font-size:2rem;font-weight:700;color:#085041;line-height:1.1;margin:6px 0 4px}
.time-early{font-size:.92rem;color:#0F6E56;margin-bottom:10px}
.time-meta{font-size:.8rem;color:#0F6E56;border-top:1px solid #9fe1cb;padding-top:10px;margin-top:10px}
.notice{background:var(--color-background-secondary);border-radius:8px;padding:10px 14px;font-size:.82rem;color:var(--color-text-secondary);line-height:1.65;margin-bottom:1rem}
.not-found{background:#fff8ec;border:1.5px solid #fac775;border-radius:12px;padding:1.1rem 1.3rem;margin-bottom:1rem}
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
            cred_dict=dict(st.secrets["firebase_credentials"])
            if "private_key" in cred_dict:
                cred_dict["private_key"]=cred_dict["private_key"].replace("\\n","\n")
            firebase_admin.initialize_app(credentials.Certificate(cred_dict),
                                           {"databaseURL":st.secrets["firebase_url"]})
        return db, True
    except: return None, False

_fb, FIREBASE_OK=init_firebase()
_LP="/tmp/clc_local_db.json"

def _ll():
    import json
    if os.path.exists(_LP):
        with open(_LP) as f: return json.load(f)
    return {}

def db_get_all(path):
    if FIREBASE_OK: return _fb.reference(path).get() or {}
    data=_ll()
    for k in path.strip("/").split("/"):
        data=data.get(k) if isinstance(data,dict) else None
        if data is None: return {}
    return data if isinstance(data,dict) else {}

def db_get(path):
    if FIREBASE_OK: return _fb.reference(path).get()
    data=_ll()
    for k in path.strip("/").split("/"):
        data=data.get(k) if isinstance(data,dict) else None
        if data is None: return None
    return data

# ══════════════════════════════════════════════════════
# HEADER
# ══════════════════════════════════════════════════════
st.markdown(
    '<div class="clc-hdr"><div class="clc-logo">🎓</div><div>'
    '<div class="clc-title">CLC Oral Placement Interview 口試時間查詢</div>'
    '<div class="clc-sub">Chinese Language Center · NCKU · 5/27–5/29, 2025</div>'
    '</div></div>', unsafe_allow_html=True)

# ══════════════════════════════════════════════════════
# MAIN: Name lookup
# ══════════════════════════════════════════════════════
st.markdown("#### Check your interview time / 查詢您的口試時間")
st.markdown("""
<div class="notice">
Enter your name exactly as registered with CLC to see your scheduled interview time.<br>
<span style="color:var(--color-text-secondary)">請輸入報名時填寫的姓名，查詢您的分配口試時間。</span>
</div>
""", unsafe_allow_html=True)

name = st.text_input(
    "Your name / 您的姓名",
    placeholder="e.g. Tanaka Yuki / 田中優木",
    help="Enter the exact name given to CLC / 請輸入提交給 CLC 的完整姓名"
)

if st.button("查詢 / Look up", type="primary", use_container_width=True):
    name = name.strip()
    if not name:
        st.error("請輸入姓名 / Please enter your name")
    else:
        # Load data
        students_list = db_get_all("students_list")
        assignments   = db_get_all("assignments")
        config        = db_get("config") or {}
        dates         = config.get("dates", [])
        settings      = config.get("settings", {})
        teacher_slots = config.get("teacher_slots", {})

        # Find student by name (case-insensitive)
        stu = next(
            (s for s in students_list.values()
             if isinstance(s, dict) and s.get("name","").strip().lower() == name.lower()),
            None
        )

        if not stu:
            st.markdown("""
            <div class="not-found">
              <div style="font-weight:600;color:#633806;margin-bottom:6px">❌ No record found / 查無紀錄</div>
              <div style="font-size:.85rem;color:#854F0B">
                We could not find a record for this name. Please check your spelling, or contact CLC staff.<br>
                查無此姓名，請確認拼寫是否正確，或聯繫 CLC 工作人員。
              </div>
            </div>""", unsafe_allow_html=True)
        else:
            sid = stu.get("id","")
            asgn = assignments.get(sid) if isinstance(assignments, dict) else None

            if not asgn or not isinstance(asgn, dict):
                st.info(
                    "Your interview time has not been assigned yet. "
                    "Please check back later or contact CLC.\n\n"
                    "您的口試時間尚未排定，請稍後再查詢或聯繫 CLC 工作人員。"
                )
            else:
                di          = asgn.get("di", 0)
                tst         = asgn.get("tst", "")
                local_str   = asgn.get("local_str", "")
                early_str   = asgn.get("early_str", "")
                abbr        = asgn.get("tz_abbr", "")
                teachers    = asgn.get("teachers", "")
                iso         = asgn.get("iso", "")
                group       = asgn.get("group", "asia")
                country     = stu.get("country", "")
                d = dates[di] if isinstance(dates, list) and di < len(dates) else {"zh":"?","en":"?"}

                # Meet link
                meet_url = settings.get("meet_links",{}).get(f"{iso}_{group}","")
                admin_email = settings.get("admin_email","clc@ncku.edu.tw")

                # ── Schedule card ────────────────────────
                st.markdown(f"""
                <div class="time-card">
                  <div style="font-size:.8rem;font-weight:500;color:#085041">✅ Your interview is scheduled / 口試時間已排定</div>
                  <div class="time-local">{local_str}</div>
                  <div class="time-early">⏰ Please join <strong>20 minutes early</strong> at: <strong>{early_str}</strong></div>
                  <div class="time-meta">
                    📍 {country} &nbsp;·&nbsp; {abbr}<br>
                    📅 {d['en']} ({d['zh']}) &nbsp;·&nbsp; 🕐 Taiwan Standard Time: <strong>{tst} TST</strong>
                    {"<br>👥 Interviewer: "+teachers if teachers else ""}
                  </div>
                </div>""", unsafe_allow_html=True)

                # ── Meet link ────────────────────────────
                if meet_url:
                    st.markdown(
                        f'<a href="{meet_url}" target="_blank" style="display:flex;align-items:center;'
                        f'justify-content:center;gap:8px;background:#E8F5E9;color:#1B5E20;'
                        f'border:1.5px solid #81C784;border-radius:10px;padding:14px;'
                        f'text-decoration:none;font-size:1rem;font-weight:700;margin-bottom:1rem">'
                        f'🎥 Join Google Meet / 加入 Google Meet</a>',
                        unsafe_allow_html=True)
                else:
                    st.markdown("""
                    <div class="notice">
                    🎥 The Google Meet link will be sent by CLC staff before your interview.<br>
                    Google Meet 連結將由 CLC 工作人員於口試前另行寄送。
                    </div>""", unsafe_allow_html=True)

                # ── Cannot attend button ──────────────────
                st.divider()
                subject = urllib.parse.quote(
                    f"口試時間更改申請 / Interview Reschedule Request – {name}")
                body = urllib.parse.quote(
                    f"Dear CLC,\n\n"
                    f"My name is {name} (Student ID: {sid}).\n"
                    f"I am unable to attend my scheduled interview:\n\n"
                    f"  Date: {d['en']} ({d['zh']})\n"
                    f"  My local time: {local_str} ({abbr})\n"
                    f"  Taiwan time: {tst} TST\n\n"
                    f"Could you please arrange an alternative time? "
                    f"My available times are: [please fill in]\n\n"
                    f"Thank you very much.\n{name}"
                )
                st.markdown(
                    f'<a href="mailto:{admin_email}?subject={subject}&body={body}" '
                    f'style="display:inline-flex;align-items:center;gap:8px;'
                    f'border:0.5px solid var(--color-border-secondary);border-radius:8px;'
                    f'padding:10px 16px;text-decoration:none;font-size:.85rem;'
                    f'color:var(--color-text-secondary);background:var(--color-background-secondary)">'
                    f'✉️ I cannot attend this time / 此時間無法出席，申請更改'
                    f'</a>',
                    unsafe_allow_html=True)
                st.caption("Clicking this button will open your email app with a pre-filled reschedule request to CLC. / 點擊後會開啟您的 Email 程式，並自動填入更改申請內容。")

# Footer notice
st.markdown("""
<div class="notice" style="margin-top:2rem">
If you have any questions, please contact the Chinese Language Center directly.<br>
如有任何問題，請直接聯繫成大華語中心。
</div>""", unsafe_allow_html=True)
