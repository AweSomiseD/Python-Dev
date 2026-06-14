import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
import subprocess
import sys
import database
from datetime import datetime
import winsound
import os

BG_COLOR = "#0f1c2e"
PANEL_COLOR = "#081424"
BTN_COLOR = "#1f3b5b"
BTN_MENU = "#2a4f77"
HOVER_COLOR = "#3b6ea5"

class CustomerInfoDialog:
    """Dialog to get customer information before printing receipt"""
    def __init__(self, parent):
        self.parent = parent
        self.result = None
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Customer Information")
        self.dialog.geometry("500x500")
        self.dialog.configure(bg="#f0f0f0")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Make dialog resizable
        self.dialog.resizable(True, True)
        
        # Center the dialog
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - 250
        y = (self.dialog.winfo_screenheight() // 2) - 250
        self.dialog.geometry(f"+{x}+{y}")
        
        self.create_widgets()
    
    def create_widgets(self):
        # Title
        tk.Label(self.dialog, text="🧾 Customer Information", 
                font=("Segoe UI", 16, "bold"),
                bg="#f0f0f0", fg="#2c3e50").pack(pady=15)
        
        # Main frame with scrollbar
        main_frame = tk.Frame(self.dialog, bg="#f0f0f0")
        main_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        canvas = tk.Canvas(main_frame, bg="#f0f0f0", highlightthickness=0)
        scrollbar = tk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="#f0f0f0")
        
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Customer Name
        tk.Label(scrollable_frame, text="Customer Name:", font=("Segoe UI", 11),
                bg="#f0f0f0", fg="#2c3e50").pack(anchor="w", pady=(10,5))
        self.name_entry = tk.Entry(scrollable_frame, font=("Segoe UI", 11), width=40,
                                   bg="white", fg="#333")
        self.name_entry.pack(fill="x", pady=(0,10))
        self.name_entry.insert(0, "Walk-in Customer")
        
        # Phone Number
        tk.Label(scrollable_frame, text="Phone Number:", font=("Segoe UI", 11),
                bg="#f0f0f0", fg="#2c3e50").pack(anchor="w", pady=(10,5))
        self.phone_entry = tk.Entry(scrollable_frame, font=("Segoe UI", 11), width=40,
                                    bg="white", fg="#333")
        self.phone_entry.pack(fill="x", pady=(0,10))
        
        # Address
        tk.Label(scrollable_frame, text="Delivery Address:", font=("Segoe UI", 11),
                bg="#f0f0f0", fg="#2c3e50").pack(anchor="w", pady=(10,5))
        self.address_entry = tk.Text(scrollable_frame, font=("Segoe UI", 10), 
                                     height=3, width=40, bg="white", fg="#333")
        self.address_entry.pack(fill="x", pady=(0,10))
        
        # Receipt Copies (Number input instead of radio buttons)
        tk.Label(scrollable_frame, text="Number of Receipt Copies:", font=("Segoe UI", 11),
                bg="#f0f0f0", fg="#2c3e50").pack(anchor="w", pady=(10,5))
        
        copies_frame = tk.Frame(scrollable_frame, bg="#f0f0f0")
        copies_frame.pack(fill="x", pady=5)
        
        self.copies_var = tk.IntVar(value=1)
        self.copies_entry = tk.Entry(copies_frame, font=("Segoe UI", 11), width=10,
                                     bg="white", fg="#333", textvariable=self.copies_var)
        self.copies_entry.pack(side="left", padx=5)
        
        tk.Label(copies_frame, text="(1 to 5 copies)", font=("Segoe UI", 9),
                bg="#f0f0f0", fg="#7f8c8d").pack(side="left", padx=5)
        
        # Buttons
        btn_frame = tk.Frame(scrollable_frame, bg="#f0f0f0")
        btn_frame.pack(pady=20)
        
        tk.Button(btn_frame, text="✓ Print Receipt", command=self.on_ok,
                 bg="#27ae60", fg="white", font=("Segoe UI", 11, "bold"),
                 padx=25, pady=10, cursor="hand2").pack(side="left", padx=10)
        
        tk.Button(btn_frame, text="✗ Cancel", command=self.on_cancel,
                 bg="#e74c3c", fg="white", font=("Segoe UI", 11, "bold"),
                 padx=25, pady=10, cursor="hand2").pack(side="left", padx=10)
        
        self.dialog.bind("<Return>", lambda e: self.on_ok())
        self.dialog.bind("<Escape>", lambda e: self.on_cancel())
    
    def on_ok(self):
        copies = self.copies_var.get()
        if copies < 1 or copies > 5:
            messagebox.showerror("Error", "Please enter number of copies between 1 and 5")
            return
        
        self.result = {
            'name': self.name_entry.get().strip(),
            'phone': self.phone_entry.get().strip(),
            'address': self.address_entry.get("1.0", tk.END).strip(),
            'copies': copies
        }
        if not self.result['name']:
            self.result['name'] = "Walk-in Customer"
        self.dialog.destroy()
    
    def on_cancel(self):
        self.result = None
        self.dialog.destroy()
    
    def get_result(self):
        self.dialog.wait_window()
        return self.result


class ReceiptPreviewDialog:
    """Show receipt preview window (manual close only)"""
    def __init__(self, parent, receipt_text, order_id, total, copies=1, printer_success=False):
        self.parent = parent
        self.receipt_text = receipt_text
        self.order_id = order_id
        self.total = total
        self.copies = copies
        self.printer_success = printer_success
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(f"Receipt Preview - Order #{order_id}")
        self.dialog.geometry("550x650")
        self.dialog.configure(bg="#f0f0f0")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Make dialog resizable
        self.dialog.resizable(True, True)
        
        # Center the dialog and bring to front
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - 275
        y = (self.dialog.winfo_screenheight() // 2) - 325
        self.dialog.geometry(f"+{x}+{y}")
        self.dialog.lift()
        self.dialog.focus_force()
        
        self.create_widgets()
    
    def create_widgets(self):
        # Header based on printer status
        if self.printer_success:
            header_color = "#27ae60"
            header_text = f"✅ Receipt Printed Successfully! ({self.copies} copy/copies)"
        else:
            header_color = "#e74c3c"
            header_text = "⚠️ Printer Not Connected - Receipt Saved Locally"
        
        header_frame = tk.Frame(self.dialog, bg=header_color, height=60)
        header_frame.pack(fill="x")
        
        tk.Label(header_frame, text=header_text, 
                font=("Segoe UI", 12, "bold"),
                bg=header_color, fg="white").pack(pady=15)
        
        # Receipt display area with scroll
        receipt_frame = tk.Frame(self.dialog, bg="white", relief="solid", bd=1)
        receipt_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Scrollbar for receipt
        receipt_scrollbar = tk.Scrollbar(receipt_frame)
        receipt_scrollbar.pack(side="right", fill="y")
        
        self.receipt_text_widget = tk.Text(receipt_frame, font=("Courier New", 10), 
                                           wrap="word", yscrollcommand=receipt_scrollbar.set,
                                           bg="white", fg="#333")
        self.receipt_text_widget.pack(side="left", fill="both", expand=True)
        receipt_scrollbar.config(command=self.receipt_text_widget.yview)
        
        # Insert receipt text
        self.receipt_text_widget.insert("1.0", self.receipt_text)
        self.receipt_text_widget.config(state="disabled")
        
        # Close button only (no print button, no auto-close timer)
        btn_frame = tk.Frame(self.dialog, bg="#f0f0f0")
        btn_frame.pack(pady=15)
        
        tk.Button(btn_frame, text="✓ Close", command=self.close,
                 bg="#3498db", fg="white", font=("Segoe UI", 11, "bold"),
                 padx=30, pady=8, cursor="hand2").pack()
        
        self.dialog.bind("<Escape>", lambda e: self.close())
    
    def close(self):
        self.dialog.destroy()


class POS:
    def __init__(self, root):
        self.root = root
        self.root.title("Perfect Bites POS")
        self.root.state("zoomed")
        self.root.configure(bg=BG_COLOR)
        
        self.order_items = []  # List of (item_name, price, quantity)
        self.current_category = None
        self.create_ui()
        self.bind_mousewheel_to_center()
    
    def play_success_beep(self):
        """Play success sound when receipt printed"""
        try:
            winsound.Beep(1000, 200)
            winsound.Beep(1200, 200)
            winsound.Beep(1500, 300)
        except:
            pass
    
    def play_error_beep(self):
        """Play error sound when printer not available"""
        try:
            winsound.Beep(800, 800)
        except:
            pass
    
    def bind_mousewheel_to_center(self):
        def on_mousewheel(event):
            if hasattr(self, 'current_canvas') and self.current_canvas:
                self.current_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        def on_mousewheel_linux(event):
            if hasattr(self, 'current_canvas') and self.current_canvas:
                if event.num == 4:
                    self.current_canvas.yview_scroll(-1, "units")
                elif event.num == 5:
                    self.current_canvas.yview_scroll(1, "units")
        
        self.root.bind("<MouseWheel>", on_mousewheel)
        self.root.bind("<Button-4>", on_mousewheel_linux)
        self.root.bind("<Button-5>", on_mousewheel_linux)
    
    def create_ui(self):
        top = tk.Frame(self.root, bg=BG_COLOR)
        top.pack(fill="x", pady=10)
        
        admin_btn = tk.Button(
            top, text="🔐 Admin Login",
            bg="#d35400", fg="white",
            font=("Segoe UI", 10, "bold"),
            bd=0, padx=15, pady=6,
            command=self.open_admin,
            cursor="hand2"
        )
        admin_btn.pack(side="left", padx=20)
        self.add_hover(admin_btn, "#d35400", "#e67e22")
        
        tk.Label(
            top, text="Perfect Bites",
            font=("Segoe UI", 28, "bold"),
            fg="white", bg=BG_COLOR
        ).pack(side="left", expand=True)
        
        body = tk.Frame(self.root, bg=BG_COLOR)
        body.pack(fill="both", expand=True)
        
        left = tk.Frame(body, bg=BG_COLOR, width=260)
        left.pack(side="left", fill="y", padx=10)
        left.pack_propagate(False)
        
        tk.Label(left, text="CATEGORIES", bg=BG_COLOR, fg="white", font=("Segoe UI", 14, "bold")).pack(pady=10)
        
        cat_canvas = tk.Canvas(left, bg=BG_COLOR, highlightthickness=0, height=500)
        cat_scrollbar = tk.Scrollbar(left, orient="vertical", command=cat_canvas.yview)
        cat_scrollable = tk.Frame(cat_canvas, bg=BG_COLOR)
        
        cat_scrollable.bind("<Configure>", lambda e: cat_canvas.configure(scrollregion=cat_canvas.bbox("all")))
        cat_canvas.create_window((0, 0), window=cat_scrollable, anchor="nw")
        cat_canvas.configure(yscrollcommand=cat_scrollbar.set)
        
        cat_canvas.pack(side="left", fill="both", expand=True)
        cat_scrollbar.pack(side="right", fill="y")
        
        self.cat_btn(cat_scrollable, "🍕 Pizza", self.normal_pizza)
        self.cat_btn(cat_scrollable, "⭐ Special Pizza", self.special_pizza)
        self.cat_btn(cat_scrollable, "🍔 Burgers", self.burgers)
        self.cat_btn(cat_scrollable, "🍟 Fries", self.fries)
        self.cat_btn(cat_scrollable, "🥗 Side Orders", self.side_orders)
        self.cat_btn(cat_scrollable, "🌯 Shawarma", self.shawarma)
        self.cat_btn(cat_scrollable, "🫓 Paratha", self.paratha)
        self.cat_btn(cat_scrollable, "🌯 Wraps", self.wraps)
        self.cat_btn(cat_scrollable, "🥤 Cold Drinks", self.cold_drinks)
        self.cat_btn(cat_scrollable, "🎁 Deals", self.deals_menu)
        
        self.center = tk.Frame(body, bg=BG_COLOR)
        self.center.pack(side="left", fill="both", expand=True)
        
        search_frame = tk.Frame(self.center, bg=BG_COLOR)
        search_frame.pack(fill="x", pady=10, padx=20)
        
        tk.Label(search_frame, text="🔍 Search:", font=("Segoe UI", 12, "bold"), 
                fg="white", bg=BG_COLOR).pack(side="left", padx=5)
        
        self.search_entry = tk.Entry(search_frame, font=("Segoe UI", 12), width=40)
        self.search_entry.pack(side="left", padx=5)
        self.search_entry.bind("<KeyRelease>", self.search_products)
        
        self.search_btn = tk.Button(search_frame, text="Search", command=self.search_products,
                                   bg="#27ae60", fg="white", font=("Segoe UI", 10, "bold"),
                                   padx=15, pady=5, cursor="hand2")
        self.search_btn.pack(side="left", padx=5)
        self.add_hover(self.search_btn, "#27ae60", "#2ecc71")
        
        self.clear_search_btn = tk.Button(search_frame, text="Clear", command=self.clear_search,
                                         bg="#e74c3c", fg="white", font=("Segoe UI", 10, "bold"),
                                         padx=15, pady=5, cursor="hand2")
        self.clear_search_btn.pack(side="left", padx=5)
        self.add_hover(self.clear_search_btn, "#e74c3c", "#c0392b")
        
        self.center_title = tk.Label(self.center, text="Select Category", bg=BG_COLOR, fg="white", 
                                     font=("Segoe UI", 18, "bold"))
        self.center_title.pack(pady=10)
        
        self.center_canvas = tk.Canvas(self.center, bg=BG_COLOR, highlightthickness=0)
        center_scrollbar = tk.Scrollbar(self.center, orient="vertical", command=self.center_canvas.yview)
        self.scrollable_frame = tk.Frame(self.center_canvas, bg=BG_COLOR)
        
        self.scrollable_frame.bind("<Configure>", lambda e: self.center_canvas.configure(scrollregion=self.center_canvas.bbox("all")))
        self.center_canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.center_canvas.configure(yscrollcommand=center_scrollbar.set)
        
        self.center_canvas.pack(side="left", fill="both", expand=True)
        center_scrollbar.pack(side="right", fill="y")
        
        self.current_canvas = self.center_canvas
        self.menu_area = self.scrollable_frame
        
        right = tk.Frame(body, bg=PANEL_COLOR, width=480)
        right.pack(side="right", fill="y")
        
        tk.Label(right, text="YOUR ORDER", bg=PANEL_COLOR, fg="white", 
                font=("Segoe UI", 14, "bold")).pack(pady=10)
        
        self.order_box = tk.Listbox(right, font=("Segoe UI", 11), bg="#eaeaea", fg="black", 
                                    width=42, height=22)
        self.order_box.pack(padx=10, pady=5, fill="both", expand=True)
        
        self.action_btn(right, "❌ Remove Selected", self.remove_item)
        self.action_btn(right, "🧾 Print Receipt", self.show_customer_info)
        self.action_btn(right, "🗑 Clear Order", self.clear_order)
    
    def show_customer_info(self):
        """Show customer info dialog before printing"""
        if not self.order_items:
            messagebox.showwarning("Warning", "No items in order")
            return
        
        dialog = CustomerInfoDialog(self.root)
        customer_info = dialog.get_result()
        
        if customer_info:
            self.generate_and_print_receipt(customer_info)
    
    def search_products(self, event=None):
        search_text = self.search_entry.get().strip().lower()
        
        if not search_text:
            if self.current_category:
                self.load_items_from_db(self.current_category)
            return
        
        self.center_title.config(text=f"🔍 Search Results for '{search_text}'")
        
        for w in self.menu_area.winfo_children():
            w.destroy()
        
        all_products = database.get_all_products()
        
        search_results = []
        for pid, name, cat in all_products:
            if search_text in name.lower():
                search_results.append((pid, name, cat))
        
        if not search_results:
            no_result_label = tk.Label(self.menu_area, text=f"❌ No products found for '{search_text}'", 
                                       bg=BG_COLOR, fg="white", font=("Segoe UI", 16, "bold"))
            no_result_label.pack(pady=50)
            return
        
        cols = 2
        for i, (pid, name, cat) in enumerate(search_results):
            if cat in ["Pizza", "Special"]:
                price = database.get_price(name, "M")
                total_stock = sum(database.get_stock(name, size) for size in ["S", "M", "L", "XL"])
                btn_color = "#e67e22" if total_stock > 0 else "#7f8c8d"
            else:
                price = database.get_price(name, "Regular")
                stock = database.get_stock(name)
                btn_color = "#e67e22" if stock > 0 else "#7f8c8d"
            
            row = i // cols
            col = i % cols
            
            btn = tk.Button(self.menu_area,
                           text=f"{name}\nRs {price}\n({cat})",
                           bg=btn_color,
                           fg="white",
                           font=("Segoe UI", 9, "bold"),
                           width=26, height=3,
                           command=lambda n=name, c=cat: self.select_and_add(n, c))
            btn.grid(row=row, column=col, padx=10, pady=10)
            self.add_hover(btn, btn_color, "#f39c12" if btn_color != "#7f8c8d" else "#95a5a6")
        
        self.center_canvas.yview_moveto(0)
    
    def clear_search(self):
        self.search_entry.delete(0, tk.END)
        if self.current_category:
            self.load_items_from_db(self.current_category)
        else:
            self.normal_pizza()
    
    def add_hover(self, btn, normal, hover):
        btn.bind("<Enter>", lambda e: btn.config(bg=hover))
        btn.bind("<Leave>", lambda e: btn.config(bg=normal))
    
    def cat_btn(self, parent, text, cmd):
        btn = tk.Button(parent, text=text, command=cmd, bg=BTN_COLOR, fg="white", 
                       font=("Segoe UI", 11), width=20, pady=8, bd=0)
        btn.pack(pady=5)
        self.add_hover(btn, BTN_COLOR, HOVER_COLOR)
    
    def menu_btn(self, row, col, name, price, category, stock=None):
        if category in ["Pizza", "Special"]:
            total_stock = sum(database.get_stock(name, size) for size in ["S", "M", "L", "XL"])
            if total_stock <= 0:
                btn_color = "#7f8c8d"
                stock_text = "\n⛔ ALL SIZES OUT"
            else:
                btn_color = BTN_MENU
                stock_text = ""
            btn_text = f"{name}\nRs {price}{stock_text}"
        else:
            if stock is None:
                stock = database.get_stock(name)
            
            if stock <= 0:
                btn_color = "#7f8c8d"
                stock_text = "\n⛔ OUT OF STOCK"
            elif stock <= 5:
                btn_color = "#e67e22"
                stock_text = f"\n⚠️ Only {stock} left"
            else:
                btn_color = BTN_MENU
                stock_text = ""
            btn_text = f"{name}\nRs {price}{stock_text}"
        
        btn = tk.Button(self.menu_area,
                        text=btn_text,
                        bg=btn_color, fg="white",
                        font=("Segoe UI", 11, "bold"),
                        width=26, height=3,
                        command=lambda: self.select_and_add(name, category))
        btn.grid(row=row, column=col, padx=10, pady=10)
        self.add_hover(btn, btn_color, HOVER_COLOR if btn_color != "#7f8c8d" else "#95a5a6")
    
    def action_btn(self, parent, text, cmd):
        btn = tk.Button(parent, text=text, command=cmd, bg=BTN_COLOR, fg="white", 
                       font=("Segoe UI", 11), width=25, pady=6, bd=0)
        btn.pack(pady=5)
        self.add_hover(btn, BTN_COLOR, HOVER_COLOR)
    
    def open_admin(self):
        subprocess.Popen([sys.executable, "admin.py"])
    
    def clear_menu(self, title, category):
        for w in self.menu_area.winfo_children():
            w.destroy()
        self.center_title.config(text=title)
        self.current_category = category
        self.search_entry.delete(0, tk.END)
        self.center_canvas.yview_moveto(0)
    
    def add_item(self, name, price, quantity=1):
        if price <= 0:
            messagebox.showerror("Error", f"Price not set for {name}. Please contact admin.")
            return False
        
        total_price = price * quantity
        display_text = f"{name} x{quantity} - Rs {total_price}"
        self.order_items.append((name, price, quantity))
        self.order_box.insert("end", display_text)
        self.order_box.yview_moveto(1)
        return True
    
    def remove_item(self):
        if self.order_box.curselection():
            i = self.order_box.curselection()[0]
            self.order_box.delete(i)
            self.order_items.pop(i)
    
    def clear_order(self):
        self.order_items.clear()
        self.order_box.delete(0, "end")
    
    def get_logo_text(self):
        """Return ASCII logo"""
        logo = ""
        try:
            logo_path = "logo.txt"
            if os.path.exists(logo_path):
                with open(logo_path, 'r', encoding='utf-8') as f:
                    logo = f.read()
        except:
            pass
        
        if not logo:
            logo = "         PERFECT BITES"
        return logo
    
    def save_receipt_to_file(self, receipt_text, order_id):
        try:
            if not os.path.exists("receipts"):
                os.makedirs("receipts")
            
            filename = f"receipts/RECEIPT_{order_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(receipt_text)
            return filename
        except Exception as e:
            print(f"Error saving receipt: {e}")
            return None
    
    def generate_and_print_receipt(self, customer_info):
        """Generate receipt, print immediately, show preview"""
        if not self.order_items:
            return
        
        now = datetime.now().strftime("%d-%m-%Y %I:%M %p")
        total = sum(price * qty for _, price, qty in self.order_items)
        
        # Save to database and update stock
        with database.get_connection() as conn:
            cur = conn.cursor()
            cur.execute("INSERT INTO orders (total) VALUES (?)", (total,))
            order_id = cur.lastrowid
            for name, price, qty in self.order_items:
                cur.execute(
                    "INSERT INTO order_items (order_id, item_name, price, quantity) VALUES (?, ?, ?, ?)",
                    (order_id, name, price, qty)
                )
                # Update stock
                if "(" in name and ")" in name:
                    product_name = name.split(" (")[0]
                    size = name.split("(")[1].split(")")[0]
                    database.update_stock(product_name, -qty, size)
                else:
                    database.update_stock(name, -qty)
        
        # ========== BUILD RECEIPT ==========
        receipt = ""
        receipt += "="*48 + "\n"
        
        # Logo area
        logo = self.get_logo_text()
        receipt += f"{logo:^48}\n"
        receipt += "="*48 + "\n"
        receipt += "        Fast-Food Restaurant\n"
        receipt += "-"*48 + "\n"
        
        # Order & Customer Details
        receipt += f"Order #: {order_id}\n"
        receipt += f"Date: {now}\n"
        receipt += f"Customer: {customer_info['name']}\n"
        if customer_info['phone']:
            receipt += f"Phone: {customer_info['phone']}\n"
        if customer_info['address']:
            address_lines = customer_info['address'].split('\n')
            receipt += f"Address: {address_lines[0][:40]}\n"
            for line in address_lines[1:]:
                receipt += f"         {line[:40]}\n"
        receipt += "-"*48 + "\n"
        receipt += "Item                    Qty    Price     Total\n"
        receipt += "-"*48 + "\n"
        
        for name, price, qty in self.order_items:
            name_short = name[:20] if len(name) > 20 else name
            item_total = price * qty
            receipt += f"{name_short:<20} {qty:>3}   Rs {price:>5}   Rs {item_total:>6}\n"
        
        receipt += "-"*48 + "\n"
        receipt += f"{'TOTAL':<36} Rs {total:>8}\n"
        receipt += "="*48 + "\n"
        receipt += "      Thank You For Your Order!\n"
        receipt += "           Visit Again! ❤️\n"
        receipt += "="*48 + "\n"
        
        # Save to file
        self.save_receipt_to_file(receipt, order_id)
        
        # ========== PRINT TO THERMAL PRINTER ==========
        copies = customer_info['copies']
        printer_success = False
        
        try:
            import win32print
            printers = win32print.EnumPrinters(win32print.PRINTER_ENUM_LOCAL | win32print.PRINTER_ENUM_CONNECTIONS)
            if not printers:
                printer_success = False
            else:
                printer_name = win32print.GetDefaultPrinter()
                if not printer_name:
                    printer_success = False
                else:
                    h_printer = win32print.OpenPrinter(printer_name)
                    
                    for copy in range(copies):
                        win32print.StartDocPrinter(h_printer, 1, (f"Receipt Copy {copy+1}", None, "RAW"))
                        win32print.StartPagePrinter(h_printer)
                        win32print.WritePrinter(h_printer, receipt.encode("utf-8"))
                        win32print.EndPagePrinter(h_printer)
                        win32print.EndDocPrinter(h_printer)
                    
                    win32print.ClosePrinter(h_printer)
                    printer_success = True
                    
        except ImportError:
            printer_success = False
        except Exception as e:
            printer_success = False
        
        # ========== PLAY SOUND ==========
        if printer_success:
            self.play_success_beep()
        else:
            self.play_error_beep()
        
        # ========== SHOW SUCCESS POPUP ==========
        if printer_success:
            messagebox.showinfo("Success", f"✅ Receipt printed successfully!\n\n{copies} copy/copies printed.\n\nOrder #: {order_id}\nCustomer: {customer_info['name']}")
        else:
            messagebox.showwarning("Printer Not Connected", 
                f"⚠️ Printer is not connected or not responding.\n\n✅ Receipt has been saved to 'receipts' folder.\n\nOrder #: {order_id}\nCustomer: {customer_info['name']}\n\nYou can print it later.")
        
        # ========== SHOW PREVIEW WINDOW (Manual Close) ==========
        ReceiptPreviewDialog(self.root, receipt, order_id, total, copies, printer_success)
        
        self.clear_order()
    
    def select_and_add(self, name, category):
        if category in ["Pizza", "Special"]:
            size = simpledialog.askstring("Size", "Enter size (S/M/L/XL):")
            if not size:
                return
            size = size.upper()
            if size not in ["S", "M", "L", "XL"]:
                messagebox.showerror("Error", "Invalid size! Use S/M/L/XL")
                return
            
            stock = database.get_stock(name, size)
            if stock <= 0:
                messagebox.showerror("Out of Stock", f"Sorry, '{name} ({size})' is out of stock!")
                return
            
            price = database.get_price(name, size)
            if price <= 0:
                messagebox.showerror("Error", f"Price not set for {name} ({size}).")
                return
            
            quantity = simpledialog.askinteger("Quantity", f"How many {name} ({size})?\nPrice: Rs {price} each", 
                                                minvalue=1, maxvalue=10)
            if not quantity:
                return
            
            if stock < quantity:
                messagebox.showerror("Insufficient Stock", f"Sorry, only {stock} {name} ({size}) available!")
                return
            
            self.add_item(f"{name} ({size})", price, quantity)
        else:
            stock = database.get_stock(name)
            if stock <= 0:
                messagebox.showerror("Out of Stock", f"Sorry, '{name}' is out of stock!")
                return
            
            price = database.get_price(name, "Regular")
            if price <= 0:
                messagebox.showerror("Error", f"Price not set for {name}.")
                return
            
            quantity = simpledialog.askinteger("Quantity", f"How many {name}?\nPrice: Rs {price} each", 
                                                minvalue=1, maxvalue=10)
            if not quantity:
                return
            
            if stock < quantity:
                messagebox.showerror("Insufficient Stock", f"Sorry, only {stock} {name} available!")
                return
            
            self.add_item(name, price, quantity)
    
    def load_items_from_db(self, category):
        self.clear_menu(category, category)
        
        if category in ["Pizza", "Special"]:
            products = database.get_products_by_category(category)
            cols = 2
            for i, (pid, name) in enumerate(products):
                price = database.get_price(name, "M")
                row = i // cols
                col = i % cols
                
                btn = tk.Button(self.menu_area,
                               text=f"{name}\nRs {price}",
                               bg=BTN_MENU, fg="white",
                               font=("Segoe UI", 12, "bold"),
                               width=26, height=3,
                               command=lambda n=name, c=category: self.select_and_add(n, c))
                btn.grid(row=row, column=col, padx=10, pady=10)
                self.add_hover(btn, BTN_MENU, HOVER_COLOR)
        else:
            products = database.get_products_by_category(category)
            cols = 2
            for i, (pid, name, stock) in enumerate(products):
                price = database.get_price(name, "Regular")
                row = i // cols
                col = i % cols
                
                if stock <= 0:
                    btn_color = "#7f8c8d"
                    stock_text = "\n⛔ OUT OF STOCK"
                elif stock <= 5:
                    btn_color = "#e67e22"
                    stock_text = f"\n⚠️ Only {stock} left"
                else:
                    btn_color = BTN_MENU
                    stock_text = ""
                
                btn = tk.Button(self.menu_area,
                               text=f"{name}\nRs {price}{stock_text}",
                               bg=btn_color, fg="white",
                               font=("Segoe UI", 11, "bold"),
                               width=26, height=3,
                               command=lambda n=name, c=category: self.select_and_add(n, c))
                btn.grid(row=row, column=col, padx=10, pady=10)
                self.add_hover(btn, btn_color, HOVER_COLOR if btn_color != "#7f8c8d" else "#95a5a6")
    
    # Category functions
    def normal_pizza(self):
        self.load_items_from_db("Pizza")
    
    def special_pizza(self):
        self.load_items_from_db("Special")
    
    def burgers(self):
        self.load_items_from_db("Burger")
    
    def fries(self):
        self.load_items_from_db("Fries")
    
    def side_orders(self):
        self.load_items_from_db("Side")
    
    def shawarma(self):
        self.load_items_from_db("Shawarma")
    
    def paratha(self):
        self.load_items_from_db("Paratha")
    
    def wraps(self):
        self.load_items_from_db("Wraps")
    
    def cold_drinks(self):
        self.load_items_from_db("Cold Drinks")
    
    def create_tooltip(self, widget, text):
        tooltip = None
        
        def enter(event):
            nonlocal tooltip
            tooltip = tk.Toplevel(widget)
            tooltip.wm_overrideredirect(True)
            
            x = event.x_root + 15
            y = event.y_root + 15
            
            screen_width = tooltip.winfo_screenwidth()
            screen_height = tooltip.winfo_screenheight()
            
            frame = tk.Frame(tooltip, bg="black", bd=1)
            frame.pack()
            
            label = tk.Label(frame, text=text, bg="#ffffe0", fg="black",
                           font=("Segoe UI", 9), padx=8, pady=5,
                           relief="solid", borderwidth=1)
            label.pack()
            
            if x + 200 > screen_width:
                x = event.x_root - 220
            if y + 100 > screen_height:
                y = event.y_root - 50
            
            tooltip.wm_geometry(f"+{x}+{y}")
        
        def leave(event):
            nonlocal tooltip
            if tooltip:
                tooltip.destroy()
                tooltip = None
        
        widget.bind("<Enter>", enter)
        widget.bind("<Leave>", leave)
    
    def get_deal_items_text(self, deal_items):
        if not deal_items:
            return "No items in this deal"
        
        text = "📋 DEAL INCLUDES:\n"
        text += "─"*20 + "\n"
        for item_name, qty in deal_items:
            text += f"• {qty}x {item_name}\n"
        return text
    
    def get_deal_items(self, deal_id):
        items = []
        with database.get_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT product_name, qty FROM deal_items WHERE deal_id=?", (deal_id,))
            for row in cur.fetchall():
                items.append((row[0], row[1]))
        return items
    
    def deals_menu(self):
        self.clear_menu("Deals", "Deals")
        deals = database.get_all_deals()
        
        cols = 2
        for i, (did, name, price) in enumerate(deals):
            deal_items = self.get_deal_items(did)
            tooltip_text = self.get_deal_items_text(deal_items)
            
            btn = tk.Button(self.menu_area,
                            text=f"{name}\nRs {price}",
                            bg="#9b59b6", fg="white",
                            font=("Segoe UI", 12, "bold"),
                            width=26, height=3,
                            command=lambda n=name, p=price: self.add_item(n, p, 1))
            
            row = i // cols
            col = i % cols
            btn.grid(row=row, column=col, padx=10, pady=10)
            self.add_hover(btn, "#9b59b6", "#8e44ad")
            
            self.create_tooltip(btn, tooltip_text)

if __name__ == "__main__":
    database.create_tables()
    database.seed_default_data()
    root = tk.Tk()
    pos = POS(root)
    root.mainloop()