#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Thu Oct 29 09:34:27 2026

Proyecto: electrosaurio de Google (adaptacion)
Evitarás placas de cobre y atomos para que Electron no sea absorbido

Space/FlechaArriba para saltar
FlechaAbajo para agacharse
Esc para salir (o cerrando ventana)

@author: Anaya Martínez Luis Damián
"""

import pygame #para animar el juego
import random #para hacer aleatorio los obstaculos
import sys #para interactuar con el sistema
from pygame.locals import K_ESCAPE #importa definicion de teclas de pygame
import os #para interactuar con los archivos del sistema
import array #libreria para manejar arreglos
import numpy as np #libreria para funciones matematicas

# Configurar el audio antes de iniciar Pygame (44.1 kHz, 16-bit, mono)
pygame.mixer.pre_init(44100, -16, 1, 512)

# Inicialización
pygame.init()
ANCHO, ALTO = 800, 400 #tamaño de pantalla
pantalla = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("ElectronRunner") #nombre de la pestaña
reloj = pygame.time.Clock() #seteo del reloj
fuente = pygame.font.SysFont("consolas", 24) #fuente y tamaño
fuente_record = pygame.font.SysFont("consolas", 20, bold=True)

# Ruta del archivo de récord en la misma carpeta que electro.py
RUTA_RECORD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "highscore.txt")

# Paleta de colores Día y Noche
DIA_FONDO = (245, 245, 245)
DIA_TEXTO = (40, 40, 40)
DIA_electro= (50, 160, 80)
DIA_OBS = (220, 60, 60)
DIA_atomo = (225, 115, 30)
DIA_POLVO = (165, 155, 140)

NOCHE_FONDO = (20, 24, 38)
NOCHE_TEXTO = (225, 230, 240)
NOCHE_electro= (80, 210, 120)
NOCHE_OBS = (245, 90, 90)
NOCHE_atomo = (255, 165, 60)
NOCHE_POLVO = (115, 125, 150)

# Constantes del juego
SUELO_Y = 320
GRatomoDAD = 0.8

# Cargar y escalar imágenes
img_electro= pygame.image.load("img/electro.png").convert_alpha()
img_electro= pygame.transform.scale(img_electro, (50, 50))

img_electro_agachado = pygame.image.load("img/electro_agachado.png").convert_alpha()
img_electro_agachado = pygame.transform.scale(img_electro_agachado, (40, 25))

img_placa = pygame.image.load("img/placa.png").convert_alpha()
img_placa = pygame.transform.scale(img_placa, (25, 96))

#sección para cargar y escalar gifs
from PIL import Image, ImageSequence

def cargar_frames_gif(ruta, tamaño):
    gif = Image.open(ruta)
    frames = []
    for frame in ImageSequence.Iterator(gif):
        frame_rgba = frame.convert("RGBA")
        superficie = pygame.image.fromstring(
            frame_rgba.tobytes(), frame_rgba.size, "RGBA"
        ).convert_alpha()
        superficie = pygame.transform.scale(superficie, tamaño)
        frames.append(superficie)
    return frames

# Cargar los fotogramas del GIF una sola vez
frames_atomo = cargar_frames_gif("img/atomo.gif", (25, 22))

def mezclar_color(c1, c2, t):
    """Interpola suatomomente entre dos colores RGB según t (0.0 a 1.0)."""
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))

# --- Gestión de High Score local ---
def cargar_record():
    try:
        with open(RUTA_RECORD, "r", encoding="utf-8") as f:
            return int(f.read().strip())
    except (FileNotFoundError, ValueError):
        return 0

def guardar_record(puntos):
    try:
        with open(RUTA_RECORD, "w", encoding="utf-8") as f:
            f.write(str(puntos))
    except OSError:
        pass

# --- Sintetizador de 8-bits ---
def generar_sonido_8bit(freq_inicio, freq_fin, duracion, volumen=0.25):
    sample_rate = 44100
    n_muestras = int(sample_rate * duracion)
    muestras = array.array("h")
    amplitud = int(32767 * volumen)
    fase = 0.0

    for i in range(n_muestras):
        progreso = i / n_muestras
        freq = freq_inicio + (freq_fin - freq_inicio) * progreso
        fase += 2 * np.pi * freq / sample_rate
        onda = 1 if np.sin(fase) >= 0 else -1
        envolvente = 1.0 - progreso
        muestras.append(int(onda * amplitud * envolvente))

    return pygame.mixer.Sound(buffer=muestras)

# Crear efectos en memoria
sonido_salto = generar_sonido_8bit(320, 720, 0.12)
sonido_gameover = generar_sonido_8bit(280, 70, 0.35, volumen=0.35)
sonido_nivel = generar_sonido_8bit(520, 880, 0.18)
sonido_record = generar_sonido_8bit(660, 1040, 0.25, volumen=0.3)

# --- Sistema de Partículas de Polvo ---
def emitir_polvo_carrera(lista_particulas, velocidad_suelo):
    """Genera pequeñas motas de polvo detrás de las patas al correr."""
    vida = random.randint(14, 22)
    lista_particulas.append({
        "x": random.uniform(82, 96),
        "y": SUELO_Y - random.uniform(2, 5),
        "vx": -velocidad_suelo * random.uniform(0.35, 0.65),
        "vy": random.uniform(-1.1, -0.3),
        "radio": random.uniform(2.0, 3.8),
        "vida": vida,
        "vida_max": vida
    })

def emitir_polvo_aterrizaje(lista_particulas):
    """Genera una nube de polvo hacia ambos lados al caer al suelo."""
    for _ in range(10):
        vida = random.randint(18, 28)
        lista_particulas.append({
            "x": random.uniform(80, 120),
            "y": SUELO_Y - random.uniform(1, 4),
            "vx": random.uniform(-4.2, 2.2),
            "vy": random.uniform(-2.4, -0.5),
            "radio": random.uniform(2.5, 4.8),
            "vida": vida,
            "vida_max": vida
        })

def crear_estrellas(cantidad=28): #para crear el cielo estrellado
    return [
        {
            "x": random.uniform(0, ANCHO),
            "y": random.uniform(25, SUELO_Y - 70),
            "radio": random.choice([1, 2, 2]),
            "fase": random.uniform(0, np.pi * 2)
        }
        for _ in range(cantidad)
    ]

def generar_obstaculo():
    """Genera un placa terrestre o un atomo a una de tres alturas."""
    if random.random() < 0.45:
        nivel_vuelo = random.choice(["media", "media", "alta", "baja"])
        if nivel_vuelo == "media":
            y_atomo = SUELO_Y - 56
        elif nivel_vuelo == "alta":
            y_atomo = SUELO_Y - 88
        else:
            y_atomo = SUELO_Y - 28

        return {
            "tipo": "atomo",
            "rect": pygame.Rect(ANCHO, y_atomo, 38, 22)
        }
    else:
        alto_obs = random.choice([30, 50])
        return {
            "tipo": "placa",
            "rect": pygame.Rect(ANCHO, SUELO_Y - alto_obs, 25, alto_obs)
        }

def reiniciar_juego(record_actual): #inicial
    return {
        "electro_y": SUELO_Y - 50,
        "electro_vel_y": 0,
        "en_suelo": True,
        "agachado": False,
        "obstaculos": [],
        "particulas": [],
        "velocidad": 7,
        "puntos": 0,
        "high_score": record_actual,
        "nuevo_record": False,
        "aviso_record_sonado": False,
        "frames": 0,
        "tiempo_spawn": 40,
        "game_over": False,
        "es_noche": False,
        "factor_noche": 0.0,
        "estrellas": crear_estrellas(),
        "luna_x": ANCHO - 140
    }

estado = reiniciar_juego(cargar_record())

# Bucle principal
while True:
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT: #salida cerrando ventana
            if estado["nuevo_record"]:
                guardar_record(estado["high_score"])
            pygame.quit()
            sys.exit()
        if evento.type == pygame.KEYDOWN: #si se aprieta un boton
            if estado["game_over"] and evento.key == pygame.K_SPACE: #si lo absorben
                estado = reiniciar_juego(estado["high_score"]) #presiona space y reinicia
            elif not estado["game_over"]: #si no ha sido absorbido
                if (evento.key == pygame.K_SPACE or evento.key == pygame.K_UP) and estado["en_suelo"]:
                    estado["electro_vel_y"] = -15 #salto
                    estado["en_suelo"] = False
                    sonido_salto.play() 
            if evento.key == K_ESCAPE: #salida por tecla ESC
                if estado["nuevo_record"]:
                    guardar_record(estado["high_score"])
                pygame.quit()
                sys.exit()

    teclas = pygame.key.get_pressed() #guarda ultima tecla apretada
    estado["agachado"] = teclas[pygame.K_DOWN] and estado["en_suelo"] #booleano de agachado

    if not estado["game_over"]: #si no ha sido absorbido, continua el juego
        estado["frames"] += 1
        estaba_en_suelo = estado["en_suelo"]

        # Caída rápida en el aire
        if teclas[pygame.K_DOWN] and not estado["en_suelo"]:
            estado["electro_vel_y"] += 1.4

        # Física del electrosaurio
        alto_electro= 25 if estado["agachado"] else 50
        estado["electro_vel_y"] += GRatomoDAD
        estado["electro_y"] += estado["electro_vel_y"]

        if estado["electro_y"] >= SUELO_Y - alto_electro:
            estado["electro_y"] = SUELO_Y - alto_electro
            estado["electro_vel_y"] = 0
            estado["en_suelo"] = True
        
        # Detectar aterrizaje o carrera para emitir polvo
        if not estaba_en_suelo and estado["en_suelo"]:
            emitir_polvo_aterrizaje(estado["particulas"])
        elif estado["en_suelo"] and estado["frames"] % 4 == 0:
            emitir_polvo_carrera(estado["particulas"], estado["velocidad"])

        electro_rect = pygame.Rect(80, estado["electro_y"], 40, alto_electro)

        # Generar obstáculos
        estado["tiempo_spawn"] -= 1
        if estado["tiempo_spawn"] <= 0:
            estado["obstaculos"].append(generar_obstaculo())
            estado["tiempo_spawn"] = random.randint(48, 92)

        # Mover obstáculos y revisar colisiones
        for obs in estado["obstaculos"][:]:
            vel_extra = 1.2 if obs["tipo"] == "atomo" else 0
            obs["rect"].x -= (estado["velocidad"] + vel_extra)

            if obs["rect"].right < 0:
                estado["obstaculos"].remove(obs)
            if electro_rect.colliderect(obs["rect"]):
                estado["game_over"] = True
                sonido_gameover.play()
                if estado["nuevo_record"]:
                    guardar_record(estado["high_score"])

        # Puntuación, récord y dificultad
        estado["puntos"] += 1
        puntos_visibles = estado["puntos"] // 10

        if puntos_visibles > estado["high_score"]:
            # Sonar aviso solo si ya existía un récord previo mayor a 0
            if estado["high_score"] > 0 and not estado["aviso_record_sonado"]:
                sonido_record.play()
                estado["aviso_record_sonado"] = True
            estado["high_score"] = puntos_visibles
            estado["nuevo_record"] = True

        if estado["puntos"] % 500 == 0:
            estado["velocidad"] += 1
            estado["es_noche"] = not estado["es_noche"]
            sonido_nivel.play()

        # Movimiento lento del cielo
        for estrella in estado["estrellas"]:
            estrella["x"] -= 0.4
            estrella["fase"] += 0.08
            if estrella["x"] < 0:
                estrella["x"] = ANCHO

        estado["luna_x"] -= 0.15
        if estado["luna_x"] < -30:
            estado["luna_x"] = ANCHO + 30

    # Actualizar partículas de polvo (siguen disipándose incluso en Game Over)
    for p in estado["particulas"][:]:
        p["x"] += p["vx"]
        p["y"] += p["vy"]
        p["vy"] += 0.05  # Ligera gratomodad en el polvo
        p["vida"] -= 1
        if p["vida"] <= 0:
            estado["particulas"].remove(p)

    # Transición suatomo entre día y noche
    objetivo = 1.0 if estado["es_noche"] else 0.0
    if estado["factor_noche"] < objetivo:
        estado["factor_noche"] = min(1.0, estado["factor_noche"] + 0.02)
    elif estado["factor_noche"] > objetivo:
        estado["factor_noche"] = max(0.0, estado["factor_noche"] - 0.02)
    t = estado["factor_noche"]
    color_fondo = mezclar_color(DIA_FONDO, NOCHE_FONDO, t)
    color_texto = mezclar_color(DIA_TEXTO, NOCHE_TEXTO, t)
    color_electro= mezclar_color(DIA_electro, NOCHE_electro, t)
    color_obs = mezclar_color(DIA_OBS, NOCHE_OBS, t)
    color_atomo = mezclar_color(DIA_atomo, NOCHE_atomo, t)
    color_polvo_base = mezclar_color(DIA_POLVO, NOCHE_POLVO, t)

    # --- Dibujado ---
    pantalla.fill(color_fondo)

    # Estrellas y luna
    if t > 0.15:
        for estrella in estado["estrellas"]:
            brillo = 0.65 + 0.35 * np.sin(estrella["fase"])
            intensidad = min(1.0, t * brillo)
            color_estrella = mezclar_color(color_fondo, (255, 250, 210), intensidad)
            pygame.draw.circle(
                pantalla,
                color_estrella,
                (int(estrella["x"]), int(estrella["y"])),
                estrella["radio"]
            )

        color_luna = mezclar_color(color_fondo, (245, 238, 190), t)
        lx = int(estado["luna_x"])
        pygame.draw.circle(pantalla, color_luna, (lx, 75), 18)
        pygame.draw.circle(pantalla, color_fondo, (lx + 7, 70), 15)

    # Suelo
    pygame.draw.line(pantalla, color_texto, (0, SUELO_Y), (ANCHO, SUELO_Y), 2)

    # Dibujar partículas de polvo (desvaneciéndose hacia el color del fondo)
    for p in estado["particulas"]:
        alpha = max(0.0, p["vida"] / p["vida_max"])
        color_p = mezclar_color(color_fondo, color_polvo_base, alpha)
        radio_actual = max(1, int(p["radio"] * alpha))
        pygame.draw.circle(pantalla, color_p, (int(p["x"]), int(p["y"])), radio_actual)

    # Dibujar electrosaurio
    sprite_actual = img_electro_agachado if estado["agachado"] else img_electro
    pantalla.blit(sprite_actual, (80, estado["electro_y"]))

    # Dibujar obstáculos
    for obs in estado["obstaculos"]:
        if obs["tipo"] == "atomo":
            # Cambia de fotograma del GIF cada 8 frames del juego (~7.5 veces por segundo)
            indice = (estado["frames"] // 8) % len(frames_atomo)
            pantalla.blit(frames_atomo[indice], (obs["rect"].x, obs["rect"].y))
        else:
            rect = obs["rect"]
            placa_escalado = pygame.transform.scale(img_placa, (rect.width, rect.height))
            pantalla.blit(placa_escalado, (rect.x, rect.y))

    # Mostrar Récord y Puntaje actual
    puntos_visibles = estado["puntos"] // 10
    marcador = f"HI {estado['high_score']:05d}   {puntos_visibles:05d}"
    texto_puntos = fuente.render(marcador, True, color_texto)
    pantalla.blit(texto_puntos, (ANCHO - texto_puntos.get_width() - 25, 20))

    if estado["game_over"]: #mensajes de salida
        texto_go = fuente.render("GAME OVER - Presiona ESPACIO para reiniciar", True, color_obs)
        texto_go2 = fuente.render("ESC para salir", True, color_obs)
        pantalla.blit(texto_go, (ANCHO // 2 - 260, ALTO // 2 - 20))
        pantalla.blit(texto_go2, (ANCHO // 2 - 260, ALTO // 2 + 10))
        if estado["nuevo_record"]: #mensaje por si hay nuevo record
            texto_rec = fuente_record.render("¡NUEVO RÉCORD GUARDADO!", True, color_electro)
            pantalla.blit(texto_rec, (ANCHO // 2 - texto_rec.get_width() // 2, ALTO // 2 + 35))
    pygame.display.flip()
    reloj.tick(60)