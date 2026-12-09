"""Calibración de asociación conceptual. No es una probabilidad ni un modelo entrenado."""
import math
VERSION=4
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
# Curva de asociación moderada, no de equivalencia léxica.
# El coseno aporta información gradual, nunca permite alcanzar 95 por sí solo.
PRIOR=((0.,0.),(.20,5.),(.30,18.),(.40,38.),(.50,62.),(.55,74.),(.65,86.),(.75,93.),(1.,94.))
def prior(raw):
    x=clamp(raw)
    for (a,y),(b,z) in zip(PRIOR,PRIOR[1:]):
        if x<=b:return y+(z-y)*(x-a)/(b-a)
    return 94.
def score(strength,threshold,raw=None):
    c=clamp(strength)
    t=clamp(threshold,.40,.65)
    if c>=t:return round(min(97.,95+2*(c-t)/(1-t)),1)
    adjusted=95*(c/t)**.95
    if raw is not None:
        # Un coseno muy alto con evidencia centrada baja suele ser similitud de fondo.
        penalty=.65*clamp((raw-.65)/.25)*clamp(1-c/.22)
        supported=(.80*prior(raw)*(1-penalty)+.20*adjusted)*(.52/t)**.35
        adjusted=max(adjusted,supported)
    return min(94.9,round(adjusted,1))
