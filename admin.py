import tkinter as tk
from tkinter import messagebox, ttk
import database

database.create_tables()
database.seed_default_data()

class AdminPanel:
    def __init__(self, root):
        self.root = root
        self.root.title("Perfect Bites - Admin Panel")
        self.root.geometry("1200x750")
        self.root.minsize(1000, 600)
        
        # Theme colors - lightweight
        self.dark_theme = True
        self.colors = {
            "dark": {
                "bg": "#1e1e2e",
                "fg": "#cdd6f4",
                "card_bg": "#313244",
                "card_fg": "#cdd6f4",
                "button": "#89b4fa",
                "button_fg": "#1e1e2e",
                "button_hover": "#b4befe",
                "accent": "#f38ba8",
                "success": "#a6e3a1",
                "danger": "#f38ba8",
                "warning": "#f9e2af",
                "header_bg": "#181825",
                "entry_bg": "#45475a",
                "select_bg": "#cba6f7"
            },
            "light": {
                "bg": "#eff1f5",
                "fg": "#4c4f69",
                "card_bg": "#ffffff",
                "card_fg": "#4c4f69",
                "button": "#7287fd",
                "button_fg": "#ffffff",
                "button_hover": "#89b4fa",
                "accent": "#d20f39",
                "success": "#40a02b",
                "danger": "#d20f39",
                "warning": "#df8e1d",
                "header_bg": "#e6e9ef",
                "entry_bg": "#ffffff",
                "select_bg": "#7287fd"
            }
        }
        
        self.current_theme = self.colors["dark"]
        self.setup_styles()
        self.bind_global_scroll()
        self.login_screen()
    
    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Custom.TCombobox", 
                       fieldbackground=self.current_theme["entry_bg"],
                       background=self.current_theme["entry_bg"],
                       foreground=self.current_theme["fg"])
    
    def toggle_theme(self):
        self.dark_theme = not self.dark_theme
        self.current_theme = self.colors["dark"] if self.dark_theme else self.colors["light"]
        self.apply_theme()
    
    def apply_theme(self):
        self.root.configure(bg=self.current_theme["bg"])
        self.refresh_current_screen()
    
    def refresh_current_screen(self):
        if hasattr(self, 'current_screen'):
            if self.current_screen == 'dashboard':
                self.dashboard()
            elif self.current_screen == 'add_product':
                self.add_product_ui()
            elif self.current_screen == 'pizza_prices':
                self.pizza_price_ui()
            elif self.current_screen == 'regular_prices':
                self.regular_price_ui()
            elif self.current_screen == 'manage_inventory':
                self.manage_inventory_ui()
            elif self.current_screen == 'manage_pizza_inventory':
                self.manage_pizza_inventory_ui()
            elif self.current_screen == 'bulk_stock':
                self.bulk_stock_update_ui()
            elif self.current_screen == 'low_stock':
                self.low_stock_report_ui()
            elif self.current_screen == 'create_deal':
                self.create_deal_ui()
            elif self.current_screen == 'manage_deals':
                self.manage_deals_ui()
            elif self.current_screen == 'order_history':
                self.order_history()
            elif self.current_screen == 'daily_report':
                self.daily_report()
            elif self.current_screen == 'monthly_report':
                self.monthly_report()
            elif self.current_screen == 'delete_product':
                self.delete_product_ui()
    
    def bind_global_scroll(self):
        def on_mousewheel(event):
            widget = self.root.focus_get()
            if widget and hasattr(widget, 'yview'):
                try:
                    widget.yview_scroll(int(-1*(event.delta/120)), "units")
                    return
                except:
                    pass
            
            for child in self.root.winfo_children():
                if hasattr(child, 'yview'):
                    try:
                        child.yview_scroll(int(-1*(event.delta/120)), "units")
                        return
                    except:
                        pass
                
                if isinstance(child, tk.Canvas) and hasattr(child, 'yview'):
                    try:
                        child.yview_scroll(int(-1*(event.delta/120)), "units")
                        return
                    except:
                        pass
        
        def on_mousewheel_linux(event):
            widget = self.root.focus_get()
            if widget and hasattr(widget, 'yview'):
                try:
                    if event.num == 4:
                        widget.yview_scroll(-1, "units")
                    elif event.num == 5:
                        widget.yview_scroll(1, "units")
                    return
                except:
                    pass
            
            for child in self.root.winfo_children():
                if hasattr(child, 'yview'):
                    try:
                        if event.num == 4:
                            child.yview_scroll(-1, "units")
                        elif event.num == 5:
                            child.yview_scroll(1, "units")
                        return
                    except:
                        pass
                
                if isinstance(child, tk.Canvas) and hasattr(child, 'yview'):
                    try:
                        if event.num == 4:
                            child.yview_scroll(-1, "units")
                        elif event.num == 5:
                            child.yview_scroll(1, "units")
                        return
                    except:
                        pass
        
        self.root.bind("<MouseWheel>", on_mousewheel)
        self.root.bind("<Button-4>", on_mousewheel_linux)
        self.root.bind("<Button-5>", on_mousewheel_linux)
        
        def bind_recursive(widget):
            widget.bind("<MouseWheel>", on_mousewheel, add=True)
            widget.bind("<Button-4>", on_mousewheel_linux, add=True)
            widget.bind("<Button-5>", on_mousewheel_linux, add=True)
            for child in widget.winfo_children():
                bind_recursive(child)
        
        self.root.after(100, lambda: bind_recursive(self.root))
    
    def clear(self):
        for w in self.root.winfo_children():
            w.destroy()
    
    def create_scrollable_frame(self, parent):
        canvas = tk.Canvas(parent, bg=self.current_theme["bg"], highlightthickness=0)
        scrollbar = tk.Scrollbar(parent, orient="vertical", command=canvas.yview,
                                bg=self.current_theme["bg"], troughcolor=self.current_theme["bg"])
        scrollable_frame = tk.Frame(canvas, bg=self.current_theme["bg"])
        
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        return canvas, scrollbar, scrollable_frame
    
    def login_screen(self):
        self.clear()
        self.current_screen = 'login'
        
        header_frame = tk.Frame(self.root, bg=self.current_theme["header_bg"], height=100)
        header_frame.pack(fill="x")
        
        tk.Label(header_frame, text="🍕 PERFECT BITES",
                font=("Segoe UI", 28, "bold"), 
                bg=self.current_theme["header_bg"], 
                fg=self.current_theme["fg"]).pack(pady=30)
        
        login_card = tk.Frame(self.root, bg=self.current_theme["card_bg"], relief="flat", bd=0)
        login_card.pack(pady=50, padx=200, fill="both", expand=True)
        
        tk.Label(login_card, text="Admin Login", 
                font=("Segoe UI", 20, "bold"),
                bg=self.current_theme["card_bg"], 
                fg=self.current_theme["accent"]).pack(pady=20)
        
        tk.Label(login_card, text="Username", font=("Segoe UI", 11),
                bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(pady=(20,5))
        self.username = tk.Entry(login_card, font=("Segoe UI", 12), width=30,
                                bg=self.current_theme["entry_bg"], fg=self.current_theme["fg"],
                                insertbackground=self.current_theme["fg"])
        self.username.pack(pady=5)
        
        tk.Label(login_card, text="Password", font=("Segoe UI", 11),
                bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(pady=(10,5))
        self.password = tk.Entry(login_card, show="*", font=("Segoe UI", 12), width=30,
                                bg=self.current_theme["entry_bg"], fg=self.current_theme["fg"],
                                insertbackground=self.current_theme["fg"])
        self.password.pack(pady=5)
        
        btn = tk.Button(login_card, text="Login", command=self.login,
                       bg=self.current_theme["button"], fg=self.current_theme["button_fg"],
                       font=("Segoe UI", 11, "bold"), cursor="hand2", bd=0, padx=20, pady=8)
        btn.pack(pady=30)
        btn.bind("<Enter>", lambda e: btn.config(bg=self.current_theme["button_hover"]))
        btn.bind("<Leave>", lambda e: btn.config(bg=self.current_theme["button"]))
        
        theme_btn = tk.Button(login_card, text="🌓 Toggle Theme", command=self.toggle_theme,
                             bg=self.current_theme["button"], fg=self.current_theme["button_fg"],
                             font=("Segoe UI", 9), cursor="hand2", bd=0, padx=10, pady=5)
        theme_btn.pack(pady=10)
        theme_btn.bind("<Enter>", lambda e: theme_btn.config(bg=self.current_theme["button_hover"]))
        theme_btn.bind("<Leave>", lambda e: theme_btn.config(bg=self.current_theme["button"]))
    
    def login(self):
        if self.username.get() == "admin" and self.password.get() == "1234":
            self.dashboard()
        else:
            messagebox.showerror("Error", "Invalid login credentials!")
    
    def dashboard(self):
        self.clear()
        self.current_screen = 'dashboard'
        
        header_frame = tk.Frame(self.root, bg=self.current_theme["header_bg"], height=70)
        header_frame.pack(fill="x")
        
        tk.Label(header_frame, text="🍕 PERFECT BITES - Admin Dashboard",
                font=("Segoe UI", 18, "bold"),
                bg=self.current_theme["header_bg"], 
                fg=self.current_theme["fg"]).pack(side="left", padx=20, pady=20)
        
        theme_btn = tk.Button(header_frame, text="🌓", command=self.toggle_theme,
                             bg=self.current_theme["header_bg"], fg=self.current_theme["fg"],
                             font=("Segoe UI", 14), cursor="hand2", bd=0, padx=10)
        theme_btn.pack(side="right", padx=20)
        
        stats_frame = tk.Frame(self.root, bg=self.current_theme["bg"])
        stats_frame.pack(fill="x", pady=10, padx=20)
        
        products = database.get_all_products()
        deals = database.get_all_deals()
        regular_low, pizza_low = database.get_low_stock_products(10)
        
        stats = [
            ("📦 Total Products", len(products), self.current_theme["button"]),
            ("🎁 Active Deals", len(deals), self.current_theme["success"]),
            ("⚠️ Low Stock", len(regular_low) + len(pizza_low), self.current_theme["warning"])
        ]
        
        for i, (label, value, color) in enumerate(stats):
            stat_card = tk.Frame(stats_frame, bg=self.current_theme["card_bg"], relief="flat", bd=1)
            stat_card.pack(side="left", expand=True, fill="both", padx=5, pady=5)
            
            tk.Label(stat_card, text=label, font=("Segoe UI", 10),
                    bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(pady=(10,0))
            tk.Label(stat_card, text=str(value), font=("Segoe UI", 22, "bold"),
                    bg=self.current_theme["card_bg"], fg=color).pack(pady=5)
        
        canvas, scrollbar, scrollable_frame = self.create_scrollable_frame(self.root)
        canvas.pack(side="left", fill="both", expand=True, padx=20, pady=10)
        scrollbar.pack(side="right", fill="y")
        
        buttons = [
            ("➕ Add Product", self.add_product_ui, "#89b4fa"),
            ("🍕 Pizza Prices", self.pizza_price_ui, "#89b4fa"),
            ("💰 Regular Prices", self.regular_price_ui, "#89b4fa"),
            ("📦 Regular Inventory", self.manage_inventory_ui, "#cba6f7"),
            ("🍕 Pizza Inventory", self.manage_pizza_inventory_ui, "#cba6f7"),
            ("⚡ Bulk Stock", self.bulk_stock_update_ui, "#a6e3a1"),
            ("📊 Low Stock Report", self.low_stock_report_ui, "#f9e2af"),
            ("🎁 Create Deal", self.create_deal_ui, "#f38ba8"),
            ("🗑 Manage Deals", self.manage_deals_ui, "#f38ba8"),
            ("📜 Order History", self.order_history, "#89b4fa"),
            ("📊 Daily Report", self.daily_report, "#89b4fa"),
            ("📊 Monthly Report", self.monthly_report, "#89b4fa"),
            ("🗑 Manage Products", self.delete_product_ui, "#f38ba8")
        ]
        
        for i, (text, cmd, color) in enumerate(buttons):
            btn = tk.Button(scrollable_frame, text=text, command=cmd,
                           bg=color, fg="#1e1e2e", font=("Segoe UI", 10, "bold"),
                           cursor="hand2", bd=0, padx=15, pady=8)
            btn.pack(fill="x", padx=10, pady=5)
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg="#b4befe"))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg=color))
    
    def add_product_ui(self):
        self.clear()
        self.current_screen = 'add_product'
        
        header_frame = tk.Frame(self.root, bg=self.current_theme["header_bg"], height=60)
        header_frame.pack(fill="x")
        
        tk.Label(header_frame, text="➕ Add Product", 
                font=("Segoe UI", 18, "bold"),
                bg=self.current_theme["header_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=20, pady=15)
        
        back_btn = tk.Button(header_frame, text="◀ Back", command=self.dashboard,
                            bg=self.current_theme["button"], fg=self.current_theme["button_fg"],
                            font=("Segoe UI", 10), cursor="hand2", bd=0, padx=15, pady=5)
        back_btn.pack(side="right", padx=20)
        back_btn.bind("<Enter>", lambda e: back_btn.config(bg=self.current_theme["button_hover"]))
        back_btn.bind("<Leave>", lambda e: back_btn.config(bg=self.current_theme["button"]))
        
        form_card = tk.Frame(self.root, bg=self.current_theme["card_bg"], relief="flat", bd=1)
        form_card.pack(pady=30, padx=50, fill="both", expand=True)
        
        fields_frame = tk.Frame(form_card, bg=self.current_theme["card_bg"])
        fields_frame.pack(pady=30, padx=30)
        
        # Product Name
        tk.Label(fields_frame, text="Product Name:", font=("Segoe UI", 11),
                bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).grid(row=0, column=0, pady=10, padx=10, sticky="e")
        name_entry = tk.Entry(fields_frame, width=40, font=("Segoe UI", 11),
                             bg=self.current_theme["entry_bg"], fg=self.current_theme["fg"],
                             insertbackground=self.current_theme["fg"])
        name_entry.grid(row=0, column=1, pady=10, padx=10)
        
        # Category
        tk.Label(fields_frame, text="Category:", font=("Segoe UI", 11),
                bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).grid(row=1, column=0, pady=10, padx=10, sticky="e")
        category_var = tk.StringVar()
        category_combo = ttk.Combobox(fields_frame, textvariable=category_var, width=37,
                                     font=("Segoe UI", 11))
        category_combo['values'] = ('Pizza', 'Special', 'Burger', 'Fries', 'Side', 'Shawarma', 'Paratha', 'Wraps', 'Cold Drinks')
        category_combo.grid(row=1, column=1, pady=10, padx=10)
        
        # Price
        tk.Label(fields_frame, text="Default Price (Rs):", font=("Segoe UI", 11),
                bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).grid(row=2, column=0, pady=10, padx=10, sticky="e")
        price_entry = tk.Entry(fields_frame, width=40, font=("Segoe UI", 11),
                              bg=self.current_theme["entry_bg"], fg=self.current_theme["fg"],
                              insertbackground=self.current_theme["fg"])
        price_entry.grid(row=2, column=1, pady=10, padx=10)
        
        # Stock
        tk.Label(fields_frame, text="Initial Stock:", font=("Segoe UI", 11),
                bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).grid(row=3, column=0, pady=10, padx=10, sticky="e")
        stock_entry = tk.Entry(fields_frame, width=40, font=("Segoe UI", 11),
                              bg=self.current_theme["entry_bg"], fg=self.current_theme["fg"],
                              insertbackground=self.current_theme["fg"])
        stock_entry.insert(0, "0")
        stock_entry.grid(row=3, column=1, pady=10, padx=10)
        
        # Pizza size stocks (hidden initially)
        size_frame = tk.Frame(fields_frame, bg=self.current_theme["card_bg"])
        size_frame.grid(row=4, column=0, columnspan=2, pady=10)
        size_frame.grid_remove()
        
        size_entries = {}
        
        def on_category_change(*args):
            cat = category_var.get()
            if cat in ["Pizza", "Special"]:
                for w in size_frame.winfo_children():
                    w.destroy()
                size_frame.grid()
                tk.Label(size_frame, text="Initial Stock per Size:", font=("Segoe UI", 11, "bold"),
                        bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).grid(row=0, column=0, columnspan=4, pady=5)
                sizes = ["S", "M", "L", "XL"]
                for idx, size in enumerate(sizes):
                    tk.Label(size_frame, text=f"{size}:", font=("Segoe UI", 10),
                            bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).grid(row=1, column=idx*2, pady=5, padx=5)
                    entry = tk.Entry(size_frame, width=10,
                                    bg=self.current_theme["entry_bg"], fg=self.current_theme["fg"],
                                    insertbackground=self.current_theme["fg"])
                    entry.insert(0, "0")
                    entry.grid(row=1, column=idx*2+1, pady=5, padx=5)
                    size_entries[size] = entry
            else:
                size_frame.grid_remove()
        
        category_combo.bind("<<ComboboxSelected>>", on_category_change)
        
        def save():
            name = name_entry.get().strip()
            cat = category_var.get()
            price = price_entry.get().strip()
            
            if not name or not cat:
                messagebox.showerror("Error", "Product name and category required")
                return
            
            database.add_product(name, cat, 0)
            pid = database.get_product_id_by_name(name)
            
            if pid:
                if cat in ["Pizza", "Special"]:
                    for size in ["S", "M", "L", "XL"]:
                        default_price = float(price) if price else 0
                        database.set_price(pid, size, default_price)
                        if size in size_entries:
                            stock_val = size_entries[size].get()
                            initial_stock = int(stock_val) if stock_val.isdigit() else 0
                            database.set_stock(name, initial_stock, size)
                else:
                    if price:
                        database.set_price(pid, "Regular", float(price))
                    else:
                        database.set_price(pid, "Regular", 0)
                    initial_stock = int(stock_entry.get()) if stock_entry.get().isdigit() else 0
                    database.set_stock(name, initial_stock)
            
            messagebox.showinfo("Success", f"✅ Product '{name}' added successfully!")
            self.dashboard()
        
        btn_frame = tk.Frame(form_card, bg=self.current_theme["card_bg"])
        btn_frame.pack(pady=20)
        
        save_btn = tk.Button(btn_frame, text="💾 Save Product", command=save,
                            bg=self.current_theme["success"], fg="#1e1e2e",
                            font=("Segoe UI", 11, "bold"), cursor="hand2", bd=0, padx=20, pady=8)
        save_btn.pack(side="left", padx=10)
        save_btn.bind("<Enter>", lambda e: save_btn.config(bg="#a6e3a1"))
        save_btn.bind("<Leave>", lambda e: save_btn.config(bg=self.current_theme["success"]))
    
    def pizza_price_ui(self):
        self.clear()
        self.current_screen = 'pizza_prices'
        
        header_frame = tk.Frame(self.root, bg=self.current_theme["header_bg"], height=60)
        header_frame.pack(fill="x")
        
        tk.Label(header_frame, text="🍕 Pizza Price Matrix", 
                font=("Segoe UI", 18, "bold"),
                bg=self.current_theme["header_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=20, pady=15)
        
        back_btn = tk.Button(header_frame, text="◀ Back", command=self.dashboard,
                            bg=self.current_theme["button"], fg=self.current_theme["button_fg"],
                            font=("Segoe UI", 10), cursor="hand2", bd=0, padx=15, pady=5)
        back_btn.pack(side="right", padx=20)
        back_btn.bind("<Enter>", lambda e: back_btn.config(bg=self.current_theme["button_hover"]))
        back_btn.bind("<Leave>", lambda e: back_btn.config(bg=self.current_theme["button"]))
        
        canvas, scrollbar, scrollable_frame = self.create_scrollable_frame(self.root)
        canvas.pack(side="left", fill="both", expand=True, padx=20, pady=10)
        scrollbar.pack(side="right", fill="y")
        
        all_products = list(database.get_all_products())
        
        def filter_products(search_text):
            for widget in scrollable_frame.winfo_children():
                if widget not in [header_frame2, separator, search_frame]:
                    widget.destroy()
            
            filtered_products = []
            for pid, name, cat in all_products:
                if cat in ["Pizza", "Special"]:
                    if search_text == "" or search_text in name.lower():
                        filtered_products.append((pid, name, cat))
            
            self.price_boxes = {}
            sizes = ["S", "M", "L", "XL"]
            
            for pid, name, cat in filtered_products:
                row = tk.Frame(scrollable_frame, bg=self.current_theme["bg"])
                row.pack(anchor="w", pady=5)
                
                tk.Label(row, text=name, width=25, anchor="w",
                        bg=self.current_theme["bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
                self.price_boxes[pid] = {}
                
                for size in sizes:
                    current_price = database.get_price(name, size)
                    entry = tk.Entry(row, width=10, justify="center",
                                    bg=self.current_theme["entry_bg"], fg=self.current_theme["fg"],
                                    insertbackground=self.current_theme["fg"])
                    entry.insert(0, str(current_price) if current_price > 0 else "0")
                    entry.pack(side="left", padx=2)
                    self.price_boxes[pid][size] = entry
        
        search_frame = tk.Frame(scrollable_frame, bg=self.current_theme["bg"])
        search_frame.pack(fill="x", pady=5)
        tk.Label(search_frame, text="🔍 Search Pizza:", font=("Segoe UI", 10),
                bg=self.current_theme["bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
        search_entry = tk.Entry(search_frame, width=30, font=("Segoe UI", 10),
                               bg=self.current_theme["entry_bg"], fg=self.current_theme["fg"],
                               insertbackground=self.current_theme["fg"])
        search_entry.pack(side="left", padx=5)
        search_entry.bind("<KeyRelease>", lambda e: filter_products(search_entry.get().strip().lower()))
        
        header_frame2 = tk.Frame(scrollable_frame, bg=self.current_theme["card_bg"])
        header_frame2.pack(fill="x", pady=5)
        
        tk.Label(header_frame2, text="Pizza Name", width=25, font=("Segoe UI", 11, "bold"),
                bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
        
        sizes = ["S", "M", "L", "XL"]
        for size in sizes:
            tk.Label(header_frame2, text=size, width=10, font=("Segoe UI", 11, "bold"),
                    bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=2)
        
        separator = tk.Frame(scrollable_frame, height=2, bg=self.current_theme["accent"])
        separator.pack(fill="x", pady=5)
        
        filter_products("")
        
        def save():
            for pid, size_dict in self.price_boxes.items():
                for size, entry in size_dict.items():
                    val = entry.get()
                    if val and val.strip():
                        try:
                            database.set_price(pid, size, float(val))
                        except:
                            pass
            messagebox.showinfo("Success", "✅ Pizza prices updated successfully!")
            self.dashboard()
        
        btn_frame = tk.Frame(self.root, bg=self.current_theme["bg"])
        btn_frame.pack(pady=10)
        
        save_btn = tk.Button(btn_frame, text="💾 Save Prices", command=save,
                            bg=self.current_theme["success"], fg="#1e1e2e",
                            font=("Segoe UI", 11, "bold"), cursor="hand2", bd=0, padx=20, pady=8)
        save_btn.pack(side="left", padx=10)
        save_btn.bind("<Enter>", lambda e: save_btn.config(bg="#a6e3a1"))
        save_btn.bind("<Leave>", lambda e: save_btn.config(bg=self.current_theme["success"]))
    
    def regular_price_ui(self):
        self.clear()
        self.current_screen = 'regular_prices'
        
        header_frame = tk.Frame(self.root, bg=self.current_theme["header_bg"], height=60)
        header_frame.pack(fill="x")
        
        tk.Label(header_frame, text="💰 Set Regular Item Prices", 
                font=("Segoe UI", 18, "bold"),
                bg=self.current_theme["header_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=20, pady=15)
        
        back_btn = tk.Button(header_frame, text="◀ Back", command=self.dashboard,
                            bg=self.current_theme["button"], fg=self.current_theme["button_fg"],
                            font=("Segoe UI", 10), cursor="hand2", bd=0, padx=15, pady=5)
        back_btn.pack(side="right", padx=20)
        back_btn.bind("<Enter>", lambda e: back_btn.config(bg=self.current_theme["button_hover"]))
        back_btn.bind("<Leave>", lambda e: back_btn.config(bg=self.current_theme["button"]))
        
        canvas, scrollbar, scrollable_frame = self.create_scrollable_frame(self.root)
        canvas.pack(side="left", fill="both", expand=True, padx=20, pady=10)
        scrollbar.pack(side="right", fill="y")
        
        all_products = list(database.get_all_products())
        
        def filter_products(search_text):
            for widget in scrollable_frame.winfo_children():
                if widget not in [header_frame2, separator, search_frame]:
                    widget.destroy()
            
            filtered_products = []
            for pid, name, cat in all_products:
                if cat not in ["Pizza", "Special"]:
                    if search_text == "" or search_text in name.lower():
                        filtered_products.append((pid, name, cat))
            
            self.price_entries = {}
            for pid, name, cat in filtered_products:
                row = tk.Frame(scrollable_frame, bg=self.current_theme["bg"])
                row.pack(anchor="w", pady=3)
                
                tk.Label(row, text=name, width=35, anchor="w",
                        bg=self.current_theme["bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
                tk.Label(row, text=cat, width=20, anchor="w",
                        bg=self.current_theme["bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
                
                current_price = database.get_price(name, "Regular")
                entry = tk.Entry(row, width=15, justify="center",
                                bg=self.current_theme["entry_bg"], fg=self.current_theme["fg"],
                                insertbackground=self.current_theme["fg"])
                entry.insert(0, str(current_price) if current_price > 0 else "0")
                entry.pack(side="left", padx=10)
                self.price_entries[pid] = entry
        
        search_frame = tk.Frame(scrollable_frame, bg=self.current_theme["bg"])
        search_frame.pack(fill="x", pady=5)
        tk.Label(search_frame, text="🔍 Search Product:", font=("Segoe UI", 10),
                bg=self.current_theme["bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
        search_entry = tk.Entry(search_frame, width=30, font=("Segoe UI", 10),
                               bg=self.current_theme["entry_bg"], fg=self.current_theme["fg"],
                               insertbackground=self.current_theme["fg"])
        search_entry.pack(side="left", padx=5)
        search_entry.bind("<KeyRelease>", lambda e: filter_products(search_entry.get().strip().lower()))
        
        header_frame2 = tk.Frame(scrollable_frame, bg=self.current_theme["card_bg"])
        header_frame2.pack(fill="x", pady=5)
        
        tk.Label(header_frame2, text="Product Name", width=35, font=("Segoe UI", 11, "bold"),
                bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
        tk.Label(header_frame2, text="Category", width=20, font=("Segoe UI", 11, "bold"),
                bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
        tk.Label(header_frame2, text="Price (Rs)", width=15, font=("Segoe UI", 11, "bold"),
                bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
        
        separator = tk.Frame(scrollable_frame, height=2, bg=self.current_theme["accent"])
        separator.pack(fill="x", pady=5)
        
        filter_products("")
        
        def save():
            for pid, entry in self.price_entries.items():
                val = entry.get()
                if val and val.strip():
                    try:
                        database.set_price(pid, "Regular", float(val))
                    except:
                        pass
            messagebox.showinfo("Success", "✅ Prices updated successfully!")
            self.dashboard()
        
        btn_frame = tk.Frame(self.root, bg=self.current_theme["bg"])
        btn_frame.pack(pady=10)
        
        save_btn = tk.Button(btn_frame, text="💾 Save Prices", command=save,
                            bg=self.current_theme["success"], fg="#1e1e2e",
                            font=("Segoe UI", 11, "bold"), cursor="hand2", bd=0, padx=20, pady=8)
        save_btn.pack(side="left", padx=10)
        save_btn.bind("<Enter>", lambda e: save_btn.config(bg="#a6e3a1"))
        save_btn.bind("<Leave>", lambda e: save_btn.config(bg=self.current_theme["success"]))
    
    def manage_pizza_inventory_ui(self):
        self.clear()
        self.current_screen = 'manage_pizza_inventory'
        
        header_frame = tk.Frame(self.root, bg=self.current_theme["header_bg"], height=60)
        header_frame.pack(fill="x")
        
        tk.Label(header_frame, text="🍕 Manage Pizza Inventory (Size-wise)", 
                font=("Segoe UI", 18, "bold"),
                bg=self.current_theme["header_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=20, pady=15)
        
        back_btn = tk.Button(header_frame, text="◀ Back", command=self.dashboard,
                            bg=self.current_theme["button"], fg=self.current_theme["button_fg"],
                            font=("Segoe UI", 10), cursor="hand2", bd=0, padx=15, pady=5)
        back_btn.pack(side="right", padx=20)
        back_btn.bind("<Enter>", lambda e: back_btn.config(bg=self.current_theme["button_hover"]))
        back_btn.bind("<Leave>", lambda e: back_btn.config(bg=self.current_theme["button"]))
        
        canvas, scrollbar, scrollable_frame = self.create_scrollable_frame(self.root)
        canvas.pack(side="left", fill="both", expand=True, padx=20, pady=10)
        scrollbar.pack(side="right", fill="y")
        
        all_products = list(database.get_all_products())
        sizes = ["S", "M", "L", "XL"]
        
        def filter_products(search_text):
            for widget in scrollable_frame.winfo_children():
                if widget not in [header_frame2, separator, search_frame]:
                    widget.destroy()
            
            filtered_products = []
            for pid, name, cat in all_products:
                if cat in ["Pizza", "Special"]:
                    if search_text == "" or search_text in name.lower():
                        filtered_products.append((pid, name, cat))
            
            self.pizza_entries = {}
            for pid, name, cat in filtered_products:
                row = tk.Frame(scrollable_frame, bg=self.current_theme["bg"])
                row.pack(anchor="w", pady=5, fill="x")
                
                tk.Label(row, text=name, width=25, anchor="w",
                        bg=self.current_theme["bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
                tk.Label(row, text=cat, width=15, anchor="w",
                        bg=self.current_theme["bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
                
                self.pizza_entries[pid] = {'name': name, 'entries': {}}
                
                for size in sizes:
                    current_stock = database.get_stock(name, size)
                    stock_color = self.current_theme["danger"] if current_stock <= 5 else self.current_theme["warning"] if current_stock <= 10 else self.current_theme["success"]
                    
                    tk.Label(row, text=str(current_stock), width=10, fg=stock_color,
                            bg=self.current_theme["bg"], font=("Segoe UI", 10, "bold")).pack(side="left", padx=2)
                    
                    entry = tk.Entry(row, width=10, justify="center",
                                    bg=self.current_theme["entry_bg"], fg=self.current_theme["fg"],
                                    insertbackground=self.current_theme["fg"])
                    entry.insert(0, str(current_stock))
                    entry.pack(side="left", padx=2)
                    self.pizza_entries[pid]['entries'][size] = entry
        
        search_frame = tk.Frame(scrollable_frame, bg=self.current_theme["bg"])
        search_frame.pack(fill="x", pady=5)
        tk.Label(search_frame, text="🔍 Search Pizza:", font=("Segoe UI", 10),
                bg=self.current_theme["bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
        search_entry = tk.Entry(search_frame, width=30, font=("Segoe UI", 10),
                               bg=self.current_theme["entry_bg"], fg=self.current_theme["fg"],
                               insertbackground=self.current_theme["fg"])
        search_entry.pack(side="left", padx=5)
        search_entry.bind("<KeyRelease>", lambda e: filter_products(search_entry.get().strip().lower()))
        
        header_frame2 = tk.Frame(scrollable_frame, bg=self.current_theme["card_bg"])
        header_frame2.pack(fill="x", pady=5)
        
        tk.Label(header_frame2, text="Pizza Name", width=25, font=("Segoe UI", 11, "bold"),
                bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
        tk.Label(header_frame2, text="Category", width=15, font=("Segoe UI", 11, "bold"),
                bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
        
        for size in sizes:
            tk.Label(header_frame2, text=f"Stock {size}", width=10, font=("Segoe UI", 11, "bold"),
                    bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=2)
            tk.Label(header_frame2, text=f"New {size}", width=10, font=("Segoe UI", 11, "bold"),
                    bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=2)
        
        separator = tk.Frame(scrollable_frame, height=2, bg=self.current_theme["accent"])
        separator.pack(fill="x", pady=5)
        
        filter_products("")
        
        def save_all():
            updates = []
            for pid, data in self.pizza_entries.items():
                name = data['name']
                for size, entry in data['entries'].items():
                    new_qty = entry.get()
                    if new_qty and new_qty.isdigit():
                        new_qty_int = int(new_qty)
                        current_stock = database.get_stock(name, size)
                        if new_qty_int != current_stock:
                            database.set_stock(name, new_qty_int, size)
                            updates.append(f"{name} ({size}): {current_stock} → {new_qty_int}")
            
            if updates:
                messagebox.showinfo("Success", f"✅ Stock updated for {len(updates)} items!")
                self.manage_pizza_inventory_ui()
            else:
                messagebox.showinfo("Info", "No changes made to stock.")
        
        btn_frame = tk.Frame(self.root, bg=self.current_theme["bg"])
        btn_frame.pack(pady=10)
        
        save_btn = tk.Button(btn_frame, text="💾 Save All Changes", command=save_all,
                            bg=self.current_theme["success"], fg="#1e1e2e",
                            font=("Segoe UI", 11, "bold"), cursor="hand2", bd=0, padx=20, pady=8)
        save_btn.pack(side="left", padx=10)
        save_btn.bind("<Enter>", lambda e: save_btn.config(bg="#a6e3a1"))
        save_btn.bind("<Leave>", lambda e: save_btn.config(bg=self.current_theme["success"]))
    
    def manage_inventory_ui(self):
        self.clear()
        self.current_screen = 'manage_inventory'
        
        header_frame = tk.Frame(self.root, bg=self.current_theme["header_bg"], height=60)
        header_frame.pack(fill="x")
        
        tk.Label(header_frame, text="📦 Manage Regular Inventory", 
                font=("Segoe UI", 18, "bold"),
                bg=self.current_theme["header_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=20, pady=15)
        
        back_btn = tk.Button(header_frame, text="◀ Back", command=self.dashboard,
                            bg=self.current_theme["button"], fg=self.current_theme["button_fg"],
                            font=("Segoe UI", 10), cursor="hand2", bd=0, padx=15, pady=5)
        back_btn.pack(side="right", padx=20)
        back_btn.bind("<Enter>", lambda e: back_btn.config(bg=self.current_theme["button_hover"]))
        back_btn.bind("<Leave>", lambda e: back_btn.config(bg=self.current_theme["button"]))
        
        canvas, scrollbar, scrollable_frame = self.create_scrollable_frame(self.root)
        canvas.pack(side="left", fill="both", expand=True, padx=20, pady=10)
        scrollbar.pack(side="right", fill="y")
        
        regular_items, pizza_items = database.get_all_inventory()
        
        def filter_inventory(search_text):
            for widget in scrollable_frame.winfo_children():
                if widget not in [header_frame2, separator, search_frame]:
                    widget.destroy()
            
            for pid, name, cat, stock, threshold, last_updated in regular_items:
                if search_text == "" or search_text in name.lower():
                    row = tk.Frame(scrollable_frame, bg=self.current_theme["bg"])
                    row.pack(anchor="w", pady=3)
                    
                    stock_color = self.current_theme["danger"] if stock <= threshold else self.current_theme["warning"] if stock <= 20 else self.current_theme["success"]
                    
                    tk.Label(row, text=name, width=30, anchor="w",
                            bg=self.current_theme["bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
                    tk.Label(row, text=cat, width=18, anchor="w",
                            bg=self.current_theme["bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
                    tk.Label(row, text=str(stock), width=15, fg=stock_color,
                            bg=self.current_theme["bg"], font=("Segoe UI", 10, "bold")).pack(side="left", padx=10)
                    
                    new_stock_entry = tk.Entry(row, width=15, justify="center",
                                              bg=self.current_theme["entry_bg"], fg=self.current_theme["fg"],
                                              insertbackground=self.current_theme["fg"])
                    new_stock_entry.insert(0, str(stock))
                    new_stock_entry.pack(side="left", padx=10)
                    
                    def update(name=name, entry=new_stock_entry):
                        new_qty = entry.get()
                        if new_qty and new_qty.isdigit():
                            database.set_stock(name, int(new_qty))
                            messagebox.showinfo("Success", f"✅ Stock updated for {name}")
                            self.manage_inventory_ui()
                    
                    update_btn = tk.Button(row, text="Update", command=update,
                                          bg=self.current_theme["success"], fg="#1e1e2e",
                                          font=("Segoe UI", 9, "bold"), cursor="hand2", bd=0, padx=10, pady=3)
                    update_btn.pack(side="left", padx=10)
                    update_btn.bind("<Enter>", lambda e, b=update_btn: b.config(bg="#a6e3a1"))
                    update_btn.bind("<Leave>", lambda e, b=update_btn: b.config(bg=self.current_theme["success"]))
        
        search_frame = tk.Frame(scrollable_frame, bg=self.current_theme["bg"])
        search_frame.pack(fill="x", pady=5)
        tk.Label(search_frame, text="🔍 Search Product:", font=("Segoe UI", 10),
                bg=self.current_theme["bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
        search_entry = tk.Entry(search_frame, width=30, font=("Segoe UI", 10),
                               bg=self.current_theme["entry_bg"], fg=self.current_theme["fg"],
                               insertbackground=self.current_theme["fg"])
        search_entry.pack(side="left", padx=5)
        search_entry.bind("<KeyRelease>", lambda e: filter_inventory(search_entry.get().strip().lower()))
        
        header_frame2 = tk.Frame(scrollable_frame, bg=self.current_theme["card_bg"])
        header_frame2.pack(fill="x", pady=5)
        
        tk.Label(header_frame2, text="Product Name", width=30, font=("Segoe UI", 11, "bold"),
                bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
        tk.Label(header_frame2, text="Category", width=18, font=("Segoe UI", 11, "bold"),
                bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
        tk.Label(header_frame2, text="Current Stock", width=15, font=("Segoe UI", 11, "bold"),
                bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
        tk.Label(header_frame2, text="New Stock", width=15, font=("Segoe UI", 11, "bold"),
                bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
        tk.Label(header_frame2, text="Action", width=10, font=("Segoe UI", 11, "bold"),
                bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
        
        separator = tk.Frame(scrollable_frame, height=2, bg=self.current_theme["accent"])
        separator.pack(fill="x", pady=5)
        
        filter_inventory("")
    
    def bulk_stock_update_ui(self):
        self.clear()
        self.current_screen = 'bulk_stock'
        
        header_frame = tk.Frame(self.root, bg=self.current_theme["header_bg"], height=60)
        header_frame.pack(fill="x")
        
        tk.Label(header_frame, text="⚡ Bulk Stock Update", 
                font=("Segoe UI", 18, "bold"),
                bg=self.current_theme["header_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=20, pady=15)
        
        back_btn = tk.Button(header_frame, text="◀ Back", command=self.dashboard,
                            bg=self.current_theme["button"], fg=self.current_theme["button_fg"],
                            font=("Segoe UI", 10), cursor="hand2", bd=0, padx=15, pady=5)
        back_btn.pack(side="right", padx=20)
        back_btn.bind("<Enter>", lambda e: back_btn.config(bg=self.current_theme["button_hover"]))
        back_btn.bind("<Leave>", lambda e: back_btn.config(bg=self.current_theme["button"]))
        
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Regular items tab
        regular_frame = tk.Frame(notebook, bg=self.current_theme["bg"])
        notebook.add(regular_frame, text="Regular Items")
        
        canvas1, scrollbar1, scrollable_frame1 = self.create_scrollable_frame(regular_frame)
        canvas1.pack(side="left", fill="both", expand=True)
        scrollbar1.pack(side="right", fill="y")
        
        regular_items, pizza_items = database.get_all_inventory()
        
        def filter_regular(search_text):
            for widget in scrollable_frame1.winfo_children():
                if widget not in [header_reg, sep_reg, search_frame_reg]:
                    widget.destroy()
            
            self.bulk_entries = {}
            for pid, name, cat, stock, threshold, last_updated in regular_items:
                if search_text == "" or search_text in name.lower():
                    row = tk.Frame(scrollable_frame1, bg=self.current_theme["bg"])
                    row.pack(anchor="w", pady=3)
                    
                    tk.Label(row, text=name, width=35, anchor="w",
                            bg=self.current_theme["bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
                    tk.Label(row, text=cat, width=20, anchor="w",
                            bg=self.current_theme["bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
                    tk.Label(row, text=str(stock), width=15,
                            bg=self.current_theme["bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
                    
                    entry = tk.Entry(row, width=15, justify="center",
                                    bg=self.current_theme["entry_bg"], fg=self.current_theme["fg"],
                                    insertbackground=self.current_theme["fg"])
                    entry.insert(0, str(stock))
                    entry.pack(side="left", padx=10)
                    self.bulk_entries[name] = entry
        
        search_frame_reg = tk.Frame(scrollable_frame1, bg=self.current_theme["bg"])
        search_frame_reg.pack(fill="x", pady=5)
        tk.Label(search_frame_reg, text="🔍 Search Product:", font=("Segoe UI", 10),
                bg=self.current_theme["bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
        search_entry_reg = tk.Entry(search_frame_reg, width=30, font=("Segoe UI", 10),
                                   bg=self.current_theme["entry_bg"], fg=self.current_theme["fg"],
                                   insertbackground=self.current_theme["fg"])
        search_entry_reg.pack(side="left", padx=5)
        search_entry_reg.bind("<KeyRelease>", lambda e: filter_regular(search_entry_reg.get().strip().lower()))
        
        header_reg = tk.Frame(scrollable_frame1, bg=self.current_theme["card_bg"])
        header_reg.pack(fill="x", pady=5)
        tk.Label(header_reg, text="Product Name", width=35, font=("Segoe UI", 11, "bold"),
                bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
        tk.Label(header_reg, text="Category", width=20, font=("Segoe UI", 11, "bold"),
                bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
        tk.Label(header_reg, text="Current Stock", width=15, font=("Segoe UI", 11, "bold"),
                bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
        tk.Label(header_reg, text="New Stock", width=15, font=("Segoe UI", 11, "bold"),
                bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
        
        sep_reg = tk.Frame(scrollable_frame1, height=2, bg=self.current_theme["accent"])
        sep_reg.pack(fill="x", pady=5)
        
        filter_regular("")
        
        # Pizza items tab
        pizza_frame = tk.Frame(notebook, bg=self.current_theme["bg"])
        notebook.add(pizza_frame, text="Pizza Items (Size-wise)")
        
        canvas2, scrollbar2, scrollable_frame2 = self.create_scrollable_frame(pizza_frame)
        canvas2.pack(side="left", fill="both", expand=True)
        scrollbar2.pack(side="right", fill="y")
        
        all_products = list(database.get_all_products())
        
        def filter_pizza(search_text):
            for widget in scrollable_frame2.winfo_children():
                if widget not in [header_pizza, sep_pizza, search_frame_pizza]:
                    widget.destroy()
            
            self.pizza_bulk_entries = {}
            for pid, name, cat in all_products:
                if cat in ["Pizza", "Special"]:
                    if search_text == "" or search_text in name.lower():
                        row = tk.Frame(scrollable_frame2, bg=self.current_theme["bg"])
                        row.pack(anchor="w", pady=5)
                        
                        tk.Label(row, text=name, width=25, anchor="w",
                                bg=self.current_theme["bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
                        self.pizza_bulk_entries[name] = {}
                        
                        for size in ["S", "M", "L", "XL"]:
                            current_stock = database.get_stock(name, size)
                            tk.Label(row, text=str(current_stock), width=10,
                                    bg=self.current_theme["bg"], fg=self.current_theme["fg"]).pack(side="left", padx=2)
                            
                            entry = tk.Entry(row, width=10, justify="center",
                                            bg=self.current_theme["entry_bg"], fg=self.current_theme["fg"],
                                            insertbackground=self.current_theme["fg"])
                            entry.insert(0, str(current_stock))
                            entry.pack(side="left", padx=2)
                            self.pizza_bulk_entries[name][size] = entry
        
        search_frame_pizza = tk.Frame(scrollable_frame2, bg=self.current_theme["bg"])
        search_frame_pizza.pack(fill="x", pady=5)
        tk.Label(search_frame_pizza, text="🔍 Search Pizza:", font=("Segoe UI", 10),
                bg=self.current_theme["bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
        search_entry_pizza = tk.Entry(search_frame_pizza, width=30, font=("Segoe UI", 10),
                                     bg=self.current_theme["entry_bg"], fg=self.current_theme["fg"],
                                     insertbackground=self.current_theme["fg"])
        search_entry_pizza.pack(side="left", padx=5)
        search_entry_pizza.bind("<KeyRelease>", lambda e: filter_pizza(search_entry_pizza.get().strip().lower()))
        
        header_pizza = tk.Frame(scrollable_frame2, bg=self.current_theme["card_bg"])
        header_pizza.pack(fill="x", pady=5)
        tk.Label(header_pizza, text="Pizza Name", width=25, font=("Segoe UI", 11, "bold"),
                bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
        for size in ["S", "M", "L", "XL"]:
            tk.Label(header_pizza, text=f"Stock {size}", width=10, font=("Segoe UI", 11, "bold"),
                    bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=2)
            tk.Label(header_pizza, text=f"New {size}", width=10, font=("Segoe UI", 11, "bold"),
                    bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=2)
        
        sep_pizza = tk.Frame(scrollable_frame2, height=2, bg=self.current_theme["accent"])
        sep_pizza.pack(fill="x", pady=5)
        
        filter_pizza("")
        
        def save_all():
            regular_updates = []
            for name, entry in self.bulk_entries.items():
                new_qty = entry.get()
                if new_qty and new_qty.isdigit():
                    new_qty_int = int(new_qty)
                    current_stock = database.get_stock(name)
                    if new_qty_int != current_stock:
                        database.set_stock(name, new_qty_int)
                        regular_updates.append(f"{name}: {current_stock} → {new_qty_int}")
            
            pizza_updates = []
            for name, sizes in self.pizza_bulk_entries.items():
                for size, entry in sizes.items():
                    new_qty = entry.get()
                    if new_qty and new_qty.isdigit():
                        new_qty_int = int(new_qty)
                        current_stock = database.get_stock(name, size)
                        if new_qty_int != current_stock:
                            database.set_stock(name, new_qty_int, size)
                            pizza_updates.append(f"{name} ({size}): {current_stock} → {new_qty_int}")
            
            total_updates = len(regular_updates) + len(pizza_updates)
            if total_updates > 0:
                messagebox.showinfo("Success", f"✅ Stock updated for {total_updates} items!")
                self.bulk_stock_update_ui()
            else:
                messagebox.showinfo("Info", "No changes made to stock.")
        
        btn_frame = tk.Frame(self.root, bg=self.current_theme["bg"])
        btn_frame.pack(pady=10)
        
        save_btn = tk.Button(btn_frame, text="💾 Save All Changes", command=save_all,
                            bg=self.current_theme["success"], fg="#1e1e2e",
                            font=("Segoe UI", 11, "bold"), cursor="hand2", bd=0, padx=20, pady=8)
        save_btn.pack(padx=10)
        save_btn.bind("<Enter>", lambda e: save_btn.config(bg="#a6e3a1"))
        save_btn.bind("<Leave>", lambda e: save_btn.config(bg=self.current_theme["success"]))
    
    def low_stock_report_ui(self):
        self.clear()
        self.current_screen = 'low_stock'
        
        header_frame = tk.Frame(self.root, bg=self.current_theme["header_bg"], height=60)
        header_frame.pack(fill="x")
        
        tk.Label(header_frame, text="📊 Low Stock Report", 
                font=("Segoe UI", 18, "bold"),
                bg=self.current_theme["header_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=20, pady=15)
        
        back_btn = tk.Button(header_frame, text="◀ Back", command=self.dashboard,
                            bg=self.current_theme["button"], fg=self.current_theme["button_fg"],
                            font=("Segoe UI", 10), cursor="hand2", bd=0, padx=15, pady=5)
        back_btn.pack(side="right", padx=20)
        back_btn.bind("<Enter>", lambda e: back_btn.config(bg=self.current_theme["button_hover"]))
        back_btn.bind("<Leave>", lambda e: back_btn.config(bg=self.current_theme["button"]))
        
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill="both", expand=True, padx=20, pady=10)
        
        regular_low, pizza_low = database.get_low_stock_products(10)
        
        # Regular items tab
        regular_frame = tk.Frame(notebook, bg=self.current_theme["bg"])
        notebook.add(regular_frame, text="Regular Items")
        
        if not regular_low:
            tk.Label(regular_frame, text="✅ No low stock items in regular inventory!", 
                    font=("Segoe UI", 14), fg=self.current_theme["success"],
                    bg=self.current_theme["bg"]).pack(pady=50)
        else:
            canvas, scrollbar, scrollable_frame = self.create_scrollable_frame(regular_frame)
            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")
            
            header = tk.Frame(scrollable_frame, bg=self.current_theme["card_bg"])
            header.pack(fill="x", pady=5)
            tk.Label(header, text="Product Name", width=35, font=("Segoe UI", 11, "bold"),
                    bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
            tk.Label(header, text="Category", width=20, font=("Segoe UI", 11, "bold"),
                    bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
            tk.Label(header, text="Current Stock", width=15, font=("Segoe UI", 11, "bold"),
                    bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
            tk.Label(header, text="Status", width=15, font=("Segoe UI", 11, "bold"),
                    bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
            
            sep = tk.Frame(scrollable_frame, height=2, bg=self.current_theme["accent"])
            sep.pack(fill="x", pady=5)
            
            for name, cat, stock in regular_low:
                row = tk.Frame(scrollable_frame, bg=self.current_theme["bg"])
                row.pack(anchor="w", pady=3)
                
                status = "🔴 CRITICAL" if stock <= 5 else "🟠 LOW STOCK"
                status_color = self.current_theme["danger"] if stock <= 5 else self.current_theme["warning"]
                
                tk.Label(row, text=name, width=35, anchor="w",
                        bg=self.current_theme["bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
                tk.Label(row, text=cat, width=20, anchor="w",
                        bg=self.current_theme["bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
                tk.Label(row, text=str(stock), width=15, fg=self.current_theme["danger"],
                        bg=self.current_theme["bg"], font=("Segoe UI", 10, "bold")).pack(side="left", padx=10)
                tk.Label(row, text=status, width=15, fg=status_color,
                        bg=self.current_theme["bg"], font=("Segoe UI", 10, "bold")).pack(side="left", padx=10)
        
        # Pizza items tab
        pizza_frame = tk.Frame(notebook, bg=self.current_theme["bg"])
        notebook.add(pizza_frame, text="Pizza Items")
        
        if not pizza_low:
            tk.Label(pizza_frame, text="✅ No low stock items in pizza inventory!", 
                    font=("Segoe UI", 14), fg=self.current_theme["success"],
                    bg=self.current_theme["bg"]).pack(pady=50)
        else:
            canvas, scrollbar, scrollable_frame = self.create_scrollable_frame(pizza_frame)
            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")
            
            header = tk.Frame(scrollable_frame, bg=self.current_theme["card_bg"])
            header.pack(fill="x", pady=5)
            tk.Label(header, text="Pizza Name", width=25, font=("Segoe UI", 11, "bold"),
                    bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
            tk.Label(header, text="Category", width=15, font=("Segoe UI", 11, "bold"),
                    bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
            tk.Label(header, text="Size", width=8, font=("Segoe UI", 11, "bold"),
                    bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
            tk.Label(header, text="Stock", width=10, font=("Segoe UI", 11, "bold"),
                    bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
            tk.Label(header, text="Status", width=15, font=("Segoe UI", 11, "bold"),
                    bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
            
            sep = tk.Frame(scrollable_frame, height=2, bg=self.current_theme["accent"])
            sep.pack(fill="x", pady=5)
            
            for name, cat, size, stock in pizza_low:
                row = tk.Frame(scrollable_frame, bg=self.current_theme["bg"])
                row.pack(anchor="w", pady=3)
                
                status = "🔴 CRITICAL" if stock <= 3 else "🟠 LOW STOCK"
                status_color = self.current_theme["danger"] if stock <= 3 else self.current_theme["warning"]
                
                tk.Label(row, text=name, width=25, anchor="w",
                        bg=self.current_theme["bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
                tk.Label(row, text=cat, width=15, anchor="w",
                        bg=self.current_theme["bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
                tk.Label(row, text=size, width=8, anchor="w",
                        bg=self.current_theme["bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
                tk.Label(row, text=str(stock), width=10, fg=self.current_theme["danger"],
                        bg=self.current_theme["bg"], font=("Segoe UI", 10, "bold")).pack(side="left", padx=10)
                tk.Label(row, text=status, width=15, fg=status_color,
                        bg=self.current_theme["bg"], font=("Segoe UI", 10, "bold")).pack(side="left", padx=10)
    
    # ================= FIXED CREATE DEAL UI =================
    def create_deal_ui(self):
        self.clear()
        self.current_screen = 'create_deal'
        
        header_frame = tk.Frame(self.root, bg=self.current_theme["header_bg"], height=60)
        header_frame.pack(fill="x")
        
        tk.Label(header_frame, text="🎁 Create New Deal", 
                font=("Segoe UI", 18, "bold"),
                bg=self.current_theme["header_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=20, pady=15)
        
        back_btn = tk.Button(header_frame, text="◀ Back", command=self.dashboard,
                            bg=self.current_theme["button"], fg=self.current_theme["button_fg"],
                            font=("Segoe UI", 10), cursor="hand2", bd=0, padx=15, pady=5)
        back_btn.pack(side="right", padx=20)
        back_btn.bind("<Enter>", lambda e: back_btn.config(bg=self.current_theme["button_hover"]))
        back_btn.bind("<Leave>", lambda e: back_btn.config(bg=self.current_theme["button"]))
        
        info_frame = tk.Frame(self.root, bg=self.current_theme["bg"])
        info_frame.pack(pady=10)
        
        tk.Label(info_frame, text="Deal Name:", font=("Segoe UI", 11),
                bg=self.current_theme["bg"], fg=self.current_theme["fg"]).grid(row=0, column=0, pady=5, padx=5)
        name_entry = tk.Entry(info_frame, width=40, font=("Segoe UI", 11),
                             bg=self.current_theme["entry_bg"], fg=self.current_theme["fg"],
                             insertbackground=self.current_theme["fg"])
        name_entry.grid(row=0, column=1, pady=5, padx=5)
        
        tk.Label(info_frame, text="Deal Price:", font=("Segoe UI", 11),
                bg=self.current_theme["bg"], fg=self.current_theme["fg"]).grid(row=1, column=0, pady=5, padx=5)
        price_entry = tk.Entry(info_frame, width=40, font=("Segoe UI", 11),
                              bg=self.current_theme["entry_bg"], fg=self.current_theme["fg"],
                              insertbackground=self.current_theme["fg"])
        price_entry.grid(row=1, column=1, pady=5, padx=5)
        
        tk.Label(self.root, text="Select Products for Deal:", font=("Segoe UI", 12, "bold"),
                bg=self.current_theme["bg"], fg=self.current_theme["fg"]).pack(pady=5)
        
        # Search frame
        search_frame = tk.Frame(self.root, bg=self.current_theme["bg"])
        search_frame.pack(fill="x", pady=5, padx=20)
        
        tk.Label(search_frame, text="🔍 Search Product:", font=("Segoe UI", 10),
                bg=self.current_theme["bg"], fg=self.current_theme["fg"]).pack(side="left", padx=5)
        search_entry = tk.Entry(search_frame, width=30, font=("Segoe UI", 10),
                               bg=self.current_theme["entry_bg"], fg=self.current_theme["fg"],
                               insertbackground=self.current_theme["fg"])
        search_entry.pack(side="left", padx=5)
        
        # Canvas for scrollable products
        canvas, scrollbar, scrollable_frame = self.create_scrollable_frame(self.root)
        canvas.pack(side="left", fill="both", expand=True, padx=20, pady=10)
        scrollbar.pack(side="right", fill="y")
        
        # Header
        header_frame2 = tk.Frame(scrollable_frame, bg=self.current_theme["card_bg"])
        header_frame2.pack(fill="x", pady=5)
        tk.Label(header_frame2, text="Select", width=8, font=("Segoe UI", 11, "bold"),
                bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=5)
        tk.Label(header_frame2, text="Product Name", width=30, anchor="w", font=("Segoe UI", 11, "bold"),
                bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=5)
        tk.Label(header_frame2, text="Category", width=15, anchor="w", font=("Segoe UI", 11, "bold"),
                bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=5)
        tk.Label(header_frame2, text="Quantity", width=10, font=("Segoe UI", 11, "bold"),
                bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=5)
        
        separator = tk.Frame(scrollable_frame, height=2, bg=self.current_theme["accent"])
        separator.pack(fill="x", pady=5)
        
        # Store all products and selected items
        all_products = list(database.get_all_products())
        
        # Dictionary to store selected items persistently
        selected_items = {}  # pid -> {'name': name, 'cat': cat, 'qty': qty}
        
        def refresh_display(search_text=""):
            """Refresh the display based on search text, preserving selections"""
            # Clear existing product rows (keep header and separator)
            for widget in scrollable_frame.winfo_children():
                if widget not in [header_frame2, separator]:
                    widget.destroy()
            
            # Filter products based on search text
            filtered_products = []
            for pid, name, cat in all_products:
                if search_text == "" or search_text in name.lower():
                    filtered_products.append((pid, name, cat))
            
            # Display filtered products
            for pid, name, cat in filtered_products:
                row = tk.Frame(scrollable_frame, bg=self.current_theme["bg"])
                row.pack(anchor="w", pady=2)
                
                # Check if this product was previously selected
                was_selected = pid in selected_items
                var = tk.IntVar(value=1 if was_selected else 0)
                
                # Get saved quantity or default to 1
                default_qty = selected_items[pid]['qty'] if was_selected else "1"
                
                # Checkbutton
                chk = tk.Checkbutton(row, variable=var, bg=self.current_theme["bg"],
                                    selectcolor=self.current_theme["card_bg"],
                                    activebackground=self.current_theme["bg"])
                chk.pack(side="left", padx=5)
                
                # Product name label
                tk.Label(row, text=name, width=30, anchor="w",
                        bg=self.current_theme["bg"], fg=self.current_theme["fg"]).pack(side="left", padx=5)
                
                # Category label
                tk.Label(row, text=cat, width=15, anchor="w",
                        bg=self.current_theme["bg"], fg=self.current_theme["fg"]).pack(side="left", padx=5)
                
                # Quantity entry
                qty_entry = tk.Entry(row, width=8, justify="center",
                                    bg=self.current_theme["entry_bg"], fg=self.current_theme["fg"],
                                    insertbackground=self.current_theme["fg"])
                qty_entry.insert(0, default_qty)
                qty_entry.pack(side="left", padx=5)
                
                # Function to update selection when checkbox changes
                def on_check_change(p=pid, n=name, c=cat, v=var, q=qty_entry):
                    if v.get():
                        # Product selected - add to selected_items
                        qty_val = q.get()
                        qty_val = int(qty_val) if qty_val and qty_val.isdigit() else 1
                        selected_items[p] = {'name': n, 'cat': c, 'qty': str(qty_val)}
                    else:
                        # Product deselected - remove from selected_items
                        if p in selected_items:
                            del selected_items[p]
                
                # Function to update quantity when changed
                def on_qty_change(p=pid, n=name, c=cat, v=var, q=qty_entry):
                    if v.get():  # Only update if selected
                        qty_val = q.get()
                        qty_val = int(qty_val) if qty_val and qty_val.isdigit() else 1
                        selected_items[p] = {'name': n, 'cat': c, 'qty': str(qty_val)}
                
                # Bind events
                var.trace_add('write', lambda *args, p=pid, n=name, c=cat, v=var, q=qty_entry: on_check_change(p, n, c, v, q))
                qty_entry.bind("<KeyRelease>", lambda e, p=pid, n=name, c=cat, v=var, q=qty_entry: on_qty_change(p, n, c, v, q))
                
                # If previously selected, ensure the quantity entry shows saved value
                if was_selected:
                    qty_entry.delete(0, tk.END)
                    qty_entry.insert(0, selected_items[pid]['qty'])
        
        # Bind search to refresh function
        search_entry.bind("<KeyRelease>", lambda e: refresh_display(search_entry.get().strip().lower()))
        
        # Initial display
        refresh_display("")
        
        def save():
            deal_name = name_entry.get().strip()
            deal_price = price_entry.get().strip()
            
            if not deal_name or not deal_price:
                messagebox.showerror("Error", "Deal name and price required")
                return
            
            if not selected_items:
                messagebox.showwarning("Warning", "No products selected for the deal!")
                return
            
            try:
                deal_id = database.create_deal(deal_name, float(deal_price))
                added = 0
                for pid, data in selected_items.items():
                    qty = int(data['qty']) if data['qty'].isdigit() else 1
                    database.add_deal_item(deal_id, data['name'], qty)
                    added += 1
                
                messagebox.showinfo("Success", f"✅ Deal '{deal_name}' created with {added} items!")
                self.dashboard()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to create deal: {str(e)}")
        
        btn_frame = tk.Frame(self.root, bg=self.current_theme["bg"])
        btn_frame.pack(pady=10)
        
        save_btn = tk.Button(btn_frame, text="💾 Save Deal", command=save,
                            bg=self.current_theme["success"], fg="#1e1e2e",
                            font=("Segoe UI", 11, "bold"), cursor="hand2", bd=0, padx=20, pady=8)
        save_btn.pack(side="left", padx=10)
        save_btn.bind("<Enter>", lambda e: save_btn.config(bg="#a6e3a1"))
        save_btn.bind("<Leave>", lambda e: save_btn.config(bg=self.current_theme["success"]))
    
    def manage_deals_ui(self):
        self.clear()
        self.current_screen = 'manage_deals'
        
        header_frame = tk.Frame(self.root, bg=self.current_theme["header_bg"], height=60)
        header_frame.pack(fill="x")
        
        tk.Label(header_frame, text="🗑 Manage Deals", 
                font=("Segoe UI", 18, "bold"),
                bg=self.current_theme["header_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=20, pady=15)
        
        back_btn = tk.Button(header_frame, text="◀ Back", command=self.dashboard,
                            bg=self.current_theme["button"], fg=self.current_theme["button_fg"],
                            font=("Segoe UI", 10), cursor="hand2", bd=0, padx=15, pady=5)
        back_btn.pack(side="right", padx=20)
        back_btn.bind("<Enter>", lambda e: back_btn.config(bg=self.current_theme["button_hover"]))
        back_btn.bind("<Leave>", lambda e: back_btn.config(bg=self.current_theme["button"]))
        
        canvas, scrollbar, scrollable_frame = self.create_scrollable_frame(self.root)
        canvas.pack(side="left", fill="both", expand=True, padx=20, pady=10)
        scrollbar.pack(side="right", fill="y")
        
        all_deals = list(database.get_all_deals())
        
        def filter_deals(search_text):
            for widget in scrollable_frame.winfo_children():
                if widget not in [header_frame2, separator, search_frame]:
                    widget.destroy()
            
            for deal_id, name, price in all_deals:
                if search_text == "" or search_text in name.lower():
                    deal_items = self.get_deal_items(deal_id)
                    items_text = ", ".join([f"{qty}x {item}" for item, qty in deal_items])
                    if len(items_text) > 30:
                        items_text = items_text[:27] + "..."
                    
                    row = tk.Frame(scrollable_frame, bg=self.current_theme["bg"])
                    row.pack(anchor="w", pady=5, fill="x")
                    
                    tk.Label(row, text=name, width=30, anchor="w",
                            bg=self.current_theme["bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
                    tk.Label(row, text=f"Rs {price}", width=15, anchor="w",
                            bg=self.current_theme["bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
                    tk.Label(row, text=items_text, width=25, anchor="w", fg=self.current_theme["warning"],
                            bg=self.current_theme["bg"]).pack(side="left", padx=10)
                    
                    del_btn = tk.Button(row, text="🗑 Delete", 
                                       command=lambda d_id=deal_id, d_name=name: self.confirm_delete_deal(d_id, d_name),
                                       bg=self.current_theme["danger"], fg="#1e1e2e",
                                       font=("Segoe UI", 9, "bold"), cursor="hand2", bd=0, padx=10, pady=3)
                    del_btn.pack(side="left", padx=5)
                    del_btn.bind("<Enter>", lambda e, b=del_btn: b.config(bg="#f38ba8"))
                    del_btn.bind("<Leave>", lambda e, b=del_btn: b.config(bg=self.current_theme["danger"]))
                    
                    view_btn = tk.Button(row, text="📋 View", 
                                        command=lambda d_id=deal_id, d_name=name: self.view_deal_items(d_id, d_name),
                                        bg=self.current_theme["button"], fg=self.current_theme["button_fg"],
                                        font=("Segoe UI", 9, "bold"), cursor="hand2", bd=0, padx=10, pady=3)
                    view_btn.pack(side="left", padx=5)
                    view_btn.bind("<Enter>", lambda e, b=view_btn: b.config(bg=self.current_theme["button_hover"]))
                    view_btn.bind("<Leave>", lambda e, b=view_btn: b.config(bg=self.current_theme["button"]))
        
        search_frame = tk.Frame(scrollable_frame, bg=self.current_theme["bg"])
        search_frame.pack(fill="x", pady=5)
        tk.Label(search_frame, text="🔍 Search Deal:", font=("Segoe UI", 10),
                bg=self.current_theme["bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
        search_entry = tk.Entry(search_frame, width=30, font=("Segoe UI", 10),
                               bg=self.current_theme["entry_bg"], fg=self.current_theme["fg"],
                               insertbackground=self.current_theme["fg"])
        search_entry.pack(side="left", padx=5)
        search_entry.bind("<KeyRelease>", lambda e: filter_deals(search_entry.get().strip().lower()))
        
        header_frame2 = tk.Frame(scrollable_frame, bg=self.current_theme["card_bg"])
        header_frame2.pack(fill="x", pady=5)
        tk.Label(header_frame2, text="Deal Name", width=30, font=("Segoe UI", 11, "bold"),
                bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
        tk.Label(header_frame2, text="Price (Rs)", width=15, font=("Segoe UI", 11, "bold"),
                bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
        tk.Label(header_frame2, text="Items in Deal", width=25, font=("Segoe UI", 11, "bold"),
                bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
        tk.Label(header_frame2, text="Action", width=15, font=("Segoe UI", 11, "bold"),
                bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
        
        separator = tk.Frame(scrollable_frame, height=2, bg=self.current_theme["accent"])
        separator.pack(fill="x", pady=5)
        
        filter_deals("")
    
    def get_deal_items(self, deal_id):
        items = []
        with database.get_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT product_name, qty FROM deal_items WHERE deal_id=?", (deal_id,))
            for row in cur.fetchall():
                items.append((row[0], row[1]))
        return items
    
    def view_deal_items(self, deal_id, deal_name):
        items = self.get_deal_items(deal_id)
        
        view_win = tk.Toplevel(self.root)
        view_win.title(f"Deal Items: {deal_name}")
        view_win.geometry("400x350")
        view_win.configure(bg=self.current_theme["bg"])
        view_win.transient(self.root)
        view_win.grab_set()
        
        tk.Label(view_win, text=f"📋 {deal_name}", font=("Segoe UI", 14, "bold"),
                bg=self.current_theme["bg"], fg=self.current_theme["accent"]).pack(pady=10)
        
        items_frame = tk.Frame(view_win, bg=self.current_theme["card_bg"])
        items_frame.pack(pady=10, padx=20, fill="both", expand=True)
        
        for item_name, qty in items:
            tk.Label(items_frame, text=f"• {qty}x {item_name}", font=("Segoe UI", 10), 
                    anchor="w", bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(fill="x", pady=3, padx=10)
        
        close_btn = tk.Button(view_win, text="Close", command=view_win.destroy,
                             bg=self.current_theme["button"], fg=self.current_theme["button_fg"],
                             font=("Segoe UI", 10), cursor="hand2", bd=0, padx=15, pady=5)
        close_btn.pack(pady=10)
        close_btn.bind("<Enter>", lambda e: close_btn.config(bg=self.current_theme["button_hover"]))
        close_btn.bind("<Leave>", lambda e: close_btn.config(bg=self.current_theme["button"]))
    
    def confirm_delete_deal(self, deal_id, deal_name):
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete deal '{deal_name}'?\n\nThis action cannot be undone!"):
            with database.get_connection() as conn:
                conn.execute("DELETE FROM deal_items WHERE deal_id=?", (deal_id,))
                conn.execute("DELETE FROM deals WHERE id=?", (deal_id,))
            
            messagebox.showinfo("Success", f"✅ Deal '{deal_name}' deleted successfully!")
            self.manage_deals_ui()
    
    def delete_product_ui(self):
        self.clear()
        self.current_screen = 'delete_product'
        
        header_frame = tk.Frame(self.root, bg=self.current_theme["header_bg"], height=60)
        header_frame.pack(fill="x")
        
        tk.Label(header_frame, text="🗑 Delete Products", 
                font=("Segoe UI", 18, "bold"),
                bg=self.current_theme["header_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=20, pady=15)
        
        back_btn = tk.Button(header_frame, text="◀ Back", command=self.dashboard,
                            bg=self.current_theme["button"], fg=self.current_theme["button_fg"],
                            font=("Segoe UI", 10), cursor="hand2", bd=0, padx=15, pady=5)
        back_btn.pack(side="right", padx=20)
        back_btn.bind("<Enter>", lambda e: back_btn.config(bg=self.current_theme["button_hover"]))
        back_btn.bind("<Leave>", lambda e: back_btn.config(bg=self.current_theme["button"]))
        
        canvas, scrollbar, scrollable_frame = self.create_scrollable_frame(self.root)
        canvas.pack(side="left", fill="both", expand=True, padx=20, pady=10)
        scrollbar.pack(side="right", fill="y")
        
        all_products = list(database.get_all_products())
        
        def filter_products(search_text):
            for widget in scrollable_frame.winfo_children():
                if widget not in [search_frame, header_frame2, separator]:
                    widget.destroy()
            
            for pid, name, cat in all_products:
                if search_text == "" or search_text in name.lower():
                    row = tk.Frame(scrollable_frame, bg=self.current_theme["bg"])
                    row.pack(anchor="w", pady=3)
                    
                    tk.Label(row, text=name, width=35, anchor="w",
                            bg=self.current_theme["bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
                    tk.Label(row, text=cat, width=20, anchor="w",
                            bg=self.current_theme["bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
                    
                    del_btn = tk.Button(row, text="🗑 Delete", 
                                       command=lambda n=name: self.confirm_delete(n),
                                       bg=self.current_theme["danger"], fg="#1e1e2e",
                                       font=("Segoe UI", 9, "bold"), cursor="hand2", bd=0, padx=10, pady=3)
                    del_btn.pack(side="left", padx=10)
                    del_btn.bind("<Enter>", lambda e, b=del_btn: b.config(bg="#f38ba8"))
                    del_btn.bind("<Leave>", lambda e, b=del_btn: b.config(bg=self.current_theme["danger"]))
        
        search_frame = tk.Frame(scrollable_frame, bg=self.current_theme["bg"])
        search_frame.pack(fill="x", pady=5)
        tk.Label(search_frame, text="🔍 Search Product:", font=("Segoe UI", 10),
                bg=self.current_theme["bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
        search_entry = tk.Entry(search_frame, width=30, font=("Segoe UI", 10),
                               bg=self.current_theme["entry_bg"], fg=self.current_theme["fg"],
                               insertbackground=self.current_theme["fg"])
        search_entry.pack(side="left", padx=5)
        search_entry.bind("<KeyRelease>", lambda e: filter_products(search_entry.get().strip().lower()))
        
        header_frame2 = tk.Frame(scrollable_frame, bg=self.current_theme["card_bg"])
        header_frame2.pack(fill="x", pady=5)
        tk.Label(header_frame2, text="Product Name", width=35, font=("Segoe UI", 11, "bold"),
                bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
        tk.Label(header_frame2, text="Category", width=20, font=("Segoe UI", 11, "bold"),
                bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
        tk.Label(header_frame2, text="Action", width=12, font=("Segoe UI", 11, "bold"),
                bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
        
        separator = tk.Frame(scrollable_frame, height=2, bg=self.current_theme["accent"])
        separator.pack(fill="x", pady=5)
        
        filter_products("")
    
    def confirm_delete(self, product_name):
        with database.get_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*) FROM deal_items WHERE product_name=?", (product_name,))
            count = cur.fetchone()[0]
            
            if count > 0:
                if not messagebox.askyesno("Warning", f"⚠️ Product '{product_name}' is used in {count} deal(s).\nDeleting it will affect those deals.\n\nStill want to delete?"):
                    return
        
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete '{product_name}'?\n\nThis action cannot be undone!"):
            database.delete_product(product_name)
            messagebox.showinfo("Success", f"✅ '{product_name}' has been deleted successfully!")
            self.delete_product_ui()
    
    def order_history(self):
        self.clear()
        self.current_screen = 'order_history'
        
        header_frame = tk.Frame(self.root, bg=self.current_theme["header_bg"], height=60)
        header_frame.pack(fill="x")
        
        tk.Label(header_frame, text="📜 Order History", 
                font=("Segoe UI", 18, "bold"),
                bg=self.current_theme["header_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=20, pady=15)
        
        back_btn = tk.Button(header_frame, text="◀ Back", command=self.dashboard,
                            bg=self.current_theme["button"], fg=self.current_theme["button_fg"],
                            font=("Segoe UI", 10), cursor="hand2", bd=0, padx=15, pady=5)
        back_btn.pack(side="right", padx=20)
        back_btn.bind("<Enter>", lambda e: back_btn.config(bg=self.current_theme["button_hover"]))
        back_btn.bind("<Leave>", lambda e: back_btn.config(bg=self.current_theme["button"]))
        
        frame = tk.Frame(self.root, bg=self.current_theme["bg"])
        frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        scrollbar = tk.Scrollbar(frame, bg=self.current_theme["bg"])
        scrollbar.pack(side="right", fill="y")
        
        listbox = tk.Listbox(frame, font=("Segoe UI", 11), yscrollcommand=scrollbar.set, height=20,
                            bg=self.current_theme["card_bg"], fg=self.current_theme["fg"],
                            selectbackground=self.current_theme["accent"])
        listbox.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=listbox.yview)
        
        with database.get_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT id, total, created_at FROM orders ORDER BY id DESC")
            for r in cur.fetchall():
                listbox.insert("end", f"Order #{r[0]} | Rs {r[1]} | {r[2]}")
        
        def view_order_details():
            selection = listbox.curselection()
            if selection:
                order_text = listbox.get(selection[0])
                order_id = order_text.split("|")[0].split("#")[1].strip()
                
                detail_win = tk.Toplevel(self.root)
                detail_win.title(f"Order #{order_id} Details")
                detail_win.geometry("550x450")
                detail_win.configure(bg=self.current_theme["bg"])
                detail_win.transient(self.root)
                detail_win.grab_set()
                
                tk.Label(detail_win, text=f"📋 Order #{order_id}", font=("Segoe UI", 16, "bold"),
                        bg=self.current_theme["bg"], fg=self.current_theme["accent"]).pack(pady=10)
                
                items_frame = tk.Frame(detail_win, bg=self.current_theme["card_bg"])
                items_frame.pack(pady=10, padx=20, fill="both", expand=True)
                
                items_canvas = tk.Canvas(items_frame, bg=self.current_theme["card_bg"], highlightthickness=0)
                items_scrollbar = tk.Scrollbar(items_frame, orient="vertical", command=items_canvas.yview)
                items_scrollable = tk.Frame(items_canvas, bg=self.current_theme["card_bg"])
                
                items_scrollable.bind("<Configure>", lambda e: items_canvas.configure(scrollregion=items_canvas.bbox("all")))
                items_canvas.create_window((0, 0), window=items_scrollable, anchor="nw")
                items_canvas.configure(yscrollcommand=items_scrollbar.set)
                
                items_canvas.pack(side="left", fill="both", expand=True)
                items_scrollbar.pack(side="right", fill="y")
                
                with database.get_connection() as conn:
                    cur = conn.cursor()
                    cur.execute("SELECT item_name, price, quantity FROM order_items WHERE order_id=?", (order_id,))
                    items = cur.fetchall()
                    
                    total = 0
                    for name, price, qty in items:
                        row_frame = tk.Frame(items_scrollable, bg=self.current_theme["card_bg"])
                        row_frame.pack(fill="x", pady=5, padx=10)
                        tk.Label(row_frame, text=f"{qty}x", width=5, anchor="w",
                                bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left")
                        tk.Label(row_frame, text=name, width=35, anchor="w",
                                bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=10)
                        tk.Label(row_frame, text=f"Rs {price}", width=12, anchor="e",
                                bg=self.current_theme["card_bg"], fg=self.current_theme["fg"]).pack(side="right")
                        total += price
                    
                    total_frame = tk.Frame(items_scrollable, bg=self.current_theme["accent"])
                    total_frame.pack(fill="x", pady=10)
                    tk.Label(total_frame, text=f"TOTAL: Rs {total}", font=("Segoe UI", 14, "bold"),
                            bg=self.current_theme["accent"], fg="#1e1e2e").pack(pady=5)
                
                close_btn = tk.Button(detail_win, text="Close", command=detail_win.destroy,
                                     bg=self.current_theme["button"], fg=self.current_theme["button_fg"],
                                     font=("Segoe UI", 10), cursor="hand2", bd=0, padx=15, pady=5)
                close_btn.pack(pady=10)
                close_btn.bind("<Enter>", lambda e: close_btn.config(bg=self.current_theme["button_hover"]))
                close_btn.bind("<Leave>", lambda e: close_btn.config(bg=self.current_theme["button"]))
        
        btn_frame = tk.Frame(self.root, bg=self.current_theme["bg"])
        btn_frame.pack(pady=10)
        
        view_btn = tk.Button(btn_frame, text="📋 View Details", command=view_order_details,
                            bg=self.current_theme["button"], fg=self.current_theme["button_fg"],
                            font=("Segoe UI", 10), cursor="hand2", bd=0, padx=15, pady=5)
        view_btn.pack(side="left", padx=5)
        view_btn.bind("<Enter>", lambda e: view_btn.config(bg=self.current_theme["button_hover"]))
        view_btn.bind("<Leave>", lambda e: view_btn.config(bg=self.current_theme["button"]))
    
    def daily_report(self):
        self.clear()
        self.current_screen = 'daily_report'
        
        header_frame = tk.Frame(self.root, bg=self.current_theme["header_bg"], height=60)
        header_frame.pack(fill="x")
        
        tk.Label(header_frame, text="📊 Daily Report", 
                font=("Segoe UI", 18, "bold"),
                bg=self.current_theme["header_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=20, pady=15)
        
        back_btn = tk.Button(header_frame, text="◀ Back", command=self.dashboard,
                            bg=self.current_theme["button"], fg=self.current_theme["button_fg"],
                            font=("Segoe UI", 10), cursor="hand2", bd=0, padx=15, pady=5)
        back_btn.pack(side="right", padx=20)
        back_btn.bind("<Enter>", lambda e: back_btn.config(bg=self.current_theme["button_hover"]))
        back_btn.bind("<Leave>", lambda e: back_btn.config(bg=self.current_theme["button"]))
        
        canvas, scrollbar, scrollable_frame = self.create_scrollable_frame(self.root)
        canvas.pack(side="left", fill="both", expand=True, padx=20, pady=10)
        scrollbar.pack(side="right", fill="y")
        
        text_widget = tk.Text(scrollable_frame, font=("Courier", 11), wrap="word",
                             bg=self.current_theme["card_bg"], fg=self.current_theme["fg"])
        text_widget.pack(side="left", fill="both", expand=True)
        
        with database.get_connection() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT DATE(created_at), COUNT(*), SUM(total), ROUND(AVG(total), 2)
                FROM orders
                GROUP BY DATE(created_at)
                ORDER BY DATE(created_at) DESC
            """)
            
            text_widget.insert("end", "📊 Daily Sales Report\n" + "="*50 + "\n\n")
            for d, c, s, avg in cur.fetchall():
                text_widget.insert("end", f"📅 Date: {d}\n")
                text_widget.insert("end", f"📝 Orders: {c}\n")
                text_widget.insert("end", f"💰 Total Sales: Rs {s if s else 0}\n")
                text_widget.insert("end", f"📊 Average Order: Rs {avg if avg else 0}\n")
                text_widget.insert("end", "-"*50 + "\n\n")
        
        text_widget.config(state="disabled")
    
    def monthly_report(self):
        self.clear()
        self.current_screen = 'monthly_report'
        
        header_frame = tk.Frame(self.root, bg=self.current_theme["header_bg"], height=60)
        header_frame.pack(fill="x")
        
        tk.Label(header_frame, text="📊 Monthly Report", 
                font=("Segoe UI", 18, "bold"),
                bg=self.current_theme["header_bg"], fg=self.current_theme["fg"]).pack(side="left", padx=20, pady=15)
        
        back_btn = tk.Button(header_frame, text="◀ Back", command=self.dashboard,
                            bg=self.current_theme["button"], fg=self.current_theme["button_fg"],
                            font=("Segoe UI", 10), cursor="hand2", bd=0, padx=15, pady=5)
        back_btn.pack(side="right", padx=20)
        back_btn.bind("<Enter>", lambda e: back_btn.config(bg=self.current_theme["button_hover"]))
        back_btn.bind("<Leave>", lambda e: back_btn.config(bg=self.current_theme["button"]))
        
        canvas, scrollbar, scrollable_frame = self.create_scrollable_frame(self.root)
        canvas.pack(side="left", fill="both", expand=True, padx=20, pady=10)
        scrollbar.pack(side="right", fill="y")
        
        text_widget = tk.Text(scrollable_frame, font=("Courier", 11), wrap="word",
                             bg=self.current_theme["card_bg"], fg=self.current_theme["fg"])
        text_widget.pack(side="left", fill="both", expand=True)
        
        with database.get_connection() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT strftime('%Y-%m', created_at),
                       COUNT(*), SUM(total), ROUND(AVG(total), 2),
                       MIN(total), MAX(total)
                FROM orders
                GROUP BY strftime('%Y-%m', created_at)
                ORDER BY 1 DESC
            """)
            
            text_widget.insert("end", "📊 Monthly Sales Report\n" + "="*50 + "\n\n")
            for m, c, s, avg, min_amt, max_amt in cur.fetchall():
                text_widget.insert("end", f"📆 Month: {m}\n")
                text_widget.insert("end", f"📝 Orders: {c}\n")
                text_widget.insert("end", f"💰 Total Sales: Rs {s if s else 0}\n")
                text_widget.insert("end", f"📊 Average Order: Rs {avg if avg else 0}\n")
                text_widget.insert("end", f"⬇️ Minimum: Rs {min_amt if min_amt else 0}\n")
                text_widget.insert("end", f"⬆️ Maximum: Rs {max_amt if max_amt else 0}\n")
                text_widget.insert("end", "-"*50 + "\n\n")
        
        text_widget.config(state="disabled")

if __name__ == "__main__":
    root = tk.Tk()
    app = AdminPanel(root)
    root.mainloop()