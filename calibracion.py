"""Calibración de asociación conceptual. No es una probabilidad ni un modelo entrenado."""
import math
VERSION=3
def clamp(x,lo=0.,hi=1.):
    return max(lo,min(hi,x))
def evidence(raw,centered,background_a,background_b):
    """Descontar similitud de fondo y exigir apoyo del coseno centrado."""
    values=(raw,centered,background_a,background_b)
    if not all(isinstance(x,(int,float)) and math.isfinite(x) and -1.001<=x<=1.001 for x in values):
        raise ValueError('Medición semántica inválida. Recarga el modelo.')
    background=max(0.,background_a,background_b)
    excess=clamp((raw-background)/max(.10,1-background))
    centered=clamp(centered)
    return min(.65*centered+.35*excess,excess+.15)
def score(strength,threshold):
    """95 requiere evidencia elevada; 99 no se concede a una relación no verificada."""
    c=clamp(strength)
    t=clamp(threshold,.40,.65)
    if c<t:return min(94.9,round(95*(c/t)**1.55,1))
    return round(min(97.,95+2*(c-t)/(1-t)),1)
