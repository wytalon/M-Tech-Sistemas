import requests
import base64
import json
import psycopg2  # O driver do Postgres
import time

# --- CONFIGURAÇÕES ---
BASE_URL = "http://localhost:21465/api/mtech"
TOKEN = "$2b$10$zaqs00kfe.NjpStDhzkHx.xoR6yIdqKy08wAokEbaWoBxUB.wuf6y"
HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json"
}

# --- FUNÇÃO DO BANCO DE DADOS ---
def buscar_clientes_do_banco():
    try:
        # Ajuste a 'password' com a sua senha do Postgres
        conexao = psycopg2.connect(
            host="localhost",
            database="chatbot",
            user="postgres",
            password="cs-martins2",
            port="5433"
        )
        cursor = conexao.cursor()
        
        # Aqui você coloca o nome da sua tabela (ex: clientes)
        cursor.execute("SELECT nome, telefone FROM clientes WHERE ativo = True")
        
        clientes = cursor.fetchall()
        cursor.close()
        conexao.close()
        return clientes
    except Exception as e:
        print(f"❌ Erro ao conectar no Postgres: {e}")
        return []

# --- FUNÇÕES DE ENVIO ---
def enviar_texto(numero, mensagem):
    url = f"{BASE_URL}/send-message"
    payload = {"phone": f"{numero}@c.us", "message": mensagem}
    requests.post(url, json=payload, headers=HEADERS)

def enviar_pdf(numero, caminho_arquivo, nome_exibicao):
    url = f"{BASE_URL}/send-file"
    with open(caminho_arquivo, "rb") as f:
        pdf_b64 = base64.b64encode(f.read()).decode('utf-8')
    
    payload = {
        "phone": f"{numero}@c.us",
        "base64": f"data:application/pdf;base64,{pdf_b64}",
        "filename": nome_exibicao,
        "caption": "Segue o documento solicitado pela M-Tech."
    }
    requests.post(url, json=payload, headers=HEADERS)

# --- EXECUÇÃO PRINCIPAL ---
if __name__ == "__main__":
    lista_clientes = buscar_clientes_do_banco()
    
    if not lista_clientes:
        print("⚠️ Ninguém para enviar hoje.")
    else:
        for nome, telefone in lista_clientes:
            print(f"Processando: {nome}...")
            
            # 1. Enviar Boas-vindas
            enviar_texto(telefone, f"Olá {nome}, tudo bem?")
            
            # 2. Enviar PDF (opcional)
            # enviar_pdf(telefone, "C:/docs/boleto.pdf", "Boleto.pdf")
            
            time.sleep(3) # Pausa de segurança
        
        print("🚀 Processo concluído!")