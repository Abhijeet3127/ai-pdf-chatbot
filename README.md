# AI PDF Chatbot

A free, powerful AI-powered chatbot that allows you to chat with your PDF documents using Google's Gemini API. Built with Streamlit for a seamless user experience.

## 🚀 Features
- **PDF Analysis**: Upload any PDF document and instantly chat with it.
- **Context-Aware**: The AI understands the full context of the document.
- **Free to Use**: Utilizes the free tier of Google's Gemini API.
- **Secure**: API keys are managed locally via environment variables.
- **Fast & Efficient**: Uses Gemini's native file processing for speed.

## 🛠️ Tech Stack
- **Frontend**: [Streamlit](https://streamlit.io/) - For the interactive web interface.
- **AI Model**: [Google Gemini 2.0 Flash](https://deepmind.google/technologies/gemini/) - High-performance, low-latency multimodal model.
- **SDK**: `google-generativeai` - Official Python client for Gemini API.
- **Environment**: `python-dotenv` - For secure API key management.

## 🧠 How It Works (Logic)
1.  **File Upload**: When you upload a PDF, the app saves it temporarily to the disk.
2.  **Gemini Upload**: The file is uploaded directly to Google's Gemini File API (`genai.upload_file`). This is more efficient than extracting text manually as it preserves document structure (tables, headers, etc.).
3.  **Processing**: The app waits for Gemini to process the file (usually takes a few seconds).
4.  **Context Initialization**: A chat session is initialized with the uploaded file as part of the context history.
5.  **Chat Loop**: When you ask a question, the full chat history (including the document reference) is sent to the model, which generates a response based on the PDF content.

## ⚡ Performance & Memory
- **Speed**: We use `gemini-2.0-flash`, which is optimized for speed and low latency. By offloading the "reading" to Gemini's servers, we avoid heavy local processing.
- **Memory**:
    - **Local**: Minimal memory usage. The PDF is streamed to the API and not held entirely in RAM.
    - **Context Window**: Gemini 2.0 Flash has a massive context window (up to 1M tokens), allowing it to "remember" the entire document and long conversation history without truncation.

## 🏃‍♂️ How to Run

### Prerequisites
- Python 3.10 or higher installed.
- A Google Gemini API Key. Get it [here](https://aistudio.google.com/app/apikey).

### Installation
1.  Clone the repository (or download the files).
2.  Create a virtual environment (optional but recommended):
    ```bash
    python -m venv venv
    # Windows
    .\venv\Scripts\activate
    # Mac/Linux
    source venv/bin/activate
    ```
3.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```

### Configuration
1.  Create a `.env` file in the root directory.
2.  Add your API key:
    ```env
    GOOGLE_API_KEY=your_actual_api_key_here
    ```

### Running the App
Execute the following command in your terminal:
```bash
streamlit run app.py
```
The app will open in your default web browser at `http://localhost:8501`.

## 📂 Project Structure
- `app.py`: Main application logic and UI.
- `requirements.txt`: List of Python dependencies.
- `.env`: Configuration file for API keys (not committed to git).
- `.gitignore`: Specifies files to be ignored by git.
