# Examen 3 - CI3641 Lenguajes de Programacion I

Abel Zavaleta | Carnet: 15-11574

**X = 5, Y = 7, Z = 4**

Este repositorio contiene las respuestas y codigo para el tercer examen.

```
├── pregunta1/       → Calculos de direcciones de arreglos
├── pregunta2/       → Simulador de manejador de tipos
└── examen.md        → Enunciado del examen
```

## Pregunta 1: Direcciones de Arreglos Multidimensionales

Se muestra como se almacenan los arreglos multidimensionales en memoria. Basicamente cuando declaras un arreglo 3D, el compilador tiene que decidir como mapear esos tres indices a una direccion de memoria lineal. Hay dos formas principales de hacerlo: **row-major** y **column-major**.

### Planteamiento del problema

Con las constantes (X=5, Y=7, Z=4), los parametros quedan:

**Limites del arreglo:**

- L₁ = min(5, 7) = 5, U₁ = max(5, 7) + 1 = 8
- L₂ = min(5, 4) = 4, U₂ = max(5, 4) + 1 = 6
- L₃ = min(7, 4) = 4, U₃ = max(7, 4) + 1 = 8

**Indices a calcular:**

- I = ⌊(5 + 8) / 2⌋ = 6
- J = ⌊(4 + 6) / 2⌋ = 5
- K = ⌊(4 + 8) / 2⌋ = 6

**Declaracion:**

```
M : array [5..8] of array [4..6] of array [4..8] of T
```

Donde:

- Direccion base = 0
- Tamaño de T = 4 bytes
- Buscamos la direccion de M[6][5][6]

### (a) Row-Major Order

En row-major, recorremos las dimensiones de izquierda a derecha. La última dimension (la mas a la derecha) varia mas rapido.

**Formula:**

```
address = base + ((i - L₁) × size₂ × size₃ + (j - L₂) × size₃ + (k - L₃)) × element_size
```

Donde:

- size₁ = 8 - 5 + 1 = 4
- size₂ = 6 - 4 + 1 = 3
- size₃ = 8 - 4 + 1 = 5

**Calculo paso a paso:**

1. Calcular offsets relativos:

   - i - L₁ = 6 - 5 = 1
   - j - L₂ = 5 - 4 = 1
   - k - L₃ = 6 - 4 = 2

2. Calcular offset total:

   - offset = 1 × 3 × 5 + 1 × 5 + 2
   - offset = 15 + 5 + 2
   - offset = 22 elementos

3. Convertir a bytes:
   - address = 0 + 22 × 4
   - **address = 88 bytes**

### (b) Column-Major Order

En column-major recorremos de derecha a izquierda. La primera dimension varia mas rapido.

**Formula:**

```
address = base + ((k - L₃) × size₁ × size₂ + (j - L₂) × size₁ + (i - L₁)) × element_size
```

**Calculo paso a paso:**

1. Calcular offsets relativos:

   - i - L₁ = 6 - 5 = 1
   - j - L₂ = 5 - 4 = 1
   - k - L₃ = 6 - 4 = 2

2. Calcular offset total:

   - offset = 2 × 4 × 3 + 1 × 4 + 1
   - offset = 24 + 4 + 1
   - offset = 29 elementos

3. Convertir a bytes:
   - address = 0 + 29 × 4
   - **address = 116 bytes**

### Implementacion

A continuacion script en Python que calcula todo esto automaticamente y muestra el proceso paso a paso

**Como ejecutar:**

```bash
python3 pregunta1/calculo_direcciones.py
```

El programa muestra todos los pasos del calculo de forma clara y detallada.

---

## Pregunta 2: Simulador de Manejador de Tipos

Se explora como los compiladores manejan la memoria y la alineacion de datos. La idea es hacer un simulador que pueda definir tipos de datos y calcular cuanta memoria usan, considerando el padding que se necesita por la alineacion ya es un requisito del hardware. Por ejemplo, un `int` de 4 bytes tipicamente debe estar en una direccion que sea múltiplo de 4. Si no esta alineado, en algunos procesadores el programa crashea, y en otros simplemente no es eficiente.

Por eso, cuando se define un struct:

```c
struct ejemplo {
    char a;    // 1 byte
    int b;     // 4 bytes
    char c;    // 1 byte
};
```

El compilador no usa solo 6 bytes (1 + 4 + 1). En realidad usa 12 bytes porque tiene que agregar padding:

```
[a][_][_][_][b][b][b][b][c][_][_][_]
 1   padding   4 bytes      1  padding
```

### Funcionalidades del simulador

El programa acepta los siguientes comandos:

#### 1. ATOMICO <nombre> <representacion> <alineacion>

Define un tipo atomico basico.

**Ejemplo:**

```
> ATOMICO char 1 1
OK: Tipo atomico 'char' definido (tamaño: 1 bytes, alineacion: 1 bytes)

> ATOMICO int 4 4
OK: Tipo atomico 'int' definido (tamaño: 4 bytes, alineacion: 4 bytes)
```

#### 2. STRUCT <nombre> <tipo1> <tipo2> ...

Define un registro (struct) con campos de tipos ya definidos.

**Ejemplo:**

```
> STRUCT foo char int
OK: Struct 'foo' definido con 2 campo(s)
```

#### 3. UNION <nombre> <tipo1> <tipo2> ...

Define un registro variante (union). En un union, todos los campos comparten la misma posicion de memoria.

**Ejemplo:**

```
> UNION bar int foo
OK: Union 'bar' definido con 2 variante(s)
```

#### 4. DESCRIBIR <nombre>

Muestra informacion detallada sobre un tipo, incluyendo tres estrategias diferentes:

- **Sin empaquetar:** La estrategia normal, con padding para respetar alineaciones
- **Empaquetado:** Sin padding entre campos
- **Reordenado optimamente:** Reordena los campos para minimizar el padding

**Ejemplo:**

```
> DESCRIBIR foo
======================================================================
DESCRIPCIoN DEL TIPO: foo
======================================================================

Tipo: STRUCT
Campos: char, int

┌─ SIN EMPAQUETAR ─────────────────────────────────────────────┐
│ Tamaño:                 8 bytes                              │
│ Alineacion:             4 bytes                              │
│ Bytes desperdiciados:   3 bytes                              │
└──────────────────────────────────────────────────────────────┘

┌─ EMPAQUETADO ────────────────────────────────────────────────┐
│ Tamaño:                 8 bytes                              │
│ Alineacion:             4 bytes                              │
│ Bytes desperdiciados:   3 bytes                              │
└──────────────────────────────────────────────────────────────┘

┌─ REORDENADO oPTIMAMENTE ─────────────────────────────────────┐
│ Orden optimo: int, char                                      │
│ Tamaño:                 8 bytes                              │
│ Alineacion:             4 bytes                              │
│ Bytes desperdiciados:   3 bytes                              │
└──────────────────────────────────────────────────────────────┘
```

#### 5. SALIR

Sale del simulador.

### Estrategias

El simulador implementa tres estrategias:

1. **Sin empaquetar (Unpacked):**

   - Cada campo esta alineado según su alineacion natural
   - Es la estrategia por defecto de la mayoria de compiladores
   - Puede desperdiciar bastante memoria pero es la mas rapida

2. **Empaquetado (Packed):**

   - Los campos se colocan uno tras otro sin padding intermedio
   - Solo se agrega padding al final si es necesario
   - Ahorra memoria pero puede ser mas lento

3. **Reordenado optimo:**
   - Reordena los campos por alineacion (mayor a menor)
   - Minimiza el padding total
   - Es lo que hacen algunos compiladores con optimizacion

### Archivos

- `type_manager.py` - El simulador completo
- `test_type_manager.py` - Pruebas con >80% de cobertura

### Como ejecutar

**Modo interactivo:**

```bash
python3 pregunta2/type_manager.py
```

### Pruebas unitarias

El codigo incluye unas de pruebas que cubre:

- Definicion de tipos atomicos (validos e invalidos)
- Definicion de structs (simples, anidados, con campos repetidos)
- Definicion de unions (simples, con structs)
- Calculos de alineacion
- Las tres estrategias de layout
- Comandos de la CLI
- Casos extremos y errores

**Ejecutar pruebas:**

```bash
python3 pregunta2/test_type_manager.py
```

**Cobertura de codigo:**

Para verificar la cobertura ejecutamos:

```bash
# Instalar coverage si no lo tienes
python3 -m pip install coverage

# Ejecutar pruebas con coverage
python3 -m coverage run pregunta2/test_type_manager.py

# Ver reporte
python3 -m coverage report -m pregunta2/type_manager.py
```

El codigo alcanza **84% de cobertura** :(

---

Abel Zavaleta | 15-11574  
CI3641 - Lenguajes de Programacion I  
Universidad Simon Bolivar  
Sep-Dic 2025
