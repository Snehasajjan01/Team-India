import streamlit as st

from summarizer import format_plain_explanation, generate_scheme_json_and_script, make_three_line_summary
from text_extractor import extract_text_from_pdf_bytes
from voice import text_to_mp3_bytes


st.set_page_config(page_title="AI Bharat Content Transformer", page_icon="📄", layout="centered")


def _render_autoplay_audio(mp3_bytes: bytes) -> None:
    import base64

    b64 = base64.b64encode(mp3_bytes).decode("utf-8")
    html = f"""
    <audio controls autoplay style="width: 100%;">
      <source src="data:audio/mpeg;base64,{b64}" type="audio/mpeg">
      Your browser does not support the audio element.
    </audio>
    """
    st.components.v1.html(html, height=60)


st.title("AI Bharat Content Transformer")
st.caption("Upload a PDF and get a structured scheme explanation + voice.")

uploaded = st.file_uploader("Upload PDF (max 10MB)", type=["pdf"], accept_multiple_files=False)

if uploaded is not None:
    size_bytes = getattr(uploaded, "size", None)
    if size_bytes is not None and size_bytes > 10 * 1024 * 1024:
        st.error("File too large. Please upload a PDF up to 10MB.")
        st.stop()
    st.success("PDF uploaded successfully.")

autoplay = st.checkbox("Auto-play audio after generation", value=False)

out_lang_label = st.selectbox(
    "Output language",
    options=[
        ("English", "en"),
        ("Hindi (हिन्दी)", "hi"),
        ("Kannada (ಕನ್ನಡ)", "kn"),
        ("Telugu (తెలుగు)", "te"),
        ("Tamil (தமிழ்)", "ta"),
    ],
    index=0,
    format_func=lambda x: x[0],
)
output_lang = out_lang_label[1]

generate = st.button("Generate Explanation", type="primary", disabled=(uploaded is None))

if "schema_json" not in st.session_state:
    st.session_state.schema_json = None
if "spoken_script" not in st.session_state:
    st.session_state.spoken_script = ""
if "plain_text" not in st.session_state:
    st.session_state.plain_text = ""
if "three_line_summary" not in st.session_state:
    st.session_state.three_line_summary = ""
if "mp3_bytes" not in st.session_state:
    st.session_state.mp3_bytes = b""

if generate:
    try:
        with st.spinner("Processing PDF..."):
            pdf_bytes = uploaded.getvalue()
            full_text = extract_text_from_pdf_bytes(pdf_bytes)

            if not full_text.strip():
                st.error("No readable text detected in this PDF. Please upload a text-based PDF.")
                st.stop()

        with st.spinner("Generating simple explanation..."):
            schema, script, tts_lang = generate_scheme_json_and_script(full_text, output_lang=output_lang)
            plain_text = format_plain_explanation(schema)
            three_lines = make_three_line_summary(schema)

        with st.spinner("Generating voice..."):
            # Speak the 3-line summary (clean + short). Keep it <= 2 minutes by construction.
            mp3 = text_to_mp3_bytes(three_lines.replace("\n", " "), lang=tts_lang)

        st.session_state.schema_json = schema
        st.session_state.spoken_script = script
        st.session_state.plain_text = plain_text
        st.session_state.three_line_summary = three_lines
        st.session_state.mp3_bytes = mp3

    except Exception as e:
        st.error(f"Something went wrong: {e}")

if st.session_state.plain_text:
    st.subheader("Explanation (plain text)")
    st.text(st.session_state.plain_text)

    st.subheader("3-line summary")
    st.text(st.session_state.three_line_summary)

    st.download_button(
        "Download text",
        data=(st.session_state.plain_text + "\n\n3-line summary:\n" + st.session_state.three_line_summary).encode("utf-8"),
        file_name="ai_bharat_explanation.txt",
        mime="text/plain",
        use_container_width=True,
    )

    st.subheader("Audio")
    if autoplay:
        _render_autoplay_audio(st.session_state.mp3_bytes)
    else:
        st.audio(st.session_state.mp3_bytes, format="audio/mp3")

    st.download_button(
        "Download MP3",
        data=st.session_state.mp3_bytes,
        file_name="ai_bharat_explanation.mp3",
        mime="audio/mpeg",
        use_container_width=True,
    )
