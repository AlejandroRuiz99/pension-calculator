# 🚀 Despliegue en Heroku - Simulador de Pensiones

Este documento explica cómo desplegar la API del Simulador de Pensiones en Heroku.

## 📋 Requisitos Previos

- Cuenta de Heroku ([heroku.com](https://heroku.com))
- Heroku CLI instalado ([CLI de Heroku](https://devcenter.heroku.com/articles/heroku-cli))
- Git configurado

## 🛠️ Archivos de Configuración Incluidos

### Archivos Heroku
- **`Procfile`** - Define cómo ejecutar la aplicación
- **`runtime.txt`** - Especifica la versión de Python
- **`requirements.txt`** - Dependencias de Python
- **`app.json`** - Configuración de la aplicación

### Configuración de la API
- **Variables de entorno** configuradas para producción
- **CORS** configurado según entorno
- **Logging** optimizado para producción
- **Puerto dinámico** de Heroku

## 🚀 Despliegue Paso a Paso

### 1. Preparar el repositorio
```bash
# Clonar o navegar al directorio del proyecto
cd pension-calculator

# Inicializar Git (si no está inicializado)
git init
git add .
git commit -m "Initial commit - Pension Calculator API"
```

### 2. Crear aplicación en Heroku
```bash
# Instalar Heroku CLI y hacer login
heroku login

# Crear nueva aplicación (cambiar 'tu-app-name' por un nombre único)
heroku create tu-app-name

# O usar nombre automático
heroku create
```

### 3. Configurar variables de entorno
```bash
# Configurar entorno de producción
heroku config:set ENVIRONMENT=production
heroku config:set DEBUG=false

# Verificar configuración
heroku config
```

### 4. Desplegar
```bash
# Hacer push a Heroku
git push heroku main

# Ver logs en tiempo real
heroku logs --tail
```

### 5. Verificar despliegue
```bash
# Abrir la aplicación en el navegador
heroku open

# O visitar manualmente
https://tu-app-name.herokuapp.com
```

## 📊 Endpoints Disponibles

Una vez desplegado, la API estará disponible en:

### Documentación
- **Swagger UI**: `https://tu-app-name.herokuapp.com/docs`
- **ReDoc**: `https://tu-app-name.herokuapp.com/redoc`

### Endpoints Principales
- **`GET /`** - Información general de la API
- **`GET /health`** - Health check
- **`POST /simular-pension`** - Simular cálculo de pensión
- **`GET /info/tipos-jubilacion`** - Tipos de jubilación disponibles
- **`GET /info/requisitos/{tipo}`** - Requisitos por tipo

## 🔧 Configuración de Producción

### Variables de Entorno
```bash
# Configuraciones recomendadas
heroku config:set ENVIRONMENT=production
heroku config:set DEBUG=false
heroku config:set LOG_LEVEL=info
```

### CORS
En producción, actualizar los dominios permitidos en `main.py`:
```python
allowed_origins = [
    "https://tu-dominio-frontend.com",
    "https://www.tu-dominio-frontend.com"
]
```

## 📈 Monitoreo

### Ver logs
```bash
# Logs en tiempo real
heroku logs --tail

# Logs específicos
heroku logs --source app --dyno web

# Logs con filtro
heroku logs --grep "ERROR"
```

### Métricas
- Acceder al dashboard de Heroku para métricas de CPU, memoria y throughput
- Configurar alertas en caso de errores

## 🔄 Actualizaciones

### Desplegar nuevas versiones
```bash
# Hacer cambios en el código
git add .
git commit -m "Descripción de cambios"
git push heroku main

# Ver el progreso del despliegue
heroku logs --tail
```

### Rollback
```bash
# Ver releases anteriores
heroku releases

# Hacer rollback a versión anterior
heroku rollback v123
```

## 🔍 Troubleshooting

### Problemas Comunes

**1. Error de puerto**
- Heroku asigna puerto dinámicamente
- Verificar que se usa `PORT` de variable de entorno

**2. Dependencias faltantes**
```bash
# Regenerar requirements.txt
pip freeze > requirements.txt
git add requirements.txt
git commit -m "Update requirements"
git push heroku main
```

**3. Error de memoria**
- Subir a plan superior si es necesario
- Optimizar carga de configuraciones

**4. Ver errores detallados**
```bash
heroku logs --tail
heroku ps:exec
```

## 💰 Costos

### Plan Gratuito (Eco)
- 550-1000 horas gratuitas/mes
- Aplicación duerme después de 30 min de inactividad
- Suficiente para desarrollo y testing

### Plan Pagado (Basic)
- $7/mes aproximadamente
- Sin hibernación
- Métricas avanzadas

## 🔒 Seguridad

### Recomendaciones
1. **Variables de entorno** para datos sensibles
2. **HTTPS** habilitado por defecto en Heroku
3. **CORS** configurado correctamente
4. **Rate limiting** (implementar si es necesario)

## 📝 Logs y Debugging

```bash
# Diferentes tipos de logs
heroku logs --source heroku          # Logs de la plataforma
heroku logs --source app             # Logs de la aplicación
heroku logs --dyno web.1             # Logs de dyno específico
```

## 🎯 Ejemplo de Uso

Una vez desplegado:

```bash
# Test de health check
curl https://tu-app-name.herokuapp.com/health

# Test de simulación
curl -X POST https://tu-app-name.herokuapp.com/simular-pension \
  -H "Content-Type: application/json" \
  -d '{
    "fecha_nacimiento": "1965-03-01",
    "fecha_jubilacion_deseada": "2028-03-01",
    "sexo": "M",
    "carencia_generica": 17921,
    "carencia_especifica": 5480,
    "base_reguladora": 1853.87,
    "tipo_jubilacion": "anticipada_voluntaria",
    "otras_rentas_anuales": 0
  }'
```

¡La API estará lista para usar en producción! 🎉
