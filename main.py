import os
import fitz  # PyMuPDF
import pytesseract
import re
from dateutil import parser
from pdf2image import convert_from_path
import requests

# -------- CONFIGURAÇÕES --------
INPUT_FOLDER = r"C:\Users\pedro\Documents\PDFS"
GEMMA_API_URL = "http://localhost:11434/api/generate"  # ajuste conforme endpoint do Gemma
MODEL_NAME   = "gemma-1b-instruct"  # ou o nome exato do modelo Gemma que você instalou

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"  # ajuste se necessário

# -------- FUNÇÕES DE EXTRAÇÃO DE TEXTO --------
def extract_text_from_pdf(file_path):
    text = ""
    with fitz.open(file_path) as pdf:
        for page in pdf:
            text += page.get_text()
    if text.strip():
        return text
    return extract_text_from_image_pdf(file_path)

def extract_text_from_image_pdf(pdf_path):
    pages = convert_from_path(pdf_path)
    text = ""
    for page in pages:
        text += pytesseract.image_to_string(page, lang="por")
    return text

# -------- EXTRAÇÃO DE DATA FINAL --------
def parse_possible_date(s):
    try:
        return parser.parse(s, dayfirst=True, fuzzy=True)
    except:
        return None

def extract_final_date(text: str) -> str:
    date_patterns = [
        r'\d{1,2}[\/\-\.\s]\d{1,2}[\/\-\.\s]\d{2,4}',
        r'\d{4}[\/\-\.\s]\d{1,2}[\/\-\.\s]\d{1,2}'
    ]
    found = []
    for patt in date_patterns:
        for m in re.finditer(patt, text):
            dt = parse_possible_date(m.group(0))
            if dt:
                found.append(dt)
    interval_regex = r'(\d{1,2}[\/\-\.\s]\d{1,2}[\/\-\.\s]\d{2,4})\s*(?:a|até|\-|\u2013|\u2014)\s*(\d{1,2}[\/\-\.\s]\d{1,2}[\/\-\.\s]\d{2,4})'
    for m in re.finditer(interval_regex, text):
        d1 = parse_possible_date(m.group(1))
        d2 = parse_possible_date(m.group(2))
        if d1: found.append(d1)
        if d2: found.append(d2)
    if not found:
        return "SEM_DATA"
    final_dt = max(found)
    return final_dt.strftime("%d-%m-%Y")

# -------- EXTRAÇÃO DE NOME --------
def extract_name(text):
    patterns = [
        r"Nome[:\-]\s*(.+)",
        r"Funcionário[:\-]\s*(.+)",
        r"Colaborador[:\-]\s*(.+)"
    ]
    for patt in patterns:
        match = re.search(patt, text, re.IGNORECASE)
        if match:
            return match.group(1).split("\n")[0].strip()

    # chamada ao Gemma como fallback
    prompt = f"""
Você é um assistente especializado em documentos de RH.
A partir do texto a seguir, identifique o nome completo do colaborador. Se não houver nome claro, responda "DESCONHECIDO".

Texto:
{text}
"""
    response = requests.post(
        GEMMA_API_URL,
        json={
            "model": "gemma‑3n",
            "prompt": prompt
        }
    )
    if response.status_code == 200:
        try:
            data = response.json()
            name = data.get("text", "").strip()
            if name:
                return name
        except:
            pass

    return "DESCONHECIDO"

# -------- EXTRAÇÃO DE TIPO --------
def extract_tipo(text):
    t = text.lower()
    if "carta" in t:
        return "carta"
    elif "advertência" in t or "advertencia" in t:
        return "advertencia"
    elif "ponto" in t or "registro de ponto" in t:
        return "ponto"
    else:
        return "desconhecido"

# -------- RENOMEAÇÃO DE ARQUIVO --------
def rename_pdf(file_path, tipo, nome, data_str):
    folder = os.path.dirname(file_path)
    nome_safe = nome.replace(" ", "_")
    data_safe = data_str.replace("/", "-").replace(".", "-")

    if tipo == "carta":
        base_name = f"CARTA_{nome_safe}_{data_safe}.pdf"
    elif tipo == "advertencia":
        base_name = f"ADVERTENCIA_{data_safe}_{nome_safe}.pdf"
    elif tipo == "ponto":
        base_name = f"PONTO_{data_safe}_{nome_safe}.pdf"
    else:
        base_name = f"DESCONHECIDO_{data_safe}_{nome_safe}.pdf"

    new_path = os.path.join(folder, base_name)
    count = 1
    while os.path.exists(new_path):
        name_no_ext, ext = os.path.splitext(base_name)
        new_path = os.path.join(folder, f"{name_no_ext} ({count}){ext}")
        count += 1

    os.rename(file_path, new_path)
    print(f"✅ Renomeado para: {os.path.basename(new_path)}")

# -------- FUNÇÃO PRINCIPAL --------
def main():
    for file in os.listdir(INPUT_FOLDER):
        if file.lower().endswith(".pdf"):
            path = os.path.join(INPUT_FOLDER, file)
            print(f"Processando: {file}")
            text = extract_text_from_pdf(path)
            data = extract_final_date(text)
            tipo = extract_tipo(text)
            nome = extract_name(text)
            rename_pdf(path, tipo, nome, data)

if __name__ == "__main__":
    main()
