import streamlit as st
import fitz
import google.generativeai as genai

st.title("📚 Exam Buddy Agent")

# --- Yaha apni API Key daalo ---
# Key ko kisi ko mat bhejo
API_KEY =st.secrets["GEMINI_API_KEY"]
genai.configure(api_key=API_KEY)
model = genai.GenerativeModel("gemini-3.8-flash")

language = st.selectbox(
    "Answer in which language?",
    ["Bengali + English Mix", "Hindi + English Mix", "English Only"]
)

uploaded_file = st.file_uploader("Upload your PDF", type="pdf")

if uploaded_file:
    doc = fitz.open(stream=uploaded_file.read(), filetype="pdf")
    full_text = ""
    for page in doc:
        full_text += page.get_text()

    st.success(f"PDF Read Done! Total Pages: {len(doc)}")

    # --- Feature 1: Ask Doubt ---
    st.subheader("❓ Ask Doubt From PDF")
    question = st.text_input("Apna question likho:")

    if st.button("Ask Agent"):
        if question:
            prompt = f"""
            You are a friendly college teacher from West Bengal.
            Answer in: {language}. Explain in simple words like a friend.
            Use ONLY this PDF content to answer:
            {full_text[:8000]}

            Question: {question}
            """
            with st.spinner("Agent soch raha hai..."):
                response = model.generate_content(prompt)
                st.write(response.text)
        else:
            st.warning("Pehle question likho!")
    # --- Feature 2: Make Exam Paper ---
    st.subheader("📝 Make Exam Paper From PDF")

    if st.button("Make Exam Paper"):
        exam_prompt = f"""
        You are a university examiner.
        From this PDF content, make an exam paper:
        {full_text[:3000]}

        Make:
        5 MCQs with 4 options each + Correct Answer at end
        2 Long Questions (5 marks each)
        Language: {language}
        """
        with st.spinner("Exam Paper ban raha hai..."):
            exam_response = model.generate_content(exam_prompt)
            st.write(exam_response.text)
    # --- Feature 3: Check Answer + Marks - KILLER FEATURE ---
    st.subheader("✅ Check My Answer - Get Marks")

    exam_question = st.text_input("Question likho (jo exam me aaya tha):")
    your_answer = st.text_area("Apna answer yaha likho:", height=150)

    if st.button("Check & Give Marks"):
        if exam_question and your_answer:
            check_prompt = f"""
            You are a STRICT university examiner from West Bengal.
            Language: {language}

            PDF Content (for reference):
            {full_text[:3000]}

            Question: {exam_question}
            Student Answer: {your_answer}

            Do this:
            1. Give Marks out of 10
            2. Tell 2 Good Points
            3. Tell 2 Mistakes - jaha marks katenge
            4. Tell how to improve to get 10/10
            Be honest, like a real teacher.
            """
            with st.spinner("Teacher copy check kar raha hai..."):
                check_response = model.generate_content(check_prompt)
                st.write(check_response.text)
        else:
            st.warning("Pehle Question aur Answer dono likho!")