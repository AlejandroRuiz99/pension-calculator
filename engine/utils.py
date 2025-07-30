"""
Utilidades comunes para el motor de reglas de pensiones
Funciones auxiliares y constantes compartidas
"""

from datetime import date, datetime
from decimal import Decimal
from typing import Union


def dias_a_anos(dias: int) -> float:
    """
    Convertir días cotizados a años (365 días exactos por año)
    
    Args:
        dias: Número de días cotizados
        
    Returns:
        Años equivalentes (float)
    """
    return dias / 365.0


def anos_a_dias(anos: float) -> int:
    """
    Convertir años a días cotizados (365 días exactos por año)
    
    Args:
        anos: Número de años
        
    Returns:
        Días equivalentes (int)
    """
    return int(anos * 365)


def calcular_edad_jubilacion(fecha_nacimiento: date, fecha_jubilacion: date) -> float:
    """
    Calcular edad de jubilación en años (365 días exactos por año)
    
    Args:
        fecha_nacimiento: Fecha de nacimiento
        fecha_jubilacion: Fecha de jubilación
        
    Returns:
        Edad en años (float)
    """
    diferencia = fecha_jubilacion - fecha_nacimiento
    return diferencia.days / 365.0  # Cambiado de 365.25 a 365.0


def convertir_decimal(valor: Union[str, int, float, Decimal]) -> Decimal:
    """
    Convertir un valor a Decimal de forma segura
    
    Args:
        valor: Valor a convertir
        
    Returns:
        Valor como Decimal
    """
    if isinstance(valor, Decimal):
        return valor
    return Decimal(str(valor))


def formatear_moneda(importe: Union[Decimal, float]) -> str:
    """
    Formatear un importe como moneda española
    
    Args:
        importe: Importe a formatear
        
    Returns:
        String formateado (ej: "1.234,56 €")
    """
    if isinstance(importe, float):
        importe = Decimal(str(importe))
    
    # Formatear con separadores de miles y decimales
    return f"{importe:,.2f} €".replace(",", "X").replace(".", ",").replace("X", ".")


def validar_fecha_string(fecha_str: str) -> bool:
    """
    Validar si una cadena tiene formato de fecha válido
    
    Args:
        fecha_str: Cadena con fecha (formato YYYY-MM-DD)
        
    Returns:
        True si es válida, False en caso contrario
    """
    try:
        datetime.strptime(fecha_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def es_año_bisiesto(año: int) -> bool:
    """
    Verificar si un año es bisiesto
    
    Args:
        año: Año a verificar
        
    Returns:
        True si es bisiesto, False en caso contrario
    """
    return año % 4 == 0 and (año % 100 != 0 or año % 400 == 0)


# Constantes útiles
DIAS_POR_ANO = 365  # Siempre 365 días exactos
MESES_POR_ANO = 12
PAGAS_POR_ANO = 14 