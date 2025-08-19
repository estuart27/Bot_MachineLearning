import json
from datetime import datetime
from faq_loader import carregar_faq
from faq_search import FAQSearch
from bot_analytics import BotAnalytics
from preprocessador_texto import PreprocessadorTexto  # seu módulo
from ContextManager import ContextManager


class ChatbotCeliaMarmitaria:
    def __init__(self, faq_path="data/faq.json"):
        # Carrega FAQ
        with open(faq_path, 'r', encoding='utf-8') as f:
            self.faq = json.load(f)
        
        # Inicializa componentes
        self.faq_search = FAQSearch(self.faq)
        self.preprocessador = PreprocessadorTexto()
        self.context_manager = ContextManager()
        self.analytics = BotAnalytics()
        
        # Mensagens de boas-vindas
        self.saudacoes = [
            "Olá! Bem-vindo à Celia Marmitaria! 😊 Como posso ajudar?",
            "Oi! Que bom te ver aqui! Em que posso te ajudar hoje?",
            "Bem-vindo à Celia Marmitaria! Estou aqui para ajudar com o que precisar!"
        ]

    def saudar_usuario(self):
        """Retorna saudação aleatória"""
        import random
        return random.choice(self.saudacoes)

    def processar_mensagem(self, user_id, mensagem):
        """Processa mensagem do usuário - método principal"""
        try:
            # 1. Preprocessa a mensagem
            mensagem_limpa = self.preprocessador.processar_pergunta(mensagem)
            
            # 2. Verifica se é saudação inicial
            if self._eh_saudacao(mensagem):
                self.context_manager.iniciar_sessao(user_id)
                resposta = self.saudar_usuario()
                tipo = "saudacao"
                confianca = 1.0
                categoria = "geral"
            
            else:
                # 3. Processa com contexto
                resultado = self.context_manager.processar_pergunta_contextual(
                    user_id, mensagem_limpa, self.faq_search
                )
                
                resposta = resultado["resposta"]
                confianca = resultado["confianca"]
                tipo = resultado["tipo"]
                categoria = resultado.get("categoria", "geral")
            
            # 4. Adiciona ao contexto
            self.context_manager.adicionar_interacao(
                user_id, mensagem, resposta, categoria
            )
            
            # 5. Log para analytics
            self.analytics.log_interacao(mensagem, resposta, confianca, tipo, categoria)
            
            # 6. Adiciona toque pessoal baseado no horário
            resposta = self._personalizar_resposta(resposta)
            
            return {
                "resposta": resposta,
                "confianca": confianca,
                "tipo": tipo,
                "categoria": categoria,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            # Fallback para erros
            resposta_erro = "Desculpe, tive um problema técnico. Pode repetir sua pergunta? 😅"
            return {
                "resposta": resposta_erro,
                "confianca": 0.0,
                "tipo": "erro",
                "categoria": "sistema",
                "erro": str(e)
            }

    def _eh_saudacao(self, mensagem):
        """Detecta se é uma saudação"""
        saudacoes = ["oi", "olá", "ola", "hello", "hey", "bom dia", "boa tarde", "boa noite"]
        mensagem_lower = mensagem.lower()
        return any(saudacao in mensagem_lower for saudacao in saudacoes)

    def _personalizar_resposta(self, resposta):
        """Adiciona toque pessoal baseado no horário"""
        hora = datetime.now().hour
        
        if 6 <= hora < 12:
            periodo = "Bom dia!"
        elif 12 <= hora < 18:
            periodo = "Boa tarde!"
        else:
            periodo = "Boa noite!"
            
        # Adiciona saudação apenas em algumas respostas
        if any(palavra in resposta.lower() for palavra in ["bem-vindo", "olá", "oi"]):
            resposta = f"{periodo} {resposta}"
            
        return resposta

    def obter_sugestoes_rapidas(self, user_id):
        """Retorna sugestões baseadas no contexto"""
        contexto = self.context_manager.obter_contexto(user_id)
        
        if contexto == "fazendo_pedido":
            return [
                "Quero marmita média",
                "Marmita grande, por favor",
                "Qual o cardápio hoje?"
            ]
        elif contexto == "escolhendo_pratos":
            return [
                "Frango assado com arroz",
                "Carne de panela",
                "Pronto, só isso"
            ]
        else:
            return [
                "Horário de funcionamento",
                "Fazer um pedido",
                "Preço das marmitas",
                "Formas de pagamento"
            ]

    def gerar_relatorio_admin(self):
        """Gera relatório para administradores"""
        relatorio_analytics = self.analytics.gerar_relatorio_semanal()
        sugestoes = self.analytics.sugerir_melhorias()
        
        return {
            "relatorio": relatorio_analytics,
            "sugestoes": sugestoes,
            "sessoes_ativas": len(self.context_manager.sessoes),
            "timestamp": datetime.now().isoformat()
        }

    def resetar_contexto(self, user_id):
        """Reseta contexto do usuário (útil para testes)"""
        if user_id in self.context_manager.sessoes:
            self.context_manager.sessoes[user_id]["contexto_atual"] = None
        
        return "Contexto resetado! Como posso ajudar?"

# Exemplo de uso
if __name__ == "__main__":
    bot = ChatbotCeliaMarmitaria()
    
    # Simula conversa
    user_id = "usuario_123"
    
    print("=== TESTE DO BOT ===")
    print(bot.processar_mensagem(user_id, "Oi!")["resposta"])
    print(bot.processar_mensagem(user_id, "Quero fazer um pedido")["resposta"])
    print(bot.processar_mensagem(user_id, "Marmita média")["resposta"])
    print(bot.processar_mensagem(user_id, "Frango assado com arroz")["resposta"])
    print(bot.processar_mensagem(user_id, "Pronto")["resposta"])