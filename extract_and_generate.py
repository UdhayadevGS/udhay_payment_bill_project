import re
from datetime import datetime
from docx import Document
from docxtpl import DocxTemplate


def read_docx_text(path):
    doc = Document(path)
    text = " ".join(p.text.strip() for p in doc.paragraphs if p.text)
    return re.sub(r"\s+", " ", text)


def safe_search(pattern, text):
    m = re.search(pattern, text, re.IGNORECASE)
    return m.group(1).strip() if m else ""


def extract_fields(text):
    # ✅ ONLY SALE DEED DATE (THIS IS THE KEY FIX)
    sale_deed_date = safe_search(
        r"SALE\s+DEED\s+dated\s+(\d{2}[\/\-]\d{2}[\/\-]\d{4})",
        text
    )

    document_no = safe_search(
        r"Document\s+No\.?\s*(\d+)",
        text
    )

    document_year = safe_search(
        r"Document\s+No\.?\s*\d+\s+of\s+(\d{4})",
        text
    )

    sub_registrar = safe_search(
        r"office\s+of\s+the\s+Sub\s+Registrar,\s*([A-Za-z\s]+)",
        text
    )

    cca_application = safe_search(
        r"(CCA\/Online\/[0-9\/]+)",
        text
    )

    # Bill date = today (correct behaviour)
    bill_date = datetime.today().strftime("%d/%m/%Y")

    return {
        "BILL_DATE": bill_date,
        "SALE_DEED_DATE": sale_deed_date,
        "DOCUMENT_NO": document_no,
        "DOCUMENT_YEAR": document_year,
        "SUB_REGISTRAR_OFFICE": sub_registrar,
        "CCA_APPLICATION": cca_application,
    }


def generate_payment_request(input_doc, template_doc, output_doc):
    text = read_docx_text(input_doc)
    context = extract_fields(text)

    # Lenient mode – never crash
    for key in [
        "BILL_DATE",
        "SALE_DEED_DATE",
        "DOCUMENT_NO",
        "DOCUMENT_YEAR",
        "SUB_REGISTRAR_OFFICE",
        "CCA_APPLICATION",
    ]:
        context.setdefault(key, "")

    doc = DocxTemplate(template_doc)
    doc.render(context)
    doc.save(output_doc)
