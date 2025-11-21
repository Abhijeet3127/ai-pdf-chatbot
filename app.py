import streamlit as st
import google.generativeai as genai
import os
import time
import tempfile

from dotenv import load_dotenv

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
    if "chat_session" not in st.session_state:
        st.session_state.chat_session = None
    if "uploaded_file" not in st.session_state:
        st.session_state.uploaded_file = None

initialize_session_state()

# Configure Gemini
api_key = os.getenv("GOOGLE_API_KEY")
if api_key:
    genai.configure(api_key=api_key)

with st.sidebar:
    st.title("📄 AI PDF Chatbot")
    st.markdown("Upload a PDF and chat with its content using Google Gemini.")
    
    if not api_key:
        st.error("GOOGLE_API_KEY not found in .env file.")
    
    uploaded_file = st.file_uploader("Upload your PDF", type=['pdf'])
    
    if uploaded_file and api_key:
        if st.session_state.uploaded_file != uploaded_file.name:
            with st.spinner("Processing PDF..."):
                try:
                    # Save to temp file
                    with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
                        tmp_file.write(uploaded_file.getvalue())
                        tmp_file_path = tmp_file.name

                    # Upload to Gemini
                    file_ref = genai.upload_file(tmp_file_path, mime_type="application/pdf")
                    
                    # Wait for processing
                    while file_ref.state.name == "PROCESSING":
                        time.sleep(2)
                        file_ref = genai.get_file(file_ref.name)
                    
                    if file_ref.state.name == "FAILED":
                        st.error("File processing failed.")
                    else:
                        st.success("PDF processed successfully!")
                        st.session_state.uploaded_file = uploaded_file.name
                        
                        # Initialize chat
                        model = genai.GenerativeModel(
                            model_name="gemini-2.0-flash",
                            system_instruction="You are a helpful assistant. Answer questions based on the provided PDF document."
                        )
                        st.session_state.chat_session = model.start_chat(
                            history=[
                                {
                                    "role": "user",
                                    "parts": [file_ref, "Analyze this document and be ready to answer questions about it."]
                                },
                                {
                                    "role": "model",
                                    "parts": ["I have analyzed the document. What would you like to know?"]
                                }
                            ]
                        )
                        # Clear previous chat history when new file is uploaded
                        st.session_state.messages = []
                        
                except Exception as e:
                    st.error(f"An error occurred: {str(e)}")
                finally:
                    # Cleanup temp file
                    if 'tmp_file_path' in locals():
                        os.unlink(tmp_file_path)

    st.markdown("---")
    st.markdown("Built with Streamlit & Gemini")

# Main Chat Interface
st.header("Chat with your Document")

if not api_key:
    st.info("Please enter your Gemini API Key in the sidebar to get started.")
elif not uploaded_file:
    st.info("Please upload a PDF document to start chatting.")
else:
    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat input
    if prompt := st.chat_input("Ask a question about your PDF..."):
        # Add user message to state
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # Generate response
        if st.session_state.chat_session:
            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    try:
                        response = st.session_state.chat_session.send_message(prompt)
                        st.markdown(response.text)
                        st.session_state.messages.append({"role": "assistant", "content": response.text})
                    except Exception as e:
                        st.error(f"Error generating response: {str(e)}")
