"""
Gestor centralizado de configuración para el sistema de pensiones
Carga y gestiona todos los archivos de configuración modulares
"""

import yaml
import os
import copy
from typing import Dict, Any
from pathlib import Path


class ConfigManager:
    """Gestor centralizado de configuración del sistema de pensiones"""
    
    def __init__(self, config_dir: str = None):
        """
        Inicializar el gestor de configuración
        
        Args:
            config_dir: Directorio de configuración. Si es None, usa el directorio actual
        """
        if config_dir is None:
            self.config_dir = Path(__file__).parent
        else:
            self.config_dir = Path(config_dir)
        
        self._config = {}
        self._load_all_configs()
    
    def _load_all_configs(self):
        """Cargar todos los archivos de configuración"""
        config_files = {
            'edades': 'edades_jubilacion.yaml',
            'cotizacion': 'cotizacion_requisitos.yaml',
            'porcentajes': 'porcentajes_pension.yaml',
            'coeficientes': 'coeficientes_reductores.yaml',
            'topes': 'topes_pensiones.yaml'
        }
        
        for key, filename in config_files.items():
            file_path = self.config_dir / filename
            if file_path.exists():
                with open(file_path, 'r', encoding='utf-8') as file:
                    self._config[key] = yaml.safe_load(file)
            else:
                raise FileNotFoundError(f"Archivo de configuración no encontrado: {file_path}")
    
    def get_edades_jubilacion(self) -> Dict[str, Any]:
        """Obtener configuración de edades de jubilación"""
        return self._config.get('edades', {})
    
    def get_requisitos_cotizacion(self) -> Dict[str, Any]:
        """Obtener configuración de requisitos de cotización"""
        return self._config.get('cotizacion', {})
    
    def get_porcentajes_pension(self) -> Dict[str, Any]:
        """Obtener configuración de porcentajes de pensión"""
        return self._config.get('porcentajes', {})
    
    def get_coeficientes_reductores(self) -> Dict[str, Any]:
        """Obtener configuración de coeficientes reductores"""
        coef_config = self._config.get('coeficientes', {})
        # Si tiene la nueva estructura, usarla
        if 'porcentajes_aplicables' in coef_config:
            return coef_config['porcentajes_aplicables']
        # Fallback a estructura antigua
        return coef_config
    
    def get_topes_pensiones(self, año: int = 2025) -> Dict[str, Any]:
        """
        Obtener configuración de topes de pensiones con actualización por IPC
        
        Args:
            año: Año para el cual calcular los topes (default: 2025)
            
        Returns:
            Configuración de topes ajustados por IPC si corresponde
        """
        print(f"\n🔍 DEBUG: get_topes_pensiones(año={año})")
        topes_config = copy.deepcopy(self._config.get('topes', {}))
        print(f"   - valor_base_original: €{topes_config['pension_maxima']['anual']:,.2f}")
        
        # Si hay configuración de IPC y el año es posterior al año base
        if 'revalorizacion_ipc' in topes_config and año > topes_config['revalorizacion_ipc']['año_base']:
            año_base = topes_config['revalorizacion_ipc']['año_base']
            ipc_anual = topes_config['revalorizacion_ipc']['ipc_anual'] / 100.0  # Convertir % a decimal
            años_transcurridos = año - año_base
            
            print(f"   - año_base: {año_base}")
            print(f"   - ipc_anual: {ipc_anual}")
            print(f"   - años_transcurridos: {años_transcurridos}")
            
            # Calcular factor de actualización acumulado
            factor_actualizacion = (1 + ipc_anual) ** años_transcurridos
            print(f"   - factor_actualizacion: {factor_actualizacion}")
            
            # Aplicar IPC a pensión máxima si está configurado
            if topes_config['revalorizacion_ipc'].get('aplicar_a_maxima', True):
                valor_original = topes_config['pension_maxima']['anual']
                topes_config['pension_maxima']['anual'] *= factor_actualizacion
                topes_config['pension_maxima']['mensual'] *= factor_actualizacion
                print(f"   - pension_maxima: €{valor_original:,.2f} → €{topes_config['pension_maxima']['anual']:,.2f}")
            
            # Aplicar IPC a pensiones mínimas si está configurado
            if topes_config['revalorizacion_ipc'].get('aplicar_a_minima', True):
                for key in topes_config['pensiones_minimas']:
                    topes_config['pensiones_minimas'][key] *= factor_actualizacion
                
                # También actualizar límites de ingresos para complemento
                topes_config['limites_ingresos_complemento']['general'] *= factor_actualizacion
        
        print(f"   📊 RESULTADO: pension_maxima_anual = €{topes_config['pension_maxima']['anual']:,.2f}")
        return topes_config
    
    def calcular_pension_maxima_ajustada(self, año: int) -> Dict[str, float]:
        """
        Calcular la pensión máxima ajustada por IPC para un año específico
        
        Args:
            año: Año para el cual calcular la pensión máxima
            
        Returns:
            Diccionario con pensión máxima anual y mensual ajustada
        """
        topes = self.get_topes_pensiones(año)
        return {
            'anual': round(topes['pension_maxima']['anual'], 2),
            'mensual': round(topes['pension_maxima']['mensual'], 2),
            'año_calculo': año
        }
    
    def get_edad_ordinaria(self, año: int, años_cotizados: float) -> float:
        """
        Obtener edad ordinaria según año y años cotizados
        
        Args:
            año: Año de jubilación
            años_cotizados: Años cotizados del trabajador
            
        Returns:
            Edad ordinaria aplicable
        """
        edades_config = self.get_edades_jubilacion()
        
        if año >= 2027:
            config_año = edades_config['edades_por_año']['2027_en_adelante']
        else:
            # Claves del YAML son strings ("2024", "2025", "2026")
            key = str(año)
            fallback_key = '2025'
            config_año = edades_config['edades_por_año'].get(
                key,
                edades_config['edades_por_año'][fallback_key]
            )
        
        if años_cotizados >= config_año['cotizacion_para_reduccion']:
            return config_año['edad_ordinaria_reducida']
        else:
            # Convertir a años decimales para el período transitorio
            edad_base = config_año['edad_ordinaria_max']
            if año == 2025:
                return edad_base + (8/12)  # 66 años y 8 meses
            elif año == 2026:
                return edad_base + (10/12)  # 66 años y 10 meses
            elif año == 2024:
                return edad_base + (6/12)  # 66 años y 6 meses
            else:
                return edad_base
    
    def get_carencia_minima(self, tipo_jubilacion: str) -> int:
        """
        Obtener carencia mínima según tipo de jubilación
        
        Args:
            tipo_jubilacion: Tipo de jubilación
            
        Returns:
            Años de carencia mínima requeridos
        """
        cotizacion_config = self.get_requisitos_cotizacion()
        return cotizacion_config['por_tipo'].get(tipo_jubilacion, 15)
    
    def get_limite_anticipacion(self, tipo_jubilacion: str) -> int:
        """
        Obtener límite de anticipación en meses
        
        Args:
            tipo_jubilacion: Tipo de jubilación anticipada
            
        Returns:
            Meses máximos de anticipación
        """
        edades_config = self.get_edades_jubilacion()
        limites = edades_config.get('limites_anticipacion', {})
        
        if tipo_jubilacion == "anticipada_involuntaria":
            return limites.get('involuntaria', 48)
        elif tipo_jubilacion == "anticipada_voluntaria":
            return limites.get('voluntaria', 24)
        elif tipo_jubilacion == "parcial":
            return limites.get('parcial_con_relevo', 36)
        
        return 0
    
    def get_coeficiente_reductor_config(self, tipo_anticipacion: str, años_cotizados: float) -> Dict[str, float]:
        """
        Obtener configuración de coeficientes reductores
        
        Args:
            tipo_anticipacion: 'involuntaria' o 'voluntaria'
            años_cotizados: Años cotizados del trabajador
            
        Returns:
            Diccionario con coeficientes por meses
        """
        print(f"\n🔍 DEBUG: get_coeficiente_reductor_config")
        print(f"   - tipo_anticipacion: {tipo_anticipacion}")
        print(f"   - años_cotizados: {años_cotizados}")
        
        coef_config = self.get_coeficientes_reductores()
        print(f"   - configuración cargada: {bool(coef_config)}")
        print(f"   - claves principales: {list(coef_config.keys()) if coef_config else 'None'}")
        
        # Usar nueva estructura de datos
        if tipo_anticipacion == 'involuntaria':
            tipo_key = 'jubilacion_anticipada_involuntaria'
        else:
            tipo_key = 'jubilacion_anticipada_voluntaria'
        
        print(f"   - buscando clave: {tipo_key}")
        
        if tipo_key in coef_config:
            # Nueva estructura: buscar el rango correcto
            coeficientes_data = coef_config[tipo_key]['coeficientes_reductores']
            print(f"   ✅ Nueva estructura encontrada")
            print(f"   - número de rangos disponibles: {len(coeficientes_data)}")
            
            for i, rango_data in enumerate(coeficientes_data):
                rango = rango_data['rango']
                print(f"   - rango {i}: {rango['min']} <= {años_cotizados} < {rango['max']} ? {rango['min'] <= años_cotizados < rango['max']}")
                
                if rango['min'] <= años_cotizados < rango['max']:
                    resultado = rango_data['meses_adelanto']
                    print(f"   ✅ Rango encontrado: {rango['descripcion']}")
                    print(f"   📊 Coeficientes: {len(resultado)} valores desde {min(resultado.keys())} hasta {max(resultado.keys())} meses")
                    return resultado
            
            # Si no encuentra rango, usar el último (más de 44.5 años)
            resultado = coeficientes_data[-1]['meses_adelanto']
            print(f"   ⚠️  No se encontró rango exacto, usando el último")
            print(f"   📊 Coeficientes por defecto: {len(resultado)} valores")
            return resultado
        
        # Fallback a estructura antigua
        print(f"   ⚠️  Usando estructura antigua")
        if años_cotizados < 38.5:
            tramo = 'menos_38_5_años'
        elif años_cotizados < 41.5:
            tramo = 'entre_38_5_y_41_5_años'
        elif años_cotizados < 44.5:
            tramo = 'entre_41_5_y_44_5_años'
        else:
            tramo = 'mas_44_5_años'
        
        print(f"   - tramo antiguo: {tramo}")
        resultado = coef_config[tipo_anticipacion][tramo]
        print(f"   📊 Coeficientes antiguos: {len(resultado) if resultado else 0} valores")
        return resultado
    
    def get_pension_maxima_anual(self, año: int = 2025) -> float:
        """
        Obtener pensión máxima anual
        
        Args:
            año: Año para el cual calcular la pensión máxima (default: 2025)
        """
        topes_config = self.get_topes_pensiones(año)
        return topes_config['pension_maxima']['anual']
    
    def get_pension_minima(self, edad: float, año: int = 2025) -> float:
        """
        Obtener pensión mínima según edad (aplicando valor estándar)
        
        Args:
            edad: Edad del pensionista
            año: Año para el cual calcular la pensión mínima (default: 2025)
            
        Returns:
            Pensión mínima anual
        """
        topes_config = self.get_topes_pensiones(año)
        minimas = topes_config['pensiones_minimas']
        
        # Usar valor estándar según edad
        key = "con_65_mas" if edad >= 65 else "con_menos_65"
        
        return minimas.get(key, minimas['con_65_mas'])
    
    def get_limite_ingresos_complemento(self, año: int = 2025) -> float:
        """
        Obtener límite de ingresos para complemento a mínimos
        
        Args:
            año: Año para el cual obtener el límite (default: 2025)
            
        Returns:
            Límite de ingresos anuales
        """
        topes_config = self.get_topes_pensiones(año)
        limites = topes_config['limites_ingresos_complemento']
        
        return limites['general']
    
    def get_config(self) -> Dict[str, Any]:
        """
        Obtener toda la configuración del sistema
        
        Returns:
            Diccionario con toda la configuración
        """
        return {
            'edades_jubilacion': self.get_edades_jubilacion(),
            'cotizacion_minima': self.get_requisitos_cotizacion(),
            'porcentajes_pension': self.get_porcentajes_pension(),
            'coeficientes_reductores': self.get_coeficientes_reductores(),
            'topes_pension_2025': self.get_topes_pensiones(2025)
        }
    
    def reload_config(self):
        """Recargar toda la configuración desde los archivos"""
        self._config.clear()
        self._load_all_configs()


# Instancia global del gestor de configuración
config_manager = ConfigManager() 