import time
import re
from duckduckgo_search import DDGS

def buscar_perfil_instagram(nome_restaurante):
    print(f"[BUSCA IG] Pesquisando: {nome_restaurante}...")
    
    query = f'"{nome_restaurante}" delivery site:instagram.com'
    link_encontrado = "Não encontrado"
    texto_resumo = ""
    
    try:
        with DDGS() as ddgs:
            resultados = list(ddgs.text(query, max_results=3))
            
            if resultados:
                primeiro_resultado = resultados[0]
                link_encontrado = primeiro_resultado.get('href', 'Não encontrado')
                texto_resumo = primeiro_resultado.get('body', '')
                
        time.sleep(2) # Pausa amigável entre pesquisas
                    
    except Exception as e:
        print(f"  [ERRO] Falha na busca por {nome_restaurante}: {e}")
        
    return link_encontrado, texto_resumo