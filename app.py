import streamlit as st
import google.generativeai as genai
import fitz  # PyMuPDF
import random

st.set_page_config(page_title="Exam Buddy - V2", page_icon="📚")
st.title("📚 Exam Buddy Agent - V2")

# API Key
api_key = st.sidebar.text_input("🔑 Apni Gemini API Key Daalo:", type="password")
if not api_key:
    st.warning("Pehle API Key daalo, phir app chalegi")
    st.stop()
genai.configure(api_key=api_key)
model = genai.GenerativeModel("gemini-1.5-flash")

# Sidebar - Mode Select
mode = st.sidebar.selectbox("Kya karna hai?",
    ["💬 Chat with PDF", "📝 Quiz Generator", "📅 Study Planner", "📇 Flashcards"])

lang = st.sidebar.selectbox("Language", ["English", "Bengali", "Hindi", "Hinglish"])

uploaded = st.file_uploader("Upload your PDF", type="pdf")

pdf_text = ""
if uploaded:
    doc = fitz.open(stream=uploaded.read(), filetype="pdf")
    pdf_text = ""
    for page in doc:
        pdf_text += page.get_text()
    st.success(f"PDF Loaded! {len(doc)} pages")

    # 1. CHAT MODE
    if mode == "💬 Chat with PDF":
        q = st.text_input("Apna sawal puchho:")
        if st.button("Ask") and q:
            prompt = f"Answer in {lang}. Based on this PDF: {pdf_text[:8000]}\nQuestion: {q}"
            ans = model.generate_content(prompt)
            st.write(ans.text)

    # 2. QUIZ MODE
    if mode == "📝 Quiz Generator":
        if st.button("Generate 5 MCQs"):
            prompt = f"Create 5 MCQs in {lang} from this text with 4 options and correct answer at end. Text: {pdf_text[:6000]}"
            quiz = model.generate_content(prompt)
            st.session_state['quiz'] = quiz.text
        if 'quiz' in st.session_state:
            st.write(st.session_state['quiz'])

    # 3. PLANNER MODE
    if mode == "📅 Study Planner":
        exam_date = st.date_input("Exam kab hai?")
        days = st.number_input("Roz kitne ghante padhoge?", 1, 10, 3)
        if st.button("Make My Plan"):
            prompt = f"Make a daily study plan in {lang} for exam on {exam_date}, {days} hours per day. Topics: {pdf_text[:4000]}"
            plan = model.generate_content(prompt)
            st.write(plan.text)

    # 4. FLASHCARD MODE
    if mode == "📇 Flashcards":
        if st.button("Make Flashcards"):
            prompt = f"Make 10 flashcards (Question: Answer) in {lang} from: {pdf_text[:6000]}"
            cards = model.generate_content(prompt)
            st.write(cards.text)
else:
    st.info("Pehle PDF upload karo 👆")
