import pygame
import random
import sys

# Inicialização do Pygame
pygame.init()

# Cores
PRETO = (0, 0, 0)
BRANCO = (255, 255, 255)
CIANO = (0, 255, 255)
AZUL = (0, 0, 255)
LARANJA = (255, 165, 0)
AMARELO = (255, 255, 0)
VERDE = (0, 255, 0)
ROXO = (128, 0, 128)
VERMELHO = (255, 0, 0)

# Configurações do jogo
LARGURA_TELA = 800
ALTURA_TELA = 600
TAMANHO_BLOCO = 30
LARGURA_GRADE = 10
ALTURA_GRADE = 20
LATERAL_ESQUERDA = (LARGURA_TELA - LARGURA_GRADE * TAMANHO_BLOCO) // 2

# Formas dos tetrominós
FORMAS = [
    [[1, 1, 1, 1]],  # I
    [[1, 1], [1, 1]],  # O
    [[1, 1, 1], [0, 1, 0]],  # T
    [[1, 1, 1], [1, 0, 0]],  # L
    [[1, 1, 1], [0, 0, 1]],  # J
    [[0, 1, 1], [1, 1, 0]],  # S
    [[1, 1, 0], [0, 1, 1]]   # Z
]

CORES = [CIANO, AMARELO, ROXO, LARANJA, AZUL, VERDE, VERMELHO]

# Configuração da tela
tela = pygame.display.set_mode((LARGURA_TELA, ALTURA_TELA))
pygame.display.set_caption("Brick Game - Estilo Tetris")
relogio = pygame.time.Clock()
fonte = pygame.font.SysFont('Arial', 25, bold=True)

class Tetromino:
    def __init__(self):
        self.forma_index = random.randint(0, len(FORMAS) - 1)
        self.forma = FORMAS[self.forma_index]
        self.cor = CORES[self.forma_index]
        self.linha = 0
        self.coluna = LARGURA_GRADE // 2 - len(self.forma[0]) // 2

    def rotacionar(self):
        # Transpõe a matriz para rotacionar
        linhas = len(self.forma)
        colunas = len(self.forma[0])
        forma_rotacionada = [[0 for _ in range(linhas)] for _ in range(colunas)]
        
        for r in range(linhas):
            for c in range(colunas):
                forma_rotacionada[c][linhas-1-r] = self.forma[r][c]
        
        return forma_rotacionada

class Jogo:
    def __init__(self):
        self.grade = [[0 for _ in range(LARGURA_GRADE)] for _ in range(ALTURA_GRADE)]
        self.pontuacao = 0
        self.nivel = 1
        self.linhas_eliminadas = 0
        self.game_over = False
        self.tetromino_atual = self.novo_tetromino()
        self.proximo_tetromino = self.novo_tetromino()
        self.velocidade_queda = 0.5  # blocos por segundo
        self.tempo_ultima_queda = 0

    def novo_tetromino(self):
        return Tetromino()

    def tetromino_valido(self, tetromino, linha, coluna, forma=None):
        if forma is None:
            forma = tetromino.forma
        
        for r, linha_forma in enumerate(forma):
            for c, valor in enumerate(linha_forma):
                if valor:
                    # Verifica se está dentro dos limites
                    if (linha + r >= ALTURA_GRADE or 
                        coluna + c < 0 or 
                        coluna + c >= LARGURA_GRADE or 
                        (linha + r >= 0 and self.grade[linha + r][coluna + c])):
                        return False
        return True

    def fixar_tetromino(self):
        for r, linha_forma in enumerate(self.tetromino_atual.forma):
            for c, valor in enumerate(linha_forma):
                if valor and self.tetromino_atual.linha + r >= 0:
                    self.grade[self.tetromino_atual.linha + r][self.tetromino_atual.coluna + c] = self.tetromino_atual.cor
        
        self.verificar_linhas_completas()
        self.tetromino_atual = self.proximo_tetromino
        self.proximo_tetromino = self.novo_tetromino()
        
        # Verifica game over
        if not self.tetromino_valido(self.tetromino_atual, self.tetromino_atual.linha, self.tetromino_atual.coluna):
            self.game_over = True

    def verificar_linhas_completas(self):
        linhas_para_eliminar = []
        for r in range(ALTURA_GRADE):
            if all(self.grade[r]):
                linhas_para_eliminar.append(r)
        
        for linha in linhas_para_eliminar:
            # Remove a linha completa
            del self.grade[linha]
            # Adiciona nova linha no topo
            self.grade.insert(0, [0 for _ in range(LARGURA_GRADE)])
        
        # Atualiza pontuação
        if linhas_para_eliminar:
            self.linhas_eliminadas += len(linhas_para_eliminar)
            self.pontuacao += {1: 100, 2: 300, 3: 500, 4: 800}[len(linhas_para_eliminar)] * self.nivel
            self.nivel = self.linhas_eliminadas // 10 + 1
            self.velocidade_queda = 0.5 + (self.nivel - 1) * 0.1

    def mover(self, dx, dy):
        if not self.game_over:
            nova_coluna = self.tetromino_atual.coluna + dx
            nova_linha = self.tetromino_atual.linha + dy
            
            if self.tetromino_valido(self.tetromino_atual, nova_linha, nova_coluna):
                self.tetromino_atual.coluna = nova_coluna
                self.tetromino_atual.linha = nova_linha
                return True
        return False

    def rotacionar_tetromino(self):
        if not self.game_over:
            forma_rotacionada = self.tetromino_atual.rotacionar()
            if self.tetromino_valido(self.tetromino_atual, self.tetromino_atual.linha, self.tetromino_atual.coluna, forma_rotacionada):
                self.tetromino_atual.forma = forma_rotacionada

    def descer_rapido(self):
        if not self.game_over:
            while self.mover(0, 1):
                pass
            self.fixar_tetromino()

    def desenhar_grade(self):
        for r in range(ALTURA_GRADE):
            for c in range(LARGURA_GRADE):
                if self.grade[r][c]:
                    pygame.draw.rect(tela, self.grade[r][c], 
                                   [LATERAL_ESQUERDA + c * TAMANHO_BLOCO, 
                                    r * TAMANHO_BLOCO, 
                                    TAMANHO_BLOCO, TAMANHO_BLOCO])
                    pygame.draw.rect(tela, BRANCO, 
                                   [LATERAL_ESQUERDA + c * TAMANHO_BLOCO, 
                                    r * TAMANHO_BLOCO, 
                                    TAMANHO_BLOCO, TAMANHO_BLOCO], 1)

    def desenhar_tetromino(self, tetromino, offset_x=0, offset_y=0):
        for r, linha_forma in enumerate(tetromino.forma):
            for c, valor in enumerate(linha_forma):
                if valor:
                    pygame.draw.rect(tela, tetromino.cor, 
                                   [LATERAL_ESQUERDA + (tetromino.coluna + c + offset_x) * TAMANHO_BLOCO, 
                                    (tetromino.linha + r + offset_y) * TAMANHO_BLOCO, 
                                    TAMANHO_BLOCO, TAMANHO_BLOCO])
                    pygame.draw.rect(tela, BRANCO, 
                                   [LATERAL_ESQUERDA + (tetromino.coluna + c + offset_x) * TAMANHO_BLOCO, 
                                    (tetromino.linha + r + offset_y) * TAMANHO_BLOCO, 
                                    TAMANHO_BLOCO, TAMANHO_BLOCO], 1)

    def desenhar_proximo_tetromino(self):
        texto_proximo = fonte.render("Próxima Peça:", True, BRANCO)
        tela.blit(texto_proximo, [LARGURA_TELA - 200, 50])
        
        # Desenha o próximo tetromino
        for r, linha_forma in enumerate(self.proximo_tetromino.forma):
            for c, valor in enumerate(linha_forma):
                if valor:
                    pygame.draw.rect(tela, self.proximo_tetromino.cor, 
                                   [LARGURA_TELA - 150 + c * TAMANHO_BLOCO, 
                                    100 + r * TAMANHO_BLOCO, 
                                    TAMANHO_BLOCO, TAMANHO_BLOCO])
                    pygame.draw.rect(tela, BRANCO, 
                                   [LARGURA_TELA - 150 + c * TAMANHO_BLOCO, 
                                    100 + r * TAMANHO_BLOCO, 
                                    TAMANHO_BLOCO, TAMANHO_BLOCO], 1)

    def desenhar_informacoes(self):
        texto_pontuacao = fonte.render(f"Pontuação: {self.pontuacao}", True, BRANCO)
        texto_nivel = fonte.render(f"Nível: {self.nivel}", True, BRANCO)
        texto_linhas = fonte.render(f"Linhas: {self.linhas_eliminadas}", True, BRANCO)
        
        tela.blit(texto_pontuacao, [LARGURA_TELA - 200, 200])
        tela.blit(texto_nivel, [LARGURA_TELA - 200, 230])
        tela.blit(texto_linhas, [LARGURA_TELA - 200, 260])

    def desenhar(self):
        tela.fill(PRETO)
        
        # Desenha borda da área de jogo
        pygame.draw.rect(tela, BRANCO, 
                        [LATERAL_ESQUERDA - 2, 0, 
                         LARGURA_GRADE * TAMANHO_BLOCO + 4, 
                         ALTURA_GRADE * TAMANHO_BLOCO], 2)
        
        self.desenhar_grade()
        
        if not self.game_over:
            self.desenhar_tetromino(self.tetromino_atual)
        
        self.desenhar_proximo_tetromino()
        self.desenhar_informacoes()
        
        if self.game_over:
            texto_game_over = fonte.render("GAME OVER!", True, VERMELHO)
            texto_reiniciar = fonte.render("Pressione R para reiniciar", True, BRANCO)
            tela.blit(texto_game_over, [LARGURA_TELA // 2 - 80, ALTURA_TELA // 2 - 30])
            tela.blit(texto_reiniciar, [LARGURA_TELA // 2 - 120, ALTURA_TELA // 2 + 10])

def main():
    jogo = Jogo()
    executando = True
    
    while executando:
        tempo_atual = pygame.time.get_ticks() / 1000  # tempo em segundos
        
        # Queda automática do tetromino
        if not jogo.game_over and tempo_atual - jogo.tempo_ultima_queda > 1 / jogo.velocidade_queda:
            if not jogo.mover(0, 1):
                jogo.fixar_tetromino()
            jogo.tempo_ultima_queda = tempo_atual
        
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                executando = False
            
            if evento.type == pygame.KEYDOWN:
                if not jogo.game_over:
                    if evento.key == pygame.K_LEFT:
                        jogo.mover(-1, 0)
                    elif evento.key == pygame.K_RIGHT:
                        jogo.mover(1, 0)
                    elif evento.key == pygame.K_DOWN:
                        jogo.mover(0, 1)
                    elif evento.key == pygame.K_UP:
                        jogo.rotacionar_tetromino()
                    elif evento.key == pygame.K_SPACE:
                        jogo.descer_rapido()
                
                if evento.key == pygame.K_r and jogo.game_over:
                    jogo = Jogo()  # Reinicia o jogo
        
        jogo.desenhar()
        pygame.display.update()
        relogio.tick(60)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()