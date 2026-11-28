#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wed Oct 20 07:24:57 2026

Proyecto: Pendulo simple

Simulación de un péndulo y su resolución por el método de Runge-Kutta 
de orden 4.

@author: Anaya Martínez Luis Damián
"""
import pygame #libreria para animar
import numpy as np #util para calculos
import matplotlib.pyplot as plt #para la grafica final

# Configuración inicial
ANCHO, ALTO = 800, 600 #tamaño de la pantalla
FPS = 60 #fotogramas por segundo

# Colores usados
FONDO = (0, 0, 0)
BLANCO = (240, 240, 240)
ACENTO = (80, 180, 255)
PIVOTE_COLOR = (255, 100, 100)

# Parámetros físicos del péndulo
PIVOTE = (ANCHO // 2, 120)
ESCALA = 150          # Píxeles por metro
LONGITUD = 2.0        # Metros
GRAVEDAD = 9.81       # aceleracion de la gravedad
AMORTIGUACION = 0.199 # Fricción del aire (usa 0 para amplitud constante)

# Estado inicial
angulo = np.pi / 3  # 60 grados
vel_angular = 0.0
radio_esfera = 22
arrastrando = False

# Listas para registrar datos de la gráfica
tiempos = [] #guardado de tiempos
amplitudes = [] #guardado de amplitudes
tiempo_total = 0.0 #tiempo de la ejecucion

pygame.init() #inicia ventana
pantalla = pygame.display.set_mode((ANCHO, ALTO)) #inicia pantalla
pygame.display.set_caption("Simulación de Péndulo Simple CON RK4")
reloj = pygame.time.Clock() #titulo y reloj 
corriendo = True #inicia simulacion


def derivada(theta, omega):
    """Devuelve (dtheta/dt, domega/dt) en un instante dado."""
    dtheta_dt = omega 
    domega_dt = -(GRAVEDAD / LONGITUD) * np.sin(theta) - AMORTIGUACION * omega
    return dtheta_dt, domega_dt


def paso_rk4(theta, omega, dt):
    """Avanza el estado del péndulo un paso dt usando Runge-Kutta de orden 4."""
    k1_theta, k1_omega = derivada(theta, omega) #primeros termino
    k2_theta, k2_omega = derivada( #segundos termino
        theta + 0.5 * dt * k1_theta,
        omega + 0.5 * dt * k1_omega
    )
    k3_theta, k3_omega = derivada( #terceros terminos
        theta + 0.5 * dt * k2_theta,
        omega + 0.5 * dt * k2_omega
    )
    k4_theta, k4_omega = derivada( #cuartos terminos
        theta + dt * k3_theta,
        omega + dt * k3_omega
    )
    #calculo de los nuevos puntos con RK4
    nuevo_theta = theta + (dt / 6.0) * (k1_theta + 2 * k2_theta + 2 * k3_theta + k4_theta)
    nuevo_omega = omega + (dt / 6.0) * (k1_omega + 2 * k2_omega + 2 * k3_omega + k4_omega)
    return nuevo_theta, nuevo_omega #la funcion regresa los nuevos puntos


while corriendo: #mientras corre la simulacion
    dt = reloj.tick(FPS) / 1000.0 
    tiempo_total += dt 
    largo_px = LONGITUD * ESCALA 
    pos_x = PIVOTE[0] + largo_px * np.sin(angulo)
    pos_y = PIVOTE[1] + largo_px * np.cos(angulo)

    for evento in pygame.event.get(): #verifica si sale o manipulamos
        if evento.type == pygame.QUIT: #si cerramos la ventana
            corriendo = False #acaba programa
        elif evento.type == pygame.MOUSEBUTTONDOWN: #si damos clic
            mx, my = evento.pos #y sostenemos pendulo
            if np.hypot(mx - pos_x, my - pos_y) <= radio_esfera + 10:
                arrastrando = True 
        elif evento.type == pygame.MOUSEBUTTONUP: #si dejamos de dar clic
            arrastrando = False #dejamos de arrastrar

    if arrastrando: #parte del codigo para manipular pendulo
        mx, my = pygame.mouse.get_pos()
        angulo = np.atan2(mx - PIVOTE[0], my - PIVOTE[1])
        vel_angular = 0.0
    else: #parte del pendulo libre
        angulo, vel_angular = paso_rk4(angulo, vel_angular, dt)

    # Guardar el tiempo (s) y la amplitud angular en grados
    tiempos.append(tiempo_total)
    amplitudes.append(np.degrees(angulo))

    # Actualizar posición y dibujar
    pos_x = PIVOTE[0] + largo_px * np.sin(angulo)
    pos_y = PIVOTE[1] + largo_px * np.cos(angulo)

    pantalla.fill(FONDO) #pinta el fondo y el pendulo
    pygame.draw.line(pantalla, BLANCO, PIVOTE, (pos_x, pos_y), 3)
    pygame.draw.circle(pantalla, PIVOTE_COLOR, PIVOTE, 7)
    pygame.draw.circle(pantalla, ACENTO, (int(pos_x), int(pos_y)), radio_esfera)
    pygame.display.flip() #dibujo e impresión del pendulo en la pantalla

pygame.quit() #saliendo del ciclo cierra el programa

# Generar la gráfica al cerrar Pygame
if tiempos: #medidas acumuladas
    plt.figure(figsize=(10, 5)) 
    plt.plot(tiempos, amplitudes, color="blue", linewidth=2)
    plt.axhline(0, color="gray", linestyle="--", linewidth=1)
    plt.title("Amplitud del péndulo vs tiempo") #titulo
    plt.xlabel("Tiempo (s)") #eje horizontal
    plt.ylabel("Amplitud (°)") #eje vertical
    plt.grid(True, alpha=0.3) #lineas divisorias
    plt.tight_layout() #ajusta ancho de la grafica
    plt.show() #imprime en consola la grafica