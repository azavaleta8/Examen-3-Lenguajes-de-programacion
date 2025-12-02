#!/usr/bin/env python3
# Abel Zavaleta | 15-11574

import unittest
import sys
import io
from type_manager import TypeManager, TypeManagerCLI, AtomicType, StructType, UnionType


class TestAtomicTypes(unittest.TestCase):
    """Pruebas para tipos atomicos."""
    
    def setUp(self):
        """Inicializa un manejador para cada prueba."""
        self.manager = TypeManager()
    
    def test_define_atomic_basic(self):
        """Prueba la definicion basica de un tipo atomico."""
        result = self.manager.define_atomic("int", 4, 4)
        self.assertIn("OK", result)
        self.assertIn("int", self.manager.types)
    
    def test_define_atomic_multiple(self):
        """Prueba definir multiples tipos atomicos."""
        self.manager.define_atomic("char", 1, 1)
        self.manager.define_atomic("int", 4, 4)
        self.manager.define_atomic("double", 8, 8)
        
        self.assertEqual(len(self.manager.types), 3)
        self.assertIn("char", self.manager.types)
        self.assertIn("int", self.manager.types)
        self.assertIn("double", self.manager.types)
    
    def test_define_atomic_duplicate(self):
        """Prueba que no se puede definir un tipo duplicado."""
        self.manager.define_atomic("int", 4, 4)
        result = self.manager.define_atomic("int", 4, 4)
        self.assertIn("ERROR", result)
    
    def test_define_atomic_invalid_size(self):
        """Prueba que el tamano debe ser positivo."""
        result = self.manager.define_atomic("bad", 0, 4)
        self.assertIn("ERROR", result)
        
        result = self.manager.define_atomic("bad", -5, 4)
        self.assertIn("ERROR", result)
    
    def test_define_atomic_invalid_alignment(self):
        """Prueba que la alineacion debe ser positiva."""
        result = self.manager.define_atomic("bad", 4, 0)
        self.assertIn("ERROR", result)
        
        result = self.manager.define_atomic("bad", 4, -2)
        self.assertIn("ERROR", result)
    
    def test_get_atomic_type_info(self):
        """Prueba obtener informacion de un tipo atomico."""
        self.manager.define_atomic("int", 4, 4)
        info = self.manager.get_type_info("int")
        
        self.assertIsNotNone(info)
        self.assertEqual(info[0], 4)  # tamano
        self.assertEqual(info[1], 4)  # alineacion


class TestStructTypes(unittest.TestCase):
    """Pruebas para structs."""
    
    def setUp(self):
        """Inicializa un manejador con tipos basicos."""
        self.manager = TypeManager()
        self.manager.define_atomic("char", 1, 1)
        self.manager.define_atomic("int", 4, 4)
        self.manager.define_atomic("double", 8, 8)
    
    def test_define_struct_basic(self):
        """Prueba la definicion basica de un struct."""
        result = self.manager.define_struct("foo", ["char", "int"])
        self.assertIn("OK", result)
        self.assertIn("foo", self.manager.types)
    
    def test_define_struct_empty(self):
        """Prueba que un struct no puede estar vacio."""
        result = self.manager.define_struct("empty", [])
        self.assertIn("ERROR", result)
    
    def test_define_struct_undefined_field(self):
        """Prueba que todos los campos deben estar definidos."""
        result = self.manager.define_struct("bad", ["char", "undefined_type"])
        self.assertIn("ERROR", result)
    
    def test_struct_unpacked_calculation(self):
        """Prueba el calculo de struct sin empaquetar."""
        # char (1 byte) + padding (3) + int (4 bytes) = 8 bytes
        self.manager.define_struct("foo", ["char", "int"])
        size, alignment, wasted = self.manager._calculate_struct_unpacked(["char", "int"])
        
        self.assertEqual(size, 8)
        self.assertEqual(alignment, 4)
        self.assertEqual(wasted, 3)
    
    def test_struct_packed_calculation(self):
        """Prueba el calculo de struct empaquetado."""
        # char (1 byte) + int (4 bytes) = 5 bytes, alineado a 4 = 8 bytes
        self.manager.define_struct("foo", ["char", "int"])
        size, alignment, wasted = self.manager._calculate_struct_packed(["char", "int"])
        
        self.assertEqual(size, 8)
        self.assertEqual(alignment, 4)
        self.assertEqual(wasted, 3)
    
    def test_struct_reordered_calculation(self):
        """Prueba el calculo de struct reordenado."""
        # Orden original: char, int, char
        # Sin reordenar: 1 + 3 (padding) + 4 + 1 + 3 (padding) = 12 bytes
        # Reordenado (int, char, char): 4 + 1 + 1 + 2 (padding) = 8 bytes
        self.manager.define_struct("foo", ["char", "int", "char"])
        size, alignment, wasted, order = self.manager._calculate_struct_reordered(["char", "int", "char"])
        
        # El orden optimo deberia poner int primero
        self.assertEqual(order[0], "int")
        self.assertLess(size, 12)  # Debe ser mas eficiente
    
    def test_struct_nested(self):
        """Prueba structs anidados."""
        self.manager.define_struct("inner", ["int", "int"])
        result = self.manager.define_struct("outer", ["char", "inner"])
        self.assertIn("OK", result)


class TestUnionTypes(unittest.TestCase):
    """Pruebas para unions."""
    
    def setUp(self):
        """Inicializa un manejador con tipos basicos."""
        self.manager = TypeManager()
        self.manager.define_atomic("char", 1, 1)
        self.manager.define_atomic("int", 4, 4)
        self.manager.define_atomic("double", 8, 8)
    
    def test_define_union_basic(self):
        """Prueba la definicion basica de un union."""
        result = self.manager.define_union("bar", ["int", "double"])
        self.assertIn("OK", result)
        self.assertIn("bar", self.manager.types)
    
    def test_define_union_empty(self):
        """Prueba que un union no puede estar vacio."""
        result = self.manager.define_union("empty", [])
        self.assertIn("ERROR", result)
    
    def test_define_union_undefined_variant(self):
        """Prueba que todas las variantes deben estar definidas."""
        result = self.manager.define_union("bad", ["int", "undefined_type"])
        self.assertIn("ERROR", result)
    
    def test_union_size_calculation(self):
        """Prueba el calculo del tamano de un union."""
        # Union de int (4 bytes) y double (8 bytes) = 8 bytes
        self.manager.define_union("bar", ["int", "double"])
        info = self.manager.get_type_info("bar")
        
        self.assertIsNotNone(info)
        self.assertEqual(info[0], 8)  # tamano = max(4, 8)
        self.assertEqual(info[1], 8)  # alineacion = max(4, 8)
    
    def test_union_with_struct(self):
        """Prueba union con un struct."""
        self.manager.define_struct("foo", ["int", "int"])
        result = self.manager.define_union("bar", ["int", "foo"])
        self.assertIn("OK", result)


class TestDescribeCommand(unittest.TestCase):
    """Pruebas para el comando DESCRIBIR."""
    
    def setUp(self):
        """Inicializa un manejador con tipos de ejemplo."""
        self.manager = TypeManager()
        self.manager.define_atomic("char", 1, 1)
        self.manager.define_atomic("int", 4, 4)
        self.manager.define_atomic("double", 8, 8)
    
    def test_describe_undefined_type(self):
        """Prueba describir un tipo no definido."""
        result = self.manager.describe_type("undefined")
        self.assertIn("ERROR", result)
    
    def test_describe_atomic(self):
        """Prueba describir un tipo atomico."""
        result = self.manager.describe_type("int")
        self.assertIn("ATOMICO", result)
        self.assertIn("4 bytes", result)
    
    def test_describe_struct(self):
        """Prueba describir un struct."""
        self.manager.define_struct("foo", ["char", "int"])
        result = self.manager.describe_type("foo")
        
        self.assertIn("STRUCT", result)
        self.assertIn("SIN EMPAQUETAR", result)
        self.assertIn("EMPAQUETADO", result)
        self.assertIn("REORDENADO", result)
    
    def test_describe_union(self):
        """Prueba describir un union."""
        self.manager.define_union("bar", ["int", "double"])
        result = self.manager.describe_type("bar")
        
        self.assertIn("UNION", result)
        self.assertIn("8 bytes", result)


class TestAlignment(unittest.TestCase):
    """Pruebas para calculos de alineacion."""
    
    def setUp(self):
        """Inicializa un manejador."""
        self.manager = TypeManager()
    
    def test_align_offset_already_aligned(self):
        """Prueba alinear un offset que ya esta alineado."""
        result = self.manager._align_offset(8, 4)
        self.assertEqual(result, 8)
    
    def test_align_offset_not_aligned(self):
        """Prueba alinear un offset que no esta alineado."""
        result = self.manager._align_offset(5, 4)
        self.assertEqual(result, 8)
        
        result = self.manager._align_offset(1, 8)
        self.assertEqual(result, 8)
    
    def test_align_offset_alignment_one(self):
        """Prueba alineacion de 1 (siempre alineado)."""
        result = self.manager._align_offset(7, 1)
        self.assertEqual(result, 7)


class TestCLI(unittest.TestCase):
    """Pruebas para la interfaz de linea de comandos."""
    
    def setUp(self):
        """Inicializa la CLI."""
        self.cli = TypeManagerCLI()
    
    def test_parse_atomico(self):
        """Prueba parsear el comando ATOMICO."""
        result = self.cli.parse_command("ATOMICO int 4 4")
        self.assertIn("OK", result)
    
    def test_parse_atomico_invalid(self):
        """Prueba parsear ATOMICO con argumentos invalidos."""
        result = self.cli.parse_command("ATOMICO int")
        self.assertIn("ERROR", result)
        
        result = self.cli.parse_command("ATOMICO int abc 4")
        self.assertIn("ERROR", result)
    
    def test_parse_struct(self):
        """Prueba parsear el comando STRUCT."""
        self.cli.parse_command("ATOMICO char 1 1")
        self.cli.parse_command("ATOMICO int 4 4")
        result = self.cli.parse_command("STRUCT foo char int")
        self.assertIn("OK", result)
    
    def test_parse_struct_invalid(self):
        """Prueba parsear STRUCT con argumentos invalidos."""
        result = self.cli.parse_command("STRUCT foo")
        self.assertIn("ERROR", result)
    
    def test_parse_union(self):
        """Prueba parsear el comando UNION."""
        self.cli.parse_command("ATOMICO int 4 4")
        self.cli.parse_command("ATOMICO double 8 8")
        result = self.cli.parse_command("UNION bar int double")
        self.assertIn("OK", result)
    
    def test_parse_union_invalid(self):
        """Prueba parsear UNION con argumentos invalidos."""
        result = self.cli.parse_command("UNION bar")
        self.assertIn("ERROR", result)
    
    def test_parse_describir(self):
        """Prueba parsear el comando DESCRIBIR."""
        self.cli.parse_command("ATOMICO int 4 4")
        result = self.cli.parse_command("DESCRIBIR int")
        self.assertIn("ATOMICO", result)
    
    def test_parse_describir_invalid(self):
        """Prueba parsear DESCRIBIR con argumentos invalidos."""
        result = self.cli.parse_command("DESCRIBIR")
        self.assertIn("ERROR", result)
    
    def test_parse_salir(self):
        """Prueba parsear el comando SALIR."""
        result = self.cli.parse_command("SALIR")
        self.assertFalse(self.cli.running)
    
    def test_parse_unknown_command(self):
        """Prueba parsear un comando desconocido."""
        result = self.cli.parse_command("COMANDO_INVALIDO")
        self.assertIn("ERROR", result)
    
    def test_parse_empty_command(self):
        """Prueba parsear un comando vacio."""
        result = self.cli.parse_command("")
        self.assertIsNone(result)
    
    def test_case_insensitive(self):
        """Prueba que los comandos no son sensibles a mayusculas."""
        result = self.cli.parse_command("atomico int 4 4")
        self.assertIn("OK", result)
        
        result = self.cli.parse_command("AtOmIcO char 1 1")
        self.assertIn("OK", result)


class TestComplexScenarios(unittest.TestCase):
    """Pruebas de escenarios complejos."""
    
    def setUp(self):
        """Inicializa un manejador con tipos complejos."""
        self.manager = TypeManager()
        self.manager.define_atomic("char", 1, 1)
        self.manager.define_atomic("short", 2, 2)
        self.manager.define_atomic("int", 4, 4)
        self.manager.define_atomic("long", 8, 8)
    
    def test_complex_struct(self):
        """Prueba un struct complejo con multiples campos."""
        # struct con: char, char, short, int, long
        self.manager.define_struct("complex", ["char", "char", "short", "int", "long"])
        info = self.manager.get_type_info("complex")
        
        self.assertIsNotNone(info)
        self.assertGreater(info[0], 0)  # tiene un tamano positivo
    
    def test_nested_structs(self):
        """Prueba structs anidados multiples niveles."""
        self.manager.define_struct("level1", ["char", "int"])
        self.manager.define_struct("level2", ["level1", "short"])
        self.manager.define_struct("level3", ["level2", "long"])
        
        info = self.manager.get_type_info("level3")
        self.assertIsNotNone(info)
    
    def test_union_of_structs(self):
        """Prueba union de structs."""
        self.manager.define_struct("small", ["char", "char"])
        self.manager.define_struct("large", ["long", "long"])
        self.manager.define_union("mixed", ["small", "large"])
        
        info = self.manager.get_type_info("mixed")
        self.assertIsNotNone(info)
    
    def test_struct_of_unions(self):
        """Prueba struct que contiene unions."""
        self.manager.define_union("variant", ["int", "long"])
        self.manager.define_struct("container", ["char", "variant"])
        
        info = self.manager.get_type_info("container")
        self.assertIsNotNone(info)
    
    def test_example_from_exam(self):
        """Prueba los ejemplos del enunciado del examen."""
        # ATOMICO char 1 2
        self.manager.define_atomic("char", 1, 2)
        
        # ATOMICO int 4 4
        self.manager.define_atomic("int", 4, 4)
        
        # STRUCT foo char int
        result = self.manager.define_struct("foo", ["char", "int"])
        self.assertIn("OK", result)
        
        # UNION bar int foo int
        result = self.manager.define_union("bar", ["int", "foo", "int"])
        self.assertIn("OK", result)
        
        # Verificar que se pueden describir
        foo_desc = self.manager.describe_type("foo")
        self.assertIn("STRUCT", foo_desc)
        
        bar_desc = self.manager.describe_type("bar")
        self.assertIn("UNION", bar_desc)


class TestEdgeCases(unittest.TestCase):
    """Pruebas de casos extremos."""
    
    def setUp(self):
        """Inicializa un manejador."""
        self.manager = TypeManager()
    
    def test_type_with_alignment_larger_than_size(self):
        """Prueba tipo con alineacion mayor que tamano."""
        # Esto es valido en algunos sistemas
        result = self.manager.define_atomic("weird", 1, 4)
        self.assertIn("OK", result)
    
    def test_struct_single_field(self):
        """Prueba struct con un solo campo."""
        self.manager.define_atomic("int", 4, 4)
        result = self.manager.define_struct("single", ["int"])
        self.assertIn("OK", result)
    
    def test_union_single_variant(self):
        """Prueba union con una sola variante."""
        self.manager.define_atomic("int", 4, 4)
        result = self.manager.define_union("single", ["int"])
        self.assertIn("OK", result)
    
    def test_struct_all_same_type(self):
        """Prueba struct con todos los campos del mismo tipo."""
        self.manager.define_atomic("int", 4, 4)
        self.manager.define_struct("array_like", ["int", "int", "int", "int"])
        
        size, alignment, wasted = self.manager._calculate_struct_unpacked(["int", "int", "int", "int"])
        self.assertEqual(size, 16)
        self.assertEqual(wasted, 0)

def run_tests():
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Agregar todas las clases de prueba
    suite.addTests(loader.loadTestsFromTestCase(TestAtomicTypes))
    suite.addTests(loader.loadTestsFromTestCase(TestStructTypes))
    suite.addTests(loader.loadTestsFromTestCase(TestUnionTypes))
    suite.addTests(loader.loadTestsFromTestCase(TestDescribeCommand))
    suite.addTests(loader.loadTestsFromTestCase(TestAlignment))
    suite.addTests(loader.loadTestsFromTestCase(TestCLI))
    suite.addTests(loader.loadTestsFromTestCase(TestComplexScenarios))
    suite.addTests(loader.loadTestsFromTestCase(TestEdgeCases))
    
    # Ejecutar pruebas
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Mostrar resumen
    print("\n" + "=" * 70)
    print("RESUMEN DE PRUEBAS")
    print("=" * 70)
    print(f"Pruebas ejecutadas: {result.testsRun}")
    print(f"Exitosas: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Fallidas: {len(result.failures)}")
    print(f"Errores: {len(result.errors)}")
    print("=" * 70)
    
    if result.wasSuccessful():
        print("TODAS LAS PRUEBAS PASARON")
    else:
        print("ALGUNAS PRUEBAS FALLARON")
    print()
    
    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)

