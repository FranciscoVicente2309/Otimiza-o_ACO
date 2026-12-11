# Relatório Técnico — Otimização por Colônia de Formigas (ACO) Aplicada ao Problema do Caixeiro Viajante (TSP)

**Disciplina:** ECT2524 — Introdução à Otimização  
**Instituição:** Escola de Ciências e Tecnologia — Universidade Federal do Rio Grande do Norte (UFRN)  
**Docente:** Prof. Éverton Santi  
**Tema:** Projeto Final (Unidade 2) — Opção 1: Metaheurística para o TSP  

## Integrantes da Equipe
* [Francisco Vicente de Oliveira Neto - 20230025124]

---

## 1. Introdução e Motivação

O Problema do Caixeiro Viajante (*Traveling Salesman Problem* — TSP) é um dos problemas clássicos mais estudados na otimização combinatória. Dado um conjunto de $n$ cidades e as distâncias entre cada par de cidades, o objetivo consiste em encontrar um ciclo hamiltoniano (uma rota fechada que visita cada cidade exatamente uma vez e retorna à origem) de custo total mínimo.

Do ponto de vista da teoria da complexidade computacional, o TSP pertence à classe NP-difícil. Em sua versão simétrica, o espaço de busca possui $\frac{(n - 1)!}{2}$ rotas viáveis distintas, o que torna a enumeração exaustiva e até mesmo formulações de Programação Linear Inteira Mista (como MTZ e MCF, estudadas na Unidade 1) computacionalmente inviáveis em tempo hábil ou memória disponível à medida que $n$ cresce para centenas de cidades.

Enquanto métodos construtivos simples (como o Vizinho Mais Próximo) são rápidos, mas ficam presos a decisões gulosas iniciais, e buscas locais puras (como a vizinhança 2-opt) convergem para o primeiro ótimo local encontrado sem mecanismos de escape, as metaheurísticas oferecem um equilíbrio estratégico entre exploração (*diversificação* do espaço de busca) e explotação (*intensificação* em regiões promissoras). Neste trabalho, implementou-se a metaheurística Otimização por Colônia de Formigas (*Ant Colony Optimization* — ACO) para resolver quatro instâncias clássicas da biblioteca TSPLIB.

---

## 2. Metodologia: Ant Colony Optimization (ACO)

A Otimização por Colônia de Formigas (proposta originalmente por Marco Dorigo como *Ant System*) é uma metaheurística populacional inspirada no comportamento de forrageamento de formigas reais, que depositam uma substância química chamada feromônio no solo para marcar caminhos promissores entre o ninho e a fonte de alimento.

### - Construção Probabilística das Rotas
A cada iteração, $m$ formigas artificiais partem de cidades iniciais sorteadas aleatoriamente e constroem rotas completas passo a passo. Quando uma formiga $k$ está na cidade $i$, a probabilidade $P_{ij}^k$ de escolher uma cidade ainda não visitada $j \in \mathcal{N}_i^k$ é dada pela regra de transição proporcional aleatória:

$$P_{ij}^k = \frac{[\tau_{ij}]^{\alpha} \cdot [\eta_{ij}]^{\beta}}{\sum_{l \in \mathcal{N}_i^k} [\tau_{il}]^{\alpha} \cdot [\eta_{il}]^{\beta}}$$

Onde:
* $\tau_{ij}$ representa a intensidade da trilha de feromônio na aresta $(i, j)$, atuando como memória coletiva aprendida ao longo das iterações;
* $\eta_{ij} = \frac{1}{d_{ij}}$ é a visibilidade heurística (inverso da distância euclidiana arredondada), favorecendo deslocamentos curtos;
* $\alpha$ e $\beta$ são parâmetros positivos que controlam a importância relativa entre o rastro de feromônio (experiência acumulada) e a informação heurística gulosa (distância imediata).

### - Atualização e Evaporação do Feromônio
Após todas as $m$ formigas completarem suas rotas na iteração corrente, a matriz de feromônios é atualizada em duas etapas:

1. **Evaporação:** Todas as arestas sofrem um decaimento controlado pela taxa de evaporação $\rho \in (0, 1)$, evitando a convergência prematura para ótimos locais ruins e permitindo que caminhos antigos sejam esquecidos:
   $$\tau_{ij} \leftarrow (1 - \rho)\tau_{ij}$$

2. **Depósito:** Cada formiga $k$ deposita uma quantidade de feromônio inversamente proporcional ao comprimento total $L_k$ da rota que construiu:
   $$\tau_{ij} \leftarrow \tau_{ij} + \sum_{k=1}^{m} \Delta \tau_{ij}^k, \quad \text{onde } \Delta \tau_{ij}^k = \begin{cases} \dfrac{Q}{L_k}, & \text{se a aresta } (i, j) \text{ pertence à rota da formiga } k \\ 0, & \text{caso contrário} \end{cases}$$

### - Arquitetura do Código
O sistema foi estruturado em Python seguindo o paradigma de Orientação a Objetos, dividido em três módulos autocontidos na pasta `codigo/`:
* `tsplib_loader.py` (`TSPLIBLoader`): realiza o *parsing* dos arquivos `.tsp` da TSPLIB e calcula a matriz simétrica de distâncias segundo a métrica `EUC_2D` ($d_{ij} = \text{nint}\left(\sqrt{(x_i - x_j)^2 + (y_i - y_j)^2}\right)$).
* `aco.py` (`AntColonyTSP`): encapsula a inicialização da matriz de feromônios ($\tau_0 = 1/n$), a construção vetorizada das probabilidades com `numpy`, a atualização evaporativa/cumulativa e o rastreamento da melhor solução global (*best-so-far*).
* `main.py`: orquestra a execução experimental sobre as quatro instâncias, controla as sementes pseudoaleatórias, mede os tempos de execução com `time.perf_counter()` e consolida as estatísticas.

---

## 3. Protocolo Experimental e Ambiente Computacional

### - Instâncias Avaliadas
Foram utilizadas as quatro instâncias padrão da TSPLIB (tipo `EUC_2D`), cujos valores ótimos globais são conhecidos na literatura:
* **`berlin52`:** $52$ cidades (locais em Berlim) — Ótimo conhecido: **$7.542$**
* **`kroA100`:** $100$ cidades (coordenadas aleatórias agrupadas) — Ótimo conhecido: **$21.282$**
* **`ch150`:** $150$ cidades (distribuição espacial uniforme) — Ótimo conhecido: **$6.528$**
* **`kroA200`:** $200$ cidades (coordenadas aleatórias agrupadas) — Ótimo conhecido: **$29.368$**

### - Configuração de Parâmetros e Réplicas
Para garantir uma comparação justa e estatisticamente consistente sem ajuste fino específico por instância (*overfitting* de parâmetros), manteve-se a mesma configuração fixa em todos os testes:
* **Número de formigas (`n_formigas`):** $30$
* **Número de iterações (`n_iteracoes`):** $150$ (totalizando $4.500$ avaliações de rotas por réplica)
* **Peso do feromônio (`alpha`):** $1.0$
* **Peso da visibilidade (`beta`):** $3.0$
* **Taxa de evaporação (`rho`):** $0.5$
* **Constante de depósito (`Q`):** $100.0$
* **Réplicas:** $10$ execuções independentes por instância, utilizando sementes fixadas (`seeds = [10, 20, 30, 40, 50, 60, 70, 80, 90, 100]`) para assegurar total reprodutibilidade.

### - Ambiente Computacional
Os experimentos foram executados de forma sequencial (1 *thread* principal) nas seguintes condições de hardware e software:
- **Processador (CPU):** 13th Gen Intel(R) Core(TM) i7-13620H @ 2.40 GHz — 16 CPUs lógicas (10 núcleos / 16 threads)
- **Memória RAM:** 16 GB (16.384 MB)
- **GPU (não utilizada na execução):** NVIDIA GeForce RTX 4050 Laptop GPU (6 GB VRAM)
* **Sistema Operacional:** [Windows 11]
* **Linguagem e Bibliotecas:** Python [ex. 3.14.12] com `numpy` [ex. 2.5.5].

---

## 4. Resultados Experimentais

A tabela a seguir consolida os resultados obtidos após as 10 réplicas para cada instância. As métricas reportadas são:
* **Best:** menor custo encontrado entre as 10 réplicas;
* **Média:** média aritmética dos custos finais das 10 réplicas;
* **Desvio Padrão:** desvio padrão amostral ($ddof = 1$) dos custos das 10 réplicas;
* **Tempo Médio (s):** tempo médio de parede (*wall-clock*) por réplica, em segundos;
* **Gap (%):** desvio percentual relativo da melhor solução obtida frente ao ótimo conhecido da TSPLIB, calculado por:
  $$\text{Gap (\%)} = \left(\frac{\text{Best} - \text{Ótimo}}{\text{Ótimo}}\right) \times 100$$

| Instância | Ótimo | Best | Média | Desvio Padrão | Tempo Médio (s) | Gap (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| berlin52 | 7542 | 7642 | 7696.70 | 76.08 | 2.04 | 1.33% |
| kroA100 | 21282 | 22613 | 23081.30 | 226.03 | 3.97 | 6.25% |
| ch150 | 6528 | 6736 | 6885.90 | 95.16 | 7.20 | 3.19% |
| kroA200 | 29368 | 33721 | 34231.70 | 342.55 | 8.68 | 14.82% |

---

## 5. Análise e Discussão dos Resultados

### - Qualidade das Soluções e Influência da Topologia das Instâncias
Os resultados demonstram que a metaheurística ACO foi capaz de encontrar soluções de alta qualidade utilizando um orçamento computacional reduzido. Na instância `berlin52`, o algoritmo atingiu custo $7.642$, ficando a apenas $1,33\%$ do ótimo global ($7.542$). Destaca-se também o desempenho na instância `ch150` ($150$ cidades), na qual o ACO alcançou um *gap* de apenas $3,19\%$ ($6.736$ contra $6.528$), superando proporcionalmente o desempenho obtido na instância menor `kroA100` ($6,25\%$).

Esse comportamento evidencia o impacto da distribuição espacial dos nós sobre a dinâmica do ACO: enquanto a `ch150` possui cidades distribuídas de maneira relativamente homogênea no plano — favorecendo o equilíbrio entre visibilidade local ($\eta_{ij}$) e reforço de feromônio —, as instâncias da família `kro` (`kroA100` e `kroA200`) apresentam agrupamentos (*clusters*) irregulares separados por grandes distâncias. Com um limite fixo de $150$ iterações e $30$ formigas, a colônia enfrenta maior dificuldade para explorar transições inter-clusters no espaço combinatorial de $199!/2$ rotas da `kroA200`, resultando em um *gap* de $14,82\%$.

### - Estabilidade Estatística entre Réplicas
Por ser um método estocástico guiado por probabilidades, a análise da dispersão entre as 10 sementes é fundamental. Observa-se uma baixa variabilidade relativa nas instâncias `berlin52` (desvio padrão de $76,08$, cerca de $0,99\%$ da média) e `ch150` (desvio padrão de $95,16$, ou $1,38\%$ da média), indicando que a convergência da colônia é robusta e pouco sensível à semente inicial nesses cenários. Mesmo na maior instância (`kroA200`), o desvio padrão de $342,55$ corresponde a aproximadamente $1,00\%$ do custo médio ($34.231,70$), confirmando a consistência estatística do algoritmo.

### - Escalabilidade Computacional vs. Métodos Exatos
Em relação ao desempenho temporal, o tempo médio de execução cresceu de forma suave e previsível conforme o número de cidades aumentou: $2,04\text{ s}$ ($n=52$), $3,97\text{ s}$ ($n=100$), $7,20\text{ s}$ ($n=150$) e $8,68\text{ s}$ ($n=200$). Esse crescimento polinomial — governado pela complexidade $\mathcal{O}(T \cdot m \cdot n^2)$ de construção das rotas ao longo das $T$ iterações — contrasta drasticamente com os métodos exatos da Unidade 1, nos quais o crescimento exponencial da árvore *branch-and-bound* e o número de variáveis $\mathcal{O}(n^3)$ da formulação MCF inviabilizavam a resolução das instâncias de $150$ e $200$ cidades dentro de limites razoáveis de tempo e memória.

### - Limitações e Possibilidades de Melhoria (Hibridização)
Como limitação inerente ao *Ant System* canônico implementado, nota-se que as formigas realizam apenas a fase construtiva guiada por feromônio, sem refinamento fino nas sub-rotas geradas. Como trabalho futuro, a hibridização do ACO com uma busca local leve (como o operador 2-opt aplicado apenas à melhor formiga de cada iteração — abordagem conhecida como *ACO + Local Search*) reduziria drasticamente os cruzamentos residuais de arestas nas instâncias agrupadas (`kroA100` e `kroA200`), aproximando os *gaps* de zero com pequeno acréscimo no tempo computacional.

---

## 6. Conclusão

O projeto cumpriu plenamente o objetivo de projetar, implementar e avaliar uma metaheurística para o Problema do Caixeiro Viajante. A arquitetura orientada a objetos desenvolvida em Python mostrou-se modular, reprodutível e computacionalmente eficiente, resolvendo instâncias de até $200$ cidades em menos de $9$ segundos por réplica e alcançando desvios próximos ao ótimo global ($1,33\%$ a $3,19\%$ em distribuições regulares). Os experimentos comprovaram na prática o compromisso fundamental da otimização combinatória: abrir mão da garantia formal de otimalidade permite obter soluções de excelente qualidade em tempo viável para problemas NP-difíceis de grande porte.

---

## 7. Referências

* DORIGO, M.; MANIEZZO, V.; COLORNI, A. **Ant System: Optimization by a Colony of Cooperating Agents**. *IEEE Transactions on Systems, Man, and Cybernetics, Part B (Cybernetics)*, v. 26, n. 1, p. 29–41, 1996.
* REINELT, G. **TSPLIB — A Traveling Salesman Problem Library**. *ORSA Journal on Computing*, v. 3, n. 4, p. 376–384, 1991.
* GOLDBARG, M. C.; LUNA, H. P. L. **Otimização Combinatória e Programação Linear: Modelos e Algoritmos**. 2. ed. Rio de Janeiro: Elsevier, 2005.
* SANTI, É. **Notas de Aula — ECT2524: Introdução à Otimização (Aulas 5 a 9)**. Escola de Ciências e Tecnologia, UFRN, 2026.