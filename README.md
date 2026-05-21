# Sistema de Ordenamiento Masivo de Datos

## Estructura
```
proyecto/
├── main.py
└── libs/
    ├── __init__.py
    ├── ordenamientos.py   # algoritmos internos y externos
    └── busquedas.py       # secuencial, binaria, hash
```

## Requisitos
```
pip install pandas openpyxl
```

## Ejecución
```
python main.py
```

## Algoritmos implementados
**Internos:** Burbuja, Inserción, Selección, Shell, Quick, Heap, Radix  
**Externos:** Mezcla Directa, Mezcla Equilibrada  
**Búsquedas:** Secuencial, Binaria, Hash  

## Restricciones cumplidas
- ❌ No usa `.sort()` ni `sorted()`
- ✅ pandas solo para lectura/escritura de archivos
