#!/usr/bin/env python3
# Abel Zavaleta | 15-11574

class ArrayAddressCalculator:
    """Calculadora de direcciones para arreglos multidimensionales."""
    
    def __init__(self, x: int, y: int, z: int):
        """
        Inicializa el calculador con los valores X, Y, Z.
        """
        self.x = x
        self.y = y
        self.z = z
        
        # Calcular los limites del arreglo
        self.l1 = min(x, y)
        self.u1 = max(x, y) + 1
        
        self.l2 = min(x, z)
        self.u2 = max(x, z) + 1
        
        self.l3 = min(y, z)
        self.u3 = max(y, z) + 1
        
        # Calcular los indices I, J, K
        self.i = (self.l1 + self.u1) // 2
        self.j = (self.l2 + self.u2) // 2
        self.k = (self.l3 + self.u3) // 2
        
        # Calcular los tamanos de cada dimension
        self.size1 = self.u1 - self.l1 + 1
        self.size2 = self.u2 - self.l2 + 1
        self.size3 = self.u3 - self.l3 + 1
        
        # Parametros del arreglo
        self.base_address = 0
        self.element_size = 4
    
    def print_parameters(self):
        """Imprime todos los parametros calculados."""
        print("=" * 70)
        print("PARAMETROS DEL PROBLEMA")
        print("=" * 70)
        print(f"\nConstantes del carne:")
        print(f"  X = {self.x}, Y = {self.y}, Z = {self.z}")
        
        print(f"\nLimites del arreglo:")
        print(f"  L1 = min(X, Y) = min({self.x}, {self.y}) = {self.l1}")
        print(f"  U1 = max(X, Y) + 1 = max({self.x}, {self.y}) + 1 = {self.u1}")
        print(f"  L2 = min(X, Z) = min({self.x}, {self.z}) = {self.l2}")
        print(f"  U2 = max(X, Z) + 1 = max({self.x}, {self.z}) + 1 = {self.u2}")
        print(f"  L3 = min(Y, Z) = min({self.y}, {self.z}) = {self.l3}")
        print(f"  U3 = max(Y, Z) + 1 = max({self.y}, {self.z}) + 1 = {self.u3}")
        
        print(f"\nIndices a calcular:")
        print(f"  I = floor((L1 + U1) / 2) = floor(({self.l1} + {self.u1}) / 2) = {self.i}")
        print(f"  J = floor((L2 + U2) / 2) = floor(({self.l2} + {self.u2}) / 2) = {self.j}")
        print(f"  K = floor((L3 + U3) / 2) = floor(({self.l3} + {self.u3}) / 2) = {self.k}")
        
        print(f"\nDeclaracion del arreglo:")
        print(f"  M : array [{self.l1}..{self.u1}] of array [{self.l2}..{self.u2}] of array [{self.l3}..{self.u3}] of T")
        
        print(f"\nTamanos de cada dimension:")
        print(f"  size1 = U1 - L1 + 1 = {self.u1} - {self.l1} + 1 = {self.size1}")
        print(f"  size2 = U2 - L2 + 1 = {self.u2} - {self.l2} + 1 = {self.size2}")
        print(f"  size3 = U3 - L3 + 1 = {self.u3} - {self.l3} + 1 = {self.size3}")
        
        print(f"\nDatos del problema:")
        print(f"  Direccion base: {self.base_address}")
        print(f"  Tamano del tipo T: {self.element_size} bytes")
        print(f"  Buscamos: M[{self.i}][{self.j}][{self.k}]")
        print()
    
    def calculate_row_major(self) -> int:
        """
        Calcula la direccion en row-major order.
        
        En row-major, los elementos se almacenan recorriendo primero
        la dimension mas interna (la de mas a la derecha).
        
        Formula:
        address = base + ((i - L1) * size2 * size3 + (j - L2) * size3 + (k - L3)) * element_size
        
        Returns:
            La direccion calculada
        """
        i_offset = self.i - self.l1
        j_offset = self.j - self.l2
        k_offset = self.k - self.l3
        
        offset_elements = (i_offset * self.size2 * self.size3 + 
                          j_offset * self.size3 + 
                          k_offset)
        
        address = self.base_address + offset_elements * self.element_size
        
        return address, i_offset, j_offset, k_offset, offset_elements
    
    def calculate_column_major(self) -> int:
        """
        Calcula la direccion en column-major order.
        
        En column-major, los elementos se almacenan recorriendo primero
        la dimension mas externa (la de mas a la izquierda).
        
        Formula:
        address = base + ((k - L3) * size1 * size2 + (j - L2) * size1 + (i - L1)) * element_size
        
        Returns:
            La direccion calculada
        """
        i_offset = self.i - self.l1
        j_offset = self.j - self.l2
        k_offset = self.k - self.l3
        
        offset_elements = (k_offset * self.size1 * self.size2 + 
                          j_offset * self.size1 + 
                          i_offset)
        
        address = self.base_address + offset_elements * self.element_size
        
        return address, i_offset, j_offset, k_offset, offset_elements
    
    def print_row_major(self):
        """Imprime el calculo detallado para row-major."""
        print("=" * 70)
        print("(a) DIRECCION EN ROW-MAJOR ORDER")
        print("=" * 70)
        print("\nEn row-major, recorremos las dimensiones de izquierda a derecha")
        print("La dimension mas a la derecha varia mas rapidamente\n")
        
        address, i_off, j_off, k_off, total_off = self.calculate_row_major()
        
        print("Formula:")
        print("  address = base + ((i - L1) x size2 x size3 + (j - L2) x size3 + (k - L3)) x element_size")
        print()
        
        print("Paso 1: Calcular los offsets relativos")
        print(f"  i - L1 = {self.i} - {self.l1} = {i_off}")
        print(f"  j - L2 = {self.j} - {self.l2} = {j_off}")
        print(f"  k - L3 = {self.k} - {self.l3} = {k_off}")
        print()
        
        print("Paso 2: Calcular el offset total en elementos")
        print(f"  offset = ({i_off}) x {self.size2} x {self.size3} + ({j_off}) x {self.size3} + ({k_off})")
        print(f"  offset = {i_off * self.size2 * self.size3} + {j_off * self.size3} + {k_off}")
        print(f"  offset = {total_off} elementos")
        print()
        
        print("Paso 3: Convertir a bytes y sumar la direccion base")
        print(f"  address = {self.base_address} + {total_off} * {self.element_size}")
        print(f"  address = {self.base_address} + {total_off * self.element_size}")
        print()
        
        print("+" + "=" * 68 + "+")
        print(f"  RESPUESTA (a): La direccion de M[{self.i}][{self.j}][{self.k}] es {address} bytes")
        print("+" + "=" * 68 + "+")
        print()
    
    def print_column_major(self):
        """Imprime el calculo detallado para column-major."""
        print("=" * 70)
        print("(b) DIRECCION EN COLUMN-MAJOR ORDER")
        print("=" * 70)
        print("\nEn column-major, recorremos las dimensiones de derecha a izquierda")
        print("La dimension mas a la izquierda varia mas rapidamente\n")
        
        address, i_off, j_off, k_off, total_off = self.calculate_column_major()
        
        print("Formula:")
        print("  address = base + ((k - L3) x size1 x size2 + (j - L2) x size1 + (i - L1)) x element_size")
        print()
        
        print("Paso 1: Calcular los offsets relativos")
        print(f"  i - L1 = {self.i} - {self.l1} = {i_off}")
        print(f"  j - L2 = {self.j} - {self.l2} = {j_off}")
        print(f"  k - L3 = {self.k} - {self.l3} = {k_off}")
        print()
        
        print("Paso 2: Calcular el offset total en elementos")
        print(f"  offset = ({k_off}) x {self.size1} x {self.size2} + ({j_off}) x {self.size1} + ({i_off})")
        print(f"  offset = {k_off * self.size1 * self.size2} + {j_off * self.size1} + {i_off}")
        print(f"  offset = {total_off} elementos")
        print()
        
        print("Paso 3: Convertir a bytes y sumar la direccion base")
        print(f"  address = {self.base_address} + {total_off} * {self.element_size}")
        print(f"  address = {self.base_address} + {total_off * self.element_size}")
        print()
        
        print("+" + "=" * 68 + "+")
        print(f"  RESPUESTA (b): La direccion de M[{self.i}][{self.j}][{self.k}] es {address} bytes")
        print("+" + "=" * 68 + "+")
        print()


def main():
    x, y, z = 5, 7, 4
    
    print()
    print("+" + "=" * 68 + "+")
    print("|" + " " * 68 + "|")
    print("|" + "    CALCULADORA DE DIRECCIONES DE ARREGLOS MULTIDIMENSIONALES    ".center(68) + "|")
    print("|" + " " * 68 + "|")
    print("+" + "=" * 68 + "+")
    print()
    
    calc = ArrayAddressCalculator(x, y, z)
    calc.print_parameters()
    calc.print_row_major()
    calc.print_column_major()

if __name__ == "__main__":
    main()

