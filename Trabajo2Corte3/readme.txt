Propósito
Proporcionar una implementación didáctica, mínima y autocontenida que demuestre cómo una gramática LL(1) (subconjunto de Python) dirige la traducción desde texto fuente hasta una representación intermedia en tres direcciones, usando una tabla de símbolos estructurada por regiones y niveles. El código entrega trazas de las acciones del ETDS y el código intermedio resultante.

Contenido del proyecto

Analizador léxico (tokenizador) que produce tokens según la gramática proporcionada.

Parser LL(1) que construye un AST conforme a las producciones: program, stmt_list, stmt, def_stmt, if_stmt, for_stmt, while_stmt, class_stmt, assignment, return_stmt, pass_stmt, expr_stmt, etc.

AST_D: el árbol sintáctico decorado con atributos mínimos (tipos básicos de literales cuando aplican).

ETDS: conjunto de acciones semánticas integradas en la traducción que: crean y eliminan regiones, insertan entradas en la tabla de símbolos, asignan offsets y registran instantáneas.

Tabla de símbolos: estructura por regiones; cada entrada contiene: identificador, categoría, tipo (si está determinado), nivel y offset.

Generador de código de tres direcciones: emite instrucciones atómicas (const, assign, operaciones binarias, call, label, ret, index, list, dict, iter_init, iter_next, etc.).
