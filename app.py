import gradio as gr
import zipfile
import os
import uuid
from extract_and_generate import generate_payment_request

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

TEMPLATE_FILE = os.path.join(
    BASE_DIR, "private", "psb_bill_template.docx"
)

OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")
os.makedirs(OUTPUT_DIR, exist_ok=True)


def process_files(files):
    batch_id = uuid.uuid4().hex[:6]
    batch_dir = os.path.join(OUTPUT_DIR, batch_id)
    os.makedirs(batch_dir, exist_ok=True)

    input_docs = []

    for file in files:
        # ZIP upload
        if file.name.lower().endswith(".zip"):
            with zipfile.ZipFile(file.name, "r") as z:
                z.extractall(batch_dir)

            # 🔑 walk all folders
            for root, _, filenames in os.walk(batch_dir):
                for fname in filenames:
                    if fname.lower().endswith(".docx"):
                        input_docs.append(os.path.join(root, fname))

        # Direct DOCX upload
        elif file.name.lower().endswith(".docx"):
            input_docs.append(file.name)

    if not input_docs:
        raise ValueError("No DOCX files found")

    output_docs = []

    for doc in input_docs:
        out_name = os.path.basename(doc).replace(
            ".docx", "_payment_request.docx"
        )
        out_path = os.path.join(batch_dir, out_name)

        generate_payment_request(
            doc,
            TEMPLATE_FILE,
            out_path
        )
        output_docs.append(out_path)

    zip_output = os.path.join(
        OUTPUT_DIR,
        f"payment_requests_{batch_id}.zip"
    )

    with zipfile.ZipFile(zip_output, "w", zipfile.ZIP_DEFLATED) as z:
        for f in output_docs:
            z.write(f, arcname=os.path.basename(f))

    return zip_output


gr.Interface(
    fn=process_files,
    inputs=gr.File(file_count="multiple", label="Upload DOCX or ZIP"),
    outputs=gr.File(label="Download Payment Requests ZIP"),
    title="Batch Payment Request Generator"
).launch()
