import sympy as sp
def solve():
    x = sp.Symbol('x')
    eq = sp.Eq(x**2 + 5*x + 6, 0)
    ans = sp.solve(eq, x)
    if any(i.is_real and i < 0 for i in ans):
        return "Negative solutions"
    return str(ans[0]) + ", " + str(ans[1])

print(solve())
