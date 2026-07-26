import re
import spacy

# Load spacy model for detecting names and entities
nlp = spacy.load("en_core_web_sm")

def mask_pii(text):
    """
    Detects and masks sensitive information in the given text.
    Returns masked text.
    """

    # Mask email addresses
    text = re.sub(r'[\w\.-]+@[\w\.-]+\.\w+', '[EMAIL_MASKED]', text)

    # Mask phone numbers (simple pattern for 10 digit numbers)
    text = re.sub(r'\b\d{10}\b', '[PHONE_MASKED]', text)

    # Mask patterns like "password: xyz123" or "Password is abc" or "Password - abc"
    text = re.sub(r'(?i)(password|pwd)\s*(is|[:\-])?\s*\S+', '[PASSWORD_MASKED]', text)

    # Mask client ID patterns like "Client ID: CID12345"
    text = re.sub(r'(?i)(client\s*id|customer\s*id)\s*[:\-]?\s*\S+', '[CLIENT_ID_MASKED]', text)

    # Use spacy to detect and mask person names
    doc = nlp(text)
    for ent in doc.ents:
        if ent.label_ == "PERSON":
            text = text.replace(ent.text, "[NAME_MASKED]")

    return text


# quick test - remove this later or keep for reference
if __name__ == "__main__":
    sample_text = """
    Hi, my name is Rahul Sharma. My email is rahul.sharma@gmail.com 
    and my phone number is 9876543210. My password is Test@123.
    Client ID: CID98765
    """
    print("Original:")
    print(sample_text)
    print("\nMasked:")
    print(mask_pii(sample_text))