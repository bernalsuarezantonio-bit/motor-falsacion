"""
Verbalizador · enganche del LLM CIEGO al trastorno.

Traduce el estado interno (números/variables de proceso) a habla de entrevista.
REGLA: el prompt describe el estado SIN léxico sintomático ni nombre de
trastorno; el síntoma debe salir de la traducción honesta del estado, no de
recitar el manual. El prompt definitivo (PROMPT_TEMPLATE) llega en la tarea T6.
Stub por ahora.
"""


def verbalize(state, llm=None):
    """Resumen textual del estado de proceso. Stub previo al LLM (tarea T6)."""
    return (f"[estado] control≈{state['C'].mean():.2f} · premio_esperado≈{state['R']:.2f} "
            f"→ (traducir con LLM ciego a habla de entrevista)")
