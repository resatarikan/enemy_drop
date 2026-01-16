import pygame
import random
import sys

# ------------ AYARLAR ------------ #
WIDTH, HEIGHT = 520, 720
FPS = 60

PLAYER_SIZE = (42, 42)
ENEMY_SIZE = (32, 32)

START_ENEMY_SPEED = 4
MAX_ENEMY_SPEED = 18
ENEMY_SPAWN_BASE = 800  # ms

ACCEL_SCORE_STEP = 250   # her 250 skor zorluk artar

# ------------ RENKLER ------------ #
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE  = (40, 150, 255)
RED   = (220, 40, 40)
GRAY  = (60, 60, 60)
YELLOW = (250, 210, 50)

pygame.init()
pygame.display.set_caption("ENEMY RAIN - SUPER HARD")
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
CLOCK = pygame.time.Clock()
FONT_BIG = pygame.font.SysFont("arialblack", 42)
FONT = pygame.font.SysFont("arial", 24)
FONT_SMALL = pygame.font.SysFont("arial", 18)

ENEMY_SPAWN_EVENT = pygame.USEREVENT + 1

# ------------ CLASS'LAR ------------ #
class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface(PLAYER_SIZE)
        self.image.fill(BLUE)
        self.rect = self.image.get_rect()
        self.rect.centerx = WIDTH // 2
        self.rect.bottom = HEIGHT - 40
        self.speed_x = 0
        self.speed = 7

    def update(self):
        keys = pygame.key.get_pressed()
        self.speed_x = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.speed_x = -self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.speed_x = self.speed

        self.rect.x += self.speed_x

        # ekran sınırları
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > WIDTH:
            self.rect.right = WIDTH


class Enemy(pygame.sprite.Sprite):
    def __init__(self, speed):
        super().__init__()
        self.image = pygame.Surface(ENEMY_SIZE)
        self.image.fill(RED)
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(0, WIDTH - self.rect.width)
        self.rect.y = -self.rect.height
        self.speed = speed

    def update(self):
        self.rect.y += self.speed
        if self.rect.top > HEIGHT:
            self.kill()


class Game:
    def __init__(self):
        self.running = True
        self.playing = True
        self.paused = False

        self.all_sprites = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()

        self.player = Player()
        self.all_sprites.add(self.player)

        self.score = 0
        self.best_score = 0

        self.enemy_speed = START_ENEMY_SPEED
        self.spawn_delay = ENEMY_SPAWN_BASE   # ms

        pygame.time.set_timer(ENEMY_SPAWN_EVENT, self.spawn_delay)

    def reset(self):
        self.all_sprites.empty()
        self.enemies.empty()
        self.player = Player()
        self.all_sprites.add(self.player)
        self.score = 0
        self.enemy_speed = START_ENEMY_SPEED
        self.spawn_delay = ENEMY_SPAWN_BASE
        pygame.time.set_timer(ENEMY_SPAWN_EVENT, self.spawn_delay)

    def spawn_enemy(self):
        enemy = Enemy(self.enemy_speed)
        self.all_sprites.add(enemy)
        self.enemies.add(enemy)

    def increase_difficulty(self):
        # skor belli aralıkları geçtikçe hız ve spawn oranı artsın
        level = self.score // ACCEL_SCORE_STEP
        self.enemy_speed = min(START_ENEMY_SPEED + level * 2, MAX_ENEMY_SPEED)
        new_delay = max(250, ENEMY_SPAWN_BASE - level * 80)
        if new_delay != self.spawn_delay:
            self.spawn_delay = new_delay
            pygame.time.set_timer(ENEMY_SPAWN_EVENT, self.spawn_delay)

    def draw_hud(self):
        score_surf = FONT.render(f"Score: {self.score}", True, WHITE)
        best_surf = FONT.render(f"Best: {self.best_score}", True, YELLOW)
        info_surf = FONT_SMALL.render("← → / A D: hareket | P: pause | ESC: cik", True, GRAY)

        WIN.blit(score_surf, (10, 10))
        WIN.blit(best_surf, (10, 40))
        WIN.blit(info_surf, (10, HEIGHT - 24))

    def draw_background(self):
        WIN.fill(BLACK)
        # basit şeritler (profesyonel his için)
        for i in range(0, HEIGHT, 40):
            pygame.draw.line(WIN, (20, 20, 20), (0, i), (WIDTH, i), 1)

    def pause_screen(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        WIN.blit(overlay, (0, 0))

        text = FONT_BIG.render("PAUSED", True, WHITE)
        msg = FONT.render("Devam: P  |  Cikis: ESC", True, WHITE)
        WIN.blit(text, (WIDTH//2 - text.get_width()//2, HEIGHT//2 - 40))
        WIN.blit(msg, (WIDTH//2 - msg.get_width()//2, HEIGHT//2 + 10))
        pygame.display.flip()

        waiting = True
        while waiting:
            CLOCK.tick(15)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_p:
                        waiting = False
                    if event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()

    def game_over_screen(self):
        if self.score > self.best_score:
            self.best_score = self.score

        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        WIN.blit(overlay, (0, 0))

        title = FONT_BIG.render("GAME OVER", True, RED)
        s1 = FONT.render(f"Score: {self.score}", True, WHITE)
        s2 = FONT.render(f"Best: {self.best_score}", True, YELLOW)
        s3 = FONT.render("Enter: yeniden oyna  |  Q: cik", True, WHITE)

        WIN.blit(title, (WIDTH//2 - title.get_width()//2, HEIGHT//2 - 80))
        WIN.blit(s1, (WIDTH//2 - s1.get_width()//2, HEIGHT//2 - 20))
        WIN.blit(s2, (WIDTH//2 - s2.get_width()//2, HEIGHT//2 + 15))
        WIN.blit(s3, (WIDTH//2 - s3.get_width()//2, HEIGHT//2 + 60))
        pygame.display.flip()

        waiting = True
        while waiting:
            CLOCK.tick(15)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        self.reset()
                        waiting = False
                    if event.key == pygame.K_q:
                        pygame.quit()
                        sys.exit()

    def run(self):
        while self.running:
            CLOCK.tick(FPS)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.running = False
                    if event.key == pygame.K_p:
                        self.pause_screen()
                if event.type == ENEMY_SPAWN_EVENT:
                    self.spawn_enemy()

            # update
            self.all_sprites.update()

            # çarpışma?
            if pygame.sprite.spritecollideany(self.player, self.enemies):
                self.game_over_screen()

            # skor + zorluk
            self.score += 1
            self.increase_difficulty()

            # çizim
            self.draw_background()
            self.all_sprites.draw(WIN)
            self.draw_hud()
            pygame.display.flip()

        pygame.quit()
        sys.exit()


def main():
    game = Game()
    game.run()

if __name__ == "__main__":
    main()
