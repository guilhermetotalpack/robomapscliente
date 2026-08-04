import streamlit as st
import pandas as pd
import io
import re
import os
import subprocess
from extratores.maps import buscar_restaurantes_google_maps

# Garante a instalação do navegador Chromium no servidor na nuvem
try:
    subprocess.run(["playwright", "install", "chromium"], check=True)
except Exception as e:
    pass

# Configuração da página do Streamlit
st.set_page_config(
    page_title="Prospector TotalPack",
    page_icon="📦",
    layout="centered"
)

# Estilização e Título
st.title("📦 Prospector de Leads TotalPack")
st.markdown("Busque restaurantes no Google Maps e baixe a planilha com os contatos de WhatsApp limpos.")

st.divider()

# Formulário de Pesquisa
termo_pesquisa = st.text_input(
    "Digite o que deseja prospectar:",
    placeholder="Ex: Marmitaria na Penha Rio de Janeiro"
)

limite_leads = st.number_input(
    "Quantidade máxima de estabelecimentos:",
    min_value=5,
    max_value=50,
    value=15,
    step=5
)

# Botão de Ação
if st.button("🚀 Iniciar Prospecção", type="primary", use_container_width=True):
    if not termo_pesquisa.strip():
        st.warning("Por favor, digite um termo de pesquisa válido.")
    else:
        # Cria os elementos visuais de progresso
        barra_progresso = st.progress(0)
        texto_status = st.empty()
        
        def atualizar_status(percentual, mensagem):
            barra_progresso.progress(percentual)
            texto_status.text(mensagem)

        # Executa o robô do Maps
        with st.spinner("O robô está trabalhando no Google Maps..."):
            resultados = buscar_restaurantes_google_maps(
                termo_busca=termo_pesquisa,
                limite=limite_leads,
                callback_progresso=atualizar_status
            )
        
        if resultados:
            st.success(f"🎉 Prospecção concluída! Encontrados {len(resultados)} estabelecimentos.")
            
            # Converte os resultados para um DataFrame do Pandas
            df = pd.DataFrame(resultados)
            
            # Mostra uma prévia da tabela na tela
            st.subheader("Prévia dos Resultados")
            st.dataframe(df, use_container_width=True)
            
            # --- GERADOR AUTOMÁTICO DO NOME DO ARQUIVO ---
            # Transforma "Marmitaria na Penha RJ" em "marmitaria_na_penha_rj"
            nome_limpo = re.sub(r'[^a-zA-Z0-9\s]', '', termo_pesquisa).lower().replace(" ", "_")
            nome_arquivo_excel = f"prospeccao_{nome_limpo}.xlsx"
            
            # Converte o DataFrame para memória (sem precisar salvar no disco do servidor)
            buffer = io.BytesIO()
            with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                df.to_excel(writer, index=False)
            buffer.seek(0)
            
            # Botão de Download direto no navegador
            st.download_button(
                label=f"📥 Baixar Planilha ({nome_arquivo_excel})",
                data=buffer,
                file_name=nome_arquivo_excel,
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )
        else:
            st.error("Nenhum estabelecimento foi encontrado para essa busca. Tente alterar o termo.")