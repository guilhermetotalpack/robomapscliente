import pandas as pd
import os

def salvar_lead_excel(dados_leads, nome_arquivo="prospeccao_ifood.xlsx"):
    if not dados_leads:
        print("[AVISO] Nenhum dado para salvar.")
        return
        
    pasta_excel = "excel"
    os.makedirs(pasta_excel, exist_ok=True)
    caminho_saida = os.path.join(pasta_excel, nome_arquivo)
    
    df = pd.DataFrame(dados_leads)
    df.to_excel(caminho_saida, index=False)
    print(f"[EXCEL] Planilha criada com sucesso em: {caminho_saida}")