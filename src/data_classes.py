from json import JSONEncoder

class Ingrediente:
    def __init__(self, nombre: str, cantidad: float, unidad: str):
        self.nombre = nombre
        self.cantidad = cantidad
        self.unidad = unidad
    
    def __str__(self):
        return f"{self.nombre}: {self.cantidad} {self.unidad}"


class Receta:
    def __init__(self, nombre: str, precio: float, ingredientes: list[Ingrediente]):
        self.nombre = nombre
        self.precio = precio
        self.ingredientes = ingredientes
        
    def __str__(self):
        return f"Nombre: {self.nombre}\nPrecio: {self.precio}\nIngredientes: {self.ingredientes}"


class RecetasEncoder(JSONEncoder):
    def default(self, o):
        return o.__dict__