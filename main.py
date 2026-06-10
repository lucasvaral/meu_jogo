import pygame
import sys
import os
import random
from datetime import datetime
import pyttsx3

# Importando a função obrigatória do arquivo externo
from recursos.trabalho import desenhar_texto

# Inicialização do Pygame e Voz
pygame.init()
try:
    engine = pyttsx3.init()
except:
    engine = None

# Configuração da Tela (Requisito do Trabalho: 1000x700)
LARGURA, ALTURA = 1000, 700
tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("Invasao Espacial - Pensamento Computacional")

RELOGIO = pygame.time.Clock()

# Cores
BRANCO = (255, 255, 255)
PRETO = (0, 0, 0)
AMARELO = (255, 255, 0)
CINZA = (150, 150, 150)

# Estados do Jogo
TELA_BOAS_VINDAS = 0
JOGANDO = 1
PAUSADO = 2
GAME_OVER = 3
estado_atual = TELA_BOAS_VINDAS

# Variáveis do Sistema
nome_jogador = ""
pontos = 0
recordista_nome = "Ninguem"
recordista_pontos = 0

# Elemento Pulsante (Sol)
raio_sol = 40
sol_crescendo = True

# Tentar carregar Recursos da pasta bases/ se ela existir
try:
    img_fundo = pygame.image.load("bases/fundo.png")
    img_fundo = pygame.transform.scale(img_fundo, (LARGURA, ALTURA))
    img_nave = pygame.image.load("bases/player.png")
    img_nave = pygame.transform.scale(img_nave, (60, 60))
    img_meteoro = pygame.image.load("bases/inimigo.png")
    img_meteoro = pygame.transform.scale(img_meteoro, (50, 50))
    TEM_ASSETS = True
except:
    TEM_ASSETS = False

# Posições iniciais
nave_x = 470
nave_y = 600  # Movimento travado no eixo X (Fica na parte inferior)
nave_velocidade = 8

meteoro_x = random.randint(0, 950)
meteoro_y = -50
meteoro_velocidade = 6

# Elemento Decorativo (Estrela Cadente Randômica)
decorativo_x = random.randint(0, 1000)
decorativo_y = random.randint(0, 300)
decorativo_dx = random.choice([-2, 2])
decorativo_dy = random.choice([-1, 1])

def carregar_recorde():
    global recordista_nome, recordista_pontos
    if os.path.exists("log.dat"):
        with open("log.dat", "r") as f:
            for linha in f:
                partes = linha.strip().split(";")
                if len(partes) == 4:
                    n, p, d, h = partes
                    if int(p) >= recordista_pontos:
                        recordista_pontos = int(p)
                        recordista_nome = n

def salvar_partida():
    agora = datetime.now()
    data_str = agora.strftime("%d/%m/%Y")
    hora_str = agora.strftime("%H:%M:%S")
    with open("log.dat", "a") as f:
        f.write(f"{nome_jogador};{pontos};{data_str};{hora_str}\n")

carregar_recorde()

rodando = True
while rodando:
    RELOGIO.tick(60)
    
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            rodando = False
            
        if evento.type == pygame.KEYDOWN:
            # Requisito: Tecla ESC fecha imediatamente
            if evento.key == pygame.K_ESCAPE:
                rodando = False
                
            if estado_atual == TELA_BOAS_VINDAS:
                if evento.key == pygame.K_BACKSPACE:
                    nome_jogador = nome_jogador[:-1]
                elif evento.key == pygame.K_RETURN and nome_jogador.strip() != "":
                    estado_atual = JOGANDO
                    if engine:
                        try:
                            engine.say("Prepare se")
                            engine.runAndWait()
                        except:
                            pass
                elif evento.unicode.isalnum() and len(nome_jogador) < 12:
                    nome_jogador += evento.unicode
            
            # Requisito: Tecla Espaço pausa o jogo
            elif evento.key == pygame.K_SPACE:
                if estado_atual == JOGANDO:
                    estado_atual = PAUSADO
                elif estado_atual == PAUSADO:
                    estado_atual = JOGANDO
                    
            elif estado_atual == GAME_OVER and evento.key == pygame.K_RETURN:
                pontos = 0
                nave_x = 470
                meteoro_y = -50
                meteoro_x = random.randint(0, 950)
                carregar_recorde()
                estado_atual = JOGANDO

    # Lógica de Atualização
    if estado_atual == JOGANDO:
        # Movimentação apenas no eixo X (Esquerda e Direita)
        teclas = pygame.key.get_pressed()
        if teclas[pygame.K_LEFT] and nave_x > 0:
            nave_x -= nave_velocidade
        if teclas[pygame.K_RIGHT] and nave_x < LARGURA - 60:
            nave_x += nave_velocidade
            
        # Movimentação do Obstáculo (Meteoro caindo)
        meteoro_y += meteoro_velocidade
        if meteoro_y > ALTURA:
            meteoro_y = -50
            meteoro_x = random.randint(0, 950)
            pontos += 1
            meteoro_velocidade += 0.2
            
        # Movimentação Randômica Decorativa (Estrela cadente)
        decorativo_x += decorativo_dx
        decorativo_y += decorativo_dy
        if decorativo_x < 0 or decorativo_x > LARGURA: decorativo_dx *= -1
        if decorativo_y < 0 or decorativo_y > 300: decorativo_dy *= -1
        
        # Sol Pulsante (Aumenta e diminui de tamanho)
        if sol_crescendo:
            raio_sol += 0.15
            if raio_sol >= 50: sol_crescendo = False
        else:
            raio_sol -= 0.15
            if raio_sol <= 35: sol_crescendo = True
            
        # Colisão
        rect_nave = pygame.Rect(nave_x, nave_y, 60, 60)
        rect_meteoro = pygame.Rect(meteoro_x, meteoro_y, 50, 50)
        
        if rect_nave.colliderect(rect_meteoro):
            salvar_partida()
            estado_atual = GAME_OVER
            if engine:
                try:
                    engine.say("Fim de jogo")
                    engine.runAndWait()
                except:
                    pass

    # Desenhar na Tela
    if TEM_ASSETS:
        tela.blit(img_fundo, (0, 0))
    else:
        tela.fill(PRETO)

    if estado_atual == TELA_BOAS_VINDAS:
        desenhar_texto(tela, "INVASAO ESPACIAL", 50, AMARELO, 300, 80)
        desenhar_texto(tela, f"Digite seu nome: {nome_jogador}", 30, BRANCO, 350, 220)
        desenhar_texto(tela, "MECANICA: Use as SETAS (Esquerda/Direita) para jogar.", 24, BRANCO, 220, 320)
        desenhar_texto(tela, "Pressione ESC para fechar.", 20, CINZA, 380, 360)
        desenhar_texto(tela, f"RECORDISTA: {recordista_nome} - {recordista_pontos} Pts", 26, AMARELO, 330, 440)
        
        pygame.draw.rect(tela, CINZA, (400, 530, 200, 50))
        desenhar_texto(tela, "APERTE ENTER", 24, PRETO, 425, 542)

    elif estado_atual == JOGANDO or estado_atual == PAUSADO:
        # Desenha o Sol Pulsante e a Estrela Cadente
        pygame.draw.circle(tela, AMARELO, (900, 100), int(raio_sol))
        pygame.draw.circle(tela, BRANCO, (decorativo_x, decorativo_y), 4)
        
        if TEM_ASSETS:
            tela.blit(img_nave, (nave_x, nave_y))
            tela.blit(img_meteoro, (meteoro_x, meteoro_y))
        else:
            # Quadrados de segurança se não houver imagens prontas
            pygame.draw.rect(tela, BRANCO, (nave_x, nave_y, 60, 60))
            pygame.draw.rect(tela, (255, 0, 0), (meteoro_x, meteoro_y, 50, 50))
            
        desenhar_texto(tela, f"Pontos: {pontos}", 30, BRANCO, 20, 20)
        desenhar_texto(tela, "Pressione ESPACO para pausar.", 16, CINZA, 20, 660)
        
        if estado_atual == PAUSADO:
            desenhar_texto(tela, "PAUSE", 80, AMARELO, 380, 300)

    elif estado_atual == GAME_OVER:
        desenhar_texto(tela, "GAME OVER", 60, (255, 0, 0), 360, 150)
        desenhar_texto(tela, f"Sua Pontuacao: {pontos}", 30, BRANCO, 400, 260)
        desenhar_texto(tela, f"O maior pontuador atual e: {recordista_nome} ({recordista_pontos} pts)", 26, AMARELO, 250, 360)
        desenhar_texto(tela, "Pressione ENTER para reiniciar ou ESC para sair", 22, BRANCO, 240, 500)

    pygame.display.flip()

pygame.quit()
sys.exit()