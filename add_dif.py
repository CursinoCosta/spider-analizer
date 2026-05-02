import json

def guess_difficulty(query_str):
    """Calcula a dificuldade baseada na heurística de cláusulas SQL."""
    q = query_str.lower()
    joins = q.count("join")
    group_by = q.count("group by")
    order_by = q.count("order by")
    nested_selects = q.count("select") - 1 
    set_ops = q.count("intersect") + q.count("union") + q.count("except")

    if set_ops > 0 or joins > 2 or nested_selects > 1:
        return "extra"
    if joins == 2 or nested_selects == 1 or q.count("having") > 0:
        return "hard"
    if joins == 1 or group_by > 0 or order_by > 0 or q.count("limit") > 0:
        return "medium"
    
    return "easy"

def main():
    arquivo_entrada = "dev.json"
    arquivo_saida = "dev_with_difficulty.json"
    
    print(f"Lendo {arquivo_entrada}...")
    try:
        with open(arquivo_entrada, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except FileNotFoundError:
        print(f"Erro: O arquivo {arquivo_entrada} não foi encontrado.")
        return

    print("Calculando e injetando as dificuldades...")
    for item in data:
        item['difficulty'] = guess_difficulty(item['query'])

    print(f"Salvando resultados em {arquivo_saida}...")
    with open(arquivo_saida, 'w', encoding='utf-8') as f:
        # indent=4 deixa o JSON bonito e legível para humanos
        json.dump(data, f, indent=4, ensure_ascii=False)
        
    print("Sucesso! Seu dataset atualizado está pronto.")

if __name__ == "__main__":
    main()