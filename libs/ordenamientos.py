"""
Librería de algoritmos de ordenamiento internos y externos.
RESTRICCIÓN: No usa .sort() ni sorted().
"""

# ─────────────────────────────────────────
# ORDENAMIENTOS INTERNOS
# ─────────────────────────────────────────

def burbuja(arr, ascendente=True):
    arr = arr[:]
    n = len(arr)
    for i in range(n):
        for j in range(0, n - i - 1):
            cond = arr[j] > arr[j+1] if ascendente else arr[j] < arr[j+1]
            if cond:
                arr[j], arr[j+1] = arr[j+1], arr[j]
    return arr


def insercion(arr, ascendente=True):
    arr = arr[:]
    for i in range(1, len(arr)):
        key = arr[i]
        j = i - 1
        while j >= 0 and (arr[j] > key if ascendente else arr[j] < key):
            arr[j+1] = arr[j]
            j -= 1
        arr[j+1] = key
    return arr


def seleccion(arr, ascendente=True):
    arr = arr[:]
    n = len(arr)
    for i in range(n):
        idx = i
        for j in range(i+1, n):
            cond = arr[j] < arr[idx] if ascendente else arr[j] > arr[idx]
            if cond:
                idx = j
        arr[i], arr[idx] = arr[idx], arr[i]
    return arr


def shell_sort(arr, ascendente=True):
    arr = arr[:]
    n = len(arr)
    gap = n // 2
    while gap > 0:
        for i in range(gap, n):
            temp = arr[i]
            j = i
            while j >= gap and (arr[j-gap] > temp if ascendente else arr[j-gap] < temp):
                arr[j] = arr[j-gap]
                j -= gap
            arr[j] = temp
        gap //= 2
    return arr


def quick_sort(arr, ascendente=True):
    arr = arr[:]
    def _qs(a, ini, fin):
        if ini < fin:
            pivot = a[fin]
            i = ini - 1
            for j in range(ini, fin):
                cond = a[j] < pivot if ascendente else a[j] > pivot
                if cond:
                    i += 1
                    a[i], a[j] = a[j], a[i]
            a[i+1], a[fin] = a[fin], a[i+1]
            pi = i + 1
            _qs(a, ini, pi-1)
            _qs(a, pi+1, fin)
    _qs(arr, 0, len(arr)-1)
    return arr


def heap_sort(arr, ascendente=True):
    arr = arr[:]
    n = len(arr)
    def heapify(a, size, i):
        largest = i
        l, r = 2*i+1, 2*i+2
        if l < size and (a[l] > a[largest] if ascendente else a[l] < a[largest]):
            largest = l
        if r < size and (a[r] > a[largest] if ascendente else a[r] < a[largest]):
            largest = r
        if largest != i:
            a[i], a[largest] = a[largest], a[i]
            heapify(a, size, largest)
    for i in range(n//2-1, -1, -1):
        heapify(arr, n, i)
    for i in range(n-1, 0, -1):
        arr[0], arr[i] = arr[i], arr[0]
        heapify(arr, i, 0)
    return arr


def radix_sort(arr, ascendente=True):
    arr = arr[:]
    if not arr:
        return arr
    max_val = max(arr) if ascendente else max(arr)
    exp = 1
    while max_val // exp > 0:
        n = len(arr)
        output = [0] * n
        count = [0] * 10
        for x in arr:
            count[(x // exp) % 10] += 1
        for i in range(1, 10):
            count[i] += count[i-1]
        for i in range(n-1, -1, -1):
            idx = (arr[i] // exp) % 10
            output[count[idx]-1] = arr[i]
            count[idx] -= 1
        arr = output
        exp *= 10
    if not ascendente:
        arr = arr[::-1]
    return arr


# ─────────────────────────────────────────
# ORDENAMIENTOS EXTERNOS
# ─────────────────────────────────────────

def mezcla_directa(lista, ascendente=True):
    """Merge sort externo (mezcla directa)."""
    def merge(L, R):
        res, i, j = [], 0, 0
        while i < len(L) and j < len(R):
            cond = L[i] <= R[j] if ascendente else L[i] >= R[j]
            if cond:
                res.append(L[i]); i += 1
            else:
                res.append(R[j]); j += 1
        res += L[i:] + R[j:]
        return res
    def _sort(a):
        if len(a) <= 1:
            return a
        m = len(a) // 2
        return merge(_sort(a[:m]), _sort(a[m:]))
    return _sort(list(lista))


def mezcla_equilibrada(lista, k=3, ascendente=True):
    """Mezcla equilibrada en k sublistas."""
    sublistas = [[] for _ in range(k)]
    for idx, el in enumerate(lista):
        sublistas[idx % k].append(el)
    sublistas = [mezcla_directa(s, ascendente) for s in sublistas if s]

    def merge2(a, b):
        res, i, j = [], 0, 0
        while i < len(a) and j < len(b):
            cond = a[i] <= b[j] if ascendente else a[i] >= b[j]
            if cond:
                res.append(a[i]); i += 1
            else:
                res.append(b[j]); j += 1
        return res + a[i:] + b[j:]

    while len(sublistas) > 1:
        nueva = []
        for i in range(0, len(sublistas), 2):
            if i+1 < len(sublistas):
                nueva.append(merge2(sublistas[i], sublistas[i+1]))
            else:
                nueva.append(sublistas[i])
        sublistas = nueva
    return sublistas[0]


def intercalacion(lista_a, lista_b, ascendente=True):
    """Intercalación de dos listas ya ordenadas."""
    a = mezcla_directa(lista_a, ascendente)
    b = mezcla_directa(lista_b, ascendente)
    res, i, j = [], 0, 0
    while i < len(a) and j < len(b):
        cond = a[i] <= b[j] if ascendente else a[i] >= b[j]
        if cond:
            res.append(a[i]); i += 1
        else:
            res.append(b[j]); j += 1
    res += a[i:] + b[j:]
    return res
