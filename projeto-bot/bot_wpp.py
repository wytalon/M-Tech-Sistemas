from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

# Inicia o Chrome
service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=service)
driver.get("https://web.whatsapp.com")

print(">>> AGUARDANDO LOGIN: Leia o QR Code no navegador.")

# Espera até que a lista de conversas apareça na tela
while True:
    try:
        # Tenta encontrar a barra de pesquisa ou o painel lateral
        if len(driver.find_elements(By.ID, "side")) > 0:
            break
    except:
        pass
    time.sleep(2) # Verifica a cada 2 segundos se você já logou

print(">>> BOT CONECTADO E PRONTO!")

from selenium.webdriver.common.action_chains import ActionChains

import pyperclip # Adicione isso no topo do seu arquivo

def responder_mensagens():
    try:
        # 1. Busca conversas não lidas
        unread_chats = driver.find_elements(By.XPATH, '//span[contains(@aria-label, "não lida")]')
        
        for chat in unread_chats:
            print(">>> Nova mensagem! Abrindo...")
            chat.click()
            time.sleep(2)

            # 2. Pega o texto da última mensagem recebida
            bolhas = driver.find_elements(By.XPATH, "//div[contains(@class, 'message-in')]//span[contains(@class, 'selectable-text')]")
            
            if bolhas:
                texto_recebido = bolhas[-1].text.lower()
                print(f">>> Mensagem lida: {texto_recebido}")

                # 3. Lógica de Resposta
                if "oi" in texto_recebido:
                    resposta = "Olá! Atendimento M-Tech via Python. Digite 1 para Suporte ou 2 para Financeiro."
                elif "1" in texto_recebido:
                    resposta = "Você escolheu Suporte Técnico."
                elif "2" in texto_recebido:
                    resposta = "Você escolheu o Setor Financeiro."
                else:
                    resposta = "Olá! Digite 'oi' para iniciar."

                # 4. TÉCNICA DO COPIAR E COLAR (Ctrl+V)
                # Encontra o campo de texto
                campo = driver.find_element(By.XPATH, '//footer//div[@contenteditable="true"]')
                campo.click()
                time.sleep(1)

                # Copia a resposta para a área de transferência do Windows
                pyperclip.copy(resposta)

                # Simula o comando Ctrl + V
                actions = ActionChains(driver)
                actions.key_down(Keys.CONTROL).send_keys('v').key_up(Keys.CONTROL).perform()
                time.sleep(1)
                
                # Aperta Enter para enviar
                actions.send_keys(Keys.ENTER).perform()
                
                print(">>> RESPOSTA ENVIADA COM SUCESSO!")
                
                # 5. Tira o foco para evitar loop
                driver.find_element(By.XPATH, '//div[@data-tab="3"]').click()
                time.sleep(2)

    except Exception as e:
        # print(f"Erro: {e}")
        pass

# Loop infinito
while True:
    responder_mensagens()
    time.sleep(3)