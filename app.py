import streamlit as st
import google.generativeai as genai
from PyPDF2 import PdfReader
import speech_recognition as sr
from gtts import gTTS
import io, os, tempfile

st.set_page_config(page_title="Exam Buddy V3", layout="wide")

# --- 1. API KEY - Auto Secrets, nahi to Sidebar ---
try:
    api_key = st.secrets["GEMINI_API_KEY"]
except:
    api_key = st.sidebar.text_input("🔑 API Key:", type="password")
    if not api_key:
        st.warning("API Key daalo")
        st.stop()
genai.configure(api_key=api_key)
model = genai.GenerativeModel("gemini-2.0-flash")

# --- 2. HISTORY SAVE ---
if "history" not in st.session_state:
    st.session_state.history = []
if "all_text" not in st.session_state:
    st.session_state.all_text = ""
if "audio_answer" not in st.session_state:
    st.session_state.audio_answer = None

# --- 3. SIDEBAR - ALL FEATURES START SE HI ---
st.sidebar.title("📚 Exam Buddy V3")
st.sidebar.markdown("### 1. Notes / Book Upload")
notes_file = st.sidebar.file_uploader("Notes PDF", type="pdf", key="notes")
st.sidebar.markdown("### 2. PYQ Upload")
pyq_file = st.sidebar.file_uploader("PYQ PDF", type="pdf", key="pyq")

if st.sidebar.button("🗑️ History Clear Karo"):
    st.session_state.history = []
    st.rerun()


# --- PDF READ - FAST ---
def read_pdf(f):
    if f is None:
        return ""
    reader = PdfReader(f)
    return "\n".join(
        [p.extract_text() or "" for p in reader.pages[:25]]
    )  # Time minimal - pehle 25 page hi


if notes_file or pyq_file :
    st.session_state.all_text = (
        read_pdf(notes_file) + "\nPYQ:\n" + read_pdf(
        pyq_file)
    )
    st.sidebar.success(f"Loaded! {len(st.session_state.all_text)} chars")

# --- MAIN UI ---
st.title("🎓 Exam Buddy Agent - V3")
st.markdown(
    "**Bol ke puchho | Likh ke puchho | Sun ke samjho | PYQ + Solution | History Save**"
)

col1, col2 = st.columns([3, 1])
with col1:
    question = st.text_input("✍️ Sawal likho:", placeholder="simple me samjhao...")
with col2:
    st.markdown("### 🎤 Bol Ke Puchho")
    audio_input = st.audio_input("Record karo")

# Voice to Text
if audio_input:
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as f:
        f.write(audio_input.read())
        temp_path = f.name
    r = sr.Recognizer()
    with sr.AudioFile(temp_path) as source:
        audio_data = r.record(source)
        try:
            question = r.recognize_google(audio_data, language="hi-IN")
            st.success(f"Tumne bola: {question}")
        except:
            st.error("Awaaz samajh nahi aayi, dobara bolo")
    os.unlink(temp_path)

# Buttons - Sab shuru me
c1, c2, c3, c4 = st.columns(4)
ask_btn = c1.button("🚀 Ask", use_container_width=True)
quiz_btn = c2.button("📝 Quiz Banao", use_container_width=True)
pyq_btn = c3.button("📄 PYQ Se Puchho", use_container_width=True)
summary_btn = c4.button("⚡ Quick Summary", use_container_width=True)

prompt = ""
if ask_btn or quiz_btn or pyq_btn or summary_btn:
    if not st.session_state.all_text:
        st.warning("Pehle PDF upload karo!")
    elif not question and not (quiz_btn or summary_btn):
        st.warning("Sawal likho ya bolo!")
    else:
        if ask_btn:
            prompt = f"Is content ke basis pe simple Hindi + English mix me samjhao: {question}\nContent: {st.session_state.all_text[:12000]}"
        if quiz_btn:
            prompt = f"Is content se 5 MCQ quiz banao, answer ke saath. Content: {st.session_state.all_text[:12000]}"
        if pyq_btn:
            prompt = f"PYQ aur Solution ke basis pe is sawal ka jawab do: {question}\nContent: {st.session_state.all_text[:12000]}"
        if summary_btn:
            prompt = f"Is content ka 5 point me quick summary do, exam ke liye. Content: {st.session_state.all_text[:12000]}"

        with st.spinner("Soch raha hu..."):
            resp = model.generate_content(prompt)
            answer = resp.text
            st.session_state.history.append({
                "q": question or "Quiz/Summary",
                "a": answer
            })

            # Written Answer
            st.markdown("### ✍️ Written Answer:")
            st.write(answer)

            # Verbal Answer - gTTS
            try:
                tts = gTTS(text=answer[:2000], lang='hi', slow=False)
                mp3 = io.BytesIO()
                tts.write_to_fp(mp3)
                mp3.seek(0)
                st.session_state.audio_answer = mp3.read()
                st.markdown("### 🔊 Verbal Answer - Suno:")
                st.audio(st.session_state.audio_answer, format="audio/mp3")
            except Exception as e:
                st.info("Audio nahi bana, written padh lo")

# --- HISTORY SHOW ---
st.markdown("---")
st.subheader("📜 History - Save Hai")
if st.session_state.history:
    for i, h in enumerate(reversed(st.session_state.history)):
        with st.expander(f"Q: {h['q'][:60]}"):
            st.write(h['a'])
    # Download History
    txt = "\n\n".join([f"Q: {x['q']}\nA: {x['a']}" for x in st.session_state.history])
    st.download_button("⬇️ History Download Karo", txt, "history.txt")
else:
    st.info("Abhi koi history nahi hai. Puchho to yaha save hoga.")
