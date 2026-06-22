# State Machine DSL Compiler

## Descripción General

Este proyecto implementa un **Analizador Completo (Compiler Front-End)** para un **Lenguaje de Dominio Específico (DSL)** orientado a la especificación, validación y verificación de **Máquinas de Estado Finitas (FSM - Finite State Machines)**.

El compilador fue desarrollado completamente en **Python puro**, utilizando únicamente la librería estándar, e implementa las tres fases clásicas del procesamiento de lenguajes:

* Análisis Léxico (Lexer)
* Análisis Sintáctico (Parser)
* Análisis Semántico (Semantic Analyzer)

El sistema permite detectar errores léxicos, sintácticos y semánticos, generando mensajes descriptivos con información de línea y columna para facilitar la depuración de programas escritos en el DSL.

---

# Características del DSL

El lenguaje permite modelar autómatas mediante una sintaxis declarativa basada en estados y transiciones.

## Ámbitos de Máquina

Cada autómata se define dentro de un bloque independiente:

```dsl
maquina Ejemplo {
    ...
}
```

## Estados

Los estados pueden ser:

* Normales
* Iniciales (`inicial`)
* Finales (`final`)

Ejemplo:

```dsl
estado q0 inicial;
estado q1;
estado q2 final;
```

## Transiciones

Las transiciones se representan mediante arcos dirigidos utilizando el operador `->`.

Ejemplo:

```dsl
transicion q0 -> q1 con "a";
```

---

# Arquitectura del Compilador

## Fase 1: Analizador Léxico (Lexer)

El lexer transforma el código fuente en una secuencia de tokens.

### Funcionalidades

* Tokenización mediante expresiones regulares.
* Reconocimiento de palabras reservadas.
* Identificación de identificadores y literales.
* Seguimiento preciso de línea y columna.
* Detección de caracteres inválidos sin detener la ejecución.

### Manejo de errores léxicos

Cuando se encuentra un carácter inesperado, el compilador reporta:

```text
Error Léxico: carácter inesperado '@' en línea 5, columna 12
```

y continúa procesando el resto del archivo.

---

## Fase 2: Analizador Sintáctico (Parser)

El parser recibe la secuencia de tokens y construye un Árbol de Sintaxis Abstracta (AST).

### Funcionalidades

* Construcción jerárquica del AST.
* Verificación de la gramática del lenguaje.
* Recuperación de errores mediante Modo Pánico.

### Recuperación de errores (Modo Pánico)

Ante una desviación sintáctica, el parser descarta tokens hasta encontrar puntos seguros de sincronización:

* `;`
* `}`
* `estado`
* `transicion`

Esto permite detectar múltiples errores en una sola ejecución.

Ejemplo:

```text
Error Sintáctico:
Se esperaba ';' después de la declaración de estado.
Línea: 7
Columna: 18
```

---

## Fase 3: Analizador Semántico

El analizador semántico verifica la coherencia lógica del autómata utilizando una tabla de símbolos y un análisis de dos pasadas.

### Primera Pasada

#### Registro de Estados

* Inserta los estados en la tabla de símbolos.
* Detecta redeclaraciones.

Ejemplo:

```text
Error Semántico:
El estado 'q0' ya fue declarado.
```

#### Regla de Singularidad

Cada máquina debe tener exactamente un estado inicial.

Ejemplo:

```text
Error Semántico:
La máquina contiene múltiples estados iniciales.
```

---

### Segunda Pasada

#### Existencia Referencial

Verifica que todos los estados utilizados en las transiciones existan.

Ejemplo:

```text
Error Semántico:
El estado destino 'q5' no ha sido declarado.
```

#### Determinismo Estricto

No se permiten transiciones duplicadas con la misma combinación:

```text
(origen, símbolo)
```

Ejemplo:

```text
transicion q0 -> q1 con "a";
transicion q0 -> q2 con "a";
```

Resultado:

```text
Error Semántico:
La máquina no es determinista.
Ya existe una transición desde q0 con el símbolo 'a'.
```

---

# Gramática Formal (EBNF)

```ebnf
Programa   ::= Maquina* EOF

Maquina    ::= "maquina" ID "{" Item* "}"

Item       ::= Estado
             | Transicion

Estado     ::= "estado" ID
               ("inicial" | "final")?
               ";"

Transicion ::= "transicion"
               ID
               "->"
               ID
               "con"
               STRING_LITERAL
               ";"
```

---

# Estructura del Proyecto

```text
StateMachineDSL/
│
├── StateMachine.py
│
├── prueba_valida.dsl
│
├── prueba_error_sintactico.dsl
│
├── prueba_error_semantico.dsl
│
├── .gitignore
│
└── README.md
```

## Descripción de Archivos

### StateMachine.py

Contiene la implementación completa del compilador:

* Lexer
* Parser
* AST
* Semantic Analyzer
* Función principal de ejecución

### prueba_valida.dsl

Programa correcto que demuestra una compilación exitosa.

### prueba_error_sintactico.dsl

Caso de prueba diseñado para validar la recuperación por modo pánico.

### prueba_error_semantico.dsl

Caso de prueba con errores semánticos intencionales.

### .gitignore

Evita subir archivos temporales y entornos virtuales:

```text
venv/
__pycache__/
*.pyc
```

---

# Ejemplo de Programa Válido

```dsl
maquina DetectorCadena {

    estado q0 inicial;
    estado q1;
    estado q2 final;

    transicion q0 -> q1 con "a";
    transicion q1 -> q2 con "b";

}
```

---

# Requisitos

* Python 3.x
* Librería estándar de Python

No se requiere instalar dependencias externas.

---

# Ejecución

Desde la raíz del proyecto:

## Compilación Exitosa

```bash
python StateMachine.py prueba_valida.dsl
```

Salida esperada:

```text
--- Fase 1: Lexer ---
--- Fase 2: Parser ---
--- Fase 3: Semántica ---

Compilación Exitosa
```

---

## Detección de Errores Sintácticos

```bash
python StateMachine.py prueba_error_sintactico.dsl
```

Salida esperada:

```text
Error Sintáctico:
Se esperaba ';'
Línea 6, Columna 15

Recuperación activada (Modo Pánico)
```

---

## Detección de Errores Semánticos

```bash
python StateMachine.py prueba_error_semantico.dsl
```

Salida esperada:

```text
Error Semántico:
Se detectaron múltiples estados iniciales.
```

---

# Objetivos Académicos Cubiertos

Este proyecto demuestra la implementación práctica de conceptos fundamentales de la construcción de compiladores:

* Diseño de Lenguajes de Dominio Específico (DSL).
* Análisis Léxico mediante Expresiones Regulares.
* Construcción de Árboles de Sintaxis Abstracta (AST).
* Recuperación de Errores por Modo Pánico.
* Tablas de Símbolos.
* Verificación Semántica.
* Validación de Autómatas Deterministas.
* Arquitectura Modular de Front-End de Compiladores.

---

# Autor

Proyecto académico desarrollado como práctica de construcción de compiladores y procesamiento de lenguajes formales utilizando Python.
