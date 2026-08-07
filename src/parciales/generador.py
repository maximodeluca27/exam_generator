"""Logica de randomizacion de parametros numericos y recalculo de respuestas.

Las preguntas numericas pueden tener placeholders en el enunciado, por ejemplo:

    "Un tren viaja a {v} km/h durante {t} horas. ¿Cuantos km recorrio?"

con parametros_numericos: v (valor_min=40, valor_max=120, es_entero=True) y
t (valor_min=1, valor_max=5, es_entero=True), y formula_respuesta = "v * t".

Al generar una variante, se sortean valores para v y t, se reemplazan en el
enunciado, y se recalcula la respuesta con esos mismos valores usando sympy
(para no depender de que el numero "quede bien" a ojo).
"""

import random
import re

import sympy

PLACEHOLDER_RE = re.compile(r"\{(\w+)\}")


def generar_valores(parametros):
    """parametros: lista de dicts con nombre_variable, valor_min, valor_max, es_entero."""
    valores = {}
    for p in parametros:
        nombre = p["nombre_variable"]
        if p["es_entero"]:
            valores[nombre] = random.randint(int(p["valor_min"]), int(p["valor_max"]))
        else:
            valores[nombre] = round(
                random.uniform(float(p["valor_min"]), float(p["valor_max"])), 2
            )
    return valores


def sustituir_enunciado(enunciado, valores):
    """Reemplaza los placeholders {nombre} del enunciado por los valores sorteados."""

    def _reemplazo(match):
        nombre = match.group(1)
        if nombre in valores:
            return str(valores[nombre])
        return match.group(0)

    return PLACEHOLDER_RE.sub(_reemplazo, enunciado)


def calcular_respuesta(formula, valores):
    """Evalua formula_respuesta (una expresion sympy en texto) con los valores sorteados.

    Devuelve None si no hay formula (preguntas conceptuales/desarrollo no la usan).
    """
    if not formula:
        return None

    simbolos = {nombre: sympy.symbols(nombre) for nombre in valores}
    expr = sympy.sympify(formula, locals=simbolos)
    resultado = expr.subs({simbolos[n]: valores[n] for n in valores})
    resultado = sympy.nsimplify(resultado)

    try:
        val = float(resultado)
    except (TypeError, ValueError):
        return str(resultado)

    if val == int(val):
        return str(int(val))
    return str(round(val, 4))


def generar_variante(pregunta, parametros):
    """Dada una pregunta (dict) y sus parametros numericos, genera una variante concreta.

    Devuelve (enunciado_generado, valores_usados, respuesta_generada).
    """
    if not parametros:
        return pregunta["enunciado"], {}, None

    valores = generar_valores(parametros)
    enunciado_generado = sustituir_enunciado(pregunta["enunciado"], valores)
    respuesta = calcular_respuesta(pregunta.get("formula_respuesta"), valores)
    return enunciado_generado, valores, respuesta
