"""
Sandbox · corriente de eventos con fases de controlabilidad del entorno.

El MISMO flujo de eventos para todos los agentes: las diferencias de fenotipo
se deben al MECANISMO, no al mundo (control experimental: entorno fijo).
"""

# Cada fase: (nombre, nº de pasos, ¿el mundo responde a la acción?)
PHASES = [("basal", 200, True),       # el mundo responde a la acción
          ("inducción", 200, False),  # el mundo NO responde (incontrolable)
          ("prueba", 200, True)]      # el mundo vuelve a responder

SUCCESS_IF_CONTROLLABLE = 0.85        # prob. de éxito al actuar en mundo controlable
