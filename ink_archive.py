import math
import json
import sys

def ink_archive(data):
    results = []
    for challenge in data:
        ratios = challenge['ratios']
        goods = challenge['goods']
        n = len(goods)
        INF = math.inf
        dist = [[INF] * n for _ in range(n)]
        nxt = [[-1] * n for _ in range(n)]
        rates = [[0] * n for _ in range(n)]
        
        for i in range(n):
            dist[i][i] = 0.0
            nxt[i][i] = i
            
        for r in ratios:
            u = int(r[0])
            v = int(r[1])
            rate_val = float(r[2])
            rates[u][v] = rate_val
            w = -math.log(rate_val)
            if w < dist[u][v]:
                dist[u][v] = w
                nxt[u][v] = v
                
        for k in range(n):
            for i in range(n):
                if dist[i][k] >= INF:
                    continue
                for j in range(n):
                    if dist[i][k] + dist[k][j] < dist[i][j]:
                        dist[i][j] = dist[i][k] + dist[k][j]
                        nxt[i][j] = nxt[i][k]
                        
        print("Distance matrix:")
        for row in dist:
            print(row)

        print("Nxt matrix:")
        for row in nxt:
            print(row)

        found = False
        for i in range(n):
            if dist[i][i] < 0:
                path = [i]
                cur = i
                rates_path = []
                gain = 1.0
                while nxt[cur][i] != i:
                    rates_path.append(rates[cur][nxt[cur][i]])
                    gain = gain * rates[cur][nxt[cur][i]]
                    cur = nxt[cur][i]
                    path.append(cur)
                path.append(i)
                rates_path.append(rates[cur][i])
                gain = gain * rates[cur][i]
                gain = (gain - 1) * 100
                path_names = [goods[idx] for idx in path]
                results.append({"path": path_names, "gain": gain})
                found = True
                break
                
        if not found:
            results.append({"path": [], "gain": 0.0})
            
    # print(results)
    return results