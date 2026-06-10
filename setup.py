import sys
from cx_Freeze import setup, Executable

# Arquivos extras que o jogo precisa para rodar
arquivos_extras = ['bases/', 'Recursos/', 'log.dat']

configuracao_alvo = Executable(
    script="main.py",
    base="Win32GUI" if sys.platform == "win32" else None, # Oculta a janela preta do prompt ao abrir o jogo
    target_name="InvasaoEspacial.exe"
)

setup(
    name="Invasao Espacial",
    version="1.0",
    description="Trabalho de Pensamento Computacional",
    options={"build_exe": {"include_files": arquivos_extras}},
    executables=[configuracao_alvo]
)