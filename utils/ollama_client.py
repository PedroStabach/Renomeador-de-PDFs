import requests
import json

def analyze_document_with_ollama(text: str) -> dict:
    prompt = f"""
    Você é um classificador de documentos.

    Leia o texto abaixo e me diga:
    - tipo: ("carta", "advertencia" ou "ponto")
    - nome: nome da pessoa
    - data: data no formato DD-MM-AAAA
    - motivo: (apenas se for advertência)

    Regra IMPORTANTE: se o texto contiver um intervalo de datas (por exemplo "14-04-2024 a 15-05-2025" ou "14/04/2024 - 15/05/2025"), **use a segunda data (a final)** como valor de "data". Se houver várias datas, escolha a data mais recente que represente o fim do período. Se não houver data, retorne "SEM_DATA".
    
    Responda SOMENTE em JSON válido.

    Texto:
    {text}
    """

    response = requests.post(
        "http://localhost:11434/api/generate",
        json={"model": "llama3-mini", "prompt": prompt}
    )

    output = ""
    for line in response.iter_lines():
        if line:
            data = json.loads(line.decode('utf-8'))
            output += data.get("response", "")
    try:
        return json.loads(output)
    except json.JSONDecodeError:
        return {"tipo": "desconhecido"}
