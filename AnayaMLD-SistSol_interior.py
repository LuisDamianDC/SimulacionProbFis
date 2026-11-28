#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Nov 6 21:24:34 2026
Proyecto: Sistema Solar Interior

Simula el Sistema Solar Interior (Mercurio, Venus, Tierra y Marte) haciendo
el calculo de las fuerzas gravitacionales entre el Sol y ellos

@author: Anaya Martínez Luis Damián
"""
import pygame #libreria para animar
import numpy as np #util para calculos
pygame.init() #inicializa paqueteria

w, h= 1000, 700 #tamaño de pantalla
win=pygame.display.set_mode((w, h)) #activacion de pantalla
pygame.display.set_caption("Simulador orbital del Sistema Solar interior")
#Colores de los planetas y diseño
blanco= (255, 255, 255)
amarillo = (255, 255, 0)
azul = (100, 149, 237)
rojo = (188, 39, 50)
gris = (80, 78, 81)
verde = (150, 255, 150)
#fuente de letra usada
fuente = pygame.font.SysFont("ComicSans", 16)


class planeta: #maquinaria de calculo astrofisico
    UA= 149.6e9 #Definición de unidad astronómica
    G = 6.67428E-11 #Constante de gravitación universal
    S = 200/UA #UA por 100 pixeles
    T = 86400 #segundos en un día
    def __init__(self, x, y, r, color, m , yvi=0, xvi=0):
        self.x = x*planeta.UA #Las entradas de la clase están en UA
        self.y = y*planeta.UA
        self.r = r #radio del circulo del dibujo
        self.color = color #color asignado
        self.m = m #masa
        
        self.orbit = [] #Sin órbita
        self.sun = False #No hay sol inicialmente
        self.dis= 0 #Distancia
        
        self.xv = xvi #Velocidades iniciales
        self.yv = yvi

    def draw(self, win):
        x = self.x * self.S + w / 2
        y = self.y * self.S + h / 2  # Introducimos la escala y centramos
        # Dibujado de las órbitas
        if len(self.orbit) > 2:
            actualiza = []
            for punto in self.orbit:
                x, y = punto
                x = x * self.S + w / 2
                y = y * self.S + h / 2
                actualiza.append((x, y))
            pygame.draw.lines(win, self.color, False, actualiza, 2)

        if not self.sun: #distancia al sol
            dis_t = fuente.render(f'{round(self.dis / 1000, 1)} km', 1, blanco)
            win.blit(dis_t, (x, y))

        pygame.draw.circle(win, self.color, (x, y), self.r)  # Dibujamos el planeta
        
        
    def atraccion(self, o): #atracción entre cualquier cuerpo y nuestro cuerpo
        o_x, o_y= o.x, o.y 
        dx = o_x - self.x #calculo de desplazamientos
        dy = o_y - self.y
        d = np.sqrt(dx**2+dy**2) #distancia al sol
        
        if o.sun:
            self.dis = d #distancia al sol 
        fuerza = (self.G * self.m * o.m)/ (d**2) #calculo de fuerza
        ang = np.arctan2(dy, dx) #angulo
        fuerzax = np.cos(ang) * fuerza #descomposición de fuerzas
        fuerzay = np.sin(ang) * fuerza
        return fuerzax, fuerzay #regresa fuerzas descompuestas
    
    def nuevapos(self, planetas): #para actualizar las posiciones
        total_fx = total_fy = 0
        for planeta in planetas: #para los planetas (solo ellos se mueven)
            if self == planeta:
                continue
            fx, fy = self.atraccion(planeta) #calcula atracción
            total_fx += fx 
            total_fy += fy
        self.xv += total_fx / self.m * self.T #calculo de velocidades
        self.yv += total_fy / self.m * self.T
        self.x += self.xv * self.T #calculo de posiciones
        self.y += self.yv * self.T
        self.orbit.append((self.x, self.y)) #dibujo de la orbita


def main(): #funcion principal
    run = True #Util para parar el programa
    clock = pygame.time.Clock() #Controlar frames del programa
    sol = planeta(0, 0, 30, amarillo, 1.98892e30) #caracteristicas del sol
    sol.sun = True #valores iniciales de los planetas
    mercurio = planeta(0.387, 0, 8, gris, 3.3e23, 47400)
    venus = planeta(0.723, 0, 15, verde, 4.8685e24, 35020)
    tierra = planeta(1, 0, 16, azul, 5.9742e24, 29783)
    marte = planeta(1.524, 0, 12, rojo, 6.39e23, 24077)
    #Experimento adicional (¿existe nibiru?)
    #nibiru = planeta(4, 0, 18, blanco, 6e26, 6500)  # https://es.wikipedia.org/wiki/Planeta_Nueve
    #nibiru=planeta(3, 0,18,  blanco, 6e25, 343) #https://es.wikipedia.org/wiki/Planeta_Nueve
    
    planetas = [sol, mercurio, venus, tierra, marte] #añadir nibiru si hay curiosidad
    
    while run:
        clock.tick(60) #60 fotogramas por segundo
        win.fill((0,0,0)) #fondo negro
        for event in pygame.event.get():
            if event.type == pygame.QUIT: #forma de salir de la ventana
                run=False
        for p in planetas: #dibujar todos los planetas
            p.nuevapos(planetas) #calcula la posicion de planetas
            p.draw(win) #los dibuja
        pygame.display.update() #Actualiza la pantalla
    pygame.quit()

main()
