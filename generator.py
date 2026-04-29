import random

# ============================================================
# Параметры генерации (меняйте здесь)
# ============================================================
k = 24         # размер клаузы
T = 62         # макс. число вхождений одной переменной (в любом знаке)
N = 100        # количество переменных
M = 70         # количество клауз

# ============================================================
# Проверка принципиальной возможности
# ============================================================
if M * k > N * T:
    raise ValueError(
        f"Невозможно сгенерировать формулу: "
        f"требуется {M * k} вхождений, а максимально возможно {N * T}. "
        f"Увеличьте T или N, либо уменьшите M или k."
    )

# ============================================================
# Генерация
# ============================================================
def generate_cnf(k, T, N, M, max_tries=100):
    """
    Возвращает список клауз, каждая клауза – список литералов (целые числа).
    Литерал > 0 – переменная, < 0 – отрицание.
    """
    for _ in range(max_tries):
        # 1. Случайное распределение вхождений переменных (не более T на каждую)
        pool = [v for v in range(1, N + 1) for _ in range(T)]
        random.shuffle(pool)
        selected = pool[:M * k]
        degree = {v: 0 for v in range(1, N + 1)}
        for v in selected:
            degree[v] += 1

        # 2. Построение двудольного графа (переменная–клауза) без кратных рёбер
        #    Жадный алгоритм с приоритетом наибольшей остаточной степени.
        deg = degree.copy()
        clauses = [None] * M
        clause_order = list(range(M))
        random.shuffle(clause_order)
        possible = True

        for c_idx in clause_order:
            candidates = [v for v in range(1, N + 1) if deg[v] > 0]
            if len(candidates) < k:
                possible = False
                break

            # Случайный порядок среди равных степеней, затем по убыванию степени
            random.shuffle(candidates)
            candidates.sort(key=lambda v: deg[v], reverse=True)
            chosen = candidates[:k]

            for v in chosen:
                deg[v] -= 1
            clauses[c_idx] = chosen

        if not possible:
            continue  # попробовать другое распределение степеней

        # 3. Расставляем знаки литералов случайно
        formula = []
        for chosen in clauses:
            lits = [random.choice([-1, 1]) * v for v in chosen]
            random.shuffle(lits)  # порядок внутри клаузы не важен, но для случайности
            formula.append(lits)
        return formula

    raise RuntimeError(f"Не удалось построить формулу за {max_tries} попыток.")

formula = generate_cnf(k, T, N, M)

# ============================================================
# Вывод в формате DIMACS
# ============================================================
with open("example.cnf", "w") as file:
    file.write(f"p cnf {N} {M}\n")
    for clause in formula:
        line = " ".join(str(lit) for lit in clause) + " 0"
        file.write(line + "\n")