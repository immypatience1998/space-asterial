"""
Simple Pygame Demo - Asteroid Dodger
A fun arcade game where you control a spaceship dodging asteroids!

Features:
- Moving objects (player, asteroids, stars)
- Collision detection (collect stars, avoid asteroids)
- User input (arrow keys, ESC to pause, R to restart)
- Sound effects (placeholder beeps)
"""

import pygame
import random
import sys
import os

# Initialize Pygame
pygame.init()

# Try to initialize mixer, skip sound if unavailable
try:
    pygame.mixer.init()
    has_sound = True
except pygame.error:
    has_sound = False
    print("Sound disabled - no audio device available")

# Screen dimensions
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 65, 54)
GREEN = (46, 204, 64)
BLUE = (0, 116, 217)
YELLOW = (255, 220, 0)
ORANGE = (255, 140, 0)
PURPLE = (142, 68, 173)

# Game constants
PLAYER_SIZE = 40
ASTEROID_SIZE = 35
STAR_SIZE = 25
PLAYER_SPEED = 5
ASTEROID_SPEED_MIN = 3
ASTEROID_SPEED_MAX = 6

# Setup screen
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Asteroid Dodger - Arrow Keys to Move")

# Clock for FPS
clock = pygame.time.Clock()
FPS = 60

# Try to load sounds, disable if mixer unavailable
collected_sound = None
crash_sound = None

if has_sound:
    try:
        import numpy as np
        
        def create_beep(frequency, duration, sample_rate=22050):
            """Create a simple beep sound"""
            t = np.linspace(0, duration, int(sample_rate * duration))
            waveform = np.sin(2 * np.pi * frequency * t) * 0.3
            return (waveform * 32767).astype(np.int16)
        
        # Create collection sound (higher pitch beep)
        collect_data = create_beep(880, 0.1)  # 880Hz for 0.1 seconds
        collected_sound = pygame.mixer.Sound(buffer=collect_data)
        
        # Create crash sound (lower pitch)
        crash_data = create_beep(220, 0.2)  # 220Hz for 0.2 seconds
        crash_sound = pygame.mixer.Sound(buffer=crash_data)
        
        print("Sound effects enabled!")
    except ImportError:
        print("NumPy not available, sounds disabled")
    except Exception as e:
        print(f"Sound creation error: {e}")
else:
    print("Sounds disabled - no audio device")

# Player class
class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((PLAYER_SIZE, PLAYER_SIZE), pygame.SRCALPHA)
        # Draw spaceship shape
        pygame.draw.polygon(self.image, BLUE, [(PLAYER_SIZE//2, 0), (0, PLAYER_SIZE), (PLAYER_SIZE//2, PLAYER_SIZE-10), (PLAYER_SIZE, PLAYER_SIZE)])
        pygame.draw.polygon(self.image, WHITE, [(PLAYER_SIZE//2, 5), (5, PLAYER_SIZE-5), (PLAYER_SIZE//2, PLAYER_SIZE-15), (PLAYER_SIZE-5, PLAYER_SIZE-5)])
        self.rect = self.image.get_rect()
        self.rect.centerx = SCREEN_WIDTH // 2
        self.rect.bottom = SCREEN_HEIGHT - 20
        
    def update(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and self.rect.left > 0:
            self.rect.x -= PLAYER_SPEED
        if keys[pygame.K_RIGHT] and self.rect.right < SCREEN_WIDTH:
            self.rect.x += PLAYER_SPEED
        if keys[pygame.K_UP] and self.rect.top > 0:
            self.rect.y -= PLAYER_SPEED
        if keys[pygame.K_DOWN] and self.rect.bottom < SCREEN_HEIGHT:
            self.rect.y += PLAYER_SPEED
            
    def get_pos(self):
        return self.rect.centerx, self.rect.centery

# Asteroid class - falling obstacles
class Asteroid(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((ASTEROID_SIZE, ASTEROID_SIZE), pygame.SRCALPHA)
        # Draw asteroid circle with crater details
        pygame.draw.circle(self.image, ORANGE, (ASTEROID_SIZE//2, ASTEROID_SIZE//2), ASTEROID_SIZE//2 - 2)
        pygame.draw.circle(self.image, RED, (ASTEROID_SIZE//2, ASTEROID_SIZE//2), ASTEROID_SIZE//2 - 4)
        # Add some craters
        pygame.draw.circle(self.image, (180, 90, 0), (10, 12), 4)
        pygame.draw.circle(self.image, (180, 90, 0), (24, 20), 3)
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(0, SCREEN_WIDTH - ASTEROID_SIZE)
        self.rect.y = -ASTEROID_SIZE
        self.speed = random.randint(ASTEROID_SPEED_MIN, ASTEROID_SPEED_MAX)
        
    def update(self):
        self.rect.y += self.speed
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()

# Star class - collectible items
class Star(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((STAR_SIZE, STAR_SIZE), pygame.SRCALPHA)
        # Draw star shape
        center = (STAR_SIZE // 2, STAR_SIZE // 2)
        radius = STAR_SIZE // 2
        points = []
        for i in range(10):
            angle = i * math.pi / 5 - math.pi / 2
            r = radius if i % 2 == 0 else radius / 2
            points.append((center[0] + r * math.cos(angle), center[1] + r * math.sin(angle)))
        pygame.draw.polygon(self.image, YELLOW, points)
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(20, SCREEN_WIDTH - STAR_SIZE - 20)
        self.rect.y = random.randint(50, SCREEN_HEIGHT - 150)
        
    def update(self):
        pass

import math

# Particle effects
class Particle(pygame.sprite.Sprite):
    def __init__(self, x, y, color):
        super().__init__()
        size = random.randint(4, 10)
        self.image = pygame.Surface((size, size))
        self.image.fill(color)
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        self.vel_x = random.uniform(-4, 4)
        self.vel_y = random.uniform(-4, 4)
        self.lifetime = random.randint(20, 40)
        
    def update(self):
        self.rect.x += self.vel_x
        self.rect.y += self.vel_y
        self.lifetime -= 1
        # Fade out effect
        if self.lifetime < 10:
            self.image.set_alpha(int(self.lifetime * 25))
        if self.lifetime <= 0:
            self.kill()

# Main game function
def main():
    # Sprite groups
    all_sprites = pygame.sprite.Group()
    asteroids = pygame.sprite.Group()
    stars = pygame.sprite.Group()
    particles = pygame.sprite.Group()
    
    # Create player
    player = Player()
    all_sprites.add(player)
    
    # Game variables
    score = 0
    lives = 3
    game_over = False
    paused = False
    
    # Custom events
    ADD_ASTEROID = pygame.USEREVENT + 1
    ADD_STAR = pygame.USEREVENT + 2
    pygame.time.set_timer(ADD_ASTEROID, 1000)
    pygame.time.set_timer(ADD_STAR, 3000)
    
    # Font
    font = pygame.font.Font(None, 36)
    big_font = pygame.font.Font(None, 72)
    
    # Stars background positions (static)
    bg_stars = [(random.randint(0, SCREEN_WIDTH), random.randint(0, SCREEN_HEIGHT)) for _ in range(80)]
    
    print("\n" + "="*50)
    print("  ASTEROID DODGER - GAME CONTROLS")
    print("="*50)
    print("  Arrow Keys : Move spaceship")
    print("  ESC       : Pause/Resume")
    print("  R         : Restart (when game over)")
    print("="*50 + "\n")
    
    # Game loop
    running = True
    while running:
        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    paused = not paused
                if event.key == pygame.K_r and game_over:
                    # Restart game
                    main()
                    return
                    
            elif event.type == ADD_ASTEROID and not game_over and not paused:
                asteroid = Asteroid()
                all_sprites.add(asteroid)
                asteroids.add(asteroid)
                
            elif event.type == ADD_STAR and not game_over and not paused:
                if len(stars) < 3:
                    star = Star()
                    all_sprites.add(star)
                    stars.add(star)
        
        if not game_over and not paused:
            # Update
            all_sprites.update()
            
            # Collision detection - collecting stars
            hits = pygame.sprite.spritecollide(player, stars, True)
            for hit in hits:
                score += 10
                if collected_sound:
                    collected_sound.play()
                # Spawn particles
                for _ in range(8):
                    p = Particle(hit.rect.centerx, hit.rect.centery, YELLOW)
                    all_sprites.add(p)
                    particles.add(p)
            
            # Collision detection - hitting asteroids
            hits = pygame.sprite.spritecollide(player, asteroids, True)
            for hit in hits:
                lives -= 1
                if crash_sound:
                    crash_sound.play()
                # Spawn explosion particles
                for _ in range(15):
                    p = Particle(hit.rect.centerx, hit.rect.centery, random.choice([RED, ORANGE, YELLOW]))
                    all_sprites.add(p)
                    particles.add(p)
                    
                if lives <= 0:
                    game_over = True
        
        # Drawing
        screen.fill(BLACK)
        
        # Draw stars background effect
        for bx, by in bg_stars:
            pygame.draw.circle(screen, (random.randint(150, 255), random.randint(150, 255), random.randint(150, 255)), (bx, by), 1)
        
        all_sprites.draw(screen)
        
        # Draw UI
        score_text = font.render(f"Score: {score}", True, WHITE)
        lives_text = font.render(f"Lives: {lives}", True, RED)
        screen.blit(score_text, (10, 10))
        screen.blit(lives_text, (SCREEN_WIDTH - 120, 10))
        
        if paused:
            pause_text = big_font.render("PAUSED", True, YELLOW)
            resume_text = font.render("Press ESC to resume", True, WHITE)
            text_rect = pause_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 20))
            resume_rect = resume_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 30))
            screen.blit(pause_text, text_rect)
            screen.blit(resume_text, resume_rect)
            
        if game_over:
            game_over_text = big_font.render("GAME OVER!", True, RED)
            restart_text = font.render("Press R to restart", True, WHITE)
            score_final_text = font.render(f"Final Score: {score}", True, YELLOW)
            
            text_rect = game_over_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 50))
            restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 40))
            score_rect = score_final_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2))
            
            screen.blit(game_over_text, text_rect)
            screen.blit(restart_text, restart_rect)
            screen.blit(score_final_text, score_rect)
        
        # Flip display
        pygame.display.flip()
        
        # Cap FPS
        clock.tick(FPS)
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()