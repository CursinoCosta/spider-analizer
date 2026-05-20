import json

def main():
    arquivo = "dev_with_difficulty.json"
    
    with open(arquivo, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # Injeta um ID único e sequencial para cada query
    for idx, item in enumerate(data):
        item['query_id'] = f"Q-{idx:04d}" # Formato: Q-0000, Q-0001, etc.

    with open(arquivo, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4, ensure_ascii=False)
        
    print("IDs injetados com sucesso!")

if __name__ == "__main__":
    main()