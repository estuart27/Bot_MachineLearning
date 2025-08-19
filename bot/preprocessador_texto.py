import re
import unicodedata

class PreprocessadorTexto:
    def __init__(self):
        # Correções automáticas comuns
        self.correcoes = {
            "vcs": "vocês",
            "vc": "você", 
            "pq": "porque",
            "qto": "quanto",
            "qndo": "quando",
            "tbm": "também",
            "hj": "hoje",
            "ontem": "ontem",
            "amanhã": "amanha",
            "cardpio": "cardapio",
            "entrgam": "entregam",
            "fnciona": "funciona",
            "hrario": "horario",
            "qntas": "quantas"
        }
        
        # Sinônimos para expandir busca
        self.sinonimos = {
            "marmita": ["quentinha", "prato", "comida", "refeição"],
            "entrega": ["delivery", "entregar", "levar"],
            "funciona": ["abre", "está aberto", "atende"],
            "quanto": ["preço", "valor", "custo", "custa"],
            "onde": ["endereço", "localização", "fica"]
        }

    def limpar_texto(self, texto):
        """Limpa e normaliza o texto"""
        # Remove acentos
        texto = unicodedata.normalize('NFD', texto)
        texto = ''.join(char for char in texto if unicodedata.category(char) != 'Mn')
        
        # Converte para minúsculas
        texto = texto.lower()
        
        # Remove caracteres especiais exceto espaços e pontuação básica
        texto = re.sub(r'[^a-zA-Z0-9\s\?\!\.]', '', texto)
        
        # Remove espaços extras
        texto = ' '.join(texto.split())
        
        return texto

    def corrigir_ortografia(self, texto):
        """Aplica correções automáticas"""
        palavras = texto.split()
        palavras_corrigidas = []
        
        for palavra in palavras:
            if palavra in self.correcoes:
                palavras_corrigidas.append(self.correcoes[palavra])
            else:
                palavras_corrigidas.append(palavra)
        
        return ' '.join(palavras_corrigidas)

    def expandir_sinonimos(self, texto):
        """Expande texto com sinônimos para melhor busca"""
        texto_expandido = texto
        
        for palavra, sinonimos in self.sinonimos.items():
            if palavra in texto:
                # Adiciona sinônimos ao final
                texto_expandido += " " + " ".join(sinonimos)
        
        return texto_expandido

    def processar_pergunta(self, pergunta):
        """Pipeline completo de processamento"""
        # 1. Limpeza inicial
        pergunta = self.limpar_texto(pergunta)
        
        # 2. Correção ortográfica
        pergunta = self.corrigir_ortografia(pergunta)
        
        # 3. Expansão com sinônimos
        pergunta = self.expandir_sinonimos(pergunta)
        
        return pergunta

    def extrair_entidades(self, texto):
        """Extrai informações importantes do texto"""
        entidades = {}
        
        # Extrai horários
        horarios = re.findall(r'\b(\d{1,2}):?(\d{2})?h?\b', texto)
        if horarios:
            entidades['horarios'] = horarios
            
        # Extrai valores monetários
        valores = re.findall(r'R\$?\s?(\d+)[\,\.]?(\d{2})?', texto)
        if valores:
            entidades['valores'] = valores
            
        # Extrai dias da semana
        dias = re.findall(r'\b(segunda|terça|quarta|quinta|sexta|sábado|domingo|seg|ter|qua|qui|sex|sab|dom)\b', texto)
        if dias:
            entidades['dias'] = dias
            
        # Extrai zonas/regiões
        zonas = re.findall(r'\b(zona\s+(norte|sul|leste|oeste|centro)|centro)\b', texto)
        if zonas:
            entidades['zonas'] = zonas
            
        return entidades