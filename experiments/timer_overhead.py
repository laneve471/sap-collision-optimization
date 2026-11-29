import time
import timeit

def test0():
    return

def test2():
    start = time.perf_counter()
    start = time.perf_counter()

def test4():
    start = time.perf_counter()
    start = time.perf_counter()
    start = time.perf_counter()
    start = time.perf_counter()

def test6():
    start = time.perf_counter()
    start = time.perf_counter()
    start = time.perf_counter()
    start = time.perf_counter()
    start = time.perf_counter()
    start = time.perf_counter()

n = 100000

for count, func in [(0, test0), (2, test2), (4, test4), (6, test6)]:
    results = timeit.repeat(func, number=n, repeat=5)
    avg = sum(results) / len(results) / n

    print(f"{count} : {avg * 1e9:.2f} ns")

