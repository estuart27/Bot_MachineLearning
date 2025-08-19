from datetime import datetime, timedelta

class ContextManager:
    def __init__(self):
        self.sessoes = {}  # user_id -> contexto da sessão
        
    def iniciar_sessao(self, user_id):
        """Inicia nova sessão para um usuário"""
        self.sessoes[user_id] = {
            "historico": [],
            "contexto_atual": None,
            "preferencias": {},
            "ultima_atividade": datetime.now(),
            "pedido_em_andamento": None
        }

    def adicionar_interacao(self, user_id, pergunta, resposta, contexto=None):
        """Adiciona interação ao histórico"""
        if user_id not in self.sessoes:
            self.iniciar_sessao(user_id)
            
        self.sessoes[user_id]["historico"].append({
            "timestamp": datetime.now(),
            "pergunta": pergunta,
            "resposta": resposta,
            "contexto": contexto
        })
        
        self.sessoes[user_id]["ultima_atividade"] = datetime.now()
        
        # Mantém apenas últimas 10 interações para performance
        if len(self.sessoes[user_id]["historico"]) > 10:
            self.sessoes[user_id]["historico"] = self.sessoes[user_id]["historico"][-10:]

    def definir_contexto(self, user_id, contexto):
        """Define contexto atual da conversa"""
        if user_id in self.sessoes:
            self.sessoes[user_id]["contexto_atual"] = contexto

    def obter_contexto(self, user_id):
        """Obtém contexto atual"""
        return self.sessoes.get(user_id, {}).get("contexto_atual")

    def processar_pergunta_contextual(self, user_id, pergunta, faq_search):
        """Processa pergunta considerando o contexto"""
        contexto = self.obter_contexto(user_id)
        pergunta_original = pergunta
        
        # Expande pergunta baseada no contexto
        if contexto == "fazendo_pedido":
            if "sim" in pergunta.lower() or "ok" in pergunta.lower():
                return {
                    "resposta": "Perfeito! Qual o tamanho da marmita? Temos pequena (R$ 12), média (R$ 15) ou grande (R$ 18).",
                    "confianca": 1.0,
                    "tipo": "contextual"
                }
            elif any(palavra in pergunta.lower() for palavra in ["não", "nao", "depois"]):
                self.definir_contexto(user_id, None)
                return {
                    "resposta": "Sem problemas! Quando quiser fazer um pedido, é só chamar. Em que mais posso ajudar?",
                    "confianca": 1.0,
                    "tipo": "contextual"
                }
        
        elif contexto == "escolhendo_tamanho":
            tamanhos = {
                "pequena": "R$ 12,00",
                "media": "R$ 15,00", 
                "grande": "R$ 18,00"
            }
            
            for tamanho, preco in tamanhos.items():
                if tamanho in pergunta.lower():
                    self.definir_contexto(user_id, "escolhendo_pratos")
                    return {
                        "resposta": f"Ótima escolha! Marmita {tamanho} por {preco}. Agora, quais pratos gostaria? Temos: frango assado, carne de panela, peixe grelhado, arroz, feijão, saladas...",
                        "confianca": 1.0,
                        "tipo": "contextual"
                    }
        
        elif contexto == "escolhendo_pratos":
            if "pronto" in pergunta.lower() or "só isso" in pergunta.lower():
                self.definir_contexto(user_id, "finalizando_pedido")
                return {
                    "resposta": "Perfeito! Para finalizar, preciso do seu endereço de entrega e forma de pagamento. Qual seu endereço?",
                    "confianca": 1.0,
                    "tipo": "contextual"
                }
        
        # Se não há contexto específico, detecta intenções para criar contexto
        if "quero pedir" in pergunta.lower() or "fazer pedido" in pergunta.lower():
            self.definir_contexto(user_id, "fazendo_pedido")
            return {
                "resposta": "Que ótimo! Vamos fazer seu pedido. Gostaria de uma marmita? Temos tamanhos pequena (R$ 12), média (R$ 15) e grande (R$ 18).",
                "confianca": 1.0,
                "tipo": "contextual"
            }
        
        # Se não há contexto específico, busca normal
        return faq_search.buscar_com_fallback(pergunta_original)

    def salvar_preferencia(self, user_id, chave, valor):
        """Salva preferência do usuário"""
        if user_id in self.sessoes:
            self.sessoes[user_id]["preferencias"][chave] = valor

    def obter_preferencia(self, user_id, chave):
        """Obtém preferência do usuário"""
        return self.sessoes.get(user_id, {}).get("preferencias", {}).get(chave)

    def limpar_sessoes_inativas(self, horas=24):
        """Remove sessões inativas"""
        limite = datetime.now() - timedelta(hours=horas)
        sessoes_ativas = {}
        
        for user_id, sessao in self.sessoes.items():
            if sessao["ultima_atividade"] > limite:
                sessoes_ativas[user_id] = sessao
                
        self.sessoes = sessoes_ativas

    def obter_historico_recente(self, user_id, limite=3):
        """Obtém histórico recente para contexto"""
        if user_id not in self.sessoes:
            return []
        
        return self.sessoes[user_id]["historico"][-limite:]