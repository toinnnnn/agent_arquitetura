from arquitetura import AgenteArquitetura

def main():
    print("=== Gerador de Arquitetura de Software (MVP) ===")
    escopo = input("Descreva o escopo do projeto: ")
    stack = input("Stack (opcional): ")
    agente = AgenteArquitetura()
    resposta = agente.gerar_arquitetura(escopo, stack)
    import json
    print("\n--- Arquitetura sugerida (JSON) ---\n")
    print(json.dumps(resposta, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()