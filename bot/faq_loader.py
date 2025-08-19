import json

def carregar_faq(caminho="data/faq.json"):
    with open(caminho, "r", encoding="utf-8") as f:
        return json.load(f)

