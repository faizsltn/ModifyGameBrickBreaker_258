import pygame
import random
import sys

# Inisialisasi Pygame
pygame.init()

# --- Konfigurasi Game ---
WIDTH, HEIGHT = 600, 500
FPS = 35

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)

# Inisialisasi Font
# Menggunakan font default Pygame sebagai fallback yang aman
try:
    font_small = pygame.font.Font('freesansbold.ttf', 15)
    font_large = pygame.font.Font('freesansbold.ttf', 40)
except pygame.error:
    font_small = pygame.font.Font(None, 15) 
    font_large = pygame.font.Font(None, 40)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Block Breaker: 2 Player Mode")
clock = pygame.time.Clock()

# --- Global Score and State ---
# Menyimpan skor tertinggi setiap pemain
player_scores = {"Pemain 1": 0, "Pemain 2": 0}
current_player = "Pemain 1"

# --- Kelas Game Objects ---

class Striker:
    def __init__(self, posx, posy, width, height, speed, color):
        self.posx, self.posy = posx, posy
        self.width, self.height = width, height
        self.speed = speed
        self.color = color
        self.strikerRect = pygame.Rect(self.posx, self.posy, self.width, self.height)

    def display(self):
        pygame.draw.rect(screen, self.color, self.strikerRect)

    def update(self, xFac):
        self.posx += self.speed * xFac
        if self.posx <= 0:
            self.posx = 0
        elif self.posx + self.width >= WIDTH:
            self.posx = WIDTH - self.width
        self.strikerRect.x = self.posx

    def getRect(self):
        return self.strikerRect

class Block:
    def __init__(self, posx, posy, width, height, color):
        self.posx, self.posy = posx, posy
        self.width, self.height = width, height
        self.color = color
        self.damage = 100

        # White blocks need 2 hits
        if color == WHITE:
            self.health = 200
        else:
            self.health = 100

        self.blockRect = pygame.Rect(self.posx, self.posy, self.width, self.height)

    def display(self):
        if self.health > 0:
            draw_color = self.color
            if self.health == 100 and self.color == WHITE:
                 draw_color = (200, 200, 200) # Light Gray after first hit
            
            pygame.draw.rect(screen, draw_color, self.blockRect)

    def hit(self):
        self.health -= self.damage

    def getRect(self):
        return self.blockRect

    def getHealth(self):
        return self.health

class Ball:
    def __init__(self, posx, posy, radius, speed, color):
        self.posx, self.posy = float(posx), float(posy)
        self.radius = radius
        self.speed = speed
        self.color = color
        self.xFac, self.yFac = random.choice([-1, 1]), -1

    def display(self):
        pygame.draw.circle(screen, self.color, (int(self.posx), int(self.posy)), self.radius)

    def update(self):
        self.posx += self.xFac * self.speed
        self.posy += self.yFac * self.speed

        if self.posx - self.radius <= 0 or self.posx + self.radius >= WIDTH:
            self.xFac *= -1

        if self.posy - self.radius <= 0:
            self.yFac *= -1

        if self.posy + self.radius >= HEIGHT:
            return True

        return False

    def reset(self):
        self.posx = WIDTH // 2
        self.posy = HEIGHT - 60
        self.xFac = random.choice([-1, 1])
        self.yFac = -1

    def hit(self):
        self.yFac *= -1

    def getRect(self):
        return pygame.Rect(self.posx - self.radius, self.posy - self.radius,
                           self.radius * 2, self.radius * 2)

# --- Fungsi Helper ---

def collisionChecker(rect, ball):
    if pygame.Rect.colliderect(rect, ball):
        return True
    return False

def populateBlocks(blockWidth, blockHeight, horizontalGap, verticalGap):
    listOfBlocks = []
    block_colors = [WHITE, GREEN, BLUE, YELLOW]
    
    # Blok diisi di sepertiga atas layar
    for i in range(0, WIDTH, blockWidth + horizontalGap):
        for j in range(0, HEIGHT // 3, blockHeight + verticalGap):
            listOfBlocks.append(
                Block(i, j, blockWidth, blockHeight, 
                      random.choice(block_colors)))
    return listOfBlocks

def show_start_screen(p_scores, current_p):
    global player_scores
    
    screen.fill(BLACK)
    
    # Judul
    title = font_large.render("BLOCK BREAKER 2 PLAYER", True, GREEN)
    screen.blit(title, title.get_rect(center=(WIDTH // 2, HEIGHT // 4)))
    
    # Skor Tertinggi
    p1_text = font_small.render(f"Pemain 1 SKOR TERTINGGI: {p_scores['Pemain 1']}", True, WHITE)
    p2_text = font_small.render(f"Pemain 2 SKOR TERTINGGI: {p_scores['Pemain 2']}", True, WHITE)
    screen.blit(p1_text, p1_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 50)))
    screen.blit(p2_text, p2_text.get_rect(center=(WIDTH // 2, HEIGHT // 2)))

    # Instruksi
    instruction = font_small.render(f"Giliran {current_p}. Tekan SPACE untuk Mulai", True, YELLOW)
    screen.blit(instruction, instruction.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 100)))

    pygame.display.update()
    
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    waiting = False
        clock.tick(FPS)

def show_game_over_screen():
    global player_scores
    
    p1_score = player_scores["Pemain 1"]
    p2_score = player_scores["Pemain 2"]
    
    # Menentukan Pemenang
    if p1_score > p2_score:
        winner_text = "Pemain 1 MENANG!"
    elif p2_score > p1_score:
        winner_text = "Pemain 2 MENANG!"
    else:
        winner_text = "SERI!"
        
    screen.fill(BLACK)
    
    final_text = font_large.render("PERMAINAN SELESAI!", True, RED)
    screen.blit(final_text, final_text.get_rect(center=(WIDTH // 2, HEIGHT // 4)))
    
    winner = font_large.render(winner_text, True, YELLOW)
    screen.blit(winner, winner.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 50)))
    
    p1_text = font_small.render(f"Pemain 1 Skor Akhir: {p1_score}", True, WHITE)
    p2_text = font_small.render(f"Pemain 2 Skor Akhir: {p2_score}", True, WHITE)
    screen.blit(p1_text, p1_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 30)))
    screen.blit(p2_text, p2_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 60)))
    
    restart_text = font_small.render("Tekan SPACE untuk Main Lagi", True, GREEN)
    screen.blit(restart_text, restart_text.get_rect(center=(WIDTH // 2, HEIGHT * 3 // 4)))

    pygame.display.update()
    
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    return True
        clock.tick(FPS)

# --- Game Manager ---

def main():
    global current_player, player_scores
    
    # Inisialisasi awal (dijalankan hanya sekali di awal)
    player_scores = {"Pemain 1": 0, "Pemain 2": 0}
    current_player = "Pemain 1"
    game_over = False
    
    while not game_over:
        
        # 1. Tampilkan layar start & skor pemain sebelum memulai giliran
        show_start_screen(player_scores, current_player)
        
        # Inisialisasi per Giliran
        running = True
        lives = 3
        score = 0
        strikerXFac = 0
        
        striker = Striker(WIDTH // 2 - 50, HEIGHT - 50, 100, 20, 10, WHITE)
        ball = Ball(WIDTH // 2, HEIGHT - 60, 7, 5, WHITE)
        
        blockWidth, blockHeight = 40, 15
        horizontalGap, verticalGap = 20, 20
        listOfBlocks = populateBlocks(blockWidth, blockHeight, horizontalGap, verticalGap)

        # Game Loop untuk satu Giliran
        while running:
            screen.fill(BLACK)

           

            # 1. Teks di Kiri Bawah (Nama Pemain) - Sejajar di HEIGHT - 20
            scoreText = font_small.render(f"Pemain: {current_player}", True, YELLOW)
            screen.blit(scoreText, (10, HEIGHT - 20)) 

            # 2. Teks di Kanan Bawah (Sisa Nyawa)
            livesText = font_small.render(f"Lives: {lives}", True, WHITE)
            screen.blit(livesText, (WIDTH - livesText.get_width() - 10, HEIGHT - 20)) 

            # 3. Teks di Tengah Bawah (Skor Pemain Saat Ini)
            currentScoreText = font_small.render(f"SCORE: {score}", True, GREEN)
            currentScoreRect = currentScoreText.get_rect(center=(WIDTH // 2, HEIGHT - 20))
            screen.blit(currentScoreText, currentScoreRect)

            # --- END DISPLAY INFO GAME ---


            # Level Complete
            if not listOfBlocks:
                score += 50
                ball.reset()
                listOfBlocks = populateBlocks(blockWidth, blockHeight, horizontalGap, verticalGap)
                ball.speed += 0.5


            # Event handling
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    game_over = True
                
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_LEFT:
                        strikerXFac = -1
                    if event.key == pygame.K_RIGHT:
                        strikerXFac = 1

                if event.type == pygame.KEYUP:
                    if (event.key == pygame.K_LEFT or event.key == pygame.K_RIGHT):
                        strikerXFac = 0


            # Collision check
            if collisionChecker(striker.getRect(), ball.getRect()):
                ball.hit()
                
            for block in listOfBlocks[:]:
                if collisionChecker(block.getRect(), ball.getRect()):
                    ball.hit()
                    block.hit()

                    if block.getHealth() <= 0:
                        listOfBlocks.remove(block)
                        score += 5 
                    break 


            # Update posisi
            striker.update(strikerXFac)
            lifeLost = ball.update()

            if lifeLost:
                lives -= 1
                ball.reset()
                
            # Akhiri giliran jika nyawa habis
            if lives <= 0:
                running = False 
            

            # Display objek game
            striker.display()
            ball.display()

            for block in listOfBlocks:
                block.display()

            pygame.display.update()
            clock.tick(FPS)
            
        
        # 2. Simpan Skor & Ganti Pemain
        player_scores[current_player] = score 
        
        if current_player == "Pemain 1":
            current_player = "Pemain 2"
        else:
            game_over = True # Setelah Pemain 2, game berakhir total


    # 3. Permainan Selesai Total (Pemain 1 dan Pemain 2 sudah bermain)
    should_restart = show_game_over_screen()
    if should_restart:
        main() 
    else:
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    main()