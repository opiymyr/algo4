import matplotlib.pyplot as plt


class InvestmentOptimizer:

    def max_profit_1d(self, stocks, budget):
        dp = [0] * (budget + 1)
        chosen = [[] for _ in range(budget + 1)]  

        for number, (cost, profit) in enumerate(stocks, start=1):

            for k in range(budget, cost - 1, -1):
                if dp[k - cost] + profit > dp[k]:
                    dp[k] = dp[k - cost] + profit
                    chosen[k] = chosen[k - cost] + [number]

        return dp[budget], chosen[budget]

    def max_profit_2d(self, stocks, bonds, total_budget, risk_limit):
        profit, stocks_amount, bonds_amount = self._solve(stocks, bonds, total_budget, risk_limit, years=1)[1]
        return profit, stocks_amount, bonds_amount

    def max_profit_3d(self, stocks, bonds, total_budget, risk_limit, horizon):
        return self._solve(stocks, bonds, total_budget, risk_limit, horizon)

    def _solve(self, stocks, rate, total_budget, risk_limit, years):
        limit = int(total_budget * risk_limit // 100) 
        n = len(stocks)
        result = {}

        for t in range(1, years + 1):
            dp = [[float("-inf")] * (limit + 1) for _ in range(n + 1)]
            dp[0][0] = 0

            for i in range(1, n + 1):
                cost, profit = stocks[i - 1]
                for j in range(limit + 1):
                    dp[i][j] = dp[i - 1][j]            
                    if j >= cost:                       
                        dp[i][j] = max(dp[i][j], dp[i - 1][j - cost] + profit * t)

            bond_growth = (1 + rate) ** t - 1
            options = []
            for j in range(limit + 1):
                bonds_amount = total_budget - j
                total = dp[n][j] + bonds_amount * bond_growth
                options.append((total, j, bonds_amount))

            result[t] = max(options)

        return result


def greedy(stocks, budget):
    order = sorted(range(len(stocks)),
                   key=lambda i: stocks[i][1] / stocks[i][0], reverse=True)
    total_profit, selected = 0, []
    for i in order:
        cost, profit = stocks[i]
        if cost <= budget:
            budget -= cost
            total_profit += profit
            selected.append(i + 1)
    return total_profit, sorted(selected)


def plot_profit(optimizer, stocks, rate, risk_limit, max_budget=600):
    budgets = list(range(0, max_budget + 1, 10))
    only_stocks = [optimizer.max_profit_1d(stocks, b)[0] for b in budgets]
    greedy_profit = [greedy(stocks, b)[0] for b in budgets]
    mixed = [optimizer.max_profit_2d(stocks, rate, b, risk_limit)[0] for b in budgets]

    plt.figure(figsize=(9, 5))
    plt.step(budgets, only_stocks, where="post", label="ДП: только акции")
    plt.step(budgets, greedy_profit, where="post", linestyle="--", label="Жадный: только акции")
    plt.plot(budgets, mixed, label=f"ДП: акции (до {risk_limit}%) + облигации")
    plt.xlabel("Бюджет")
    plt.ylabel("Прибыль")
    plt.title("Зависимость прибыли от бюджета")
    plt.grid(True)
    plt.legend()
    plt.savefig("profit.png", dpi=120)
    plt.show()


if __name__ == "__main__":
    stocks = [(100, 10), (200, 30), (150, 20)]
    rate, budget, risk = 0.05, 300, 50
    optimizer = InvestmentOptimizer()

    profit, selected = optimizer.max_profit_1d(stocks, budget)
    print(f"Одномерное ДП: прибыль {profit}, акции {selected}")

    profit, in_stocks, in_bonds = optimizer.max_profit_2d(stocks, rate, budget, risk)
    print(f"Двумерное ДП: stocks: {in_stocks}, bonds: {in_bonds}, profit: {profit:.1f}")

    print("\nС учётом срока:")
    horizons = optimizer.max_profit_3d(stocks, rate, budget, risk, horizon=40)
    for t in (1, 5, 10, 20, 40):
        profit, in_stocks, in_bonds = horizons[t]
        print(f"  срок {t:2}: акции {in_stocks}, облигации {in_bonds}, прибыль {profit:.1f}")

    print("\nСравнение с жадным алгоритмом:")
    tests = [
        (stocks, 300),
        ([(10, 60), (20, 100), (30, 120)], 50),
    ]
    for data, b in tests:
        print(f"  акции {data}, бюджет {b}")
        print(f"    ДП:     {optimizer.max_profit_1d(data, b)}")
        print(f"    Жадный: {greedy(data, b)}")

    plot_profit(optimizer, stocks, rate, risk)
