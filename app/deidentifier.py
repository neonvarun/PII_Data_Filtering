import os
import re  # FOr Pythins regular expressions
import fitz #For PDF processing
import speech_recognition as sr  # For speech recognition
from presidio_analyzer import AnalyzerEngine  # For PII analysis
from presidio_anonymizer import AnonymizerEngine  # For PII anonymization

def process_text(filepath):
    """Reads text from plain files"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
            return f"Error reading file: {e}"

def process_pdf(filepath):
    """Reads text from PDF files"""
    try:
        doc = fitz.open(filepath)
        text = ""
        for page in doc:
            text += page.get_text()
            return text
    except Exception as e:
        return f"Error reading PDF file : {e}"
    
def process_image(filepath):
    """Reads text from image files using OCR"""
    try:
        import pytesseract
        from PIL import Image

        pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe' 
        image = Image.open(filepath)
        text = pytesseract.image_to_string(image)
        return text
    except Exception as e:
        return f"Error reading image file: {e}"
    
def process_audio(filepath):
    """Reads text from audio files using speech recognition"""
    try:
        r = sr.Recognizer()

        file_ext = filepath.lower().split('.')[-1]
        if file_ext == 'wav':
            with sr.AudioFile(filepath) as source:
                r.adjust_for_ambient_noise(source)
                audio_data = r.record(source)
        elif file_ext in ['mp3', m4a]:
            try:
                import tempfile
                from pydub import AudioSegment

                audio = AudioSegment.from_file(filepath, format=file_ext)

                with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_wav:
                    audio.export(temp_wav.name, format='wav')


                    with sr.AudioFile(temp_wav.name) as source:
                        r.adjust_for_ambient_noise(source)
                        audio_data = r.record(source)
                    os.remove(temp_wav.name)
            except Exception as e:
                    return f"Error in conversion of files: {conv_error}"
        else:
            return f"Unsupported audio format.`${file_ext}` Please use WAV,Flac or MP3."

# for implemention of google speech recognition to transcribe with auto language detection
# multiple languages can be used
        languages_to_try= ['en-US', 'fr-FR', 'es-ES', 'de-DE', 'it-IT','zh-CN', 'ja-JP', 'hi-IN']


        for language in languages_to_try:
            try:
                text = r.recognize_google(audio_data, language=language)
                return text
            except sr.UnknownValueError:
                continue  # Try the next language if recognition fails
            except sr.RequestError as e:
                return f"Error with Google Speech Recognition service: {e}"
            
            # If no language worked, return an error message
            try: 
                text = r.recognize_google(audio_data)
                return text
            except sr.UnknownValueError:
                return "Google Speech Recognition could not understand the audio."
            except sr.RequestError as e:
                return f"Error with Google Speech Recognition service: {e}"
    except sr.UnknownValueError:
            return "Google Speech Recognition could not understand the audio.Ensure the audio is clear and try again."
    except sr.RequestError as e:
            return f"Error with Google Speech Recognition service: {e}"
    except Exception as e:
            return f"Error processing audio file: {e}"
    

#Main function for processing files and detecting PII

def process_file(filepath):
    """Processes a file based on its type and detects PII"""
    filename = os.path.basename(filepath)
    try:
        file_ext = filename.rsplit('.')[-1].lower()
    except IndexError:
        return "Error: File has no extension or is not recognized."


    # Extract text based on file type
    text = ""
    if file_ext in 'txt': 
        text = process_text(filepath)
    elif file_ext in 'pdf':
        text = process_pdf(filepath)
    elif file_ext in ['jpg', 'jpeg', 'png']:
        text = process_image(filepath)
    elif file_ext in ['wav', 'mp3', 'm4a', 'flac']:
        text = process_audio(filepath)
    else:
        return f"Unsupported file type: {file_ext}. Supported types are txt, pdf, jpg, jpeg, png, wav, mp3, m4a, flac."

    if "Error" in text:
        return text  # Return error message if any

    # Now we de-identify the extracted text using Presidio by analyzing and anonymizing it
    try:

        analyzer = AnalyzerEngine()
        anonymizer = AnonymizerEngine()

        entities_to_detect =[
            "PERSON", "EMAIL_ADDRESS", "PHONE_NUMBER", "CREDIT_CARD", "DATE_TIME",
            "LOCATION", "IP_ADDRESS", "CREDIT_DEBIT_NUMBER", "BANK_ACCOUNT_NUMBER",
            "US_SOCIAL_SECURITY_NUMBER", "UK_NATIONAL_INSURANCE_NUMBER", "AU_TAX_FILE_NUMBER",
            "US_PASSPORT_NUMBER", "UK_PASSPORT_NUMBER", "AU_PASSPORT_NUMBER","US_SSN",
            "UK_NIN", "AU_TFN", "US_ITIN", "US_EIN", "UK_UKVI_NUMBER", "AU_ABN",
            "US_DOB", "UK_DOB", "AU_DOB", "US_DL_NUMBER", "UK_DL_NUMBER", "AU_DL_NUMBER" #many more can be added
        ]

        # Auto detecting personal identifiable information in many languages
        analyzer_results = analyzer.analyze(
            text=text,
            language='en',
            entities=entities_to_detect,
        )

        anonymized_result = anonymizer.anonymize(text = text, analyzer_results=analyzer_results)
        anonymized_text = anonymized_result.text

        # If this presidio anonymization fails, we can use regex as a fallback

        import re
        # Example regex patterns for common PII types
        ssn_regex = r'\b\d{3}-\d{2}-\d{4}\b'  # US SSN format
        anonymized_text = re.sub(ssn_regex, '<US_SSN>', anonymized_text)

        # For phone numbers, we can use a more generic pattern

        #standard US phone number format
        us_phone_regex = r'\b(\d{3}-\d{3}-\d{4}|\(\d{3}\) \d{3}-\d{4})\b'
        anonymized_text = re.sub(us_phone_regex, '<PHONE_NUMBER>', anonymized_text)

        # 10 digit phone numbers
        ten_digit_regex = r'\b\d{10}\b'
        anonymized_text = re.sub(ten_digit_regex, '<PHONE_NUMBER>', anonymized_text)

        # For international formats, we can use a more generic pattern
        international_regex = r'\b\+\d{1,3}[-.\s]?\d{1,4}[-.\s]?\d{1,4}[-.\s]?\d{1,9}\b'
        anonymized_text = re.sub(international_regex, '<PHONE_NUMBER>', anonymized_text)

        # Indian phone numbers
        indian_mobile_regex = r'\b\d{10}\b'
        anonymized_text = re.sub(indian_mobile_regex, '<PHONE_NUMBER>', anonymized_text)

        # For uneqqual spacced phone numbers
        spaced_phone_regex = r'\b\d{3}\s\d{3}\s\d{4}\b'
        anonymized_text = re.sub(spaced_phone_regex, '<PHONE_NUMBER>', anonymized_text)

        # For numbers after sayin specific words like "phone" or "contact"
        context_phone_regex = r'\b(?:phone|contact)\s*:\s*(\d{3}[-.\s]?\d{3}[-.\s]?\d{4})\b'
        anonymized_text = re.sub(context_phone_regex, '<PHONE_NUMBER>', anonymized_text)

        # For numbers spoken in digits like "one two three four five six seven eight nine zero"
        digit_sequence_regex = r'\b\d{7,}\b'  # Matches sequences of 7 or more digits
        anonymized_text = re.sub(digit_sequence_regex, '<PHONE_NUMBER>', anonymized_text)

        return anonymized_text
    except Exception as e:
        # If Presidio fails completely
        import re

        ssn_regex = r'\b\d{3}-\d{2}-\d{4}\b'  # US SSN format
        fallback_text = re.sub(ssn_regex, '<US_SSN>', text)
        return f"Error processing PII with Presidio: {e}. Fallback text: {fallback_text}"































