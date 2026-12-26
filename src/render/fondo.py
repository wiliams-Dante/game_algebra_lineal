# src/render/fondo.py
import pygame
import random
import math
from variables import PARTICULAS_COLORES, COLOR_01, COLOR_25

# ==================================================
# CACHE DE SURFACES (optimización de rendimiento)
# Evita crear surfaces SRCALPHA nuevas cada frame.
# ==================================================
_cache_surfs = {}
_cache_capa_oscura = None

def _get_surf_particula(color, tamaño, glow=False):
    """
    Devuelve un surface pre-renderizado (alpha 255) para la partícula.
    Se cachea por (color, tamaño, glow). Solo hay ~20 combinaciones únicas.
    """
    key = (color, tamaño, glow)
    surf = _cache_surfs.get(key)
    if surf is None:
        if glow:
            gs = tamaño * 3
            surf = pygame.Surface((gs * 2, gs * 2), pygame.SRCALPHA)
            pygame.draw.circle(surf, (*color, 255), (gs, gs), gs)
        else:
            surf = pygame.Surface((tamaño * 2, tamaño * 2), pygame.SRCALPHA)
            pygame.draw.circle(surf, (*color, 255), (tamaño, tamaño), tamaño)
        _cache_surfs[key] = surf
    return surf

def _get_capa_oscura(ANCHO, ALTO):
    """Cachea la capa oscura semitransparente (se crea una vez)."""
    global _cache_capa_oscura
    if _cache_capa_oscura is None or _cache_capa_oscura.get_size() != (ANCHO, ALTO):
        _cache_capa_oscura = pygame.Surface((ANCHO, ALTO))
        _cache_capa_oscura.set_alpha(100)
        _cache_capa_oscura.fill(COLOR_25)
    return _cache_capa_oscura

# ==================================================
# PARTÍCULAS
# ==================================================
class _Particula:
    def __init__(self, ancho, alto):
        self.ancho = ancho
        self.alto = alto
        self.reiniciar(primera_vez=True)

    def reiniciar(self, primera_vez=False):
        self.x = random.uniform(0, self.ancho)
        self.y = random.uniform(0, self.alto)

        angulo = random.uniform(0, 2 * math.pi)
        rapidez = random.uniform(30.0, 100.0)
        self.vel_x = math.cos(angulo) * rapidez
        self.vel_y = math.sin(angulo) * rapidez

        self.tamaño = random.randint(1, 2)

        # Paleta Atardecer: jade, coral, violeta, dorado
        self.color = random.choice(PARTICULAS_COLORES)

        self.vida_max = random.uniform(4.0, 10.0)
        self.vida = self.vida_max

    def actualizar(self, dt):
        self.x += self.vel_x * dt
        self.y += self.vel_y * dt
        self.vida -= dt
        if (self.x < -50 or self.x > self.ancho + 50 or
            self.y < -50 or self.y > self.alto + 50 or
            self.vida <= 0):
            self.reiniciar(primera_vez=False)

# ==================================================
# CARGA Y DIBUJO
# ==================================================
def cargar_capas_fondo(ANCHO, ALTO):
    def cargar_capa(nombre_archivo):
        try:
            ruta = f"assets/images/sprites_fondo/{nombre_archivo}"
            img = pygame.image.load(ruta).convert_alpha()
            w, h = img.get_size()
            nuevo_w = int(w * (ALTO / h))
            return pygame.transform.scale(img, (nuevo_w, ALTO))
        except FileNotFoundError:
            return None

    return [
        (cargar_capa("fondo.png"), 0.1),
        (cargar_capa("lejos.png"), 0.3),
        (cargar_capa("medio.png"), 0.6),
        (cargar_capa("cerca.png"), 0.9)
    ]

def crear_particulas(ANCHO, ALTO, cantidad=80):
    return [_Particula(ANCHO, ALTO) for _ in range(cantidad)]

def dibujar_fondo(pantalla, camara_x, particulas, capas_fondo, ESCALA, ANCHO, ALTO, dt):
    # Noche profunda
    pantalla.fill(COLOR_01)
    for imagen, factor in capas_fondo:
        if imagen:
            parallax_x = int(-camara_x * ESCALA * factor)
            ancho_img = imagen.get_width()
            x = parallax_x % ancho_img - ancho_img
            while x < ANCHO:
                pantalla.blit(imagen, (x, 0))
                x += ancho_img

    for p in particulas:
        p.actualizar(dt)
        if -50 < p.x < ANCHO + 50 and -50 < p.y < ALTO + 50:
            alpha = 255
            if p.vida < 1.0:
                alpha = int((p.vida / 1.0) * 255)
            elif p.vida > p.vida_max - 1.0:
                alpha = int(((p.vida_max - p.vida) / 1.0) * 255)

            glow_alpha = int(alpha * 0.20)

            # Glow (surface cacheado + set_alpha como multiplicador)
            gs = p.tamaño * 3
            surf_glow = _get_surf_particula(p.color, p.tamaño, glow=True)
            surf_glow.set_alpha(glow_alpha)
            pantalla.blit(surf_glow, (p.x - gs, p.y - gs))

            # Core
            surf = _get_surf_particula(p.color, p.tamaño, glow=False)
            surf.set_alpha(alpha)
            pantalla.blit(surf, (p.x - p.tamaño, p.y - p.tamaño))

    # Capa oscura cacheada
    pantalla.blit(_get_capa_oscura(ANCHO, ALTO), (0, 0))