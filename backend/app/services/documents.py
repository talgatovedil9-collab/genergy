from pathlib import Path
import shutil
import subprocess
from docxtpl import DocxTemplate

from ..config import settings


def ensure_storage_dirs():
    Path(settings.templates_dir).mkdir(parents=True, exist_ok=True)
    Path(settings.exports_dir).mkdir(parents=True, exist_ok=True)


def save_template(upload_file) -> str:
    ensure_storage_dirs()
    template_path = Path(settings.templates_dir) / "request_template.docx"
    with template_path.open("wb") as f:
        shutil.copyfileobj(upload_file.file, f)
    return str(template_path)


def render_request_doc(rows: list[dict]) -> str:
    ensure_storage_dirs()
    template_path = Path(settings.templates_dir) / "request_template.docx"
    if not template_path.exists():
        raise FileNotFoundError("Template not uploaded")

    output_docx = Path(settings.exports_dir) / "excise_request.docx"
    tpl = DocxTemplate(str(template_path))
    tpl.render({"rows": rows})
    tpl.save(str(output_docx))
    return str(output_docx)


def convert_to_pdf(docx_path: str) -> str:
    outdir = Path(settings.exports_dir)
    cmd = ["libreoffice", "--headless", "--convert-to", "pdf", docx_path, "--outdir", str(outdir)]
    subprocess.run(cmd, check=True)
    return str((outdir / (Path(docx_path).stem + ".pdf")))
