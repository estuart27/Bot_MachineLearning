from bot.chatbot import Chatbot

if __name__ == "__main__":
    bot = Chatbot()

    while True:
        pergunta = input("Cliente: ")
        if pergunta.lower() in ["sair", "exit", "quit"]:
            break
        resposta, entidades = bot.responder(pergunta)
        print("Bot:", resposta)
        # print("Entidades extraídas:", entidades)
