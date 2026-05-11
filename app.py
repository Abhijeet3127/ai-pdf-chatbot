import streamlit as st
import os
import tempfile

from dotenv import load_dotenv
from pypdf import PdfReader
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage

# Load environment variables
load_dotenv()

# Configure page settings
st.set_page_config(
    page_title="AI PDF Chatbot",
    page_icon="📄",
    layout="wide"
)

# Custom CSS for better aesthetics
st.markdown("""
    <style>
    .stApp {
        max-width: 1200px;
        margin: 0 auto;
    }
    .chat-message {
        padding: 1.5rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
        display: flex;
    }
    .chat-message.user {
        background-color: #f0f2f6;
    }
    .chat-message.assistant {
        background-color: #ffffff;
        border: 1px solid #e0e0e0;
    }
    .chat-message .avatar {
        width: 40px;
        height: 40px;
        border-radius: 50%;
        object-fit: cover;
        margin-right: 1rem;
    }
    .chat-message .message {
        flex-grow: 1;
    }
    </style>
""", unsafe_allow_html=True)


def initialize_session_state():
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "pdf_text" not in st.session_state:
        st.session_state.pdf_text = None
    if "uploaded_file" not in st.session_state:
        st.session_state.uploaded_file = None


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract all text from a PDF given its raw bytes."""
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(file_bytes)
        tmp_path = tmp.name

    try:
        reader = PdfReader(tmp_path)
        text_parts = []
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)
        return "\n\n".join(text_parts)
    finally:
        os.unlink(tmp_path)


def get_groq_response(pdf_text: str, chat_history: list, user_question: str) -> str:
    """Send conversation to Groq and return the assistant reply."""
    api_key = os.getenv("GROQ_API_KEY")
    llm = ChatGroq(
        groq_api_key=api_key,
        model_name="llama-3.1-8b-instant",
        temperature=0.3,
    )

    system_prompt = (
        "You are a helpful assistant. The user has uploaded a PDF document. "
        "Answer questions strictly based on the content of the document provided below. "
        "If the answer is not in the document, say so clearly.\n\n"
        f"--- DOCUMENT CONTENT ---\n{pdf_text[:12000]}\n--- END OF DOCUMENT ---"
    )

    messages = [SystemMessage(content=system_prompt)]

    # Reconstruct conversation history
    for msg in chat_history:
        if msg["role"] == "user":
            messages.append(HumanMessage(content=msg["content"]))
        elif msg["role"] == "assistant":
            messages.append(AIMessage(content=msg["content"]))

    messages.append(HumanMessage(content=user_question))

    response = llm.invoke(messages)
    return response.content


# ──────────────────────────────────────────────
# Session & API key setup
# ──────────────────────────────────────────────
initialize_session_state()

api_key = os.getenv("GROQ_API_KEY")

# ──────────────────────────────────────────────
# Sidebar
# ──────────────────────────────────────────────
with st.sidebar:
    st.title("📄 AI PDF Chatbot")
    st.markdown("Upload a PDF and chat with its content using **Groq (LLaMA 3)**.")

    if not api_key:
        st.error("GROQ_API_KEY not found. Please add it to your .env file.")

    uploaded_file = st.file_uploader("Upload your PDF", type=["pdf"])

    if uploaded_file and api_key:
        if st.session_state.uploaded_file != uploaded_file.name:
            with st.spinner("Extracting text from PDF…"):
                try:
                    pdf_text = extract_text_from_pdf(uploaded_file.getvalue())
                    if not pdf_text.strip():
                        st.warning("Could not extract text. The PDF may be image-based.")
                    else:
                        st.success(f"PDF processed! ({len(pdf_text):,} characters extracted)")
                        st.session_state.pdf_text = pdf_text
                        st.session_state.uploaded_file = uploaded_file.name
                        st.session_state.messages = []  # Reset chat on new upload
                except Exception as e:
                    st.error(f"Error processing PDF: {str(e)}")

    st.markdown("---")
    st.markdown("Built with **Streamlit** & **Groq**")

# ──────────────────────────────────────────────
# Main Chat Interface
# ──────────────────────────────────────────────
st.header("Chat with your Document")

if not api_key:
    st.info("Please add your GROQ_API_KEY to the .env file to get started.")
elif not uploaded_file:
    st.info("Please upload a PDF document in the sidebar to start chatting.")
elif not st.session_state.pdf_text:
    st.warning("PDF text could not be extracted. Please try a different file.")
else:
    # Display existing chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat input
    if prompt := st.chat_input("Ask a question about your PDF…"):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Thinking…"):
                try:
                    answer = get_groq_response(
                        st.session_state.pdf_text,
                        st.session_state.messages[:-1],  # history without current question
                        prompt,
                    )
                    st.markdown(answer)
                    st.session_state.messages.append({"role": "assistant", "content": answer})
                except Exception as e:
                    st.error(f"Error generating response: {str(e)}")
