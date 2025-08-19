import json
import datetime
from collections import Counter, defaultdict

class BotAnalytics:
    def __init__(self, log_file="bot_logs.json"):
        self.log_file = log_file
        self.logs = self._carregar_logs()

    def _carregar_logs(self):
        try:
            with open(self.log_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            return []

    def log_interacao(self, pergunta, resposta, confianca, tipo, categoria=None):
        """Registra cada interação do bot"""
        log_entry = {
            "timestamp": datetime.datetime.now().isoformat(),
            "pergunta": pergunta,
            "resposta": resposta[:100] + "..." if len(resposta) > 100 else resposta,
            "confianca": confianca,
            "tipo": tipo,
            "categoria": categoria
        }
        
        self.logs.append(log_entry)
        self._salvar_logs()

    def _salvar_logs(self):
        with open(self.log_file, 'w', encoding='utf-8') as f:
            json.dump(self.logs, f, ensure_ascii=False, indent=2)

    def gerar_relatorio_semanal(self):
        """Gera relatório de performance semanal"""
        agora = datetime.datetime.now()
        uma_semana_atras = agora - datetime.timedelta(days=7)
        
        logs_semana = [
            log for log in self.logs 
            if datetime.datetime.fromisoformat(log["timestamp"]) >= uma_semana_atras
        ]
        
        if not logs_semana:
            return "Nenhuma interação na última semana."

        # Estatísticas
        total_interacoes = len(logs_semana)
        matches_diretos = len([l for l in logs_semana if l["tipo"] == "match_direto"])
        fallbacks = len([l for l in logs_semana if l["tipo"] == "fallback"])
        
        confianca_media = sum(l["confianca"] for l in logs_semana) / total_interacoes
        
        # Categorias mais consultadas
        categorias = [l["categoria"] for l in logs_semana if l["categoria"]]
        top_categorias = Counter(categorias).most_common(5)
        
        # Perguntas com baixa confiança (precisam de melhoria)
        baixa_confianca = [
            l for l in logs_semana 
            if l["confianca"] < 0.7 and l["tipo"] == "match_direto"
        ]
        
        relatorio = f"""
📊 RELATÓRIO SEMANAL - CELIA MARMITARIA BOT

📈 Estatísticas Gerais:
• Total de interações: {total_interacoes}
• Matches diretos: {matches_diretos} ({matches_diretos/total_interacoes*100:.1f}%)
• Fallbacks: {fallbacks} ({fallbacks/total_interacoes*100:.1f}%)
• Confiança média: {confianca_media:.2f}

🔥 Top Categorias Consultadas:
"""
        
        for categoria, count in top_categorias:
            relatorio += f"• {categoria}: {count} consultas\n"
        
        if baixa_confianca:
            relatorio += f"\n⚠️ Perguntas com baixa confiança ({len(baixa_confianca)}):\n"
            for log in baixa_confianca[:5]:  # Mostra apenas as 5 primeiras
                relatorio += f"• '{log['pergunta']}' (confiança: {log['confianca']:.2f})\n"
        
        return relatorio

    def sugerir_melhorias(self):
        """Sugere melhorias baseadas nos logs"""
        sugestoes = []
        
        # Analisa último mês
        agora = datetime.datetime.now()
        um_mes_atras = agora - datetime.timedelta(days=30)
        
        logs_mes = [
            log for log in self.logs 
            if datetime.datetime.fromisoformat(log["timestamp"]) >= um_mes_atras
        ]
        
        if not logs_mes:
            return "Dados insuficientes para sugestões."
        
        # Taxa de fallback muito alta
        fallback_rate = len([l for l in logs_mes if l["tipo"] == "fallback"]) / len(logs_mes)
        if fallback_rate > 0.3:
            sugestoes.append(f"🚨 Taxa de fallback alta ({fallback_rate*100:.1f}%). Considere adicionar mais variações de perguntas ao FAQ.")
        
        # Confiança baixa frequente
        baixa_confianca = [l for l in logs_mes if l["confianca"] < 0.6]
        if len(baixa_confianca) > len(logs_mes) * 0.2:
            sugestoes.append("🎯 Muitas respostas com baixa confiança. Considere ajustar o limiar ou melhorar o modelo.")
        
        # Categorias com muitos fallbacks
        fallbacks_por_categoria = defaultdict(int)
        for log in logs_mes:
            if log["tipo"] == "fallback" and log["categoria"]:
                fallbacks_por_categoria[log["categoria"]] += 1
        
        for categoria, count in fallbacks_por_categoria.items():
            if count > 10:
                sugestoes.append(f"📝 Categoria '{categoria}' com {count} fallbacks. Adicione mais perguntas desta categoria ao FAQ.")
        
        return "\n".join(sugestoes) if sugestoes else "✅ Bot funcionando bem! Nenhuma melhoria urgente detectada."