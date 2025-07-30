# 📋 TEST CASES - ESTRUCTURA ORGANIZADA

## 🎯 Descripción

Los test cases han sido reorganizados en archivos separados por tipo de jubilación para mejor organización y mantenimiento.

## 📁 Estructura de Archivos

```
ejemplos/
├── test_bateria_pruebas.py                    # 🧪 Script principal de pruebas
├── test_cases_ordinaria.py                    # 📝 Test cases jubilación ordinaria
├── test_cases_anticipada_involuntaria.py      # 📝 Test cases jubilación anticipada involuntaria
├── test_cases_anticipada_voluntaria.py        # 📝 Test cases jubilación anticipada voluntaria
├── test_cases_demorada.py                     # 📝 Test cases jubilación demorada
└── README_TEST_CASES.md                       # 📚 Esta documentación
```

## 🚀 Uso

### Ejecutar Todos los Tests
```bash
python ejemplos/test_bateria_pruebas.py
```

### Listar Tests Disponibles
```bash
python ejemplos/test_bateria_pruebas.py listar
```

### Ejecutar Test Específico
```bash
python ejemplos/test_bateria_pruebas.py test nombre_del_test
```

### Ver Detalles de un Test
```bash
python ejemplos/test_bateria_pruebas.py detalles nombre_del_test
```

## ➕ Cómo Añadir Nuevos Test Cases

### 1. Elegir el Archivo Apropiado
- **Jubilación Ordinaria**: `test_cases_ordinaria.py`
- **Jubilación Anticipada Involuntaria**: `test_cases_anticipada_involuntaria.py`
- **Jubilación Anticipada Voluntaria**: `test_cases_anticipada_voluntaria.py`
- **Jubilación Demorada**: `test_cases_demorada.py`

### 2. Copiar la Plantilla
Cada archivo tiene una plantilla comentada al final. Simplemente:
1. Descomenta la plantilla
2. Cambia el nombre por uno único
3. Rellena los datos de entrada
4. Define los resultados esperados
5. Guarda el archivo

### 3. Ejemplo de Test Case

```python
TestCase(
    nombre="mi_test_unico",
    descripcion="Descripción del caso",
    entrada={
        "fecha_nacimiento": "1965-05-15",
        "fecha_jubilacion_deseada": "2030-05-15",
        "sexo": "M",
        "carencia_generica": 12000,
        "carencia_especifica": 5400,
        "base_reguladora": "2800.00",
        "tipo_jubilacion": "ordinaria",
        "otras_rentas_anuales": "0"
    },
    esperado=ResultadoEsperado(
        porcentaje_aplicado=85.0,
        porcentaje_anticipada=100.0,
        pension_final=2380.0,
        observaciones="Observaciones opcionales"
    ),
    activo=True
),
```

## 🔧 Configuración

### Tolerancias de Prueba
En `test_bateria_pruebas.py` puedes ajustar:
- `TOLERANCIA_PORCENTAJE = 2.0`  # ± 2% en porcentajes
- `TOLERANCIA_PENSION = 100.0`   # ± 100€ en importes

### URL de la API
- `API_BASE_URL = "http://localhost:8000"`

## 📊 Estado Actual

Los archivos contienen:
- **Jubilación Ordinaria**: 2 test cases
- **Jubilación Anticipada Involuntaria**: 2 test cases  
- **Jubilación Anticipada Voluntaria**: 1 test case
- **Jubilación Demorada**: 1 test case

**Total**: 6 test cases

## 🎉 Ventajas de la Nueva Estructura

✅ **Organización**: Cada tipo de jubilación en su propio archivo
✅ **Mantenimiento**: Fácil localizar y modificar test cases específicos  
✅ **Escalabilidad**: Fácil añadir nuevos tipos de jubilación
✅ **Claridad**: Plantillas específicas para cada tipo
✅ **Compatibilidad**: El script principal funciona igual que antes 