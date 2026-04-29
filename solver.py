from pysat.formula import CNF
import math
import random

# функция проверяющая выполнимость CNF
def is_satisfiable(cnf, vars_values):
    for clause in cnf.clauses:
        is_sat = False
        for lit in clause:
            if (lit > 0 and vars_values[lit] == 1) or (lit < 0 and vars_values[-lit] == 0):
                is_sat = True
                break
        if not is_sat:
            return False
    return True

# считывание CNF
cnf = CNF(from_file='example.cnf')

lens = [len(x) for x in cnf.clauses]

# проверка на то, что CNF является k-CNF
if (min(lens) != max(lens)):
    raise Exception("Не k-CNF!")

k = min(lens)
T = 2**(math.log2((2**(k/2)*math.e**(-1) - 1)*k**(-1)))

# в какие элементарные дизъюнкции входит каждый литерал
lit_in_clauses = dict((x, []) for x in range(1, cnf.nv + 1))
for lit in range(1, cnf.nv + 1):
    for i, clause in enumerate(cnf.clauses):
        if (lit in clause) or (-lit in clause):
            lit_in_clauses[lit].append(i)

# проверка выполнимости условий теоремы
if (k & 1 == 1) or (k < 12) or (len(max(lit_in_clauses.values(), key=len)) > T):
    print("Внимание! Алгоритм может работать неправильно, поскольку не выполняются условия теоремы")

sat_clauses = set() # множество выполненных элементарных дизъюнкций
assign_var_counter = [0 for i in range(len(cnf.clauses))] # количество назначенных переменных для каждой элементарной дизъюнкции
vars_values = [-1 for i in range(cnf.nv + 1)] # массив значений переменных

# шаг 1 алгоритма
for lit in range(1, cnf.nv + 1):
    assign = True
    for num_clause in lit_in_clauses[lit]:
        if (num_clause not in sat_clauses) and (assign_var_counter[num_clause] >= (k >> 1)):
            assign = False
            break
    if assign:
        vars_values[lit] = random.randint(0, 1)
        for num_clause in lit_in_clauses[lit]:
            assign_var_counter[num_clause] += 1
            if (vars_values[lit] == 0 and (-lit in cnf.clauses[num_clause])) or (vars_values[lit] == 1 and (lit in cnf.clauses[num_clause])):
                sat_clauses.add(num_clause)

# поиск неназначенных переменных
not_assign_vars = []
for i in range(1, cnf.nv + 1):
    if vars_values[i] == -1:
        not_assign_vars.append(i)

# шаг 2 алгоритма
cnt = 2**len(not_assign_vars)
for i in range(cnt):
    tmp = i
    for var in not_assign_vars:
        vars_values[var] = tmp & 1
        tmp >>= 1
    if is_satisfiable(cnf, vars_values):
        print("CNF выполнима. Выполняющий набор:")
        for i in range(1, cnf.nv + 1):
            print(str(i) + ' — ' + str(vars_values[i]))
        exit(0)
print("CNF невыполнима")