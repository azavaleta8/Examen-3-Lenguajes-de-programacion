#!/usr/bin/env python3
# Abel Zavaleta | 15-11574

import sys
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass


@dataclass
class AtomicType:
    """Representa un tipo atomico."""
    name: str
    size: int
    alignment: int


@dataclass
class StructType:
    """Representa un registro (struct)."""
    name: str
    fields: List[str]  # Lista de nombres de tipos


@dataclass
class UnionType:
    """Representa un registro variante (union)."""
    name: str
    variants: List[str]  # Lista de nombres de tipos


class TypeManager:
    """Manejador de tipos de datos."""
    
    def __init__(self):
        """Inicializa el manejador de tipos."""
        self.types: Dict[str, AtomicType | StructType | UnionType] = {}
    
    def define_atomic(self, name: str, size: int, alignment: int) -> str:
        """
        Define un nuevo tipo atomico.
        
        Args:
            name: Nombre del tipo
            size: Tamano en bytes
            alignment: Alineacion en bytes
            
        Returns:
            Mensaje de confirmacion o error
        """
        if name in self.types:
            return f"ERROR: El tipo '{name}' ya esta definido"
        
        if size <= 0:
            return "ERROR: El tamano debe ser mayor que 0"
        
        if alignment <= 0:
            return "ERROR: La alineacion debe ser mayor que 0"
        
        self.types[name] = AtomicType(name, size, alignment)
        return f"OK: Tipo atomico '{name}' definido (tamano: {size} bytes, alineacion: {alignment} bytes)"
    
    def define_struct(self, name: str, fields: List[str]) -> str:
        """
        Define un nuevo registro (struct).
        
        Args:
            name: Nombre del struct
            fields: Lista de tipos de los campos
            
        Returns:
            Mensaje de confirmacion o error
        """
        if name in self.types:
            return f"ERROR: El tipo '{name}' ya esta definido"
        
        if not fields:
            return "ERROR: Un struct debe tener al menos un campo"
        
        # Verificar que todos los tipos existan
        for field_type in fields:
            if field_type not in self.types:
                return f"ERROR: El tipo '{field_type}' no esta definido"
        
        self.types[name] = StructType(name, fields)
        return f"OK: Struct '{name}' definido con {len(fields)} campo(s)"
    
    def define_union(self, name: str, variants: List[str]) -> str:
        """
        Define un nuevo registro variante (union).
        
        Args:
            name: Nombre del union
            variants: Lista de tipos de las variantes
            
        Returns:
            Mensaje de confirmacion o error
        """
        if name in self.types:
            return f"ERROR: El tipo '{name}' ya esta definido"
        
        if not variants:
            return "ERROR: Un union debe tener al menos una variante"
        
        # Verificar que todos los tipos existan
        for variant_type in variants:
            if variant_type not in self.types:
                return f"ERROR: El tipo '{variant_type}' no esta definido"
        
        self.types[name] = UnionType(name, variants)
        return f"OK: Union '{name}' definido con {len(variants)} variante(s)"
    
    def get_type_info(self, type_name: str) -> Optional[Tuple[int, int]]:
        """
        Obtiene el tamano y alineacion de un tipo.
        
        Args:
            type_name: Nombre del tipo
            
        Returns:
            Tupla (tamano, alineacion) o None si no existe
        """
        if type_name not in self.types:
            return None
        
        type_obj = self.types[type_name]
        
        if isinstance(type_obj, AtomicType):
            return (type_obj.size, type_obj.alignment)
        elif isinstance(type_obj, StructType):
            # Para structs, calculamos sin empaquetar
            size, alignment, _ = self._calculate_struct_unpacked(type_obj.fields)
            return (size, alignment)
        elif isinstance(type_obj, UnionType):
            # Para unions, el tamano es el maximo y la alineacion es la maxima
            max_size = 0
            max_alignment = 1
            for variant in type_obj.variants:
                info = self.get_type_info(variant)
                if info:
                    v_size, v_align = info
                    max_size = max(max_size, v_size)
                    max_alignment = max(max_alignment, v_align)
            # El tamano debe ser multiplo de la alineacion
            if max_size % max_alignment != 0:
                max_size = ((max_size // max_alignment) + 1) * max_alignment
            return (max_size, max_alignment)
        
        return None
    
    def _align_offset(self, offset: int, alignment: int) -> int:
        """
        Calcula el siguiente offset alineado.
        
        Args:
            offset: Offset actual
            alignment: Alineacion requerida
            
        Returns:
            Offset alineado
        """
        if offset % alignment == 0:
            return offset
        return ((offset // alignment) + 1) * alignment
    
    def _calculate_struct_unpacked(self, fields: List[str]) -> Tuple[int, int, int]:
        """
        Calcula tamano, alineacion y bytes desperdiciados para un struct sin empaquetar.
        
        Args:
            fields: Lista de tipos de campos
            
        Returns:
            Tupla (tamano, alineacion, bytes_desperdiciados)
        """
        offset = 0
        max_alignment = 1
        wasted = 0
        
        for field_type in fields:
            info = self.get_type_info(field_type)
            if not info:
                continue
            
            field_size, field_alignment = info
            max_alignment = max(max_alignment, field_alignment)
            
            # Alinear el offset
            old_offset = offset
            offset = self._align_offset(offset, field_alignment)
            wasted += offset - old_offset
            
            # Agregar el tamano del campo
            offset += field_size
        
        # Alinear el tamano total al alignment del struct
        total_size = self._align_offset(offset, max_alignment)
        wasted += total_size - offset
        
        return (total_size, max_alignment, wasted)
    
    def _calculate_struct_packed(self, fields: List[str]) -> Tuple[int, int, int]:
        """
        Calcula tamano, alineacion y bytes desperdiciados para un struct empaquetado.
        
        En modo empaquetado, no hay padding entre campos, pero el struct completo
        debe estar alineado a su alineacion natural.
        
        Args:
            fields: Lista de tipos de campos
            
        Returns:
            Tupla (tamano, alineacion, bytes_desperdiciados)
        """
        total_size = 0
        max_alignment = 1
        
        for field_type in fields:
            info = self.get_type_info(field_type)
            if not info:
                continue
            
            field_size, field_alignment = info
            max_alignment = max(max_alignment, field_alignment)
            total_size += field_size
        
        # El tamano debe ser multiplo de la alineacion
        aligned_size = self._align_offset(total_size, max_alignment)
        wasted = aligned_size - total_size
        
        return (aligned_size, max_alignment, wasted)
    
    def _calculate_struct_reordered(self, fields: List[str]) -> Tuple[int, int, int, List[str]]:
        """
        Calcula tamano, alineacion y bytes desperdiciados para un struct con campos reordenados.
        
        La estrategia optima es ordenar los campos por alineacion descendente,
        esto minimiza el padding.
        
        Args:
            fields: Lista de tipos de campos
            
        Returns:
            Tupla (tamano, alineacion, bytes_desperdiciados, orden_optimal)
        """
        # Obtener informacion de cada campo
        field_info = []
        for field_type in fields:
            info = self.get_type_info(field_type)
            if info:
                field_info.append((field_type, info[0], info[1]))
        
        # Ordenar por alineacion descendente, luego por tamano descendente
        field_info.sort(key=lambda x: (-x[2], -x[1]))
        
        # Calcular con el nuevo orden
        reordered_fields = [f[0] for f in field_info]
        size, alignment, wasted = self._calculate_struct_unpacked(reordered_fields)
        
        return (size, alignment, wasted, reordered_fields)
    
    def describe_type(self, name: str) -> str:
        """
        Describe un tipo mostrando su informacion.
        
        Args:
            name: Nombre del tipo
            
        Returns:
            Descripcion del tipo o mensaje de error
        """
        if name not in self.types:
            return f"ERROR: El tipo '{name}' no esta definido"
        
        type_obj = self.types[name]
        
        output = []
        output.append("=" * 70)
        output.append(f"DESCRIPCION DEL TIPO: {name}")
        output.append("=" * 70)
        output.append("")
        
        if isinstance(type_obj, AtomicType):
            output.append(f"Tipo: ATOMICO")
            output.append(f"Tamano: {type_obj.size} bytes")
            output.append(f"Alineacion: {type_obj.alignment} bytes")
            output.append(f"Bytes desperdiciados: 0")
            
        elif isinstance(type_obj, StructType):
            output.append(f"Tipo: STRUCT")
            output.append(f"Campos: {', '.join(type_obj.fields)}")
            output.append("")
            
            # Sin empaquetar
            size_unp, align_unp, waste_unp = self._calculate_struct_unpacked(type_obj.fields)
            output.append("┌─ SIN EMPAQUETAR ─────────────────────────────────────────────┐")
            output.append(f"│ Tamano:              {size_unp:4} bytes                                  │")
            output.append(f"│ Alineacion:          {align_unp:4} bytes                                  │")
            output.append(f"│ Bytes desperdiciados: {waste_unp:4} bytes                                  │")
            output.append("└──────────────────────────────────────────────────────────────┘")
            output.append("")
            
            # Empaquetado
            size_pack, align_pack, waste_pack = self._calculate_struct_packed(type_obj.fields)
            output.append("┌─ EMPAQUETADO ────────────────────────────────────────────────┐")
            output.append(f"│ Tamano:              {size_pack:4} bytes                                  │")
            output.append(f"│ Alineacion:          {align_pack:4} bytes                                  │")
            output.append(f"│ Bytes desperdiciados: {waste_pack:4} bytes                                  │")
            output.append("└──────────────────────────────────────────────────────────────┘")
            output.append("")
            
            # Reordenado
            size_reord, align_reord, waste_reord, order = self._calculate_struct_reordered(type_obj.fields)
            output.append("┌─ REORDENADO OPTIMAMENTE ─────────────────────────────────────┐")
            output.append(f"│ Orden optimo: {', '.join(order):40}│")
            output.append(f"│ Tamano:              {size_reord:4} bytes                                  │")
            output.append(f"│ Alineacion:          {align_reord:4} bytes                                  │")
            output.append(f"│ Bytes desperdiciados: {waste_reord:4} bytes                                  │")
            output.append("└──────────────────────────────────────────────────────────────┘")
            
        elif isinstance(type_obj, UnionType):
            output.append(f"Tipo: UNION")
            output.append(f"Variantes: {', '.join(type_obj.variants)}")
            output.append("")
            
            # Para unions, todas las estrategias son iguales
            info = self.get_type_info(name)
            if info:
                size, alignment = info
                output.append("┌─ INFORMACION ────────────────────────────────────────────────┐")
                output.append(f"│ Tamano:              {size:4} bytes                                  │")
                output.append(f"│ Alineacion:          {alignment:4} bytes                                  │")
                output.append(f"│ Bytes desperdiciados: {0:4} bytes                                  │")
                output.append("│                                                              │")
                output.append("│ Nota: En un union, todas las variantes comparten la misma   │")
                output.append("│ posicion de memoria. El tamano es el maximo de todas las    │")
                output.append("│ variantes, alineado a la alineacion maxima.                  │")
                output.append("└──────────────────────────────────────────────────────────────┘")
        
        output.append("")
        return "\n".join(output)


class TypeManagerCLI:
    """Interfaz de linea de comandos para el manejador de tipos."""
    
    def __init__(self):
        """Inicializa la CLI."""
        self.manager = TypeManager()
        self.running = True
    
    def print_welcome(self):
        """Imprime el mensaje de bienvenida."""
        print()
        print("+" + "=" * 68 + "+")
        print("|" + " " * 68 + "|")
        print("|" + "        SIMULADOR DE MANEJADOR DE TIPOS DE DATOS        ".center(68) + "|")
        print("|" + " " * 68 + "|")
        print("+" + "=" * 68 + "+")
        print()
        print("Comandos disponibles:")
        print("  ATOMICO <nombre> <representacion> <alineacion>")
        print("  STRUCT <nombre> <tipo1> <tipo2> ...")
        print("  UNION <nombre> <tipo1> <tipo2> ...")
        print("  DESCRIBIR <nombre>")
        print("  SALIR")
        print()
    
    def parse_command(self, line: str) -> Optional[str]:
        """
        Parsea y ejecuta un comando.
        
        Args:
            line: Linea de comando
            
        Returns:
            Mensaje de resultado o None si el comando es invalido
        """
        parts = line.strip().split()
        
        if not parts:
            return None
        
        command = parts[0].upper()
        
        if command == "SALIR":
            self.running = False
            return "Hasta luego!"
        
        elif command == "ATOMICO":
            if len(parts) != 4:
                return "ERROR: Uso correcto: ATOMICO <nombre> <representacion> <alineacion>"
            
            name = parts[1]
            try:
                size = int(parts[2])
                alignment = int(parts[3])
            except ValueError:
                return "ERROR: El tamano y la alineacion deben ser numeros enteros"
            
            return self.manager.define_atomic(name, size, alignment)
        
        elif command == "STRUCT":
            if len(parts) < 3:
                return "ERROR: Uso correcto: STRUCT <nombre> <tipo1> [<tipo2> ...]"
            
            name = parts[1]
            fields = parts[2:]
            return self.manager.define_struct(name, fields)
        
        elif command == "UNION":
            if len(parts) < 3:
                return "ERROR: Uso correcto: UNION <nombre> <tipo1> [<tipo2> ...]"
            
            name = parts[1]
            variants = parts[2:]
            return self.manager.define_union(name, variants)
        
        elif command == "DESCRIBIR":
            if len(parts) != 2:
                return "ERROR: Uso correcto: DESCRIBIR <nombre>"
            
            name = parts[1]
            return self.manager.describe_type(name)
        
        else:
            return f"ERROR: Comando '{command}' no reconocido"
    
    def run(self):
        self.print_welcome()
        
        while self.running:
            try:
                line = input("> ").strip()
                
                if not line:
                    continue
                
                result = self.parse_command(line)
                if result:
                    print(result)
                
            except KeyboardInterrupt:
                print("\n¡Hasta luego!")
                break
            except EOFError:
                print("\n¡Hasta luego!")
                break

def main():
    cli = TypeManagerCLI()
    cli.run()


if __name__ == "__main__":
    main()

