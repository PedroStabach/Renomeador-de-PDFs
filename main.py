import os
import time
from utils.pdf_reader import extract_text_from_pdf
from utils.ollama_client import analyze_document_with_ollama

WATCH_FOLDER = r"C:\Users\pedro\Documents\PDFS"

def rename_pdf(file_path, data):
    folder = os.path.dirname(file_path)
    tipo = data.get("tipo", "").lower()
    nome = data.get("nome", "DESCONHECIDO").replace(" ", "_")
    data_str = data.get("data", "SEM_DATA").replace("/", "-")

    if tipo == "carta":
        new_name = f"CARTA {nome} {data_str}.pdf"
    elif tipo == "advertencia":
        motivo = data.get("motivo", "SEM_MOTIVO").replace(" ", "_")
        new_name = f"ADVERTENCIA {motivo} {data_str} {nome}.pdf"
    elif tipo == "ponto":
        new_name = f"PONTO {data_str} {nome}.pdf"
    else:
        new_name = f"DESCONHECIDO {data_str} {nome}.pdf"

    new_path = os.path.join(folder, new_name)
    os.rename(file_path, new_path)
    print(f"✅ Renomeado para: {new_name}")

def main():
    print("👀 Monitorando a pasta por novos PDFs...")
    processed = set()

    while True:
        for file in os.listdir(WATCH_FOLDER):
            if file.endswith(".pdf") and file not in processed:
                file_path = os.path.join(WATCH_FOLDER, file)
                print(f"\n📄 Novo arquivo detectado: {file}")

                text = extract_text_from_pdf(file_path)
                result = analyze_document_with_ollama(text)

                rename_pdf(file_path, result)
                processed.add(file)
        time.sleep(5)

if __name__ == "__main__":
    main()
