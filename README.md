
---

## Estrutura do Repositório

```text
├── README.md               # Instruções de instalação e execução
├── requirements.txt        # Dependências do projeto
├── relatorio.md            # Relatório
├── apresentacao.pdf        # Slides da apresentação
└── codigo/
    ├── tsps/               # Instâncias da TSPLIB (padrão EUC_2D)
    │   ├── berlin52.tsp
    │   ├── kroA100.tsp
    │   ├── ch150.tsp
    │   └── kroA200.tsp
    ├── tsplib_loader.py    # Leitura dos arquivos .tsp e cálculo da matriz de distâncias
    ├── aco.py              # Implementação orientada a objetos da metaheurística ACO (AntColonyTSP)
    └── main.py             # Orquestrador dos experimentos (10 réplicas por instância)
```

---

## Pré-requisitos e Instalação (Windows)

O projeto foi desenvolvido em **Python 3** utilizando a biblioteca `numpy` para operações matriciais e controle de sementes pseudoaleatórias.

1. **Clone o repositório e acesse a pasta do projeto:**
   ```powershell
   git clone <URL_DO_SEU_REPOSITORIO>
   cd <NOME_DA_PASTA_DO_REPOSITORIO>
   ```

2. **Crie o ambiente virtual (`venv`):**
   ```powershell
   python -m venv venv
   ```

3. **Ative o ambiente virtual:**
   * **No PowerShell:**
     ```powershell
     .\venv\Scripts\Activate.ps1
     ```
     *(Caso o PowerShell bloqueie a execução de scripts por política de segurança, execute antes: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`)*
   * **No Prompt de Comando (CMD):**
     ```cmd
     venv\Scripts\activate.bat
     ```

4. **Instale as dependências:**
   ```powershell
   pip install -r requirements.txt
   ```

---

## Como Reproduzir os Resultados

Com o ambiente virtual `(venv)` ativado na raiz do repositório, execute o script principal:

```powershell
python codigo/main.py
```

### Protocolo Experimental Configurado
* **Instâncias avaliadas:** `berlin52` ($n = 52$), `kroA100` ($n = 100$), `ch150` ($n = 150$) e `kroA200` ($n = 200$), todas no padrão `EUC_2D` da TSPLIB.
* **Réplicas:** 10 execuções independentes por instância utilizando sementes fixadas (`seeds = [10, 20, 30, 40, 50, 60, 70, 80, 90, 100]`) para garantir reprodutibilidade.
* **Parâmetros do ACO (fixos para todas as instâncias):**
  * `n_formigas = 30` (número de formigas por iteração)
  * `n_iteracoes = 150` (critério de parada)
  * `alpha = 1.0` (peso da trilha de feromônio $\tau_{ij}$)
  * `beta = 3.0` (peso da visibilidade heurística $\eta_{ij} = 1/d_{ij}$)
  * `rho = 0.5` (taxa de evaporação do feromônio)
  * `Q = 100.0` (constante de depósito de feromônio)

Ao finalizar a execução, o script imprime no terminal a tabela em formato Markdown contendo os valores de **Best**, **Média**, **Desvio Padrão**, **Tempo Médio (s)** e **Gap (%)**, documentados e analisados no arquivo `relatorio.md`.

---

## Como Alterar Parâmetros e Sementes para Novos Testes

Caso deseje testar diferentes configurações de hiperparâmetros, alterar a quantidade de réplicas ou modificar as sementes aleatórias, edite diretamente o arquivo `codigo/testar_x_sementes.py` (linhas 18 a 27):

```python
    # Lista de sementes
    # Para testar 30 réplicas, por exemplo, altere range(1, 11) para range(1, 31)
    seeds = [10 * i for i in range(1, 11)]

    # Hiperparâmetros do Ant Colony Optimization (ACO)
    parametros_aco = {
        "n_formigas": 30,    # Tamanho da colônia (número de formigas por iteração)
        "n_iteracoes": 150,  # Critério de parada (total de iterações por execução)
        "alpha": 1.0,        # Peso da trilha de feromônio
        "beta": 3.0,         # Peso da visibilidade heurística (1 / distância)
        "rho": 0.5,          # Taxa de evaporação do feromônio (0 < rho < 1)
        "Q": 100.0           # Constante de depósito de feromônio
    } #rode 'python codigo/testar_x_sementes.py' no terminal para testar
         


