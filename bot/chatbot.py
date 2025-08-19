from .faq_loader import carregar_faq
from .faq_search import FAQSearch
from .bot_analytics import BotAnalytics
from .preprocessador_texto import PreprocessadorTexto  # seu módulo


class Chatbot:
    def __init__(self):
        self.faq = carregar_faq()
        self.search = FAQSearch(self.faq)
        self.analytics = BotAnalytics()
        self.preprocessador = PreprocessadorTexto()

    def responder(self, pergunta_cliente):
        # 1️⃣ Preprocessamento
        pergunta_processada = self.preprocessador.processar_pergunta(pergunta_cliente)
        entidades = self.preprocessador.extrair_entidades(pergunta_cliente)

        # 2️⃣ Busca no FAQ aprimorado
        resultado = self.search.buscar_com_fallback(pergunta_processada)
        resposta_final = resultado["resposta"]
        score = resultado["confianca"]
        tipo = resultado.get("tipo", "fallback")
        categoria = resultado.get("categoria", None)

        # 3️⃣ Log da interação
        self.analytics.log_interacao(
            pergunta=pergunta_cliente,
            resposta=resposta_final,
            confianca=score,
            tipo=tipo,
            categoria=categoria
        )

        # 4️⃣ Retorna resposta + entidades
        return resposta_final, entidades
