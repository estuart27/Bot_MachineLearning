from sentence_transformers import SentenceTransformer, util

class FAQSearch:
    def __init__(self, faq, modelo="all-MiniLM-L6-v2"):
        self.perguntas = [item["pergunta"] for item in faq]
        self.respostas = [item["resposta"] for item in faq]
        self.categorias = self._extrair_categorias(faq)
        self.modelo = SentenceTransformer(modelo)
        self.faq_embeddings = self.modelo.encode(self.perguntas, convert_to_tensor=True)
        
        # Respostas de fallback por categoria
        self.fallbacks = {
            "horario": "Funcionamos das 11h às 23h (seg-sab) e das 11h às 22h (dom). Posso ajudar com algo específico?",
            "entrega": "Fazemos entregas! Taxa: Centro R$3, Zona Norte R$5, Zona Sul R$6. Em que posso ajudar?",
            "cardapio": "Temos marmitas variadas com pratos caseiros. Quer saber sobre algum prato específico?",
            "pagamento": "Aceitamos Pix, cartão e dinheiro. Precisa de mais informações?",
            "default": "Desculpe, não entendi bem. Pode reformular? Ou me pergunte sobre: horários, entregas, cardápio ou preços."
        }

    def _extrair_categorias(self, faq):
        """Extrai palavras-chave por categoria"""
        categorias = {
            "horario": ["horario", "abrir", "fechar", "domingo", "funciona", "abre"],
            "entrega": ["entrega", "delivery", "zona", "taxa", "entregar", "demora"],
            "cardapio": ["cardapio", "prato", "comida", "serve", "tem", "menu"],
            "pagamento": ["pagar", "pix", "cartao", "dinheiro", "valor", "preco", "custa"]
        }
        return categorias

    def _identificar_categoria(self, pergunta):
        """Identifica a categoria mais provável da pergunta"""
        pergunta_lower = pergunta.lower()
        scores_categoria = {}
        
        for categoria, palavras in self.categorias.items():
            score = sum(1 for palavra in palavras if palavra in pergunta_lower)
            if score > 0:
                scores_categoria[categoria] = score
        
        if scores_categoria:
            return max(scores_categoria, key=scores_categoria.get)
        return "default"

    def buscar_com_fallback(self, pergunta_cliente, limiar=0.6):
        # Busca principal
        pergunta_embedding = self.modelo.encode(pergunta_cliente, convert_to_tensor=True)
        similaridades = util.cos_sim(pergunta_embedding, self.faq_embeddings)[0]
        idx_max = similaridades.argmax().item()
        score = similaridades[idx_max].item()

        if score >= limiar:
            return {
                "resposta": self.respostas[idx_max],
                "confianca": score,
                "tipo": "match_direto"
            }
        else:
            # Fallback inteligente
            categoria = self._identificar_categoria(pergunta_cliente)
            return {
                "resposta": self.fallbacks[categoria],
                "confianca": score,
                "tipo": "fallback",
                "categoria": categoria
            }

    def buscar_multiplas_respostas(self, pergunta_cliente, top_k=3, limiar=0.5):
        """Retorna múltiplas respostas possíveis"""
        pergunta_embedding = self.modelo.encode(pergunta_cliente, convert_to_tensor=True)
        similaridades = util.cos_sim(pergunta_embedding, self.faq_embeddings)[0]
        
        # Pega os top_k melhores resultados
        top_indices = similaridades.argsort(descending=True)[:top_k]
        
        resultados = []
        for idx in top_indices:
            score = similaridades[idx].item()
            if score >= limiar:
                resultados.append({
                    "pergunta": self.perguntas[idx],
                    "resposta": self.respostas[idx],
                    "score": score
                })
        
        return resultados if resultados else [self.buscar_com_fallback(pergunta_cliente)]
    

    
# class FAQSearch:
#     def __init__(self, faq, modelo="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"):
#         self.perguntas = [item["pergunta"] for item in faq]
#         self.respostas = [item["resposta"] for item in faq]

#         # 👉 Modelos recomendados em PT-BR (você pode trocar aqui)
#         modelos_sugeridos = [
#             "neuralmind/bert-base-portuguese-cased",
#             "rufimelo/Legal-BERTimbau-base",
#             "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
#         ]
#         if modelo not in modelos_sugeridos:
#             print(f"⚠️ Atenção: usando modelo {modelo}, considere um dos sugeridos para melhor PT-BR.")

#         self.modelo = SentenceTransformer(modelo)
#         self.faq_embeddings = self.modelo.encode(self.perguntas, convert_to_tensor=True)

#     # 👉 Ajuste dinâmico do limiar
#     def ajustar_limiar_dinamico(self, score, pergunta):
#         if len(pergunta.split()) <= 3:  # Perguntas muito curtas
#             return 0.7
#         elif "?" in pergunta:  # Perguntas diretas
#             return 0.6
#         else:
#             return 0.65

#     def buscar(self, pergunta_cliente):
#         pergunta_embedding = self.modelo.encode(pergunta_cliente, convert_to_tensor=True)
#         similaridades = util.cos_sim(pergunta_embedding, self.faq_embeddings)[0]
#         idx_max = similaridades.argmax().item()
#         score = similaridades[idx_max].item()

#         # 👉 Usa limiar dinâmico em vez de fixo
#         limiar = self.ajustar_limiar_dinamico(score, pergunta_cliente)

#         if score >= limiar:
#             return self.respostas[idx_max], score, limiar
#         return None, score, limiar

