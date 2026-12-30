# Purpose: a colleague's assistant has written 60 lines, “tests are green”. A small checker reads the code as a tree and finds the seven things that generated code gets wrong again and again. Then it's clear what the person still has to look at.
import ast
CODE = '''
import requests, os
API_KEY = "sk-live-8f3a91"
def ask(q, history=[]):
    history.append(q)
    r = requests.post("https://api.example.com/chat", json={"q": q, "key": API_KEY})
    try:
        return r.json()["answer"]
    except:
        return ""
def refund(order, amount):
    for i in range(3):
        requests.post("https://pay.example.com/refund", json={"order": order, "amount": amount})
def test_ask():
    ask("hello")
def test_refund():
    assert True
'''
def look(src):
    out = []; add = lambda n, t, bad: out.append((n.lineno, bad, t))
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, ast.ExceptHandler) and n.type is None: add(n, "catches every error and hides it", 2)
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and getattr(n.func.value, "id", "") == "requests" and not any(k.arg == "timeout" for k in n.keywords): add(n, f"requests.{n.func.attr} without a time limit", 2)
        if isinstance(n, ast.Assign) and isinstance(n.value, ast.Constant) and str(n.value.value).startswith(("sk-", "ghp_", "AKIA")): add(n, "a key in the code", 3)
        if isinstance(n, ast.FunctionDef):
            if any(isinstance(d, (ast.List, ast.Dict)) for d in n.args.defaults): add(n, f"{n.name}: a list as a default is shared by all customers", 3)
            if n.name.startswith("test_") and not any(isinstance(x, ast.Assert) and not isinstance(x.test, ast.Constant) for x in ast.walk(n)): add(n, f"{n.name}: checks nothing", 2)
        if isinstance(n, ast.For) and any(isinstance(x, ast.Call) and getattr(x.func, "attr", "") == "post" for x in ast.walk(n)) and "refund" in ast.dump(n): add(n, "pays up to three times: a repeat without a number that prevents it", 3)
    return sorted(out)
if __name__ == "__main__":
    L = look(CODE); [print(f"line {n:2}  {'!' * b:3} {t}") for n, b, t in L]; print(f"\n{len(L)} finds in {len(CODE.strip().splitlines())} lines, although “the tests are green”: one of them says assert True"); assert len(L) == 8
    print("\nwhat no checker sees: is that the right thing to build? is an empty answer what the customer should see? who may call refund?")
