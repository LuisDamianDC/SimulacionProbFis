#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Sun Nov 15 04:52:12 2026

Proyecto: Suma de Vectores
Software diseñado para enseñar a estudiantes de Bachillerato el Método del 
paralelogramo para sumar vectores (usado para suma de fuerzas)

Enter para reiniciar vectores
Esc para salir (o cerrando ventana)

@author: Anaya Martínez Luis Damián
"""

import pygame #para animar el juego
from pygame.locals import K_ESCAPE, K_RETURN #importa teclas de pygame
import sys #para interactuar con el sistema
import numpy as np #libreria para funciones matematicas

# --- Configuración inicial ---
pygame.init()
ANCHO, ALTO = 900, 650 #tamaño de la pantalla
PANTALLA = pygame.display.set_mode((ANCHO, ALTO)) #nombre de la pestaña
pygame.display.set_caption("Método del Paralelogramo - Suma de Fuerzas")

RELOJ = pygame.time.Clock() #set del reloj
FUENTE = pygame.font.SysFont("arial", 18) #fuentes de texto usadas
FUENTE_SUB = pygame.font.SysFont("arial", 12, bold=True)  # para subindices
FUENTE_TITULO = pygame.font.SysFont("arial", 20, bold=True)

# Origen en el centro y escala (20 píxeles = 1 Newton)
OX, OY = ANCHO // 2, ALTO // 2 #centro de coordenas en centro de ventana
ESCALA = 20 #escalado

# Colores usados
FONDO = (245, 247, 250)
CUADRICULA = (225, 230, 235) #color del enmallado del plano
EJES = (150, 160, 170)
AZUL = (30, 100, 220)      # Fuerza 1
VERDE = (30, 160, 80)      # Fuerza 2
ROJO = (220, 45, 45)       # Resultante
GRIS_PUNTEADO = (120, 120, 130)
TEXTO = (30, 30, 40)

# Fuerzas iniciales en Newtons (fx, fy)
f1 = [8.0, 4.0]
f2 = [-3.0, 7.0]
arrastrando = None  # Guarda qué vector se está moviendo ("f1" o "f2")


def a_pantalla(fx, fy):
    """Convierte coordenadas matemáticas (Newtons) a píxeles de pantalla."""
    return int(OX + fx * ESCALA), int(OY - fy * ESCALA)


def a_newtons(sx, sy):
    """Convierte píxeles de pantalla a coordenadas matemáticas (Newtons)."""
    return (sx - OX) / ESCALA, (OY - sy) / ESCALA


def dibujar_cuadricula():
    """Dibuja el plano cartesiano de fondo."""
    PANTALLA.fill(FONDO)
    for x in range(0, ANCHO, ESCALA):
        pygame.draw.line(PANTALLA, CUADRICULA, (x, 0), (x, ALTO), 1)
    for y in range(0, ALTO, ESCALA):
        pygame.draw.line(PANTALLA, CUADRICULA, (0, y), (ANCHO, y), 1)
    # Ejes X e Y
    pygame.draw.line(PANTALLA, EJES, (0, OY), (ANCHO, OY), 2)
    pygame.draw.line(PANTALLA, EJES, (OX, 0), (OX, ALTO), 2)


def dibujar_linea_punteada(inicio, fin, color, largo_trazo=8):
    """Dibuja línea punteada entre dos puntos para formar el paralelogramo."""
    x1, y1 = inicio
    x2, y2 = fin
    dx, dy = x2 - x1, y2 - y1
    distancia = np.hypot(dx, dy)
    if distancia == 0:
        return
    pasos = int(distancia // (largo_trazo * 2))
    for i in range(pasos + 1):
        t1 = (i * largo_trazo * 2) / distancia
        t2 = min(((i * largo_trazo * 2) + largo_trazo) / distancia, 1.0)
        p1 = (x1 + dx * t1, y1 + dy * t1)
        p2 = (x1 + dx * t2, y1 + dy * t2)
        pygame.draw.line(PANTALLA, color, p1, p2, 2)


def dibujar_flecha(inicio, fin, color, grosor=4):
    """Dibuja un vector con punta de flecha."""
    pygame.draw.line(PANTALLA, color, inicio, fin, grosor)
    angulo = np.atan2(fin[1] - inicio[1], fin[0] - inicio[0])
    tamano_punta = 14 #diseño de la flecha
    apertura = np.pi / 7

    p1 = (
        fin[0] - tamano_punta * np.cos(angulo - apertura),
        fin[1] - tamano_punta * np.sin(angulo - apertura),
    )
    p2 = (
        fin[0] - tamano_punta * np.cos(angulo + apertura),
        fin[1] - tamano_punta * np.sin(angulo + apertura),
    )
    pygame.draw.polygon(PANTALLA, color, [fin, p1, p2])


def info_vector(fx, fy):
    """Calcula magnitud (N) y ángulo (0° a 360°)."""
    magnitud = np.hypot(fx, fy)
    angulo = np.degrees(np.atan2(fy, fx)) % 360
    return magnitud, angulo

def dibujar_con_subindice(x, y, base, sub, resto, color):
    """Dibuja texto con subíndice y devuelve la posición X final."""
    s_base = FUENTE.render(base, True, color) #texto inicial
    s_sub = FUENTE_SUB.render(sub, True, color) #subindice
    s_resto = FUENTE.render(resto, True, color) #texto final

    PANTALLA.blit(s_base, (x, y)) 
    x += s_base.get_width()

    PANTALLA.blit(s_sub, (x, y + 7))  # Desplazado 7 px hacia abajo
    x += s_sub.get_width()

    PANTALLA.blit(s_resto, (x, y))
    return x + s_resto.get_width() #regresa la posicion

def dibujar_panel(f1, f2, f):
    """Muestra valores numéricos y controles en esquina superior izquierda."""
    panel = pygame.Rect(15, 15, 325, 155) #marco de los valores
    pygame.draw.rect(PANTALLA, (255, 255, 255), panel, border_radius=8)
    pygame.draw.rect(PANTALLA, EJES, panel, 2, border_radius=8)

    m1, a1 = info_vector(*f1) #importa información de los vectores
    m2, a2 = info_vector(*f2) #para imprimirlos adelante
    mr, ar = info_vector(*f) #vector resultado
    #Encabezado del panel
    titulo =FUENTE_TITULO.render("Arrastra las puntas azul y verde",True,TEXTO)
    PANTALLA.blit(titulo, (28, 25))

    # Datos de cada fila: (subíndice, magnitud, ángulo, color)
    filas = [
        ("1", m1, a1, AZUL), #para el vector 1
        ("2", m2, a2, VERDE), #para el vector 2
        ("R", mr, ar, ROJO), #para el vectot r
    ]

    for i, (sub, mag, ang, color) in enumerate(filas): #posicion de cada linea
        y = 55 + i * 30
        x = dibujar_con_subindice(28,y,"F",sub,f" = {mag:5.1f} N   |  ",color)
        dibujar_con_subindice(x, y, "θ", sub, f" = {ang:5.1f}°", color)
    #Pie del panel
    fin=FUENTE.render("Para reiniciar vectores, presione Enter",True,TEXTO)
    PANTALLA.blit(fin, (28, y+30)) #alineado y espaciado con ultima linea


# --- Bucle principal ---
while True:
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT: #cerrar ventana
            pygame.quit()
            sys.exit()
        if evento.type == pygame.KEYDOWN: #si se presiona un boton
            if evento.key == K_ESCAPE: #salida por tecla ESC
                pygame.quit()
                sys.exit()
            if evento.key == K_RETURN: #si se aprieta enter, resetea valores
                f1 = [8.0, 4.0]
                f2 = [-3.0, 7.0]
        elif evento.type == pygame.MOUSEBUTTONDOWN: #si se usa el raton
            mx, my = evento.pos #localiza donde hubo clic
            p1 = a_pantalla(*f1)
            p2 = a_pantalla(*f2)

            # Detectar si el clic fue cerca de la punta de F1 o F2
            if np.hypot(mx - p1[0], my - p1[1]) < 18:
                arrastrando = "f1"
            elif np.hypot(mx - p2[0], my - p2[1]) < 18:
                arrastrando = "f2"

        elif evento.type == pygame.MOUSEBUTTONUP: #si se deja de apretar
            arrastrando = None #se deja de arrastrar

        elif evento.type == pygame.MOUSEMOTION and arrastrando:
            fx, fy = a_newtons(*evento.pos)
            # Redondear a 0.5 N para que sea más fácil de leer
            fx = round(fx * 2) / 2
            fy = round(fy * 2) / 2
            if arrastrando == "f1":
                f1 = [fx, fy]
            elif arrastrando == "f2":
                f2 = [fx, fy]

    # Calcular resultante
    f= [f1[0] + f2[0], f1[1] + f2[1]]

    # Coordenadas en pantalla
    origen = (OX, OY)
    p1 = a_pantalla(*f1)
    p2 = a_pantalla(*f2)
    p= a_pantalla(*f)

    # Dibujar todo
    dibujar_cuadricula()

    # 1. Líneas paralelas punteadas (el paralelogramo)
    dibujar_linea_punteada(p1, p, GRIS_PUNTEADO)
    dibujar_linea_punteada(p2, p, GRIS_PUNTEADO)

    # 2. Vectores F1, F2 y Resultante F
    dibujar_flecha(origen, p1, AZUL, 4)
    dibujar_flecha(origen, p2, VERDE, 4)
    dibujar_flecha(origen, p, ROJO, 5)

    # 3. Círculos sutiles en las puntas arrastrables
    pygame.draw.circle(PANTALLA, AZUL, p1, 7, 2)
    pygame.draw.circle(PANTALLA, VERDE, p2, 7, 2)

    # 4. Panel de datos
    dibujar_panel(f1, f2, f)

    pygame.display.flip()
    RELOJ.tick(60)