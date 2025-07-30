# Reglas del Sistema de Cálculo de Pensiones de Jubilación

## Introducción

Este documento describe en lenguaje natural todas las reglas implementadas en el sistema de cálculo de pensiones de jubilación en España. Las reglas están basadas en la normativa oficial vigente y organizadas por categorías para facilitar su revisión por parte de expertos legales.

## Fuentes Normativas

- **Ley General de la Seguridad Social (LGSS)** - Real Decreto Legislativo 8/2015
- **Ley 21/2021** de garantía del poder adquisitivo de las pensiones
- **Real Decreto 35/2025** sobre limitación de cuantías y revalorización
- **Real Decreto-ley 2/2023** de reformas adicionales
- **Real Decreto-ley 11/2024** de modificaciones recientes

## Reglas Generales de Validación

### R001: Carencia Genérica Mínima
**Descripción:** Todo solicitante debe tener al menos 15 años de cotización efectiva.
**Fundamento Legal:** Art. 205 LGSS
**Aplicación:** Se aplica a todos los tipos de jubilación sin excepción.

### R002: Carencia Específica Mínima
**Descripción:** Al menos 2 años de los 15 años de carencia genérica deben estar comprendidos en los 15 años inmediatamente anteriores al momento de causar la pensión.
**Fundamento Legal:** Art. 205 LGSS
**Aplicación:** Se aplica a todos los tipos de jubilación.

## Reglas de Jubilación Ordinaria

### R010: Edad Ordinaria Fija (2027 en adelante)
**Descripción:** A partir de 2027, la edad ordinaria de jubilación será de 67 años, o 65 años si se acreditan al menos 38 años y 6 meses de cotización.
**Fundamento Legal:** Disposición Transitoria 7ª LGSS
**Aplicación:** Para jubilaciones a partir del 1 de enero de 2027.

### R011: Edad Ordinaria Transitoria (2024-2026)
**Descripción:** Durante el período transitorio:
- 2024: 66 años y 6 meses (o 65 con 38 años y 3 meses cotizados)
- 2025: 66 años y 8 meses (o 65 con 38 años y 3 meses cotizados)
- 2026: 66 años y 10 meses (o 65 con 38 años y 3 meses cotizados)
**Fundamento Legal:** Disposición Transitoria 7ª LGSS
**Aplicación:** Para jubilaciones entre 2024 y 2026.

## Reglas de Jubilación Anticipada Involuntaria

### R020: Límite de Anticipación
**Descripción:** La jubilación puede anticiparse como máximo 4 años (48 meses) respecto a la edad ordinaria aplicable.
**Fundamento Legal:** Art. 207.1 LGSS
**Aplicación:** Límite absoluto para cualquier anticipación involuntaria.

### R021: Carencia Mínima Específica
**Descripción:** Se requieren al menos 33 años de cotización efectiva, sin incluir proporcionalidad de pagas extras. Se puede incluir máximo 1 año de servicio militar obligatorio.
**Fundamento Legal:** Art. 207.1 LGSS
**Aplicación:** Requisito obligatorio para acceder a jubilación anticipada involuntaria.

### R022: Inscripción en Desempleo
**Descripción:** El trabajador debe estar inscrito como demandante de empleo al menos 6 meses antes de la solicitud de jubilación.
**Fundamento Legal:** Art. 207.1 LGSS
**Aplicación:** Acreditar mediante certificado del SEPE.

### R023: Causas Válidas de Cese
**Descripción:** El cese debe deberse a alguna de las siguientes causas:
- Despido colectivo por causas económicas, técnicas, organizativas o de producción (Art. 51 ET)
- Despido objetivo individual (Art. 52 ET)
- Extinción por resolución judicial en procedimiento concursal
- Muerte, jubilación o incapacidad del empresario individual
- Fuerza mayor constatada por autoridad laboral
- Extinción voluntaria por movilidad geográfica, modificaciones sustanciales o incumplimientos graves (Art. 40.1, 41.3 ó 50 ET)
- Cese por violencia de género (Art. 49.1.m ET)
**Fundamento Legal:** Art. 207.1 LGSS
**Aplicación:** Una de estas causas debe ser acreditada documentalmente.



## Reglas de Jubilación Anticipada Voluntaria

### R030: Límite de Anticipación Voluntaria
**Descripción:** La jubilación voluntaria puede anticiparse como máximo 2 años (24 meses) respecto a la edad ordinaria aplicable.
**Fundamento Legal:** Art. 208.1 LGSS
**Aplicación:** Límite absoluto para cualquier anticipación voluntaria.

### R031: Carencia Mínima Voluntaria
**Descripción:** Se requieren al menos 35 años de cotización efectiva, sin incluir proporcionalidad de pagas extras.
**Fundamento Legal:** Art. 208.1 LGSS
**Aplicación:** Requisito más exigente que la anticipada involuntaria.

### R032: Pensión Mínima Requerida
**Descripción:** La pensión resultante no puede ser inferior a la pensión mínima que correspondería al cumplir la edad ordinaria.
**Fundamento Legal:** Art. 208.1 LGSS
**Aplicación:** Se verifica en el cálculo final antes de conceder la jubilación.

## Reglas de Jubilación Parcial

### R040: Parcial Sin Relevo - Edad Ordinaria
**Descripción:** La jubilación parcial sin contrato de relevo solo es posible al alcanzar la edad ordinaria de jubilación.
**Fundamento Legal:** Art. 215 LGSS
**Aplicación:** No permite anticipación de edad.

### R041: Parcial Con Relevo - Requisitos
**Descripción:** La jubilación parcial con contrato de relevo permite anticipar hasta 3 años (36 meses) la edad ordinaria, pero requiere:
- 33 años de cotización efectiva (25 años si discapacidad ≥33%)
- 6 años de antigüedad en la empresa
- Contrato de relevo indefinido a jornada completa
**Fundamento Legal:** Art. 215 LGSS, Disposición Transitoria 4ª
**Aplicación:** Todos los requisitos deben cumplirse simultáneamente.

### R042: Reducción de Jornada
**Descripción:** La reducción de jornada debe estar entre un mínimo del 25% y un máximo del 75%. (El límite del 85% se eliminó en abril de 2025)
**Fundamento Legal:** Art. 215 LGSS, RDL 11/2024
**Aplicación:** Porcentaje fijo que se mantiene durante toda la jubilación parcial.

### R043: Limitación Primer Año
**Descripción:** Si la jubilación parcial se anticipa más de 2 años respecto a la edad ordinaria, durante el primer año la reducción máxima es del 33%.
**Fundamento Legal:** Art. 215.2 LGSS
**Aplicación:** Solo para anticipaciones superiores a 24 meses.

## Reglas de Jubilación Demorada

### R050: Edad Superior a Ordinaria
**Descripción:** Para acceder a jubilación demorada, la edad de jubilación debe ser superior a la edad ordinaria que correspondía al trabajador.
**Fundamento Legal:** Art. 210 LGSS
**Aplicación:** Requisito básico para cualquier demora.

### R051: Requisitos Cumplidos a Edad Ordinaria
**Descripción:** El trabajador debe haber cumplido los requisitos básicos (15 años cotizados) en la fecha en que alcanzó la edad ordinaria.
**Fundamento Legal:** Art. 210 LGSS
**Aplicación:** Validación retroactiva de requisitos.

## Reglas de Cálculo

### R100: Porcentaje Base por Años Cotizados
**Descripción:** El porcentaje aplicable a la base reguladora se calcula según los años cotizados:
- **A partir de 2027:** 50% con 15 años + 0,19% por cada mes adicional (meses 1-248) + 0,18% por cada mes adicional (meses 249-264). Máximo 100% con 37 años.
- **2023-2026 (transitorio):** 50% con 15 años + 0,21% por cada mes adicional (meses 1-49) + 0,19% por cada mes adicional (meses 50-258). Máximo 100% con 36,5 años.
**Fundamento Legal:** Art. 209 LGSS, Ley 21/2021
**Aplicación:** Solo se cuentan meses completos de cotización.

### R101: Coeficientes Reductores por Anticipación
**Descripción:** Se aplican coeficientes reductores mensuales según el tipo de anticipación, meses de anticipo y años cotizados. Los coeficientes son más favorables para carreras más largas y menos favorables para la anticipación voluntaria que para la involuntaria.
**Fundamento Legal:** Art. 207.2 y 208.2 LGSS, Ley 21/2021
**Aplicación:** Se aplican sobre la pensión calculada o sobre el tope máximo si procediera.

### R102: Incrementos por Demora
**Descripción:** Por cada año completo de demora se aplica un incremento del 4% sobre la pensión. Si el trabajador tenía 44,5 años o más cotizados al alcanzar la edad ordinaria, se añade un 10% adicional al incremento.
**Fundamento Legal:** Art. 210 LGSS, Ley 21/2021
**Aplicación:** El trabajador puede optar por incremento porcentual, pago único o combinación.

### R103: Aplicación de Topes
**Descripción:** 
- **Tope máximo 2025:** 45.746,40€ anuales (3.267,60€ mensuales en 14 pagas)
- **Pensiones mínimas 2025:** Valor estándar según edad:
  - 65+ años: 12.241,60€ anuales
  - Menos de 65 años: 11.452,00€ anuales
- **Complemento a mínimos:** Solo si otras rentas no superan límites establecidos
**Fundamento Legal:** Art. 57-59 LGSS, RD 35/2025
**Aplicación:** Los topes se actualizan anualmente.

### R104: Cálculo Específico Jubilación Parcial
**Descripción:** En jubilación parcial, la pensión se calcula aplicando el porcentaje de reducción de jornada sobre la pensión que correspondería a jubilación completa.
**Fundamento Legal:** Art. 215 LGSS
**Aplicación:** Durante la jubilación parcial se cobra el porcentaje correspondiente a la reducción de jornada.

## Reglas de Cotización Durante Jubilación Parcial

### R105: Cotización por Jornada Completa
**Descripción:** Durante la jubilación parcial (tanto trabajador como empresa) deben cotizar como si el trabajador estuviera a jornada completa, independientemente del porcentaje trabajado.
**Fundamento Legal:** Art. 215 LGSS, reforma 2021
**Aplicación:** Obligatorio desde abril de 2025 para todas las nuevas jubilaciones parciales.

## Observaciones Importantes

1. **Principio de Legalidad:** Todas las reglas están extraídas directamente de la normativa oficial vigente.

2. **Jerarquía Normativa:** En caso de conflicto, prevalece la norma de rango superior y la más reciente.

3. **Aplicación Temporal:** Las reglas transitorias se aplican según la fecha de jubilación, no de nacimiento.

4. **Interpretación:** Ante dudas interpretativas, se aplicará el criterio más favorable al trabajador dentro del marco legal.

5. **Actualizaciones:** Los importes económicos (topes, mínimas) se actualizan anualmente mediante Real Decreto.

## Control de Versiones

- **Versión 1.0:** Implementación inicial basada en normativa vigente enero 2025
- **Fuente:** Documentación oficial extraída del BOE y Seguridad Social
- **Próxima Revisión:** Enero 2026 o ante cambios normativos

---

*Este documento está destinado a la revisión por parte de expertos legales y debe actualizarse ante cualquier modificación normativa. Para consultas específicas, remitirse a las fuentes oficiales citadas.* 