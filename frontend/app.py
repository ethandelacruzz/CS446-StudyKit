import sys
import time
from pathlib import Path

# let this file find the backend/ folder one level up
sys.path.append(str(Path(__file__).resolve().parent.parent))

import streamlit as st

from backend.storage import upload_lecture_bytes
from backend.main import process_lecture, process_transcription

POLL_SECONDS = 5
TIMEOUT_SECONDS = 15 * 60

st.set_page_config(page_title="StudyKit", layout="centered")

# plain, slightly rough look: serif text, square corners, no extras
st.markdown(
    """
    <style>
    html, body, [class*="css"], .stMarkdown, label, button, textarea {
        font-family: Georgia, "Times New Roman", serif !important;
    }
    button, [data-baseweb="tab"], [data-testid="stFileUploaderDropzone"],
    [data-testid="stVerticalBlockBorderWrapper"], textarea {
        border-radius: 0 !important;
    }
    h1 { font-weight: normal; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("StudyKit")
st.write("Upload a lecture recording or PDF slides. You get a summary, flashcards and a quiz.")


def run_pipeline(file_name, file_bytes):
    """Upload to S3, then process. PDFs finish right away; audio gets polled."""
    key = upload_lecture_bytes(file_bytes, file_name)
    result = process_lecture(key)

    if "study_pack" in result:  # pdf, already done
        return result

    job_name = result["lecture_id"]
    start = time.time()
    while time.time() - start < TIMEOUT_SECONDS:
        result = process_transcription(job_name)
        if "study_pack" in result:
            return result
        if result["status"] == "FAILED":
            raise RuntimeError("Transcribe could not process this file.")
        time.sleep(POLL_SECONDS)

    raise TimeoutError("Transcription took too long. Try a shorter recording.")


def reset_quiz():
    st.session_state["quiz_submitted"] = False


uploaded_file = st.file_uploader(
    "Lecture file",
    type=["mp3", "mp4", "wav", "m4a", "pdf"],
)

# drop old results if a different file is picked
if uploaded_file is not None and st.session_state.get("loaded_name") != uploaded_file.name:
    st.session_state.pop("study_pack", None)
    st.session_state["loaded_name"] = uploaded_file.name

if uploaded_file is None:
    st.session_state.pop("study_pack", None)
    st.session_state.pop("loaded_name", None)
else:
    if st.button("Make study pack"):
        is_pdf = uploaded_file.name.lower().endswith(".pdf")
        msg = "Working on it..." if is_pdf else "Transcribing, this can take a few minutes..."

        try:
            with st.spinner(msg):
                result = run_pipeline(uploaded_file.name, uploaded_file.getvalue())

            st.session_state["study_pack"] = {
                "transcript": result["transcript"],
                **result["study_pack"],
            }
            st.session_state["card_index"] = 0
            st.session_state["show_back"] = False
            st.session_state["quiz_submitted"] = False
        except Exception as e:
            st.error(f"Failed: {e}")

if "study_pack" in st.session_state:
    pack = st.session_state["study_pack"]

    tab_summary, tab_cards, tab_quiz, tab_text = st.tabs(
        ["Summary", "Flashcards", "Quiz", "Transcript"]
    )

    with tab_summary:
        st.markdown(pack.get("summary", "No summary."))

    with tab_cards:
        cards = pack.get("flashcards", [])
        if cards:
            idx = st.session_state.get("card_index", 0)
            card = cards[idx]

            st.write(f"Card {idx + 1} of {len(cards)}")
            with st.container(border=True):
                if st.session_state.get("show_back", False):
                    st.markdown(f"**Answer**\n\n{card['back']}")
                else:
                    st.markdown(f"**Question**\n\n{card['front']}")

            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("Previous", disabled=(idx == 0)):
                    st.session_state["card_index"] = idx - 1
                    st.session_state["show_back"] = False
                    st.rerun()
            with col2:
                if st.button("Flip"):
                    st.session_state["show_back"] = not st.session_state.get("show_back", False)
                    st.rerun()
            with col3:
                if st.button("Next", disabled=(idx == len(cards) - 1)):
                    st.session_state["card_index"] = idx + 1
                    st.session_state["show_back"] = False
                    st.rerun()
        else:
            st.write("No flashcards.")

    with tab_quiz:
        questions = pack.get("quiz", [])
        if questions:
            user_answers = {}
            for i, q in enumerate(questions):
                st.markdown(f"{i + 1}. {q['question']}")
                user_answers[i] = st.radio(
                    f"Question {i + 1}",
                    q["options"],
                    key=f"q_{i}",
                    index=None,
                    label_visibility="collapsed",
                    on_change=reset_quiz,
                )

            if st.button("Check answers"):
                st.session_state["quiz_submitted"] = True

            if st.session_state.get("quiz_submitted", False):
                score = 0
                for i, q in enumerate(questions):
                    correct = q["answer"]
                    if user_answers.get(i) == correct:
                        score += 1
                        st.write(f"{i + 1}. Right.")
                    else:
                        st.write(f"{i + 1}. Wrong. Answer: {correct}. {q.get('explanation', '')}")
                st.write(f"Score: {score} / {len(questions)}")
        else:
            st.write("No quiz questions.")

    with tab_text:
        st.text_area("Text", pack.get("transcript", ""), height=300, label_visibility="collapsed")
