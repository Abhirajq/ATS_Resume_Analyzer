# src/extract_text.py
import fitz  # PyMuPDF
import docx

def extract_text_from_pdf(uploaded_file):
    """uploaded_file is a Streamlit UploadedFile-like object or a binary file object"""
    text = ""
    # If uploaded_file is bytes-like, use stream; else assume file-like object with .read()
    stream = uploaded_file.read() if hasattr(uploaded_file, "read") else uploaded_file
    with fitz.open(stream=stream, filetype="pdf") as pdf:
        for page in pdf:
            text += page.get_text("text")
    return text

def extract_text_from_docx(uploaded_file):
    # If Streamlit's UploadedFile passed, pass to Document by saving to temp file or read bytes
    if hasattr(uploaded_file, "read"):
        # python-docx can't read bytes directly; save to temporary file-like via BytesIO
        from io import BytesIO
        bytes_io = BytesIO(uploaded_file.read())
        doc = docx.Document(bytes_io)
    else:
        doc = docx.Document(uploaded_file)
    return "\n".join([para.text for para in doc.paragraphs])
