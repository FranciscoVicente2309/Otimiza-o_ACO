import numpy as np

class AntColonyTSP:
    def __init__(
        self,
        dist: np.ndarray,
        n_formigas: int = 30,
        n_iteracoes: int = 150,
        alpha: float = 1.0,
        beta: float = 3.0,
        rho: float = 0.5,
        Q: float = 100.0
    ):
        self.dist = dist
        self.n = len(dist)
        self.n_formigas = n_formigas
        self.n_iteracoes = n_iteracoes
        self.alpha = alpha
        self.beta = beta
        self.rho = rho
        self.Q = Q

        self.eta = np.zeros((self.n, self.n), dtype=float)
        for i in range(self.n):
            for j in range(self.n):
                if i != j:
                    self.eta[i][j] = 1.0 / max(self.dist[i][j], 1e-10)
        self.eta_beta = self.eta ** self.beta

    def _construir_rota_formiga(self, atratividade: np.ndarray, rng: np.random.Generator):
        cidade_inicial = int(rng.integers(0, self.n))
        rota = [cidade_inicial]
        visitadas = np.zeros(self.n, dtype=bool)
        visitadas[cidade_inicial] = True

        atual = cidade_inicial
        custo_total = 0.0

        for _ in range(self.n - 1):
            probs = np.where(visitadas, 0.0, atratividade[atual])
            soma_probs = probs.sum()

            if soma_probs > 0:
                probs /= soma_probs
                proxima = int(rng.choice(self.n, p=probs))
            else:
                nao_visitadas = np.where(~visitadas)[0]
                proxima = int(rng.choice(nao_visitadas))

            rota.append(proxima)
            visitadas[proxima] = True
            custo_total += self.dist[atual][proxima]
            atual = proxima

        custo_total += self.dist[atual][cidade_inicial]
        return rota, custo_total

    def _atualizar_feromonio(self, tau: np.ndarray, rotas: list, custos: list):
        # Evaporação
        tau *= (1.0 - self.rho)

        # Depósito proporcional à qualidade da rota (Q / L_k)
        for rota, custo in zip(rotas, custos):
            deposito = self.Q / custo
            for i in range(self.n):
                u = rota[i]
                v = rota[(i + 1) % self.n]
                tau[u][v] += deposito
                tau[v][u] += deposito

    def resolver(self, seed: int = 42):
        rng = np.random.default_rng(seed)
        tau = np.ones((self.n, self.n), dtype=float) * (1.0 / self.n)

        melhor_rota = None
        melhor_custo = float('inf')

        for _ in range(self.n_iteracoes):
            rotas_iteracao = []
            custos_iteracao = []

            atratividade = (tau ** self.alpha) * self.eta_beta

            for _ in range(self.n_formigas):
                rota, custo = self._construir_rota_formiga(atratividade, rng)
                rotas_iteracao.append(rota)
                custos_iteracao.append(custo)

                if custo < melhor_custo:
                    melhor_custo = custo
                    melhor_rota = rota

            self._atualizar_feromonio(tau, rotas_iteracao, custos_iteracao)

        return melhor_rota, melhor_custo