import os
import streamlit as st
from crewai import Agent, Task, Crew, Process, LLM

# 1. إعداد واجهة التطبيق للهاتف
st.set_page_config(page_title="فريق الذكاء الاصطناعي", page_icon="🚀")
st.title("🚀 فريق الوكلاء الأذكياء (Multi-Agent)")
st.caption("اكتب مهمة كبيرة، وسيقوم 3 وكلاء بالتخطيط والتنفيذ والمراجعة تلقائياً.")

# 2. جلب مفتاح Gemini بأمان من إعدادات السيرفر
api_key = st.secrets["GEMINI_API_KEY"]
os.environ["GEMINI_API_KEY"] = api_key

# تعريف العقل المدبر للفريق (نموذج Gemini السريع والقوي)
gemini_llm = LLM(
    model="gemini/gemini-2.5-flash",
    api_key=api_key
)

# 3. بناء فريق الوكلاء (توزيع الأدوار)
planner = Agent(
    role="مخطط وباحث استراتيجي",
    goal="تحليل طلب المستخدم وتقسيمه إلى خطوات دقيقة وجمع كل المعلومات اللازمة.",
    backstory="أنت خبير في التخطيط وحل المشكلات المعقدة وتنظيم الأفكار.",
    llm=gemini_llm,
    verbose=True
)

executor = Agent(
    role="منفذ محترف ومطور حلول",
    goal="تنفيذ الخطة بدقة عالية سواء بكتابة أكواد بايثون أو إعداد تقارير شاملة.",
    backstory="أنت مبرمج وكاتب محترف تحوّل الخطط إلى نتائج عملية جاهزة للاستخدام.",
    llm=gemini_llm,
    verbose=True
)

reviewer = Agent(
    role="مدير الجودة والمراجع النهائي",
    goal="مراجعة عمل المنفذ، اكتشاف أي أخطاء أو ثغرات، وتقديم النسخة النهائية بأفضل شكل.",
    backstory="أنت مدقق صارم لا يقبل إلا بالعمل المتقن والخالي من الأخطاء.",
    llm=gemini_llm,
    verbose=True
)

# 4. واجهة إدخال المهام على الهاتف
user_task = st.text_area("اكتب مهمتك الثقيلة هنا:", placeholder="مثال: صمم لي خطة كاملة لتعلم بايثون في شهر مع مشروع تطبيقي وكود جاهز...")

if st.button("تشغيل الفريق ⚡"):
    if not user_task.strip():
        st.warning("الرجاء كتابة مهمة أولاً!")
    else:
        with st.spinner("الفريق يعمل الآن: المخطط يبحث ← المنفذ يكتب ← المدير يراجع..."):
            # توزيع المهام على الفريق بالترتيب
            task1 = Task(
                description=f"حلل هذا الطلب وضع خطة عمل شاملة ومفصلة له: {user_task}",
                expected_output="خطة عمل منظمة ومفصلة تغطي كافة جوانب الطلب.",
                agent=planner
            )

            task2 = Task(
                description="نفّذ الخطة التي وضعها المخطط بالكامل، واكتب كل التفاصيل أو الأكواد المطلوبة.",
                expected_output="المنتج أو الحل الكامل بناءً على الخطة.",
                agent=executor
            )

            task3 = Task(
                description="راجع الحل النهائي، صحح أي أخطاء برمجية أو منطقية، ونسّقه باللغة العربية بشكل واضح ومرتب للمستخدم.",
                expected_output="النسخة النهائية المعتمدة والجاهزة للعرض على المستخدم.",
                agent=reviewer
            )

            # تجميع الفريق وتشغيله
            my_crew = Crew(
                agents=[planner, executor, reviewer],
                tasks=[task1, task2, task3],
                process=Process.sequential
            )

            result = my_crew.kickoff()

        st.success("تم إنجاز المهمة بنجاح!")
        st.markdown("### النتيجة النهائية المعتمدة:")
        st.markdown(result.raw)
