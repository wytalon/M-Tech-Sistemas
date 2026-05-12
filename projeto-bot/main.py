from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import traceback
import uvicorn

# Importação do banco de dados
try:
    import database
except ImportError as e:
    print(f"ERRO CRÍTICO: O arquivo database.py não foi encontrado! {e}")

app = FastAPI()

@app.post("/webhook")
async def webhook(request: Request):
    try:
        # 1. Recebimento e validação do JSON
        try:
            data = await request.json()
            print(f"\n--- Nova Mensagem Recebida ---")
            print(f"Dados brutos: {data}")
        except Exception as e:
            return JSONResponse(status_code=400, content={"error": f"JSON inválido: {e}"})

        # 2. Extração de dados (Compatível com instâncias de WhatsApp e testes manuais)
        phone = data.get('key', {}).get('remoteJid') or data.get('sender')
        message_obj = data.get('message', {})
        
        # Tratamento seguro para pegar o texto da mensagem
        user_msg = str(message_obj.get('conversation') or "").strip()

        if not phone:
            print("Erro: Identificador (telefone) não encontrado no JSON")
            return {"status": "erro", "message": "Sem telefone"}

        # 3. Consulta ao Estado Atual no Banco de Dados
        print(f"Consultando sessão para: {phone}...")
        try:
            session = database.get_user_session(phone)
        except Exception as db_err:
            print(f"ERRO DE CONEXÃO COM BANCO: {db_err}")
            raise db_err

        current_state = session['current_state'] if session else "START"
        print(f"Estado recuperado: {current_state} | Mensagem: {user_msg}")

        # 4. Lógica de Navegação (Máquina de Estados)
        
        # Comando Global para voltar ao início
        if user_msg.lower() in ["sair", "voltar", "0", "reset"]:
            reply = "Certo! Voltamos ao início. Como posso ajudar agora?\n\n1. Financeiro\n2. Técnico"
            database.save_session(phone, "AGUARDANDO_MENU")
            return {"status": "success", "reply": reply}

        # Fluxo principal
        if current_state == "START":
            reply = "Olá! Bem-vindo ao suporte da M-Tech. Digite *1* para Financeiro ou *2* para Técnico."
            database.save_session(phone, "AGUARDANDO_MENU")
    
        elif current_state == "AGUARDANDO_MENU":
            if user_msg == "1":
                reply = "Você escolheu o setor *Financeiro*. Digite seu CPF ou peça um boleto."
                database.save_session(phone, "FINANCEIRO")
            elif user_msg == "2":
                reply = "Você escolheu o setor *Técnico*. Por favor, descreva o problema que está enfrentando."
                database.save_session(phone, "TECNICO")
            else:
                reply = "⚠️ Opção inválida. Por favor, digite apenas *1* ou *2*."
        
        elif current_state == "FINANCEIRO":
            reply = f"Você está no atendimento Financeiro. Em breve um consultor analisará sua mensagem: '{user_msg}'"
            # Aqui você poderia adicionar mais lógica ou manter o estado
            
        elif current_state == "TECNICO":
            reply = f"O chamado técnico foi aberto para sua mensagem: '{user_msg}'. Aguarde o retorno."
            # Aqui você poderia adicionar mais lógica ou manter o estado

        else:
            # Caso caia em um estado não mapeado
            reply = "Olá! Digite algo para iniciarmos o atendimento."
            database.save_session(phone, "START")

        # 5. Retorno da resposta (JSON)
        print(f"Resposta enviada: {reply}")
        return {"status": "success", "reply": reply}

    except Exception as e:
        # Log detalhado do erro no terminal do servidor
        print("\n" + "!"*50)
        print("ERRO INTERNO NO SERVIDOR:")
        traceback.print_exc() 
        print("!"*50 + "\n")
        
        return JSONResponse(
            status_code=500, 
            content={
                "status": "error",
                "message": str(e), 
                "traceback": traceback.format_exc()
            }
        )

# Inicialização do servidor
if __name__ == "__main__":
    print("Iniciando servidor de testes...")
    uvicorn.run(app, host="0.0.0.0", port=8000)