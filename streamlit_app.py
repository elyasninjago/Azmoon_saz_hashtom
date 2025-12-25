import streamlit as st
import google.generativeai as genai
from docx import Document
from io import BytesIO

# --- تنظیمات صفحه و استایل گرادینت متحرک ---
st.set_page_config(page_title="آزمون‌ساز هشتم", page_icon="📝", layout="centered")

st.markdown("""
    <style>
    .stApp {
        background: linear-gradient(-45deg, #ee7752, #e73c7e, #23a6d5, #23d5ab);
        background-size: 400% 400%;
        animation: gradient 15s ease infinite;
        color: white;
    }
    @keyframes gradient {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    /* استایل دکمه شروع در وسط نیمه پایین */
    .start-container {
        display: flex;
        flex-direction: column;
        justify-content: flex-end;
        align-items: center;
        height: 70vh;
        padding-bottom: 10vh;
    }
    .stButton>button {
        border-radius: 50px;
        padding: 10px 40px;
        font-size: 22px;
        background-color: white;
        color: #e73c7e;
        border: none;
        font-weight: bold;
        transition: 0.3s;
    }
    .stButton>button:hover {
        transform: scale(1.1);
        background-color: #f0f0f0;
    }
    </style>
    """, unsafe_allow_html=True)

# --- سیستم انتخاب مدل هوشمند ---
@st.cache_resource
def load_smart_model():
    try:
        if "GEMINI_KEY" in st.secrets:
            genai.configure(api_key=st.secrets["GEMINI_KEY"])
            # پیدا کردن مدل‌های در دسترس
            models = [m.name for m in genai.list_models() if 'generateContent' in m.supported_generation_methods]
            # اولویت با مدل‌های 1.5 هست، اگر نبود اولین مدل لیست
            smart_model_name = next((m for m in models if "1.5" in m), models[0])
            return genai.GenerativeModel(smart_model_name)
    except Exception as e:
        st.error(f"خطا در شناسایی مدل: {e}")
    return None

model = load_smart_model()

# --- مدیریت صفحات ---
if 'page' not in st.session_state:
    st.session_state.page = 'start'

# --- صفحه اول: شروع ---
if st.session_state.page == 'start':
    st.markdown("""
        <div class='start-container'>
            <div style='text-align: center; margin-bottom: 20px;'>
                <h1 style='font-size: 3rem;'>آزمون‌ساز هشتم 🎓</h1>
                <p style='font-size: 1.2rem; opacity: 0.9;'>
                    برنامه‌ای هوشمند برای ساخت انواع آزمون‌های پایه هشتم<br>
                    مطابق با آخرین تغییرات کتب درسی ۱۴۰۴
                </p>
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1,2,1])
    with col2:
        if st.button("🚀 شروع آزمون"):
            st.session_state.page = 'select_lesson'
            st.rerun()

# --- صفحه دوم: انتخاب درس ---
elif st.session_state.page == 'select_lesson':
    st.markdown("### 📚 نام درس خود را انتخاب کنید:")
    lessons = ["ریاضی", "علوم تجربی", "فارسی", "عربی", "انگلیسی", "مطالعات اجتماعی", "پیام‌های آسمان", "آمادگی دفاعی", "کار و فناوری"]
    st.session_state.lesson = st.selectbox("دروس پایه هشتم:", lessons)
    
    if st.button("مرحله بعد ⬅️"):
        st.session_state.page = 'config'
        st.rerun()

# --- صفحه سوم: تنظیمات تعداد و نوع ---
elif st.session_state.page == 'config':
    st.markdown(f"### ⚙️ تنظیمات آزمون {st.session_state.lesson}")
    
    st.session_state.q_type = st.radio("نوع آزمون را انتخاب کنید:", 
                                     ["۴ گزینه‌ای", "درست/غلط", "تشریحی", "ترکیبی (همه موارد)"])
    
    st.session_state.q_count = st.select_slider("تعداد سوالات:", options=range(5, 21))
    
    st.session_state.range = st.text_input("از درس چند تا چند؟", placeholder="مثلاً: ۱ تا ۵")
    
    if st.button("ساخت آزمون 🛠️"):
        if model:
            with st.spinner("هوش مصنوعی در حال طراحی سوالات اختصاصی..."):
                prompt = f"یک آزمون {st.session_state.q_count} سوالی بصورت {st.session_state.q_type} برای درس {st.session_state.lesson} هشتم از محدوده {st.session_state.range} طراحی کن. حتماً در پایان سوالات، کلید/پاسخنامه دقیق را هم بیاور."
                response = model.generate_content(prompt)
                st.session_state.raw_data = response.text
                st.session_state.page = 'result'
                st.rerun()
        else:
            st.error("مدل هوشمند لود نشد. کلید API رو چک کن.")

# --- صفحه چهارم: نتیجه و دریافت ---
elif st.session_state.page == 'result':
    st.success("آزمون آماده شد! حالا انتخاب کن:")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("📝 انجام آزمون در سایت"):
            st.session_state.page = 'online'
            st.rerun()
    with col2:
        # ساخت فایل ورد ساده
        doc = Document()
        doc.add_heading(f"آزمون {st.session_state.lesson} - پایه هشتم", 0)
        doc.add_paragraph(st.session_state.raw_data)
        bio = BytesIO()
        doc.save(bio)
        st.download_button("💾 ذخیره به صورت Word", data=bio.getvalue(), file_name="Exam_Hhashtom.docx")

# --- صفحه پنجم: آزمون آنلاین ---
elif st.session_state.page == 'online':
    st.markdown(f"### ✍️ امتحان آنلاین: {st.session_state.lesson}")
    st.info("سوالات زیر را با دقت بخوان و در کادر پایین پاسخ بده.")
    
    st.markdown(st.session_state.raw_data)
    
    user_input = st.text_area("پاسخنامه شما (مثلاً: ۱-الف ۲-درست...):", height=200)
    
    if st.button("🔵 پایان امتحان و بررسی نتایج", type="primary"):
        with st.spinner("در حال تصحیح برگه توسط هوش مصنوعی..."):
            check_prompt = f"سوالات: {st.session_state.raw_data} \n پاسخ‌های دانش‌آموز: {user_input} \n لطفا این آزمون را تصحیح کن، نمره از ۲۰ بده و اشتباهات را بگو."
            result = model.generate_content(check_prompt)
            st.markdown("---")
            st.markdown("### 📊 نتیجه نهایی شما:")
            st.write(result.text)
            
            if st.button("شروع مجدد 🔄"):
                st.session_state.page = 'start'
                st.rerun()