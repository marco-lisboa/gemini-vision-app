import streamlit as st
import google.generativeai as genai
from PIL import Image

# ======================================================
# 1. CONFIGURAÇÃO (Chave e Modelo)
# ======================================================
# 🔴 COLE SUA CHAVE AQUI
API_KEY = st.secrets["GOOGLE_API_KEY"] 

genai.configure(api_key=API_KEY)

# Configuração EXAGERADA para não cortar nunca
generation_config = genai.GenerationConfig(
    max_output_tokens=10000,  # Limite altíssimo
    temperature=0.7
)

# ======================================================
# 2. ESTILO VISUAL (CSS) - CÂMERA GRANDE
# ======================================================
st.set_page_config(page_title="Gemini Cam", page_icon="📸", layout="centered")

st.markdown("""
    <style>
        /* Fundo Escuro (Dark Mode) */
        .stApp {
            background-color: #0e1117;
            color: white;
        }

        /* Título */
        h1 {
            color: #ffffff !important;
            text-align: center;
            font-size: 2.2rem !important;
            margin-bottom: 5px;
        }
        
        /* Subtítulo */
        .subtitle {
            text-align: center;
            color: #a0a0a0;
            font-size: 1rem;
            margin-bottom: 20px;
        }

        /* Input de Texto Arredondado */
        .stTextInput > div > div > input {
            background-color: #262730;
            color: white;
            border-radius: 20px;
            border: 1px solid #4a4a4a;
            padding: 12px;
        }

        /* --- HACK PARA AUMENTAR A CÂMERA --- */
        div[data-testid="stCameraInput"] {
            width: 100%;
            border-radius: 20px;
            border: 2px solid #333;
            overflow: hidden;
            background-color: black;
        }
        div[data-testid="stCameraInput"] video {
            object-fit: cover !important; /* Força preencher */
            border-radius: 20px !important;
        }
    </style>
""", unsafe_allow_html=True)

# ======================================================
# 3. INTERFACE
# ======================================================

st.title("Identificador App Gemini")
st.markdown('<p class="subtitle">Inteligência Artificial de Visão</p>', unsafe_allow_html=True)

# 1. Pergunta
pergunta = st.text_input("Pergunta:", value="O que é isso? Me dê detalhes.", placeholder="Escreva aqui...")

# 2. Câmera
imagem_capturada = st.camera_input("Câmera", label_visibility="collapsed")

# ======================================================
# 4. LÓGICA (Com Streaming para não cortar)
# ======================================================
if imagem_capturada:
    # Cria um container vazio para ir jogando o texto
    caixa_resposta = st.empty()
    
    with st.spinner('🤖 O Gemini está pensando...'):
        try:
            image = Image.open(imagem_capturada)

            # Tenta modelo Lite, se falhar vai pro Flash normal
            try:
                model = genai.GenerativeModel('gemini-2.5-flash')
            except:
                model = genai.GenerativeModel('gemini-2.5-flash-lite')
            
            # --- MUDANÇA PRINCIPAL: stream=True ---
            # Isso faz a resposta vir em pedacinhos, garantindo que venha tudo
            response = model.generate_content(
                [pergunta, image],
                generation_config=generation_config,
                stream=True 
            )

            # Monta a resposta na tela aos poucos
            texto_completo = ""
            for chunk in response:
                try:
                    # Só adiciona se tiver texto válido
                    if chunk.text:
                        texto_completo += chunk.text
                        caixa_resposta.success(texto_completo)
                except Exception:
                    # Se o pacote for vazio (sinal de fim), apenas ignora
                    pass
                # if chunk.text:
                #     texto_completo += chunk.text
                #     # Atualiza a tela em tempo real
                #     caixa_resposta.success(texto_completo)

        except Exception as e:

            st.error(f"Erro: {e}")

