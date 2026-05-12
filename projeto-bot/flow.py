MENU_FLUXO = {
    "START": {
        "message": "Olá! Bem-vindo à M-Tech Soluções.\n\nComo posso ajudar?\n1. Suporte Técnico\n2. Financeiro\n3. Consultar Pedido",
        "options": ["1", "2", "3"],
        "next_state": {
            "1": "SUPORTE",
            "2": "FINANCEIRO",
            "3": "PEDIDO"
        }
    },
    "SUPORTE": {
        "message": "Você entrou no Suporte. Por favor, descreva seu problema em uma única mensagem.",
        "options": [], # Aceita qualquer texto
        "next_state": "AGUARDANDO_TICKET"
    }
}