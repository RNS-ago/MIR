import json
import os
import csv
from json import JSONEncoder
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from data_classes import Ingrediente, Receta, RecetasEncoder


# ============== Main Application ==============

class InventoryConverterApp:
    # Default folder and file for recipes (relative to script location)
    SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
    PROJECT_DIR = os.path.dirname(SCRIPT_DIR)  # Go up from src to project root
    DATA_FOLDER = os.path.join(PROJECT_DIR, "data")
    DEFAULT_RECIPES_FILE = os.path.join(DATA_FOLDER, "recetas.json")
    
    def __init__(self, root):
        self.root = root
        self.root.title("Conversor de Inventario")
        self.root.geometry("1100x700")
        self.root.minsize(900, 600)
        
        # Data
        self.recetas: list[Receta] = []
        self.sales_data: list[dict] = []  # List of {product_name: quantity}
        self.inventory_usage: dict[str, float] = {}  # Calculated ingredient usage
        
        # File paths
        self.sales_csv_path = ""
        self.inventory_numbers_path = ""
        
        # Numbers document reference
        self.numbers_doc = None
        
        self.setup_ui()
        self.load_recipes()
        
    def setup_ui(self):
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky="nsew")
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        
        # ============== Top Section: File Selection ==============
        files_frame = ttk.LabelFrame(main_frame, text="Archivos", padding="10")
        files_frame.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 10))
        
        # Sales CSV
        ttk.Label(files_frame, text="CSV de Ventas:").grid(row=0, column=0, sticky="w", pady=2)
        self.sales_path_var = tk.StringVar()
        ttk.Entry(files_frame, textvariable=self.sales_path_var, width=60, state="readonly").grid(row=0, column=1, padx=5)
        ttk.Button(files_frame, text="Seleccionar archivo", command=self.select_sales_csv).grid(row=0, column=2, padx=5)
        
        # Inventory Numbers file
        ttk.Label(files_frame, text="Inventario (.numbers):").grid(row=1, column=0, sticky="w", pady=2)
        self.inventory_path_var = tk.StringVar()
        ttk.Entry(files_frame, textvariable=self.inventory_path_var, width=60, state="readonly").grid(row=1, column=1, padx=5)
        ttk.Button(files_frame, text="Seleccionar archivo", command=self.select_inventory_numbers).grid(row=1, column=2, padx=5)
        
        # Recipes file info
        ttk.Label(files_frame, text="Recetas:").grid(row=2, column=0, sticky="w", pady=2)
        self.recipes_path_var = tk.StringVar(value=self.DEFAULT_RECIPES_FILE)
        ttk.Entry(files_frame, textvariable=self.recipes_path_var, width=60, state="readonly").grid(row=2, column=1, padx=5)
        ttk.Button(files_frame, text="Seleccionar archivo", command=self.load_custom_recipes).grid(row=2, column=2, padx=5)
        
        files_frame.columnconfigure(1, weight=1)
        
        # ============== Middle Section: Data Display ==============
        data_frame = ttk.Frame(main_frame)
        data_frame.grid(row=1, column=0, columnspan=2, sticky="nsew", pady=10)
        
        # Left: Sales data
        sales_frame = ttk.LabelFrame(data_frame, text="Ventas (del CSV)", padding="5")
        sales_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 5))
        
        self.sales_tree = ttk.Treeview(sales_frame, columns=("producto", "cantidad"), show="headings", height=12)
        self.sales_tree.heading("producto", text="Producto")
        self.sales_tree.heading("cantidad", text="Cantidad Vendida")
        self.sales_tree.column("producto", width=200)
        self.sales_tree.column("cantidad", width=120)
        self.sales_tree.grid(row=0, column=0, sticky="nsew")
        
        sales_scroll = ttk.Scrollbar(sales_frame, orient="vertical", command=self.sales_tree.yview)
        sales_scroll.grid(row=0, column=1, sticky="ns")
        self.sales_tree.config(yscrollcommand=sales_scroll.set)
        
        sales_frame.columnconfigure(0, weight=1)
        sales_frame.rowconfigure(0, weight=1)
        
        # Center: Recipes
        recipes_frame = ttk.LabelFrame(data_frame, text="Recetas Disponibles", padding="5")
        recipes_frame.grid(row=0, column=1, sticky="nsew", padx=5)
        
        self.recipes_tree = ttk.Treeview(recipes_frame, columns=("nombre", "ingredientes"), show="headings", height=12)
        self.recipes_tree.heading("nombre", text="Receta")
        self.recipes_tree.heading("ingredientes", text="# Ingredientes")
        self.recipes_tree.column("nombre", width=150)
        self.recipes_tree.column("ingredientes", width=100)
        self.recipes_tree.grid(row=0, column=0, sticky="nsew")
        
        recipes_scroll = ttk.Scrollbar(recipes_frame, orient="vertical", command=self.recipes_tree.yview)
        recipes_scroll.grid(row=0, column=1, sticky="ns")
        self.recipes_tree.config(yscrollcommand=recipes_scroll.set)
        
        recipes_frame.columnconfigure(0, weight=1)
        recipes_frame.rowconfigure(0, weight=1)
        
        # Right: Calculated inventory usage
        usage_frame = ttk.LabelFrame(data_frame, text="Uso de Inventario (Calculado)", padding="5")
        usage_frame.grid(row=0, column=2, sticky="nsew", padx=(5, 0))
        
        self.usage_tree = ttk.Treeview(usage_frame, columns=("ingrediente", "cantidad", "unidad"), show="headings", height=12)
        self.usage_tree.heading("ingrediente", text="Ingrediente")
        self.usage_tree.heading("cantidad", text="Cantidad")
        self.usage_tree.heading("unidad", text="Unidad")
        self.usage_tree.column("ingrediente", width=150)
        self.usage_tree.column("cantidad", width=80)
        self.usage_tree.column("unidad", width=70)
        self.usage_tree.grid(row=0, column=0, sticky="nsew")
        
        usage_scroll = ttk.Scrollbar(usage_frame, orient="vertical", command=self.usage_tree.yview)
        usage_scroll.grid(row=0, column=1, sticky="ns")
        self.usage_tree.config(yscrollcommand=usage_scroll.set)
        
        usage_frame.columnconfigure(0, weight=1)
        usage_frame.rowconfigure(0, weight=1)
        
        data_frame.columnconfigure(0, weight=1)
        data_frame.columnconfigure(1, weight=1)
        data_frame.columnconfigure(2, weight=1)
        data_frame.rowconfigure(0, weight=1)
        
        # ============== Column Mapping Section ==============
        mapping_frame = ttk.LabelFrame(main_frame, text="Mapeo de Columnas del CSV", padding="10")
        mapping_frame.grid(row=2, column=0, columnspan=2, sticky="ew", pady=10)
        
        ttk.Label(mapping_frame, text="Delimitador:").grid(row=0, column=0, sticky="w", padx=5)
        self.delimiter_var = tk.StringVar(value="|")
        delimiter_combo = ttk.Combobox(mapping_frame, textvariable=self.delimiter_var, width=10,
                                        values=["|", ",", ";", "\\t"])
        delimiter_combo.grid(row=0, column=1, padx=5, sticky="w")
        
        ttk.Label(mapping_frame, text="Columna de Producto:").grid(row=0, column=2, sticky="w", padx=5)
        self.product_col_var = tk.StringVar()
        self.product_col_combo = ttk.Combobox(mapping_frame, textvariable=self.product_col_var, width=25, state="readonly")
        self.product_col_combo.grid(row=0, column=3, padx=5)
        
        ttk.Label(mapping_frame, text="Columna de Cantidad:").grid(row=0, column=4, sticky="w", padx=5)
        self.quantity_col_var = tk.StringVar()
        self.quantity_col_combo = ttk.Combobox(mapping_frame, textvariable=self.quantity_col_var, width=25, state="readonly")
        self.quantity_col_combo.grid(row=0, column=5, padx=5)
        
        ttk.Button(mapping_frame, text="Cargar Columnas", command=self.load_csv_headers).grid(row=0, column=6, padx=5)
        ttk.Button(mapping_frame, text="Procesar CSV", command=self.process_sales_csv).grid(row=0, column=7, padx=10)
        
        # ============== Bottom Section: Actions ==============
        actions_frame = ttk.Frame(main_frame)
        actions_frame.grid(row=3, column=0, columnspan=2, sticky="ew", pady=10)
        
        ttk.Button(actions_frame, text="Calcular Uso de Inventario", command=self.calculate_inventory_usage).grid(row=0, column=0, padx=5)
        ttk.Button(actions_frame, text="Actualizar Archivo Numbers", command=self.update_numbers_file).grid(row=0, column=1, padx=5)
        ttk.Button(actions_frame, text="Exportar Uso a CSV", command=self.export_usage_csv).grid(row=0, column=2, padx=5)
        
        # Status bar
        self.status_var = tk.StringVar(value="Listo")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief="sunken", anchor="w")
        status_bar.grid(row=4, column=0, columnspan=2, sticky="ew", pady=(10, 0))
        
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(1, weight=1)
    
    def load_recipes(self):
        """Load recipes from default file"""
        if os.path.exists(self.DEFAULT_RECIPES_FILE):
            try:
                with open(self.DEFAULT_RECIPES_FILE, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                self.recetas = []
                for item in data:
                    ingredientes = [Ingrediente(**ing) for ing in item['ingredientes']]
                    receta = Receta(item['nombre'], item['precio'], ingredientes)
                    self.recetas.append(receta)
                
                self.refresh_recipes_tree()
                self.status_var.set(f"Cargadas {len(self.recetas)} recetas")
            except Exception as e:
                self.status_var.set(f"Error cargando recetas: {e}")
        else:
            self.status_var.set("No se encontró archivo de recetas")
    
    def load_custom_recipes(self):
        """Load recipes from a custom file"""
        filepath = filedialog.askopenfilename(
            title="Seleccionar archivo de recetas",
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
            
            self.recipes_path_var.set(filepath)
            self.refresh_recipes_tree()
            self.status_var.set(f"Cargadas {len(self.recetas)} recetas desde archivo personalizado")
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar recetas: {e}")
    
    def refresh_recipes_tree(self):
        """Refresh the recipes treeview"""
        for item in self.recipes_tree.get_children():
            self.recipes_tree.delete(item)
        for receta in self.recetas:
            self.recipes_tree.insert("", tk.END, values=(receta.nombre, len(receta.ingredientes)))
    
    def select_sales_csv(self):
        """Select sales CSV file"""
        filepath = filedialog.askopenfilename(
            title="Seleccionar CSV de ventas",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        
        if filepath:
            self.sales_csv_path = filepath
            self.sales_path_var.set(filepath)
            self.status_var.set("CSV seleccionado. Configura el delimitador y haz clic en 'Cargar Columnas'")
    
    def load_csv_headers(self):
        """Load CSV headers for column mapping"""
        if not self.sales_csv_path:
            messagebox.showwarning("Aviso", "Selecciona un archivo CSV primero")
            return
        
        try:
            delimiter = self.delimiter_var.get()
            if delimiter == "\\t":
                delimiter = "\t"
            
            with open(self.sales_csv_path, 'r', encoding='utf-8') as f:
                reader = csv.reader(f, delimiter=delimiter)
                headers = next(reader)
            
            self.product_col_combo['values'] = headers
            self.quantity_col_combo['values'] = headers
            
            # Try to auto-select common column names
            for header in headers:
                lower = header.lower()
                if 'product' in lower or 'nombre' in lower or 'item' in lower:
                    self.product_col_var.set(header)
                if 'cantidad' in lower or 'quantity' in lower or 'unidades' in lower:
                    self.quantity_col_var.set(header)
            
            self.status_var.set(f"CSV cargado con {len(headers)} columnas")
        except Exception as e:
            messagebox.showerror("Error", f"Error al leer CSV: {e}")
    
    def process_sales_csv(self):
        """Process the sales CSV with selected column mapping"""
        if not self.sales_csv_path:
            messagebox.showwarning("Aviso", "Selecciona un archivo CSV primero")
            return
        
        product_col = self.product_col_var.get()
        quantity_col = self.quantity_col_var.get()
        
        if not product_col or not quantity_col:
            messagebox.showwarning("Aviso", "Selecciona las columnas de producto y cantidad")
            return
        
        try:
            delimiter = self.delimiter_var.get()
            if delimiter == "\\t":
                delimiter = "\t"
            
            self.sales_data = {}
            with open(self.sales_csv_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f, delimiter=delimiter)
                for row in reader:
                    product = row[product_col].strip()
                    if row['Nombre'].startswith("Registros"):
                        continue
                    try:
                        quantity = float(row[quantity_col])
                    except ValueError:
                        continue  # Skip rows with invalid quantity
                    
                    if product in self.sales_data:
                        self.sales_data[product] += quantity
                    else:
                        self.sales_data[product] = quantity
            
            self.refresh_sales_tree()
            self.status_var.set(f"Procesadas ventas de {len(self.sales_data)} productos")
        except Exception as e:
            messagebox.showerror("Error", f"Error al procesar CSV: {e}")
    
    def refresh_sales_tree(self):
        """Refresh the sales treeview"""
        for item in self.sales_tree.get_children():
            self.sales_tree.delete(item)
        for product, quantity in self.sales_data.items():
            self.sales_tree.insert("", tk.END, values=(product, quantity))
    
    def select_inventory_numbers(self):
        """Select inventory Numbers file"""
        filepath = filedialog.askopenfilename(
            title="Seleccionar archivo de inventario",
            filetypes=[("Numbers files", "*.numbers"), ("All files", "*.*")]
        )
        
        if filepath:
            self.inventory_numbers_path = filepath
            self.inventory_path_var.set(filepath)
            self.status_var.set(f"Archivo Numbers seleccionado: {os.path.basename(filepath)}")
    
    def calculate_inventory_usage(self):
        """Calculate inventory usage based on sales and recipes"""
        if not self.sales_data:
            messagebox.showwarning("Aviso", "Primero procesa el CSV de ventas")
            return
        
        if not self.recetas:
            messagebox.showwarning("Aviso", "No hay recetas cargadas")
            return
        
        # Create recipe lookup by name (case-insensitive)
        recipe_lookup = {r.nombre.lower(): r for r in self.recetas}
        
        # Calculate total ingredient usage
        self.inventory_usage = {}  # {ingredient_name: {quantity: X, unidad: Y}}
        unmatched_products = []
        
        for product, quantity_sold in self.sales_data.items():
            recipe = recipe_lookup.get(product.lower())
            if recipe:
                for ing in recipe.ingredientes:
                    key = ing.nombre.lower()
                    usage = ing.cantidad * quantity_sold
                    
                    if key in self.inventory_usage:
                        self.inventory_usage[key]['cantidad'] += usage
                    else:
                        self.inventory_usage[key] = {
                            'nombre': ing.nombre,
                            'cantidad': usage,
                            'unidad': ing.unidad
                        }
            else:
                unmatched_products.append(product)
        
        self.refresh_usage_tree()
        
        msg = f"Calculado uso de {len(self.inventory_usage)} ingredientes"
        if unmatched_products:
            msg += f" ({len(unmatched_products)} productos sin receta)"
        self.status_var.set(msg)
        
        if unmatched_products:
            messagebox.showinfo("Productos sin receta", 
                f"Los siguientes productos no tienen receta asociada:\n\n" + 
                "\n".join(unmatched_products[:10]) + 
                ("\n..." if len(unmatched_products) > 10 else ""))
    
    def refresh_usage_tree(self):
        """Refresh the usage treeview"""
        for item in self.usage_tree.get_children():
            self.usage_tree.delete(item)
        for key, data in sorted(self.inventory_usage.items()):
            self.usage_tree.insert("", tk.END, values=(
                data['nombre'],
                f"{data['cantidad']:.2f}",
                data['unidad']
            ))
    
    def update_numbers_file(self):
        """Update the Numbers file with inventory usage"""
        if not self.inventory_numbers_path:
            messagebox.showwarning("Aviso", "Selecciona un archivo Numbers primero")
            return
        
        if not self.inventory_usage:
            messagebox.showwarning("Aviso", "Primero calcula el uso de inventario")
            return
        
        try:
            from numbers_parser import Document
        except ImportError:
            messagebox.showerror("Error", 
                "La librería numbers-parser no está instalada.\n\n"
                "Instálala con: pip install numbers-parser")
            return
        
        try:
            # Open the Numbers document
            doc = Document(self.inventory_numbers_path)
            
            # Show dialog to select sheet and table
            self.show_numbers_editor(doc)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al abrir archivo Numbers: {e}")
    
    def show_numbers_editor(self, doc):
        """Show dialog to configure Numbers file update"""
        editor = tk.Toplevel(self.root)
        editor.title("Configurar actualización de Numbers")
        editor.geometry("500x600")
        editor.transient(self.root)
        editor.grab_set()
        
        frame = ttk.Frame(editor, padding="10")
        frame.pack(fill="both", expand=True)
        
        # Sheet selection
        ttk.Label(frame, text="Hoja:").grid(row=0, column=0, sticky="w", pady=5)
        sheet_var = tk.StringVar()
        sheet_names = [sheet.name for sheet in doc.sheets]
        sheet_combo = ttk.Combobox(frame, textvariable=sheet_var, values=sheet_names, state="readonly", width=30)
        sheet_combo.grid(row=0, column=1, pady=5)
        if sheet_names:
            sheet_combo.current(0)
        
        # Table selection
        ttk.Label(frame, text="Tabla:").grid(row=1, column=0, sticky="w", pady=5)
        table_var = tk.StringVar()
        table_combo = ttk.Combobox(frame, textvariable=table_var, state="readonly", width=30)
        table_combo.grid(row=1, column=1, pady=5)
        
        def update_tables(*args):
            sheet_name = sheet_var.get()
            if sheet_name:
                tables = [table.name for table in doc.sheets[sheet_name].tables]
                table_combo['values'] = tables
                if tables:
                    table_combo.current(0)
        
        sheet_var.trace('w', update_tables)
        update_tables()
        
        # Column mapping for Numbers
        ttk.Label(frame, text="\nMapeo de columnas en Numbers:").grid(row=2, column=0, columnspan=2, sticky="w", pady=(10, 5))
        
        ttk.Label(frame, text="Columna de Ingrediente:").grid(row=3, column=0, sticky="w", pady=5)
        ing_col_var = tk.StringVar(value="A")
        ttk.Entry(frame, textvariable=ing_col_var, width=10).grid(row=3, column=1, sticky="w", pady=5)
        
        ttk.Label(frame, text="Columna de Salida:").grid(row=4, column=0, sticky="w", pady=5)
        out_col_var = tk.StringVar(value="B")
        ttk.Entry(frame, textvariable=out_col_var, width=10).grid(row=4, column=1, sticky="w", pady=5)
        
        ttk.Label(frame, text="Fila inicial (datos):").grid(row=5, column=0, sticky="w", pady=5)
        start_row_var = tk.StringVar(value="3")
        ttk.Entry(frame, textvariable=start_row_var, width=10).grid(row=5, column=1, sticky="w", pady=5)
        
        # Options
        #append_var = tk.BooleanVar(value=False)
        #ttk.Checkbutton(frame, text="Añadir a valores existentes (en lugar de reemplazar)", 
        #               variable=append_var).grid(row=6, column=0, columnspan=2, sticky="w", pady=10)
        
        # Preview
        preview_text = tk.Text(frame, height=8, width=50)
        preview_text.grid(row=7, column=0, columnspan=2, pady=10)
        
        def preview():
            preview_text.delete(1.0, tk.END)
            preview_text.insert(tk.END, "Vista previa de cambios:\n\n")
            for key, data in list(self.inventory_usage.items())[:10]:
                preview_text.insert(tk.END, f"{data['nombre']}: -{data['cantidad']:.2f} {data['unidad']}\n")
            if len(self.inventory_usage) > 10:
                preview_text.insert(tk.END, f"... y {len(self.inventory_usage) - 10} más")
        
        preview()
        
        def column_letter_to_index(column_letter):
            index = 0
            for char in column_letter:
                index = index * 26 + (ord(char.upper()) - ord('A') + 1)
            return index - 1
        
        def apply_changes():
            try:
                sheet_name = sheet_var.get()
                table_name = table_var.get()
                ing_col = ing_col_var.get().upper()
                out_col = out_col_var.get().upper()
                start_row = int(start_row_var.get())
                #append = append_var.get()
                
                table = doc.sheets[sheet_name].tables[table_name]
                
                # Read existing ingredients from the table
                rows = table.rows(values_only=True)
                
                # Create mapping of ingredient name to row number
                ing_col_idx = column_letter_to_index(ing_col)
                out_col_idx = column_letter_to_index(out_col)
                
                updates_made = 0
                for row_idx, row in enumerate(rows):
                    if row_idx < start_row - 1:  # Skip header rows
                        continue
                    
                    if ing_col_idx < len(row):
                        cell_value = row[ing_col_idx]
                        if cell_value:
                            ing_name = str(cell_value).lower()
                            
                            if ing_name in self.inventory_usage:
                                usage = self.inventory_usage[ing_name]['cantidad']
                                
                                #if append and out_col_idx < len(row) and row[out_col_idx]:
                                #    try:
                                #        current = float(row[out_col_idx])
                                #        usage += current
                                #    except (ValueError, TypeError):
                                #        pass
                                
                                # Write the value (negative for inventory out)
                                table.write(row_idx, out_col_idx, -usage)
                                table.set_cell_formatting(row_idx, out_col_idx, "number", show_thousands_separator=True)
                                updates_made += 1
                
                # Save to a new file
                output_path = filedialog.asksaveasfilename(
                    title="Guardar archivo Numbers actualizado",
                    defaultextension=".numbers",
                    filetypes=[("Numbers files", "*.numbers")],
                    initialfile=f"inventario_actualizado_{datetime.now().strftime('%Y%m%d')}.numbers"
                )
                
                if output_path:
                    doc.save(output_path)
                    messagebox.showinfo("Éxito", f"Archivo guardado con {updates_made} actualizaciones")
                    editor.destroy()
                    
            except Exception as e:
                messagebox.showerror("Error", f"Error al actualizar: {e}")
        
        # Buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=8, column=0, columnspan=2, pady=10)
        
        ttk.Button(btn_frame, text="Aplicar Cambios", command=apply_changes).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Cancelar", command=editor.destroy).pack(side="left", padx=5)
    
    def export_usage_csv(self):
        """Export inventory usage to CSV"""
        if not self.inventory_usage:
            messagebox.showwarning("Aviso", "Primero calcula el uso de inventario")
            return
        
        filepath = filedialog.asksaveasfilename(
            title="Exportar uso de inventario",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            initialfile=f"uso_inventario_{datetime.now().strftime('%Y%m%d')}.csv"
        )
        
        if not filepath:
            return
        
        try:
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(["Ingrediente", "Cantidad Usada", "Unidad"])
                
                for key, data in sorted(self.inventory_usage.items()):
                    writer.writerow([data['nombre'], f"{data['cantidad']:.2f}", data['unidad']])
            
            messagebox.showinfo("Éxito", f"Datos exportados a {filepath}")
        except Exception as e:
            messagebox.showerror("Error", f"Error al exportar: {e}")


def main():
    root = tk.Tk()
    app = InventoryConverterApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()