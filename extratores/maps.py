from playwright.sync_api import sync_playwright
import time
import re
import urllib.parse

def limpar_telefone(texto_tel):
    if not texto_tel or texto_tel == "Sem Telefone":
        return "Sem Telefone"
    
    apenas_numeros = re.sub(r'\D', '', texto_tel)
    
    if len(apenas_numeros) >= 10:
        return apenas_numeros
        
    return "Sem Telefone"

def buscar_restaurantes_google_maps(termo_busca, limite=15, callback_progresso=None):
    resultados = []
    
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,  # No Streamlit é melhor rodar em segundo plano (headless)
            args=['--ignore-certificate-errors', '--disable-blink-features=AutomationControlled']
        )
        
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            viewport={'width': 1366, 'height': 768}
        )
        page = context.new_page()
        
        termo_codificado = urllib.parse.quote(termo_busca)
        url_maps = f"https://www.google.com/maps/search/{termo_codificado}"
        
        if callback_progresso:
            callback_progresso(0.1, f"Acessando o Google Maps para: '{termo_busca}'...")

        try:
            page.goto(url_maps, wait_until="domcontentloaded", timeout=45000)
        except Exception:
            time.sleep(3)
            page.goto(url_maps, wait_until="domcontentloaded", timeout=45000)

        time.sleep(4)
        
        if callback_progresso:
            callback_progresso(0.2, "Carregando lista de estabelecimentos...")

        painel_esquerdo = 'div[role="feed"]'
        
        try:
            page.wait_for_selector(painel_esquerdo, timeout=10000)
            for _ in range(5):
                page.hover(painel_esquerdo)
                page.mouse.wheel(0, 3000)
                time.sleep(1.5)
        except Exception:
            pass

        lugares = page.locator('a[href*="/maps/place/"]').all()
        
        links_fichas = []
        for lugar in lugares:
            href = lugar.get_attribute('href')
            if href and href not in links_fichas:
                links_fichas.append(href)
                if len(links_fichas) >= limite:
                    break

        total_fichas = len(links_fichas)
        if total_fichas == 0:
            browser.close()
            return []

        for idx, link in enumerate(links_fichas, start=1):
            try:
                # Atualiza a barra de progresso do Streamlit
                percentual = 0.2 + (0.7 * (idx / total_fichas))
                if callback_progresso:
                    callback_progresso(percentual, f"Extraindo ({idx}/{total_fichas})...")

                page.goto(link, wait_until="domcontentloaded", timeout=30000)
                time.sleep(1.5)
                
                nome = "Não identificado"
                if page.locator('h1').is_visible():
                    nome = page.locator('h1').first.text_content().strip()
                
                telefone_bruto = "Sem Telefone"
                botoes_tel = page.locator('button[data-tooltip*="telefone"], button[data-item-id*="phone"]').all()
                
                if botoes_tel:
                    telefone_bruto = botoes_tel[0].text_content().strip()
                else:
                    texto_pagina = page.content()
                    padrao_tel = r'\(?\d{2}\)?\s?(?:9\d{4}|[2-8]\d{3})[-\s]?\d{4}'
                    achados = re.findall(padrao_tel, texto_pagina)
                    if achados:
                        telefone_bruto = achados[0]

                telefone_final = limpar_telefone(telefone_bruto)
                
                resultados.append({
                    "Restaurante": nome,
                    "WhatsApp": telefone_final
                })
                
            except Exception as e:
                pass
                
        browser.close()
        
        if callback_progresso:
            callback_progresso(1.0, "Extração concluída!")
            
    return resultados