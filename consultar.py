from conexion import col_productos

# Obtener todos los productos
todos = list(col_productos.find())

# Mostrar nombre y precio de cada uno
for producto in todos:
    print(producto["nombre"], "-", producto["precio"])

# Buscar un solo producto
uno = col_productos.find_one({"nombre": "Mouse Gamer"})

print(uno["precio"])