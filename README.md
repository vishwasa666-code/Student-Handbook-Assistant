
# Student Handbook Chatbot

A beginner-friendly Flask web app for asking student handbook questions and learning basic Data Structures and Algorithms (DSA).

## Features
- Chat-style student support interface
- Upload a student handbook PDF and search its extracted text
- Optional OpenAI-powered answers using `gpt-4o-mini`
- Built-in sample DSA question-and-answer dataset
- Windows setup and start scripts

## Requirements
- Python 3.10 or newer
- Internet connection for installing packages and using the optional OpenAI service

## Run on Windows
1. Extract the ZIP file.
2. Open the extracted `Student_Handbook_Chatbot` folder in VS Code.
3. Double-click `install_windows.bat` (or run it in the terminal).
4. Copy `.env.example` to `.env`.
5. Optional: add your OpenAI API key to `.env`. Do not share or upload this key.
6. Double-click `start_windows.bat`.
7. Open http://127.0.0.1:8080 in your browser.
8. Upload your student handbook PDF in the chat page.

## Run manually
```powershell
py -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python app.py
```

## Notes
- Without an OpenAI API key, the app still searches uploaded handbook text and the included DSA sample dataset.
- PDF text extraction works for text-based PDFs. Scanned PDFs may need OCR before their text can be searched.
- This is an educational starter project. Verify important academic rules with official university sources.
