import time
import streamlit as st
from google import genai
from google.genai import types

# 1. إعداد واجهة التطبيق للهاتف
st.set_page_config(page_title="فريق الذكاء الاصطناعي", page_icon="🚀")
st.title("🚀 فريق الوكلاء الأذكياء (Three Potatoes)")
st.caption("فريق من 3 وكلاء (مخطط + منفذ + مراجع) يتعاونون لحل مهمتك بدقة.")

# 2. الاتصال بعقل Gemini وإزالة أي مسافات زائدة من المفتاح
api_key = st.secrets["GEMINI_API_KEY"].strip()
client = genai.Client(api_key=api_key)

# اختيار أفضل نموذج متاح تلقائياً في حسابك لتجنب خطأ 404
@st.cache_resource
def get_available_model():
    preferred = ["gemini-3-flash-preview", "gemini-3.1-flash-lite-preview", "gemini-2.5-flash", "gemini-2.0-flash"]
    try:
        available = [m.name.replace("models/", "") for m in client.models.list()]
        for p in preferred:
            if p in available:
                return p
        for m in available:
            if "flash" in m:
                return m
    except Exception:
        pass
    return "gemini-3-flash-preview"

MODEL_ID = get_available_model()

def run_agent(role_instruction: str, task_input: str) -> str:
    response = client.models.generate_content(
        model=MODEL_ID,
        contents=task_input,
        config=types.GenerateContentConfig(
            system_instruction=role_instruction,
            temperature=0.3
        )
    )
    return response.text

# 3. واجهة إدخال المهام على الهاتف
user_task = st.text_area("اكتب مهمتك هنا:", placeholder="مثال: اشرح لي كيف احول 01010111010 الى رقم octal")

if st.button("تشغيل الفريق ⚡"):
    if not user_task.strip():
        st.warning("الرجاء كتابة مهمة أولاً!")
    else:
        # المرحلة 1: الوكيل المخطط
        with st.status("🧠 1. الوكيل المخطط يحلل الطلب ويضع الخطة...", expanded=True) as status1:
            plan = run_agent(
                "أنت مخطط وباحث استراتيجي خبير. حلل طلب المستخدم وقسّمه إلى خطوات منطقية دقيقة دون إطالة زائدة.",
                f"ضع خطة خطوة بخطوة لحل هذا الطلب: {user_task}"
            )
            st.write(plan)
            status1.update(label="✅ 1. انتهى المخطط من وضع الخطة", state="complete", expanded=False)

        time.sleep(2)

        # المرحلة 2: الوكيل المنفذ
        with st.status("⚙️ 2. الوكيل المنفذ يكتب الحل الكامل...", expanded=True) as status2:
            execution = run_agent(
                "أنت منفذ محترف ومبرمج ومعلم خبير. نفذ الخطة بدقة عالية واشرح كل خطوة بوضوح تام.",
                f"الطلب الأصلي: {user_task}\n\nالخطة الموضوعة:\n{plan}\n\nاكتب الحل الكامل والمفصل الآن:"
            )
            st.write(execution)
            status2.update(label="✅ 2. انتهى المنفذ من إعداد الحل", state="complete", expanded=False)

        time.sleep(2)

        # المرحلة 3: الوكيل المراجع
        with st.status("🔍 3. المدير المراجع يدقق النتيجة ويعتمدها...", expanded=True) as status3:
            final_output = run_agent(
                "أنت مدير جودة صارم. راجع الحل، تأكد من صحة الحسابات والأكواد بنسبة 100%، وقدّم النسخة النهائية بأفضل تنسيق باللغة العربية.",
                f"راجع وصحح ونسّق هذا الحل النهائي للطلب ({user_task}):\n\n{execution}"
            )
            status3.update(label="✅ 3. اعتمد المدير النسخة النهائية", state="complete", expanded=False)

        st.success("تم إنجاز المهمة بنجاح بواسطة الفريق!")
        st.markdown("### 🏆 النتيجة النهائية المعتمدة:")
        st.markdown(final_output)
