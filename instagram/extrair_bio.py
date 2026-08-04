import re

def extrair_whatsapp_da_bio(link_instagram, texto_resumo=""):
    if link_instagram == "Não encontrado":
        return "Sem Link"
    
    # RegEx para encontrar números com padrão brasileiro
    padrao_telefone = r'\(?\d{2}\)?\s?(?:9\d{4}|[2-8]\d{3})[-\s]?\d{4}'
    encontrados = re.findall(padrao_telefone, texto_resumo)
    
    if encontrados:
        return f"WhatsApp: {encontrados[0].strip()}"
    
    return "Pendente (Visitar Perfil)"