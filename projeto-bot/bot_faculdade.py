from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import time

# 1. Configura o Navegador
service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=service)
driver.get("https://web.whatsapp.com")

print("Aguardando leitura do QR Code...")
# Espera até você logar manualmente
while len(driver.find_elements(By.ID, "side")) < 1:
    time.sleep(1)

print("Bot Conectado!")

def buscar_mensagens():
    # Procura por notificações de mensagens não lidas (bolinha verde)
    try:
        notificacao = driver.find_element(By.CLASS_NAME, "_2H6nH") # Classe da bolinha verde (pode variar)
        notificacao.click()
        
        # Pega a última mensagem enviada pelo cliente
        mensagens = driver.find_elements(By.CLASS_NAME, "filterable-control")
        texto_recebido = mensagens[-1].text.lower()
        
        # Lógica de Resposta
        if "financeiro" in texto_recebido:
            resposta = "Você escolheu Financeiro. Como posso ajudar?"
        elif "suporte" in texto_recebido:
            resposta = "Você escolheu Suporte Técnico. Aguarde um momento."
        else:
            resposta = "Olá! Digite 'Financeiro' ou 'Suporte'."

        # Envia a resposta
        campo_texto = driver.find_element(By.XPATH, '//*[@id="main"]/footer/div[1]/div/span[2]/div/div[2]/div[1]/div/div[1]')
        campo_texto.send_keys(resposta + Keys.ENTER)
        
    except:
        pass

# Loop para o bot ficar rodando
while True:
    buscar_mensagens()
    time.sleep(2)