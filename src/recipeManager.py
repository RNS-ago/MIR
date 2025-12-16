import json
import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from data_classes import Ingrediente, Receta, RecetasEncoder





def recetas_decoder(dct):
    """Decode JSON back to Receta and Ingrediente objects"""
    if 'ingredientes' in dct and 'nombre' in dct and 'precio' in dct:
        ingredientes = [Ingrediente(**ing) for ing in dct['ingredientes']]
        return Receta(dct['nombre'], dct['precio'], ingredientes)
    return dct


class RecipeManagerApp:
    # Default folder and file for auto-save/load (relative to script location)
    SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
    PROJECT_DIR = os.path.dirname(SCRIPT_DIR)  # Go up from src to project root
    DATA_FOLDER = os.path.join(PROJECT_DIR, "data")
    DEFAULT_FILE = os.path.join(DATA_FOLDER, "recetas.json")
    
    def __init__(self, root):
        self.root = root
        self.root.title("Gestor de Recetas")
        self.root.geometry("900x650")
        self.root.minsize(800, 600)
        
        self.recetas: list[Receta] = []
        self.current_ingredientes: list[Ingrediente] = []
        self.editing_index = None
        
        # Ensure data folder exists
        self.ensure_data_folder()
        
        self.setup_ui()
        
        # Auto-load default recipes on startup
        self.auto_load()
        
        # Save on close
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def ensure_data_folder(self):
        """Create the data folder if it doesn't exist"""
        if not os.path.exists(self.DATA_FOLDER):
            os.makedirs(self.DATA_FOLDER)
    
    def auto_load(self):
        """Automatically load recipes from default file on startup"""
        if os.path.exists(self.DEFAULT_FILE):
            try:
                with open(self.DEFAULT_FILE, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                self.recetas = []
                for item in data:
                    ingredientes = [Ingrediente(**ing) for ing in item['ingredientes']]
                    receta = Receta(item['nombre'], item['precio'], ingredientes)
                    self.recetas.append(receta)
                
                self.refresh_recipe_list()
            except Exception as e:
                print(f"Error loading default recipes: {e}")
    
    def auto_save(self):
        """Automatically save recipes to default file"""
        try:
            with open(self.DEFAULT_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.recetas, f, cls=RecetasEncoder, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving default recipes: {e}")
    
    def on_closing(self):
        """Handle window close - auto-save before exit"""
        self.auto_save()
        self.root.destroy()
        
    def setup_ui(self):
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky="nsew")
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        
        # Left panel - Recipe list
        left_frame = ttk.LabelFrame(main_frame, text="Lista de Recetas", padding="5")
        left_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 5))
        
        self.recipe_listbox = tk.Listbox(left_frame, width=30, height=20, font=("Arial", 10))
        self.recipe_listbox.grid(row=0, column=0, sticky="nsew")
        self.recipe_listbox.bind('<<ListboxSelect>>', self.on_recipe_select)
        
        scrollbar = ttk.Scrollbar(left_frame, orient="vertical", command=self.recipe_listbox.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.recipe_listbox.config(yscrollcommand=scrollbar.set)
        
        left_frame.columnconfigure(0, weight=1)
        left_frame.rowconfigure(0, weight=1)
        
        # Recipe list buttons
        list_buttons = ttk.Frame(left_frame)
        list_buttons.grid(row=1, column=0, columnspan=2, pady=(5, 0))
        
        ttk.Button(list_buttons, text="Editar", command=self.edit_recipe).grid(row=0, column=0, padx=2)
        ttk.Button(list_buttons, text="Eliminar", command=self.delete_recipe).grid(row=0, column=1, padx=2)
        ttk.Button(list_buttons, text="Nueva", command=self.new_recipe).grid(row=0, column=2, padx=2)
        
        # Right panel - Recipe editor
        right_frame = ttk.LabelFrame(main_frame, text="Editor de Receta", padding="5")
        right_frame.grid(row=0, column=1, sticky="nsew")
        
        # Recipe name
        ttk.Label(right_frame, text="Nombre de la Receta:").grid(row=0, column=0, sticky="w", pady=(0, 5))
        self.nombre_var = tk.StringVar()
        self.nombre_entry = ttk.Entry(right_frame, textvariable=self.nombre_var, width=40)
        self.nombre_entry.grid(row=0, column=1, columnspan=2, sticky="ew", pady=(0, 5))
        
        # Recipe price
        ttk.Label(right_frame, text="Precio:").grid(row=1, column=0, sticky="w", pady=(0, 5))
        self.precio_var = tk.StringVar()
        self.precio_entry = ttk.Entry(right_frame, textvariable=self.precio_var, width=15)
        self.precio_entry.grid(row=1, column=1, sticky="w", pady=(0, 5))
        
        # Ingredients section
        ing_frame = ttk.LabelFrame(right_frame, text="Ingredientes", padding="5")
        ing_frame.grid(row=2, column=0, columnspan=3, sticky="nsew", pady=10)
        
        # Ingredient inputs
        input_frame = ttk.Frame(ing_frame)
        input_frame.grid(row=0, column=0, sticky="ew", pady=(0, 5))
        
        ttk.Label(input_frame, text="Nombre:").grid(row=0, column=0, padx=(0, 5))
        self.ing_nombre_var = tk.StringVar()
        self.ing_nombre_entry = ttk.Entry(input_frame, textvariable=self.ing_nombre_var, width=20)
        self.ing_nombre_entry.grid(row=0, column=1, padx=(0, 10))
        
        ttk.Label(input_frame, text="Cantidad:").grid(row=0, column=2, padx=(0, 5))
        self.ing_cantidad_var = tk.StringVar()
        self.ing_cantidad_entry = ttk.Entry(input_frame, textvariable=self.ing_cantidad_var, width=10)
        self.ing_cantidad_entry.grid(row=0, column=3, padx=(0, 10))
        
        ttk.Label(input_frame, text="Unidad:").grid(row=0, column=4, padx=(0, 5))
        self.ing_unidad_var = tk.StringVar()
        self.ing_unidad_combo = ttk.Combobox(input_frame, textvariable=self.ing_unidad_var, width=10,
                                              values=["g", "kg", "ml", "L", "unidad", "cucharada", "cucharadita", "taza", "pizca"])
        self.ing_unidad_combo.grid(row=0, column=5, padx=(0, 10))
        
        ttk.Button(input_frame, text="Añadir", command=self.add_ingredient).grid(row=0, column=6)
        
        # Ingredients list
        self.ing_tree = ttk.Treeview(ing_frame, columns=("nombre", "cantidad", "unidad"), show="headings", height=8)
        self.ing_tree.heading("nombre", text="Nombre")
        self.ing_tree.heading("cantidad", text="Cantidad")
        self.ing_tree.heading("unidad", text="Unidad")
        self.ing_tree.column("nombre", width=200)
        self.ing_tree.column("cantidad", width=100)
        self.ing_tree.column("unidad", width=100)
        self.ing_tree.grid(row=1, column=0, sticky="nsew")
        
        ing_scrollbar = ttk.Scrollbar(ing_frame, orient="vertical", command=self.ing_tree.yview)
        ing_scrollbar.grid(row=1, column=1, sticky="ns")
        self.ing_tree.config(yscrollcommand=ing_scrollbar.set)
        
        ttk.Button(ing_frame, text="Eliminar Ingrediente", command=self.remove_ingredient).grid(row=2, column=0, pady=(5, 0))
        
        ing_frame.columnconfigure(0, weight=1)
        ing_frame.rowconfigure(1, weight=1)
        
        # Save recipe button
        save_frame = ttk.Frame(right_frame)
        save_frame.grid(row=3, column=0, columnspan=3, pady=10)
        
        ttk.Button(save_frame, text="Guardar Receta", command=self.save_recipe).grid(row=0, column=0, padx=5)
        ttk.Button(save_frame, text="Cancelar", command=self.cancel_edit).grid(row=0, column=1, padx=5)
        
        right_frame.columnconfigure(1, weight=1)
        right_frame.rowconfigure(2, weight=1)
        
        # Bottom panel - File operations
        file_frame = ttk.LabelFrame(main_frame, text="Archivo", padding="5")
        file_frame.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(10, 0))
        
        ttk.Label(file_frame, text=f"Guardado automático en: {self.DEFAULT_FILE}").grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 5))
        ttk.Button(file_frame, text="Importar desde archivo...", command=self.load_json).grid(row=1, column=0, padx=5)
        ttk.Button(file_frame, text="Exportar a archivo...", command=self.export_json).grid(row=1, column=1, padx=5)
        
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=2)
        main_frame.rowconfigure(0, weight=1)
        
    def refresh_recipe_list(self):
        """Refresh the recipe listbox"""
        self.recipe_listbox.delete(0, tk.END)
        for receta in self.recetas:
            self.recipe_listbox.insert(tk.END, f"{receta.nombre} - €{receta.precio:.2f}")
    
    def refresh_ingredients_tree(self):
        """Refresh the ingredients treeview"""
        for item in self.ing_tree.get_children():
            self.ing_tree.delete(item)
        for ing in self.current_ingredientes:
            self.ing_tree.insert("", tk.END, values=(ing.nombre, ing.cantidad, ing.unidad))
    
    def clear_editor(self):
        """Clear all editor fields"""
        self.nombre_var.set("")
        self.precio_var.set("")
        self.ing_nombre_var.set("")
        self.ing_cantidad_var.set("")
        self.ing_unidad_var.set("")
        self.current_ingredientes = []
        self.refresh_ingredients_tree()
        self.editing_index = None
    
    def on_recipe_select(self, event):
        """Handle recipe selection from listbox"""
        pass  # Just shows selection, use Edit button to actually edit
    
    def edit_recipe(self):
        """Load selected recipe into editor"""
        selection = self.recipe_listbox.curselection()
        if not selection:
            messagebox.showwarning("Aviso", "Selecciona una receta para editar")
            return
        
        index = selection[0]
        receta = self.recetas[index]
        
        self.nombre_var.set(receta.nombre)
        self.precio_var.set(str(receta.precio))
        self.current_ingredientes = [Ingrediente(ing.nombre, ing.cantidad, ing.unidad) 
                                      for ing in receta.ingredientes]
        self.refresh_ingredients_tree()
        self.editing_index = index
    
    def delete_recipe(self):
        """Delete selected recipe"""
        selection = self.recipe_listbox.curselection()
        if not selection:
            messagebox.showwarning("Aviso", "Selecciona una receta para eliminar")
            return
        
        if messagebox.askyesno("Confirmar", "¿Estás seguro de eliminar esta receta?"):
            index = selection[0]
            del self.recetas[index]
            self.refresh_recipe_list()
            self.clear_editor()
            self.auto_save()  # Auto-save after deleting recipe
    
    def new_recipe(self):
        """Start creating a new recipe"""
        self.clear_editor()
        self.nombre_entry.focus()
    
    def add_ingredient(self):
        """Add ingredient to current recipe"""
        nombre = self.ing_nombre_var.get().strip()
        cantidad_str = self.ing_cantidad_var.get().strip()
        unidad = self.ing_unidad_var.get().strip()
        
        if not nombre:
            messagebox.showwarning("Aviso", "Ingresa el nombre del ingrediente")
            return
        
        try:
            cantidad = float(cantidad_str)
        except ValueError:
            messagebox.showwarning("Aviso", "La cantidad debe ser un número")
            return
        
        if not unidad:
            messagebox.showwarning("Aviso", "Selecciona o ingresa una unidad")
            return
        
        ingrediente = Ingrediente(nombre, cantidad, unidad)
        self.current_ingredientes.append(ingrediente)
        self.refresh_ingredients_tree()
        
        # Clear ingredient inputs
        self.ing_nombre_var.set("")
        self.ing_cantidad_var.set("")
        self.ing_unidad_var.set("")
        self.ing_nombre_entry.focus()
    
    def remove_ingredient(self):
        """Remove selected ingredient"""
        selection = self.ing_tree.selection()
        if not selection:
            messagebox.showwarning("Aviso", "Selecciona un ingrediente para eliminar")
            return
        
        item = selection[0]
        index = self.ing_tree.index(item)
        del self.current_ingredientes[index]
        self.refresh_ingredients_tree()
    
    def save_recipe(self):
        """Save current recipe"""
        nombre = self.nombre_var.get().strip()
        precio_str = self.precio_var.get().strip()
        
        if not nombre:
            messagebox.showwarning("Aviso", "Ingresa el nombre de la receta")
            return
        
        # Price is optional, defaults to 0
        if not precio_str:
            precio = 0.0
        else:
            try:
                precio = float(precio_str)
            except ValueError:
                messagebox.showwarning("Aviso", "El precio debe ser un número")
                return
        
        if not self.current_ingredientes:
            messagebox.showwarning("Aviso", "Añade al menos un ingrediente")
            return
        
        # Create copy of ingredients list
        ingredientes = [Ingrediente(ing.nombre, ing.cantidad, ing.unidad) 
                        for ing in self.current_ingredientes]
        
        receta = Receta(nombre, precio, ingredientes)
        
        if self.editing_index is not None:
            self.recetas[self.editing_index] = receta
        else:
            self.recetas.append(receta)
        
        self.refresh_recipe_list()
        self.clear_editor()
        self.auto_save()  # Auto-save after adding/editing recipe
        messagebox.showinfo("Éxito", "Receta guardada correctamente")
    
    def cancel_edit(self):
        """Cancel current editing"""
        self.clear_editor()
    
    def load_json(self):
        """Load recipes from JSON file"""
        filepath = filedialog.askopenfilename(
            title="Cargar recetas",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if not filepath:
            return
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.recetas = []
            for item in data:
                ingredientes = [Ingrediente(**ing) for ing in item['ingredientes']]
                receta = Receta(item['nombre'], item['precio'], ingredientes)
                self.recetas.append(receta)
            
            self.refresh_recipe_list()
            self.clear_editor()
            self.auto_save()  # Auto-save imported recipes to default file
            messagebox.showinfo("Éxito", f"Se cargaron {len(self.recetas)} recetas")
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar archivo: {str(e)}")
    
    def export_json(self):
        """Export recipes to JSON file"""
        if not self.recetas:
            messagebox.showwarning("Aviso", "No hay recetas para exportar")
            return
        
        filepath = filedialog.asksaveasfilename(
            title="Exportar recetas",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if not filepath:
            return
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(self.recetas, f, cls=RecetasEncoder, indent=2, ensure_ascii=False)
            messagebox.showinfo("Éxito", f"Recetas exportadas a {filepath}")
        except Exception as e:
            messagebox.showerror("Error", f"Error al exportar: {str(e)}")


def main():
    root = tk.Tk()
    app = RecipeManagerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()