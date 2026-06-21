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


# ==========================================
# FASE 2: ANÁLISIS SINTÁCTICO Y AST[cite: 1, 2]
# ==========================================
class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0
        self.errors = 0

    def current(self):
        return self.tokens[self.pos]

    def consume(self, expected_type):
        if self.current().type == expected_type:
            tok = self.current()
            self.pos += 1
            return tok
        else:
            tok = self.current()
            print(f"Error sintáctico [línea {tok.line}, columna {tok.column}]: se esperaba '{expected_type}' y se encontró '{tok.value}'")
            self.errors += 1
            self.panic_mode_sync() # Recuperación de errores heurística[cite: 1]
            return None

    def panic_mode_sync(self):
        # Tokens de sincronización (Modo Pánico)[cite: 1, 2]
        sync_tokens = ['SEMI', 'RBRACE', 'KW_ESTADO', 'KW_TRANSICION', 'EOF']
        while self.current().type not in sync_tokens:
            self.pos += 1
        if self.current().type == 'SEMI':
            self.pos += 1 # Consumir el delimitador para realinearse[cite: 1]

    def parse_program(self):
        ast = []
        while self.current().type != 'EOF':
            if self.current().type == 'KW_MAQUINA':
                ast.append(self.parse_maquina())
            else:
                self.pos += 1 # Ignorar otros statements por brevedad en este ejemplo
        return ast

    def parse_maquina(self):
        self.consume('KW_MAQUINA')
        id_node = self.consume('ID')
        self.consume('LBRACE')
        items = []
        while self.current().type in ['KW_ESTADO', 'KW_TRANSICION']:
            if self.current().type == 'KW_ESTADO':
                items.append(self.parse_estado())
            elif self.current().type == 'KW_TRANSICION':
                items.append(self.parse_transicion())
        self.consume('RBRACE')
        return {'tipo': 'maquina', 'id': id_node.value if id_node else '?', 'items': items}

    def parse_estado(self):
        self.consume('KW_ESTADO')
        id_node = self.consume('ID')
        modificador = None
        if self.current().type in ['KW_INICIAL', 'KW_FINAL']:
            modificador = self.current().value
            self.pos += 1
        self.consume('SEMI')
        return {'tipo': 'estado', 'id': id_node.value if id_node else '?', 'mod': modificador}

    def parse_transicion(self):
        self.consume('KW_TRANSICION')
        origen = self.consume('ID')
        self.consume('ARROW')
        destino = self.consume('ID')
        self.consume('KW_CON')
        simbolo = self.consume('STRING_LITERAL')
        self.consume('SEMI')
        return {'tipo': 'transicion', 'origen': origen.value if origen else '?', 
                'destino': destino.value if destino else '?', 'simbolo': simbolo.value if simbolo else '?'}

# ==========================================
# FASE 3: ANÁLISIS SEMÁNTICO[cite: 1, 2]
# ==========================================
class SemanticAnalyzer:
    def __init__(self, ast):
        self.ast = ast
        self.errors = 0

    def analyze(self):
        for node in self.ast:
            if node and node.get('tipo') == 'maquina':
                self.analyze_maquina(node)

    def analyze_maquina(self, maquina):
        # Ámbito aislado de dominio para la máquina[cite: 1]
        simbolos_estados = {}
        transiciones = set()
        iniciales_count = 0

        # Primera Pasada: Recolección Sistemática de Vértices[cite: 1]
        for item in maquina['items']:
            if not item: continue
            if item['tipo'] == 'estado':
                estado_id = item['id']
                if estado_id in simbolos_estados:
                    print(f"Error semántico: estado '{estado_id}' redeclarado.")
                    self.errors += 1
                else:
                    simbolos_estados[estado_id] = item['mod']
                
                # Regla 1 del Dominio: Singularidad del Estado Inicial[cite: 1]
                if item['mod'] == 'inicial':
                    iniciales_count += 1

        if iniciales_count != 1:
            print(f"Error semántico: la máquina tiene {iniciales_count} estados iniciales; debe haber exactamente uno.")
            self.errors += 1

        # Segunda Pasada: Validación de Arcos de Transición[cite: 1]
        for item in maquina['items']:
            if not item: continue
            if item['tipo'] == 'transicion':
                origen, destino, simbolo = item['origen'], item['destino'], item['simbolo']
                
                # Regla 2: Garantía de Existencia Referencial[cite: 1]
                if origen not in simbolos_estados or destino not in simbolos_estados:
                    print(f"Error semántico: estado no declarado en la transición {origen} -> {destino}.")
                    self.errors += 1
                
                # Regla 3: Determinismo Operacional Estricto[cite: 1]
                clave_transicion = (origen, simbolo)
                if clave_transicion in transiciones:
                    print(f"Error semántico: transición duplicada no determinista para el estado '{origen}' con el símbolo {simbolo}.")
                    self.errors += 1
                else:
                    transiciones.add(clave_transicion)

if __name__ == "__main__":
    if len(sys.argv) > 1:
        with open(sys.argv[1], 'r') as f:
            source = f.read()
        print("--- Fase 1: Lexer ---")
        lexer = Lexer(source)
        print("--- Fase 2: Parser ---")
        parser = Parser(lexer.tokens)
        ast = parser.parse_program()
        if parser.errors == 0:
            print("--- Fase 3: Semántica ---")
            semantic = SemanticAnalyzer(ast)
            semantic.analyze()
            if semantic.errors == 0:
                print("Compilación Exitosa")