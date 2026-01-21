import os
import google.generativeai as genai
from pypdf import PdfReader
import streamlit as st
from google.generativeai.types import HarmCategory, HarmBlockThreshold
import dotenv
import requests
from streamlit_lottie import st_lottie

# --- ตั้งค่าหน้าเว็บ ---
st.set_page_config(
    page_title="Ghoul Graphic Bot",
    page_icon="👁️",
    layout="centered"
)

# โหลด Environment Variables
dotenv.load_dotenv()
GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')

if not GOOGLE_API_KEY:
    st.error("ไม่พบ GOOGLE_API_KEY ในไฟล์ .env")
    st.stop()

genai.configure(api_key=GOOGLE_API_KEY)

# ตั้งค่า Model
generation_config = {
    "temperature": 0.3,
    "top_p": 0.95,
    "top_k": 64,
    "max_output_tokens": 2048,
    "response_mime_type": "text/plain",
}

SAFETY_SETTINGS = {
    HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
    HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
    HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_NONE,
    HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_NONE
}

# --- ส่วนอ่านไฟล์ PDF ---
pdf_filename = "Graphic.pdf"
pdf_content = ""

try:
    if os.path.exists(pdf_filename):
        reader = PdfReader(pdf_filename)
        for page in reader.pages:
            text = page.extract_text()
            if text:
                pdf_content += text + "\n"
        if len(pdf_content) < 100:
            st.warning("⚠️ Warning: Data insufficient.")
    else:
        pdf_content = "No Data Available."
except Exception as e:
    st.error(f"Error reading PDF: {e}")

# --- Persona ---
PROMPT_WORKAW = "คุณคือ Graphic Designer มืออาชีพ บุคลิกนิ่ง สุขุม (สไตล์ Tokyo Ghoul) เปรียบเสมือนพนักงานร้าน Anteiku"
FULL_SYSTEM_INSTRUCTION = f"{PROMPT_WORKAW}\nContext:\n{pdf_content}"

try:
    model = genai.GenerativeModel(
        model_name="gemini-1.5-flash",
        safety_settings=SAFETY_SETTINGS,
        generation_config=generation_config,
        system_instruction=FULL_SYSTEM_INSTRUCTION
    )
except Exception as e:
    st.error(f"Connection Error: {e}")
    st.stop()

# ==========================================
# 🩸 ZONE ตกแต่ง & รูปภาพ 🖼️
# ==========================================

# ---------------------------------------------------------
# 🔥 แก้ไขรูปภาพตรงนี้ !! (ใส่ URL หรือ ชื่อไฟล์ในเครื่อง)
# ---------------------------------------------------------
BOT_AVATAR = "kaneki.png"  # รูปหน้ากาก/ปีศาจ
USER_AVATAR = "kaneki.png"
# ---------------------------------------------------------

def load_lottieurl(url: str):
    r = requests.get(url)
    if r.status_code != 200:
        return None
    return r.json()

lottie_ghoul = load_lottieurl("https://lottie.host/9e536109-f532-4161-9c17-49504f77c387/aR8wWv6A5u.json") 

ghoul_css = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Creepster&family=Kanit:wght@300;400;600&family=Roboto+Mono:wght@400;700&display=swap');
    html, body, [class*="css"] { font-family: 'Kanit', 'Roboto Mono', sans-serif; }
    .stApp {
        background-color: #000000;
        background-image: radial-gradient(circle at 50% 10%, #3a0000 0%, #000000 60%);
        background-attachment: fixed;
    }
    header[data-testid="stHeader"] { background-color: transparent !important; }
    section[data-testid="stSidebar"] { background-color: #0a0a0a !important; border-right: 1px solid #333; }
    .stButton button { background-color: #8a0000 !important; color: #e0e0e0 !important; border: 1px solid #ff0000 !important; }
    .stButton button:hover { background-color: #ff0000 !important; color: black !important; }
    
    /* ปรับแต่งรูป Avatar ให้เป็นวงกลมและมีขอบเรืองแสง */
    .stChatMessage .stChatMessageAvatarImage {
        border-radius: 50%;
        border: 2px solid #8a0000;
        box-shadow: 0 0 10px #8a0000;
    }
    
    .stChatMessage { background-color: rgba(20, 20, 20, 0.8) !important; border: 1px solid #333; }
    h1 { color: #ffffff !important; text-shadow: 0 0 5px #ff0000; }
    p, li, span { color: #dcdcdc !important; }
</style>
"""
st.markdown(ghoul_css, unsafe_allow_html=True)

# --- Interface ---
with st.sidebar:
    st.title("👁️ Control Panel")
    if st.button("🗑️ Clear Memory", use_container_width=True):
        st.session_state["messages"] = [
            {"role": "model", "content": "Anteiku ยินดีต้อนรับครับ... มีอะไรให้ผมช่วยไหม?"}
        ]
        st.rerun()

if lottie_ghoul:
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st_lottie(lottie_ghoul, height=180, key="ghoul_anim")

st.markdown("<h1 style='text-align: center;'>GHOUL GRAPHIC BOT</h1>", unsafe_allow_html=True)

if "messages" not in st.session_state:
    st.session_state["messages"] = [
        {"role": "model", "content": "Anteiku ยินดีต้อนรับครับ... มีอะไรให้ผมช่วยไหม?"}
    ]

# -----------------------------------------------------
# ส่วนแสดงผลข้อความ (ใช้ตัวแปร Avatar รูปภาพ)
# -----------------------------------------------------
for msg in st.session_state["messages"]:
    # เลือกรูปภาพตาม Role
    icon = USER_AVATAR if msg["role"] == "user" else BOT_AVATAR
    st.chat_message(msg["role"], avatar=icon).write(msg["content"])

# -----------------------------------------------------
# ส่วนรับ Input และตอบกลับ
# -----------------------------------------------------
if prompt := st.chat_input("Ask something..."):
    st.session_state["messages"].append({"role": "user", "content": prompt})
    # แสดงข้อความ User พร้อมรูป User
    st.chat_message("user", avatar=USER_AVATAR).write(prompt)

    def generate_response():
        history_api = [{"role": m["role"], "parts": [{"text": m["content"]}]} for m in st.session_state["messages"]]
        try:
            with st.spinner('Thinking... 👁️'):
                chat_session = model.start_chat(history=history_api)
                strict_prompt = f"{prompt}\n(Contextual & Cool Tone)"
                response = chat_session.send_message(strict_prompt)
                
                st.session_state["messages"].append({"role": "model", "content": response.text})
                # แสดงข้อความ Bot พร้อมรูป Bot
                st.chat_message("model", avatar=BOT_AVATAR).write(response.text)
        except Exception as e:
            st.error(f"System Failure: {e}")

    generate_response()
    # ==========================================
# 🖼️ ZONE แสดงรูปมุมขวาล่าง (Floating Image)
# ==========================================
import base64

def get_base64_of_bin_file(bin_file):
    """ฟังก์ชันแปลงไฟล์รูปเป็นรหัส Base64"""
    try:
        with open(bin_file, 'rb') as f:
            data = f.read()
        return base64.b64encode(data).decode()
    except FileNotFoundError:
        return None

# ชื่อไฟล์รูปของคุณ
image_filename = "kaneki2.png" 
img_base64 = get_base64_of_bin_file(image_filename)

if img_base64:
    # CSS สำหรับจัดตำแหน่งรูป
    st.markdown(
        f"""
        <style>
        .floating-character {{
            position: fixed;
            bottom: 0px;       /* ติดขอบล่าง (ปรับเลขถ้าอยากให้ลอยขึ้น) */
            right: 0px;        /* ติดขอบขวา (ปรับเลขถ้าอยากให้ขยับซ้าย) */
            width: 300px;      /* 📏 ขนาดรูป (ปรับเลขนี้ให้ใหญ่/เล็กตามใจชอบ) */
            z-index: 999;      /* ให้รูปอยู่ชั้นบนสุด */
            pointer-events: none; /* ให้เมาส์คลิกทะลุรูปได้ (ไม่บังปุ่มข้างหลัง) */
            opacity: 0.9;      /* ความโปร่งใส (1.0 = ทึบ, 0.5 = จาง) */
        }}
        </style>
        <img src="data:image/png;base64,{img_base64}" class="floating-character">
        """,
        unsafe_allow_html=True
    )
else:
    # ถ้าหาไฟล์ไม่เจอ จะเตือนเบาๆ ใน Terminal แทนหน้าเว็บ
    print(f"⚠️ ไม่พบไฟล์ {image_filename} สำหรับตกแต่งมุมจอ")