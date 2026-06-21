import re
import sys

# ==========================================
# FASE 1: ANÁLISIS LÉXICO (TOKENIZACIÓN)
# ==========================================
TOKENS_REGEX = [
    ('COMMENT_BLOCK', r'/\*.*?\*/'),      # Comentarios de bloque
    ('COMMENT_LINE',  r'//.*'),           # Comentarios de línea única
    ('STRING_LITERAL',r'"([^"\\]|\\.)*"'),# Literales de cadena
    ('ARROW',         r'->'),             # Operador de flecha para transiciones
    ('LE',            r'<='), ('GE', r'>='), ('EQ', r'=='), ('NEQ', r'!='),
    ('LT',            r'<'), ('GT', r'>'),
    ('ASSIGN',        r'='),
    ('PLUS',          r'\+'), ('MINUS', r'-'), ('STAR', r'\*'), ('SLASH', r'/'),
    ('LPAREN',        r'\('), ('RPAREN', r'\)'), 
    ('LBRACE',        r'\{'), ('RBRACE', r'\}'),
    ('SEMI',          r';'), ('COMMA', r','),
    ('KW_ESTADO',     r'\bestado\b'), ('KW_INICIAL', r'\binicial\b'), ('KW_FINAL', r'\bfinal\b'),
    ('KW_TRANSICION', r'\btransicion\b'), ('KW_CON', r'\bcon\b'), ('KW_MAQUINA', r'\bmaquina\b'),
    ('KW_IF',         r'\bif\b'), ('KW_ELSE', r'\belse\b'), ('KW_WHILE', r'\bwhile\b'),
    ('KW_INT',        r'\bint\b'), ('KW_STRING', r'\bstring\b'),
    ('ID',            r'[a-zA-Z_][a-zA-Z0-9_]*'), # Identificadores[cite: 1, 2]
    ('NUMERAL',       r'[0-9]+(\.[0-9]+)?'),      # Literales numéricos[cite: 1]
    ('WHITESPACE',    r'[ \t\r\n]+'),             # Entropía léxica[cite: 1]
    ('MISMATCH',      r'.')                       # Carácter inesperado
]

class Token:
    def __init__(self, type, value, line, column):
        self.type = type
        self.value = value
        self.line = line
        self.column = column

class Lexer:
    def __init__(self, code):
        self.code = code
        self.tokens = []
        self.tokenize()

    def tokenize(self):
        line_num = 1
        line_start = 0
        pos = 0
        while pos < len(self.code):
            match = None
            for token_type, regex in TOKENS_REGEX:
                pattern = re.compile(regex, re.DOTALL if token_type == 'COMMENT_BLOCK' else 0)
                match = pattern.match(self.code, pos)
                if match:
                    value = match.group(0)
                    column = pos - line_start + 1
                    
                    if token_type == 'MISMATCH':
                        # Error léxico no bloqueante[cite: 1]
                        print(f"Error léxico [línea {line_num}, columna {column}]: carácter inesperado '{value}'")
                    elif token_type not in ['WHITESPACE', 'COMMENT_BLOCK', 'COMMENT_LINE']:
                        self.tokens.append(Token(token_type, value, line_num, column))
                    
                    # Trazabilidad posicional: actualizar líneas y columnas[cite: 1]
                    line_breaks = value.count('\n')
                    if line_breaks > 0:
                        line_num += line_breaks
                        line_start = pos + len(value) - value.rfind('\n') - 1
                    
                    pos = match.end()
                    break
        self.tokens.append(Token('EOF', '', line_num, pos - line_start + 1))
