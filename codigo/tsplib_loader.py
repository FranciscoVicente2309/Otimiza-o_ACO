import math
import numpy as np

class TSPLIBLoader:
    @staticmethod
    def carregar_matriz_distancias(caminho_arquivo: str) -> np.ndarray:
        coords = []
        lendo_coords = False
        
        with open(caminho_arquivo, 'r') as f:
            for linha in f:
                linha = linha.strip()
                if linha == "NODE_COORD_SECTION":
                    lendo_coords = True
                    continue
                elif linha == "EOF":
                    break
                if lendo_coords and linha:
                    partes = linha.split()
                    coords.append((float(partes[1]), float(partes[2])))
        
        n = len(coords)
        dist = np.zeros((n, n), dtype=float)
        for i in range(n):
            for j in range(i + 1, n):
                dx = coords[i][0] - coords[j][0]
                dy = coords[i][1] - coords[j][1]
                d = int(round(math.hypot(dx, dy)))
                dist[i][j] = d
                dist[j][i] = d
                
        return dist