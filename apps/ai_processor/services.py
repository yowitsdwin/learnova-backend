import io
from pypdf import PdfReader
from docx import Document

def extract_text(file_obj, file_type):
    """
    Extracts text from a file-like object securely based on the file_type (.pdf or .docx).
    Uses BytesIO stream from the Django File object protecting cloud connections from early closure.
    """
    try:
        extracted_text = ""
        file_bytes = io.BytesIO(file_obj.read())

        if file_type == '.pdf':
            reader = PdfReader(file_bytes)
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    extracted_text += text + "\n"
        elif file_type == '.docx':
            doc = Document(file_bytes)
            for para in doc.paragraphs:
                extracted_text += para.text + "\n"
        else:
            raise ValueError(f"Unsupported extraction format {file_type}")
        
        return extracted_text.strip()
    except Exception as e:
        raise Exception(f"Failed to extract text: {str(e)}")
