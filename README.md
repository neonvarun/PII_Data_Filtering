# Medical Data De-identification Application

A Flask web application that processes various file types (text, PDF, images, audio) to identify and anonymize Personally Identifiable Information (PII) and Protected Health Information (PHI) from medical documents and recordings.

## Features

- **Multi-format Support**: Handles text files, PDFs, images (JPG, JPEG, PNG), and audio files (WAV, MP3, M4A, FLAC)
- **PII/PHI Detection**: Uses Microsoft Presidio for advanced PII detection and anonymization
- **Speech-to-Text**: Converts audio recordings to text for analysis
- **OCR Support**: Extracts text from images using Tesseract OCR
- **Web Interface**: Clean, user-friendly web interface for file uploads and results display

## Supported File Types

- **Text Files**: `.txt`
- **PDF Documents**: `.pdf`
- **Image Files**: `.jpg`, `.jpeg`, `.png`
- **Audio Files**: `.wav`, `.mp3`, `.m4a`, `.flac`

## Installation

1. Clone this repository:

```bash
git clone <repository-url>
cd <repository-name>
```

2. Create a virtual environment:

```bash
python -m venv .venv
```

3. Activate the virtual environment:

   - Windows: `.venv\Scripts\activate`
   - macOS/Linux: `source .venv/bin/activate`

4. Install required packages:

```bash
pip install -r requirements.txt
```

5. Install Tesseract OCR (for image processing):
   - Windows: Download from [GitHub](https://github.com/UB-Mannheim/tesseract/wiki)
   - macOS: `brew install tesseract`
   - Ubuntu: `sudo apt install tesseract-ocr`

## Usage

1. Start the Flask application:

```bash
python app/app.py
```

2. Open your browser and navigate to `http://127.0.0.1:5000`

3. Upload a file using the web interface

4. View the de-identified results on the results page

## Project Structure

```
Assignment/
├── app/
│   ├── __init__.py
│   ├── app.py              # Main Flask application
│   ├── deidentifier.py     # Core de-identification logic
│   ├── templates/          # HTML templates
│   │   ├── index.html      # Upload page
│   │   ├── result.html     # Results display page
│   │   └── style.css       # Styling
│   └── uploads/            # File upload directory
├── testFiles/              # Sample test files
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## Dependencies

- Flask - Web framework
- Presidio (Analyzer & Anonymizer) - PII detection and anonymization
- PyMuPDF (fitz) - PDF processing
- SpeechRecognition - Audio to text conversion
- Pillow (PIL) - Image processing
- pytesseract - OCR functionality
- Werkzeug - File handling utilities

## Security Notes

- The application uses a basic secret key for demo purposes
- In production, use a secure, randomly generated secret key
- Consider implementing additional security measures for file uploads
- Uploaded files are stored locally - implement cleanup routines as needed

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

This project is intended for educational and healthcare compliance purposes.
