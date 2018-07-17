from functools import lru_cache

@lru_cache(maxsize=None)
def fibonacci(n):
    '''
    Fibonacci's numbers, memoized.

    >>> fibonacci(100)
    354224848179261915075

    >>> list(map(fibonacci, range(20))) 
    ... # doctest: +NORMALIZE_WHITESPACE
    [0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 
     144, 233, 377, 610, 987, 1597, 2584, 4181]

    '''
    if n < 2: 
        return n

    return fibonacci(n-1) + fibonacci(n-2)
