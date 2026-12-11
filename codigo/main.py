from pathlib import Path
import time
import numpy as np
from tsplib_loader import TSPLIBLoader
from aco import AntColonyTSP

def main():
    # não mexa
    pasta_tsps = Path(__file__).resolve().parent / "tsps"

    instancias = [
        ("berlin52", pasta_tsps / "berlin52.tsp", 7542),
        ("kroA100",  pasta_tsps / "kroA100.tsp",  21282),
        ("ch150",    pasta_tsps / "ch150.tsp",    6528),
        ("kroA200",  pasta_tsps / "kroA200.tsp",  29368),
    ]

    seeds = [10, 20, 30, 40, 50, 60, 70, 80, 90, 100]

    parametros_aco = {
        "n_formigas": 30,
        "n_iteracoes": 150,
        "alpha": 1.0,
        "beta": 3.0,
        "rho": 0.5,
        "Q": 100.0
    }

    print("| Instância | Ótimo | Best | Média | Desvio Padrão | Tempo Médio (s) | Gap (%) |")
    print("| :--- | :---: | :---: | :---: | :---: | :---: | :---: |")

    for nome, caminho_arquivo, otimo in instancias:
        dist = TSPLIBLoader.carregar_matriz_distancias(str(caminho_arquivo))
        solver = AntColonyTSP(dist, **parametros_aco)

        custos = []
        tempos = []

        for seed in seeds:
            inicio = time.perf_counter()
            _, custo = solver.resolver(seed=seed)
            fim = time.perf_counter()

            custos.append(custo)
            tempos.append(fim - inicio)

        best = np.min(custos)
        media = np.mean(custos)
        desvio = np.std(custos, ddof=1)
        tempo_medio = np.mean(tempos)
        gap = ((best - otimo) / otimo) * 100.0

        print(f"| {nome} | {otimo} | {best:.0f} | {media:.2f} | {desvio:.2f} | {tempo_medio:.2f} | {gap:.2f}% |")

if __name__ == "__main__":
    main()