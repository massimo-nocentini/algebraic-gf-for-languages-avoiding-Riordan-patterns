
from collections import namedtuple
from functools import wraps

import sympy

J_index = namedtuple('J_index', ['j'])
W_index = namedtuple('W_index', ['w_1', 'w_0'])

def words(avoiding, ones, zeros):
    '''
    I'm a simple implementation of a word generator, in the sense of Python
    generator, inspired by a tableau schema. If exausted, `words` yields all
    binary words that don't contain pattern `avoiding`, using the given
    occurrences of `ones` and `zeros`, respectively.
    '''

    a = len(avoiding)

    def W(word, ones, zeros):

        if ones:
            one = ones[0]
            new_word = word + [one]
            if new_word[-a:] != avoiding:
                yield from W(new_word, ones[1:], zeros)

        if zeros:
            zero = zeros[0]
            new_word = word + [zero]
            if new_word[-a:] != avoiding:
                yield from W(new_word, ones, zeros[1:])

        if not ones and not zeros: yield word

    return W([], ones, zeros)

def words_as_strings(bws):
    return sorted(map(lambda w: ''.join(map(str, w)), bws), key=len)

class avoiding:

    def __init__(self, pattern, G):
        self.pattern = pattern
        self.G = G # `G` stands for *generator*

    def __call__(self, post):

        @wraps(post)
        def A(n_domain, j_domain, *args, **kwds):

            T = {J_index(j):
                    {W_index(w_1, w_0): sorted(words)
                     for w_1 in n_domain
                     for w_0 in range(w_1+1)
                     for words in [self.G(pattern,
                                          ones=[1]*w_1,
                                          zeros=[0]*w_0)]}
                 for j in j_domain
                 for pattern in [self.pattern(j)]} # implicit `let`

            res = post(T, *args, **kwds)
            return res if res else T

        return A

def rows_sums(M):
    return list(M * sympy.ones(M.rows, 1))

def group_by_ones(n_domain, words):

    Z = sympy.zeros(len(n_domain), len(n_domain))

    for o in n_domain:
        for z in range(o+1):
            Z[o, o-z] += len(words[W_index(o, z)])

    return Z

def group_by_length(n_domain, words):

    rows = len(n_domain)
    Z = sympy.zeros(2 * rows, 2 * rows)

    for o in n_domain:
        for z in range(o+1):
            Z[o+z,o-z] += len(words[W_index(o, z)])

    return Z[:rows,:rows]


def project(M, row=None, col=None):
    return list(M[row, :]) if row is not None else list(M[:, col]) if col is not None else M

@avoiding(pattern=lambda j: [1]*(j+1) + [0]*j, G=words)
def ones_then_zeros_words(table): pass

@avoiding(pattern=lambda j: [0]*(j+1) + [1]*j, G=words)
def zeros_then_ones_words(table): pass

@avoiding(pattern=lambda j: [0]*j + [1]*j, G=words)
def zeros_equals_ones_words(table): pass

@avoiding(pattern=lambda j: [1,0]*j + [1], G=words)
def one_zero_star_one_words(table): pass

@avoiding(pattern=lambda j: [0,1]*j + [0], G=words)
def zero_one_star_zero_words(table): pass

def doctests():
    '''
    Doctests, simply

    Words have to have 3 occurrences of symbol 1 and 2 occurrences of symbol 0:
    >>> w_1, w_0 = 3, 2
    >>> binary_words = sorted(words(avoiding=[1,1,0], ones=[1]*w_1, zeros=[0]*w_0))
    >>> binary_words
    [[0, 0, 1, 1, 1], [0, 1, 0, 1, 1], [1, 0, 0, 1, 1], [1, 0, 1, 0, 1]]

    >>> words_as_strings(binary_words)
    ['00111', '01011', '10011', '10101']

    Enumeration with grouping by the number of 0s, ranging
    occurrences of 0 in  {0,...,w1}, where w1 is the number of 1s:
    >>> {w_0: sorted(words(avoiding=[1,1,0], ones=[1]*w_1, zeros=[0]*w_0))
    ...  for w_0 in range(w_1+1)} # doctest: +NORMALIZE_WHITESPACE
    {0: [[1, 1, 1]],
     1: [[0, 1, 1, 1], [1, 0, 1, 1]],
     2: [[0, 0, 1, 1, 1], [0, 1, 0, 1, 1], [1, 0, 0, 1, 1], [1, 0, 1, 0, 1]],
     3: [[0, 0, 0, 1, 1, 1], [0, 0, 1, 0, 1, 1], [0, 1, 0, 0, 1, 1],
         [0, 1, 0, 1, 0, 1], [1, 0, 0, 0, 1, 1], [1, 0, 0, 1, 0, 1],
         [1, 0, 1, 0, 0, 1], [1, 0, 1, 0, 1, 0]]}

    >>> n_domain, l_domain, j_domain = list(range(11)), list(range(13)), list(range(3))

    >>> binary_words = ones_then_zeros_words(n_domain, j_domain)
    >>> words_as_strings([w for w_1 in [3] # doctest: +NORMALIZE_WHITESPACE
    ...                     for w_0 in range(w_1+1)
    ...                     for w in binary_words[J_index(1)][W_index(w_1, w_0)]])
    ['111', '0111', '1011', '00111', '01011', '10011', '10101', '000111',
     '001011', '010011', '010101', '100011', '100101', '101001', '101010']

    >>> M = group_by_ones(n_domain, binary_words[J_index(1)])
    >>> M # doctest: +NORMALIZE_WHITESPACE
    Matrix([
    [   1,   0,   0,   0,  0,  0,  0, 0, 0, 0, 0],
    [   2,   1,   0,   0,  0,  0,  0, 0, 0, 0, 0],
    [   4,   2,   1,   0,  0,  0,  0, 0, 0, 0, 0],
    [   8,   4,   2,   1,  0,  0,  0, 0, 0, 0, 0],
    [  16,   8,   4,   2,  1,  0,  0, 0, 0, 0, 0],
    [  32,  16,   8,   4,  2,  1,  0, 0, 0, 0, 0],
    [  64,  32,  16,   8,  4,  2,  1, 0, 0, 0, 0],
    [ 128,  64,  32,  16,  8,  4,  2, 1, 0, 0, 0],
    [ 256, 128,  64,  32, 16,  8,  4, 2, 1, 0, 0],
    [ 512, 256, 128,  64, 32, 16,  8, 4, 2, 1, 0],
    [1024, 512, 256, 128, 64, 32, 16, 8, 4, 2, 1]])
    >>> print(sympy.latex(M)) # doctest: +SKIP
    \left[\begin{array}{ccccccccccc}1 & 0 & 0 & 0 & 0 & 0 & 0 & 0 & 0 & 0 & 0\\2 & 1 & 0 & 0 & 0 & 0 & 0 & 0 & 0 & 0 & 0\\4 & 2 & 1 & 0 & 0 & 0 & 0 & 0 & 0 & 0 & 0\\8 & 4 & 2 & 1 & 0 & 0 & 0 & 0 & 0 & 0 & 0\\16 & 8 & 4 & 2 & 1 & 0 & 0 & 0 & 0 & 0 & 0\\32 & 16 & 8 & 4 & 2 & 1 & 0 & 0 & 0 & 0 & 0\\64 & 32 & 16 & 8 & 4 & 2 & 1 & 0 & 0 & 0 & 0\\128 & 64 & 32 & 16 & 8 & 4 & 2 & 1 & 0 & 0 & 0\\256 & 128 & 64 & 32 & 16 & 8 & 4 & 2 & 1 & 0 & 0\\512 & 256 & 128 & 64 & 32 & 16 & 8 & 4 & 2 & 1 & 0\\1024 & 512 & 256 & 128 & 64 & 32 & 16 & 8 & 4 & 2 & 1\end{array}\right]
    >>> rows_sums(M)
    [1, 3, 7, 15, 31, 63, 127, 255, 511, 1023, 2047]

    >>> binary_words = ones_then_zeros_words(l_domain, j_domain)
    >>> M = group_by_length(l_domain, binary_words[J_index(1)])
    >>> M # doctest: +NORMALIZE_WHITESPACE
    Matrix([
    [ 1,  0,  0,  0,  0, 0, 0, 0, 0, 0, 0, 0, 0],
    [ 0,  1,  0,  0,  0, 0, 0, 0, 0, 0, 0, 0, 0],
    [ 2,  0,  1,  0,  0, 0, 0, 0, 0, 0, 0, 0, 0],
    [ 0,  2,  0,  1,  0, 0, 0, 0, 0, 0, 0, 0, 0],
    [ 4,  0,  2,  0,  1, 0, 0, 0, 0, 0, 0, 0, 0],
    [ 0,  4,  0,  2,  0, 1, 0, 0, 0, 0, 0, 0, 0],
    [ 8,  0,  4,  0,  2, 0, 1, 0, 0, 0, 0, 0, 0],
    [ 0,  8,  0,  4,  0, 2, 0, 1, 0, 0, 0, 0, 0],
    [16,  0,  8,  0,  4, 0, 2, 0, 1, 0, 0, 0, 0],
    [ 0, 16,  0,  8,  0, 4, 0, 2, 0, 1, 0, 0, 0],
    [32,  0, 16,  0,  8, 0, 4, 0, 2, 0, 1, 0, 0],
    [ 0, 32,  0, 16,  0, 8, 0, 4, 0, 2, 0, 1, 0],
    [64,  0, 32,  0, 16, 0, 8, 0, 4, 0, 2, 0, 1]])
    >>> rows_sums(M)
    [1, 1, 3, 3, 7, 7, 15, 15, 31, 31, 63, 63, 127]

    >>> M = group_by_length(l_domain, binary_words[J_index(2)])
    >>> M # doctest: +NORMALIZE_WHITESPACE
    Matrix([
    [  1,   0,   0,   0,   0,   0,   0,  0,  0,  0,  0, 0, 0],
    [  0,   1,   0,   0,   0,   0,   0,  0,  0,  0,  0, 0, 0],
    [  2,   0,   1,   0,   0,   0,   0,  0,  0,  0,  0, 0, 0],
    [  0,   3,   0,   1,   0,   0,   0,  0,  0,  0,  0, 0, 0],
    [  6,   0,   4,   0,   1,   0,   0,  0,  0,  0,  0, 0, 0],
    [  0,   9,   0,   5,   0,   1,   0,  0,  0,  0,  0, 0, 0],
    [ 18,   0,  13,   0,   6,   0,   1,  0,  0,  0,  0, 0, 0],
    [  0,  29,   0,  18,   0,   7,   0,  1,  0,  0,  0, 0, 0],
    [ 58,   0,  44,   0,  24,   0,   8,  0,  1,  0,  0, 0, 0],
    [  0,  96,   0,  64,   0,  31,   0,  9,  0,  1,  0, 0, 0],
    [192,   0, 151,   0,  90,   0,  39,  0, 10,  0,  1, 0, 0],
    [  0, 325,   0, 228,   0, 123,   0, 48,  0, 11,  0, 1, 0],
    [650,   0, 524,   0, 333,   0, 164,  0, 58,  0, 12, 0, 1]])
    >>> rows_sums(M)
    [1, 1, 3, 4, 11, 15, 38, 55, 135, 201, 483, 736, 1742]


    >>> binary_words = zeros_then_ones_words(n_domain, j_domain)
    >>> words_as_strings([w for w_1 in [3] # doctest: +NORMALIZE_WHITESPACE
    ...                     for w_0 in range(w_1+1)
    ...                     for w in binary_words[J_index(1)][W_index(w_1, w_0)]])
    ['111', '0111', '1011', '1101', '1110', '01011', '01101',
     '01110', '10101', '10110', '11010', '11100', '010101', '010110',
     '011010', '011100', '101010', '101100', '110100', '111000']

    >>> M = group_by_ones(n_domain, binary_words[J_index(1)])
    >>> M # doctest: +NORMALIZE_WHITESPACE
    Matrix([
    [   1,    0,    0,   0,   0,   0,   0,   0,  0,  0, 0],
    [   2,    1,    0,   0,   0,   0,   0,   0,  0,  0, 0],
    [   4,    3,    1,   0,   0,   0,   0,   0,  0,  0, 0],
    [   8,    7,    4,   1,   0,   0,   0,   0,  0,  0, 0],
    [  16,   15,   11,   5,   1,   0,   0,   0,  0,  0, 0],
    [  32,   31,   26,  16,   6,   1,   0,   0,  0,  0, 0],
    [  64,   63,   57,  42,  22,   7,   1,   0,  0,  0, 0],
    [ 128,  127,  120,  99,  64,  29,   8,   1,  0,  0, 0],
    [ 256,  255,  247, 219, 163,  93,  37,   9,  1,  0, 0],
    [ 512,  511,  502, 466, 382, 256, 130,  46, 10,  1, 0],
    [1024, 1023, 1013, 968, 848, 638, 386, 176, 56, 11, 1]])
    >>> rows_sums(M)
    [1, 3, 8, 20, 48, 112, 256, 576, 1280, 2816, 6144]

    >>> binary_words = zeros_then_ones_words(l_domain, j_domain)
    >>> M = group_by_length(l_domain, binary_words[J_index(1)])
    >>> M # doctest: +NORMALIZE_WHITESPACE
    Matrix([
    [ 1,  0,   0,  0,   0,  0,   0,  0,  0,  0,  0, 0, 0],
    [ 0,  1,   0,  0,   0,  0,   0,  0,  0,  0,  0, 0, 0],
    [ 2,  0,   1,  0,   0,  0,   0,  0,  0,  0,  0, 0, 0],
    [ 0,  3,   0,  1,   0,  0,   0,  0,  0,  0,  0, 0, 0],
    [ 4,  0,   4,  0,   1,  0,   0,  0,  0,  0,  0, 0, 0],
    [ 0,  7,   0,  5,   0,  1,   0,  0,  0,  0,  0, 0, 0],
    [ 8,  0,  11,  0,   6,  0,   1,  0,  0,  0,  0, 0, 0],
    [ 0, 15,   0, 16,   0,  7,   0,  1,  0,  0,  0, 0, 0],
    [16,  0,  26,  0,  22,  0,   8,  0,  1,  0,  0, 0, 0],
    [ 0, 31,   0, 42,   0, 29,   0,  9,  0,  1,  0, 0, 0],
    [32,  0,  57,  0,  64,  0,  37,  0, 10,  0,  1, 0, 0],
    [ 0, 63,   0, 99,   0, 93,   0, 46,  0, 11,  0, 1, 0],
    [64,  0, 120,  0, 163,  0, 130,  0, 56,  0, 12, 0, 1]])
    >>> rows_sums(M)
    [1, 1, 3, 4, 9, 13, 26, 39, 73, 112, 201, 313, 546]

    >>> M = group_by_length(l_domain, binary_words[J_index(2)])
    >>> M # doctest: +NORMALIZE_WHITESPACE
    Matrix([
    [  1,   0,   0,   0,   0,   0,   0,  0,  0,  0,  0, 0, 0],
    [  0,   1,   0,   0,   0,   0,   0,  0,  0,  0,  0, 0, 0],
    [  2,   0,   1,   0,   0,   0,   0,  0,  0,  0,  0, 0, 0],
    [  0,   3,   0,   1,   0,   0,   0,  0,  0,  0,  0, 0, 0],
    [  6,   0,   4,   0,   1,   0,   0,  0,  0,  0,  0, 0, 0],
    [  0,  10,   0,   5,   0,   1,   0,  0,  0,  0,  0, 0, 0],
    [ 18,   0,  15,   0,   6,   0,   1,  0,  0,  0,  0, 0, 0],
    [  0,  32,   0,  21,   0,   7,   0,  1,  0,  0,  0, 0, 0],
    [ 58,   0,  52,   0,  28,   0,   8,  0,  1,  0,  0, 0, 0],
    [  0, 106,   0,  79,   0,  36,   0,  9,  0,  1,  0, 0, 0],
    [192,   0, 180,   0, 114,   0,  45,  0, 10,  0,  1, 0, 0],
    [  0, 357,   0, 288,   0, 158,   0, 55,  0, 11,  0, 1, 0],
    [650,   0, 624,   0, 439,   0, 212,  0, 66,  0, 12, 0, 1]])
    >>> rows_sums(M)
    [1, 1, 3, 4, 11, 16, 40, 61, 147, 231, 542, 870, 2004]


    >>> binary_words = zeros_equals_ones_words(n_domain, j_domain)
    >>> words_as_strings([w for w_1 in [3] # doctest: +NORMALIZE_WHITESPACE
    ...                     for w_0 in range(w_1+1)
    ...                     for w in binary_words[J_index(1)][W_index(w_1, w_0)]])
    ['111', '1110', '11100', '111000']

    >>> M = group_by_ones(n_domain, binary_words[J_index(1)])
    >>> M # doctest: +NORMALIZE_WHITESPACE
    Matrix([
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    [1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    [1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0],
    [1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0],
    [1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0],
    [1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0],
    [1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0],
    [1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]])
    >>> rows_sums(M)
    [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]

    >>> binary_words = zeros_equals_ones_words(l_domain, j_domain)
    >>> M = group_by_length(l_domain, binary_words[J_index(1)])
    >>> M # doctest: +NORMALIZE_WHITESPACE
    Matrix([
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    [1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    [1, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0],
    [0, 1, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0],
    [1, 0, 1, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0],
    [0, 1, 0, 1, 0, 1, 0, 1, 0, 0, 0, 0, 0],
    [1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 0, 0, 0],
    [0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 0, 0],
    [1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 0],
    [0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0],
    [1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1]])
    >>> rows_sums(M)
    [1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7]

    >>> M = group_by_length(l_domain, binary_words[J_index(2)])
    >>> M # doctest: +NORMALIZE_WHITESPACE
    Matrix([
    [  1,   0,   0,   0,   0,   0,   0,  0,  0,  0,  0, 0, 0],
    [  0,   1,   0,   0,   0,   0,   0,  0,  0,  0,  0, 0, 0],
    [  2,   0,   1,   0,   0,   0,   0,  0,  0,  0,  0, 0, 0],
    [  0,   3,   0,   1,   0,   0,   0,  0,  0,  0,  0, 0, 0],
    [  5,   0,   4,   0,   1,   0,   0,  0,  0,  0,  0, 0, 0],
    [  0,   8,   0,   5,   0,   1,   0,  0,  0,  0,  0, 0, 0],
    [ 14,   0,  12,   0,   6,   0,   1,  0,  0,  0,  0, 0, 0],
    [  0,  23,   0,  17,   0,   7,   0,  1,  0,  0,  0, 0, 0],
    [ 41,   0,  36,   0,  23,   0,   8,  0,  1,  0,  0, 0, 0],
    [  0,  69,   0,  54,   0,  30,   0,  9,  0,  1,  0, 0, 0],
    [124,   0, 111,   0,  78,   0,  38,  0, 10,  0,  1, 0, 0],
    [  0, 212,   0, 172,   0, 109,   0, 47,  0, 11,  0, 1, 0],
    [383,   0, 348,   0, 258,   0, 148,  0, 57,  0, 12, 0, 1]])
    >>> rows_sums(M)
    [1, 1, 3, 4, 10, 14, 33, 48, 109, 163, 362, 552, 1207]


    >>> binary_words = one_zero_star_one_words(n_domain, j_domain)
    >>> words_as_strings([w for w_1 in [3] # doctest: +NORMALIZE_WHITESPACE
    ...                     for w_0 in range(w_1+1)
    ...                     for w in binary_words[J_index(1)][W_index(w_1, w_0)]])
    ['111', '0111', '1110', '00111', '01110', '10011', '11001',
     '11100', '000111', '001110', '010011', '011001', '011100',
     '100011', '100110', '110001', '110010', '111000']

    >>> M = group_by_ones(n_domain, binary_words[J_index(1)])
    >>> M # doctest: +NORMALIZE_WHITESPACE
    Matrix([
    [    1,    0,    0,    0,   0,   0,  0,  0,  0, 0, 0],
    [    2,    1,    0,    0,   0,   0,  0,  0,  0, 0, 0],
    [    4,    2,    1,    0,   0,   0,  0,  0,  0, 0, 0],
    [   10,    5,    2,    1,   0,   0,  0,  0,  0, 0, 0],
    [   26,   13,    6,    2,   1,   0,  0,  0,  0, 0, 0],
    [   70,   35,   16,    7,   2,   1,  0,  0,  0, 0, 0],
    [  192,   96,   45,   19,   8,   2,  1,  0,  0, 0, 0],
    [  534,  267,  126,   56,  22,   9,  2,  1,  0, 0, 0],
    [ 1500,  750,  357,  160,  68,  25, 10,  2,  1, 0, 0],
    [ 4246, 2123, 1016,  463, 198,  81, 28, 11,  2, 1, 0],
    [12092, 6046, 2907, 1337, 586, 240, 95, 31, 12, 2, 1]])
    >>> rows_sums(M)
    [1, 3, 7, 18, 48, 131, 363, 1017, 2873, 8169, 23349]


    >>> binary_words = one_zero_star_one_words(l_domain, j_domain)
    >>> M = group_by_length(l_domain, binary_words[J_index(1)])
    >>> M # doctest: +NORMALIZE_WHITESPACE
    Matrix([
    [  1,  0,   0,  0,  0,  0,  0,  0,  0, 0, 0, 0, 0],
    [  0,  1,   0,  0,  0,  0,  0,  0,  0, 0, 0, 0, 0],
    [  2,  0,   1,  0,  0,  0,  0,  0,  0, 0, 0, 0, 0],
    [  0,  2,   0,  1,  0,  0,  0,  0,  0, 0, 0, 0, 0],
    [  4,  0,   2,  0,  1,  0,  0,  0,  0, 0, 0, 0, 0],
    [  0,  5,   0,  2,  0,  1,  0,  0,  0, 0, 0, 0, 0],
    [ 10,  0,   6,  0,  2,  0,  1,  0,  0, 0, 0, 0, 0],
    [  0, 13,   0,  7,  0,  2,  0,  1,  0, 0, 0, 0, 0],
    [ 26,  0,  16,  0,  8,  0,  2,  0,  1, 0, 0, 0, 0],
    [  0, 35,   0, 19,  0,  9,  0,  2,  0, 1, 0, 0, 0],
    [ 70,  0,  45,  0, 22,  0, 10,  0,  2, 0, 1, 0, 0],
    [  0, 96,   0, 56,  0, 25,  0, 11,  0, 2, 0, 1, 0],
    [192,  0, 126,  0, 68,  0, 28,  0, 12, 0, 2, 0, 1]])
    >>> rows_sums(M)
    [1, 1, 3, 3, 7, 8, 19, 23, 53, 66, 150, 191, 429]

    >>> M = group_by_length(l_domain, binary_words[J_index(2)])
    >>> M # doctest: +NORMALIZE_WHITESPACE
    Matrix([
    [  1,   0,   0,   0,   0,   0,   0,  0,  0,  0,  0, 0, 0],
    [  0,   1,   0,   0,   0,   0,   0,  0,  0,  0,  0, 0, 0],
    [  2,   0,   1,   0,   0,   0,   0,  0,  0,  0,  0, 0, 0],
    [  0,   3,   0,   1,   0,   0,   0,  0,  0,  0,  0, 0, 0],
    [  6,   0,   4,   0,   1,   0,   0,  0,  0,  0,  0, 0, 0],
    [  0,   9,   0,   5,   0,   1,   0,  0,  0,  0,  0, 0, 0],
    [ 18,   0,  13,   0,   6,   0,   1,  0,  0,  0,  0, 0, 0],
    [  0,  30,   0,  18,   0,   7,   0,  1,  0,  0,  0, 0, 0],
    [ 60,   0,  46,   0,  24,   0,   8,  0,  1,  0,  0, 0, 0],
    [  0, 102,   0,  67,   0,  31,   0,  9,  0,  1,  0, 0, 0],
    [204,   0, 163,   0,  94,   0,  39,  0, 10,  0,  1, 0, 0],
    [  0, 354,   0, 248,   0, 128,   0, 48,  0, 11,  0, 1, 0],
    [708,   0, 580,   0, 363,   0, 170,  0, 58,  0, 12, 0, 1]])
    >>> rows_sums(M)
    [1, 1, 3, 4, 11, 15, 38, 56, 139, 210, 511, 790, 1892]

    >>> binary_words = zero_one_star_zero_words(n_domain, j_domain)
    >>> words_as_strings([w for w_1 in [3] # doctest: +NORMALIZE_WHITESPACE
    ...                     for w_0 in range(w_1+1)
    ...                     for w in binary_words[J_index(1)][W_index(w_1, w_0)]])
    ['111', '0111', '1011', '1101', '1110', '00111', '01101',
     '01110', '10011', '10110', '11001', '11100', '000111',
     '001101', '001110', '011001', '011100', '100011', '100110',
     '101100', '110001', '111000']

    >>> M = group_by_ones(n_domain, binary_words[J_index(1)])
    >>> M # doctest: +NORMALIZE_WHITESPACE
    Matrix([
    [    1,    0,    0,    0,    0,   0,   0,   0,  0,  0, 0],
    [    2,    1,    0,    0,    0,   0,   0,   0,  0,  0, 0],
    [    4,    3,    1,    0,    0,   0,   0,   0,  0,  0, 0],
    [   10,    7,    4,    1,    0,   0,   0,   0,  0,  0, 0],
    [   26,   18,   11,    5,    1,   0,   0,   0,  0,  0, 0],
    [   70,   48,   30,   16,    6,   1,   0,   0,  0,  0, 0],
    [  192,  131,   83,   47,   22,   7,   1,   0,  0,  0, 0],
    [  534,  363,  232,  136,   70,  29,   8,   1,  0,  0, 0],
    [ 1500, 1017,  654,  392,  213, 100,  37,   9,  1,  0, 0],
    [ 4246, 2873, 1856, 1130,  636, 321, 138,  46, 10,  1, 0],
    [12092, 8169, 5296, 3262, 1882, 996, 468, 185, 56, 11, 1]])
    >>> rows_sums(M)
    [1, 3, 8, 22, 61, 171, 483, 1373, 3923, 11257, 32418]


    >>> binary_words = zero_one_star_zero_words(l_domain, j_domain)
    >>> M = group_by_length(l_domain, binary_words[J_index(1)])
    >>> M # doctest: +NORMALIZE_WHITESPACE
    Matrix([
    [  1,   0,   0,   0,   0,   0,   0,  0,  0,  0,  0, 0, 0],
    [  0,   1,   0,   0,   0,   0,   0,  0,  0,  0,  0, 0, 0],
    [  2,   0,   1,   0,   0,   0,   0,  0,  0,  0,  0, 0, 0],
    [  0,   3,   0,   1,   0,   0,   0,  0,  0,  0,  0, 0, 0],
    [  4,   0,   4,   0,   1,   0,   0,  0,  0,  0,  0, 0, 0],
    [  0,   7,   0,   5,   0,   1,   0,  0,  0,  0,  0, 0, 0],
    [ 10,   0,  11,   0,   6,   0,   1,  0,  0,  0,  0, 0, 0],
    [  0,  18,   0,  16,   0,   7,   0,  1,  0,  0,  0, 0, 0],
    [ 26,   0,  30,   0,  22,   0,   8,  0,  1,  0,  0, 0, 0],
    [  0,  48,   0,  47,   0,  29,   0,  9,  0,  1,  0, 0, 0],
    [ 70,   0,  83,   0,  70,   0,  37,  0, 10,  0,  1, 0, 0],
    [  0, 131,   0, 136,   0, 100,   0, 46,  0, 11,  0, 1, 0],
    [192,   0, 232,   0, 213,   0, 138,  0, 56,  0, 12, 0, 1]])
    >>> rows_sums(M)
    [1, 1, 3, 4, 9, 13, 28, 42, 87, 134, 271, 425, 844]


    >>> M = group_by_length(l_domain, binary_words[J_index(2)])
    >>> M # doctest: +NORMALIZE_WHITESPACE
    Matrix([
    [  1,   0,   0,   0,   0,   0,   0,  0,  0,  0,  0, 0, 0],
    [  0,   1,   0,   0,   0,   0,   0,  0,  0,  0,  0, 0, 0],
    [  2,   0,   1,   0,   0,   0,   0,  0,  0,  0,  0, 0, 0],
    [  0,   3,   0,   1,   0,   0,   0,  0,  0,  0,  0, 0, 0],
    [  6,   0,   4,   0,   1,   0,   0,  0,  0,  0,  0, 0, 0],
    [  0,  10,   0,   5,   0,   1,   0,  0,  0,  0,  0, 0, 0],
    [ 18,   0,  15,   0,   6,   0,   1,  0,  0,  0,  0, 0, 0],
    [  0,  32,   0,  21,   0,   7,   0,  1,  0,  0,  0, 0, 0],
    [ 60,   0,  52,   0,  28,   0,   8,  0,  1,  0,  0, 0, 0],
    [  0, 109,   0,  79,   0,  36,   0,  9,  0,  1,  0, 0, 0],
    [204,   0, 184,   0, 114,   0,  45,  0, 10,  0,  1, 0, 0],
    [  0, 377,   0, 293,   0, 158,   0, 55,  0, 11,  0, 1, 0],
    [708,   0, 654,   0, 445,   0, 212,  0, 66,  0, 12, 0, 1]])
    >>> rows_sums(M)
    [1, 1, 3, 4, 11, 16, 40, 61, 149, 234, 558, 895, 2098]


    '''
    pass

