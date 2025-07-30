# 🧪 Test Runner - Simulador de Pensiones

## 📋 Descripción

Runner de tests robusto y elegante para validar la funcionalidad del simulador de pensiones. Permite ejecutar test cases con tolerancias configurables, manejo exhaustivo de errores y feedback detallado.

## ✨ Características

- ✅ **Validación con tolerancias**: ±300€ en pensión final, ±7% en porcentajes (configurables)
- 🎯 **Manejo de errores exhaustivo**: Valida que se produzcan los errores esperados
- 🌈 **Output colorizado**: Terminal con colores para mejor legibilidad
- ⚡ **Ejecución rápida**: Requests paralelos y timeouts configurables
- 📊 **Reportes detallados**: Estadísticas completas y diagnósticos de fallos
- 🔧 **Altamente configurable**: URLs, tolerancias, filtros y modos de ejecución

## 🚀 Uso Rápido

### Instalación de dependencias
```bash
pip install colorama requests
```

### Ejecución básica
```bash
# Ejecutar todos los tests de Jubilación Anticipada Voluntaria
python test_runner.py

# O usando el script helper con más opciones
python run_tests.py
```

## 🔧 Configuración

### Tolerancias por defecto
- **Pensión final**: ±300€
- **Porcentajes**: ±7%

### URLs por defecto
- **API**: `http://localhost:8000`

## 📝 Opciones de ejecución

### Script helper (`run_tests.py`)

```bash
# Ejecutar con tolerancias personalizadas
python run_tests.py --tolerancia-pension 500 --tolerancia-porcentaje 5

# Modo verbose (mostrar detalles de tests exitosos)
python run_tests.py --verbose

# Modo debug (mostrar JSON requests)
python run_tests.py --debug

# Filtrar tests por nombre
python run_tests.py --filtro "ERROR"

# API personalizada
python run_tests.py --url http://mi-api.local:8080

# Ver todas las opciones
python run_tests.py --help
```

### Argumentos disponibles

| Argumento | Descripción | Default |
|-----------|-------------|---------|
| `--suite` | Suite a ejecutar (jav, jai, ordinaria, etc.) | `jav` |
| `--tolerancia-pension` | Tolerancia pensión en euros | `300.0` |
| `--tolerancia-porcentaje` | Tolerancia porcentajes | `7.0` |
| `--url` | URL base de la API | `http://localhost:8000` |
| `--timeout` | Timeout en segundos | `30` |
| `--verbose` | Mostrar detalles de tests exitosos | `False` |
| `--debug` | Mostrar requests JSON | `False` |
| `--solo-errores` | Mostrar solo tests que fallan | `False` |
| `--filtro` | Filtrar tests por nombre | `None` |

## 📊 Ejemplo de Output

```
============================================================
      🧪 EJECUTANDO JUBILACIÓN ANTICIPADA VOLUNTARIA       
============================================================
Total de test cases: 26

[01] Ejecutando: JAV_001_ERROR_Anticipacion_Excesiva_48_Meses
    ✅ ÉXITO (0.15s)

[02] Ejecutando: JAV_004_Trabajador_64_años
    ❌ FALLO (0.12s)
    Fallos de validación: 1
  → Pensión: esperada=3103.49€, obtenida=3200.00€, diferencia=96.51€

--------------------------------------------------
📊 RESUMEN FINAL - JUBILACIÓN ANTICIPADA VOLUNTARIA
--------------------------------------------------
Tests ejecutados: 26
Exitosos: 20
Fallidos: 6
Tiempo total: 3.45s
Tasa de éxito: 76.9%

❌ DETALLES DE FALLOS
• JAV_004_Trabajador_64_años: Fallos de validación: 1
• JAV_007_Caso_Limite_Base_Alta: Fallos de validación: 1
```

## 🎯 Tipos de validación

### 1. **Tests exitosos** ✅
Cuando los valores obtenidos están dentro de las tolerancias especificadas.

### 2. **Tests con errores esperados** ✅
Cuando se espera que la API devuelva un error y efectivamente lo hace.

### 3. **Fallos de validación** ❌
Cuando los valores superan las tolerancias configuradas.

### 4. **Errores de conexión** 🌐
Cuando no se puede conectar con la API.

### 5. **Errores de API** 🔥
Cuando la API devuelve errores HTTP inesperados.

## 🔍 Validaciones realizadas

### Para tests exitosos:
- **Pensión final**: Compara con tolerancia en euros
- **Porcentaje aplicado**: Compara con tolerancia porcentual
- **Porcentaje anticipación**: Informativo (se extrae pero no se valida estrictamente)

### Para tests de error:
- **Verificación de error esperado**: Confirma que se produce el error cuando debe producirse
- **Verificación de éxito inesperado**: Detecta cuando no se produce error esperado
- **Análisis de mensajes de error**: Extrae y muestra mensajes descriptivos

## 🛠️ Estructura del código

### Componentes principales:

1. **`Config`**: Configuración centralizada
2. **`Logger`**: Sistema de logging con colores
3. **`ValidadorResultados`**: Lógica de validación con tolerancias
4. **`ClienteAPI`**: Cliente HTTP para comunicarse con la API
5. **`TestExecutor`**: Ejecutor individual de test cases
6. **`TestRunner`**: Orquestador principal

### Modelos de datos:

- **`ResultadoTest`**: Resultado de un test individual
- **`ResumenEjecucion`**: Estadísticas de la suite completa
- **`TipoResultado`**: Enum con tipos de resultado posibles

## 🎨 Personalización

### Modificar tolerancias por código:
```python
from test_runner import Config

Config.TOLERANCIA_PENSION_EUROS = 500.0
Config.TOLERANCIA_PORCENTAJE = 5.0
```

### Añadir nuevas validaciones:
Extender la clase `ValidadorResultados` con nuevos métodos de validación.

### Customizar output:
Modificar la clase `Logger` para cambiar colores o formato.

## 🐛 Troubleshooting

### Error: "No se puede conectar con la API"
- Verificar que la API está ejecutándose
- Comprobar la URL con `--url`
- Verificar firewall/permisos de red

### Error: "Error importando test cases"
- Verificar que existe el archivo `ejemplos/test_cases_anticipada_voluntaria.py`
- Comprobar que el import es correcto

### Tests fallan por tolerancias
- Ajustar tolerancias con `--tolerancia-pension` y `--tolerancia-porcentaje`
- Usar `--debug` para ver las requests enviadas
- Verificar que la API está calculando correctamente

## 📈 Mejores prácticas

1. **Ejecutar antes de commits**: Validar que no se rompan tests existentes
2. **Usar tolerancias apropiadas**: No muy estrictas ni muy laxas
3. **Revisar fallos regularmente**: Analizar patrones en tests que fallan
4. **Filtrar por casos específicos**: Usar `--filtro` para tests específicos
5. **Modo verbose para debugging**: Usar `--verbose` para análisis detallado

## 🔄 Códigos de salida

- **0**: Todos los tests pasaron exitosamente
- **1**: Hubo fallos o errores en los tests

Útil para integración con CI/CD:
```bash
python run_tests.py || echo "Tests fallaron!"
```

## 🚧 Extensiones futuras

- Soporte para múltiples suites de tests
- Reportes en formato JSON/XML
- Integración con sistemas de CI/CD
- Métricas de performance y trending
- Comparación histórica de resultados 