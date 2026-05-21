"""
Librería de algoritmos de búsqueda.
Incluye: Búsqueda Secuencial, Binaria y Tabla Hash.
"""

# ─────────────────────────────────────────
# BÚSQUEDA SECUENCIAL
# ─────────────────────────────────────────

def busqueda_secuencial(lista, objetivo):
    for i, el in enumerate(lista):
        if el == objetivo:
            return i
    return -1


# ─────────────────────────────────────────
# BÚSQUEDA BINARIA (lista debe estar ordenada)
# ─────────────────────────────────────────

def busqueda_binaria(lista, objetivo):
    izq, der = 0, len(lista) - 1
    while izq <= der:
        medio = (izq + der) // 2
        if lista[medio] == objetivo:
            return medio
        elif lista[medio] < objetivo:
            izq = medio + 1
        else:
            der = medio - 1
    return -1


# ─────────────────────────────────────────
# TABLA HASH
# ─────────────────────────────────────────

class Nodo:
    def __init__(self, clave, valor):
        self.clave = clave
        self.valor = valor
        self.siguiente = None


class TablaHash:
    def __init__(self, capacidad=97):
        self.capacidad = capacidad
        self.tabla = [None] * self.capacidad

    def _hash(self, clave):
        val = 0
        if isinstance(clave, str):
            for c in clave:
                val += ord(c)
        else:
            val = int(clave)
        return val % self.capacidad

    def insertar(self, clave, valor):
        idx = self._hash(clave)
        nodo = Nodo(clave, valor)
        if self.tabla[idx] is None:
            self.tabla[idx] = nodo
            return
        actual = self.tabla[idx]
        while actual:
            if actual.clave == clave:
                actual.valor = valor
                return
            if actual.siguiente is None:
                break
            actual = actual.siguiente
        actual.siguiente = nodo

    def buscar(self, clave):
        idx = self._hash(clave)
        actual = self.tabla[idx]
        while actual:
            if actual.clave == clave:
                return actual.valor
            actual = actual.siguiente
        return None

    def construir_desde_lista(self, lista):
        """Inserta todos los elementos de una lista; clave=valor=elemento."""
        for el in lista:
            self.insertar(el, el)
