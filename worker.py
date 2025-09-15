from arquitetura import AgenteArquitetura

def processar_requisicao(escopo: str, stack: str = None):
    agente = AgenteArquitetura()
    return agente.gerar_arquitetura(escopo, stack)

if __name__ == "__main__":
    exemplo = "App web marketplace simples com cadastro, login, carrinho e checkout."
    print(processar_requisicao(exemplo))