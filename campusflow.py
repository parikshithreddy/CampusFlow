import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import csv
from datetime import datetime, timedelta
from collections import Counter

DB_NAME = "campusflow.db"

MENU = {
    "Veg Burger": {"price": 60, "category": "Snacks"},
    "Paneer Roll": {"price": 80, "category": "Snacks"},
    "Masala Dosa": {"price": 70, "category": "Breakfast"},
    "Veg Fried Rice": {"price": 90, "category": "Meals"},
    "Chicken Sandwich": {"price": 100, "category": "Snacks"},
    "Cold Coffee": {"price": 50, "category": "Drinks"},
    "Lime Soda": {"price": 35, "category": "Drinks"},
    "Samosa": {"price": 20, "category": "Snacks"},
}

class CampusFlow:
    def __init__(self, root):
        self.root = root
        self.root.title("CampusFlow | Smart Canteen Console")
        self.root.geometry("1180x740")
        self.root.minsize(1000, 650)
        self.root.configure(bg="#101827")
        self.conn = sqlite3.connect(DB_NAME)
        self.create_tables()
        self.setup_style()
        self.build_shell()
        self.show_dashboard()

    def create_tables(self):
        cur = self.conn.cursor()
        cur.execute("""CREATE TABLE IF NOT EXISTS orders(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer TEXT NOT NULL,
            item TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            total REAL NOT NULL,
            status TEXT NOT NULL,
            created_at TEXT NOT NULL
        )""")
        cur.execute("""CREATE TABLE IF NOT EXISTS inventory(
            item TEXT PRIMARY KEY,
            stock INTEGER NOT NULL,
            threshold INTEGER NOT NULL
        )""")
        for item in MENU:
            cur.execute("INSERT OR IGNORE INTO inventory VALUES(?,?,?)",
                        (item, 50, 10))
        self.conn.commit()

    def setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="#172338", foreground="#e8eef8",
                        fieldbackground="#172338", rowheight=30, borderwidth=0)
        style.configure("Treeview.Heading", background="#24334d",
                        foreground="#ffffff", font=("Segoe UI", 10, "bold"))
        style.map("Treeview", background=[("selected", "#315b91")])
        style.configure("TCombobox", fieldbackground="#1c2a40",
                        background="#1c2a40", foreground="white")

    def build_shell(self):
        sidebar = tk.Frame(self.root, bg="#0b1220", width=215)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        tk.Label(sidebar, text="CAMPUSFLOW", bg="#0b1220", fg="#63d6bd",
                 font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=20, pady=(27, 2))
        tk.Label(sidebar, text="SMART CANTEEN CONSOLE", bg="#0b1220", fg="#8292aa",
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=21, pady=(0, 30))
        self.content = tk.Frame(self.root, bg="#101827")
        self.content.pack(side="right", fill="both", expand=True, padx=25, pady=22)
        nav = [
            ("▦   Dashboard", self.show_dashboard),
            ("＋   New Order", self.show_new_order),
            ("≋   Live Queue", self.show_queue),
            ("▤   Inventory", self.show_inventory),
            ("◫   Insights & Reports", self.show_insights),
        ]
        for label, command in nav:
            tk.Button(sidebar, text=label, command=command, anchor="w",
                      bg="#0b1220", fg="#d6e0ef", activebackground="#1c2b43",
                      activeforeground="#63d6bd", relief="flat", bd=0,
                      font=("Segoe UI", 11), padx=20, pady=14,
                      cursor="hand2").pack(fill="x")
        tk.Label(sidebar, text="DEMO BUILD  •  v1.0", bg="#0b1220", fg="#53647e",
                 font=("Segoe UI", 8)).pack(side="bottom", pady=18)

    def clear(self):
        for widget in self.content.winfo_children():
            widget.destroy()

    def heading(self, title, subtitle):
        tk.Label(self.content, text=title, bg="#101827", fg="#f2f6fc",
                 font=("Segoe UI", 23, "bold")).pack(anchor="w")
        tk.Label(self.content, text=subtitle, bg="#101827", fg="#8fa0b8",
                 font=("Segoe UI", 10)).pack(anchor="w", pady=(3, 18))

    def card(self, parent, title, value, note, accent="#63d6bd"):
        frame = tk.Frame(parent, bg="#19263a", padx=18, pady=15)
        frame.pack(side="left", fill="both", expand=True, padx=(0, 12))
        tk.Label(frame, text=title.upper(), bg="#19263a", fg="#91a2bb",
                 font=("Segoe UI", 9, "bold")).pack(anchor="w")
        tk.Label(frame, text=value, bg="#19263a", fg=accent,
                 font=("Segoe UI", 24, "bold")).pack(anchor="w", pady=5)
        tk.Label(frame, text=note, bg="#19263a", fg="#71839d",
                 font=("Segoe UI", 9)).pack(anchor="w")
        return frame

    def fetch(self, query, args=()):
        return self.conn.execute(query, args).fetchall()

    def show_dashboard(self):
        self.clear()
        self.heading("Good day, Canteen Manager", "Your canteen operations at a glance.")
        orders = self.fetch("SELECT COUNT(*), COALESCE(SUM(total),0) FROM orders")[0]
        pending = self.fetch("SELECT COUNT(*) FROM orders WHERE status IN ('Pending','Preparing')")[0][0]
        completed = self.fetch("SELECT COUNT(*) FROM orders WHERE status='Completed'")[0][0]
        row = tk.Frame(self.content, bg="#101827")
        row.pack(fill="x", pady=(0, 20))
        self.card(row, "Total orders", orders[0], "All recorded orders")
        self.card(row, "Revenue", f"₹{orders[1]:,.0f}", "Lifetime sales", "#82aaff")
        self.card(row, "In progress", pending, "Pending + preparing", "#ffbf69")
        self.card(row, "Completed", completed, "Successfully served", "#9ee493")
        lower = tk.Frame(self.content, bg="#101827")
        lower.pack(fill="both", expand=True)
        left = tk.Frame(lower, bg="#19263a", padx=18, pady=15)
        left.pack(side="left", fill="both", expand=True, padx=(0, 12))
        right = tk.Frame(lower, bg="#19263a", padx=18, pady=15)
        right.pack(side="left", fill="both", expand=True)
        tk.Label(left, text="POPULAR ITEMS", bg="#19263a", fg="#f2f6fc",
                 font=("Segoe UI", 11, "bold")).pack(anchor="w")
        popular = self.fetch("SELECT item, SUM(quantity) q FROM orders GROUP BY item ORDER BY q DESC LIMIT 5")
        if not popular:
            tk.Label(left, text="No orders yet. Place your first order to see insights.",
                     bg="#19263a", fg="#8fa0b8", wraplength=350).pack(anchor="w", pady=25)
        else:
            for item, qty in popular:
                tk.Label(left, text=f"{item}   •   {qty} sold", bg="#19263a",
                         fg="#cbd6e6", font=("Segoe UI", 10)).pack(anchor="w", pady=9)
        tk.Label(right, text="ORDER STATUS", bg="#19263a", fg="#f2f6fc",
                 font=("Segoe UI", 11, "bold")).pack(anchor="w")
        statuses = self.fetch("SELECT status, COUNT(*) FROM orders GROUP BY status")
        if not statuses:
            tk.Label(right, text="Status distribution will appear here.",
                     bg="#19263a", fg="#8fa0b8").pack(anchor="w", pady=25)
        for status, count in statuses:
            tk.Label(right, text=f"{status}: {count}", bg="#19263a",
                     fg="#cbd6e6", font=("Segoe UI", 10)).pack(anchor="w", pady=8)
        low = self.fetch("SELECT COUNT(*) FROM inventory WHERE stock <= threshold")[0][0]
        tk.Label(self.content, text=f"Inventory alert: {low} item(s) at or below the restock threshold.",
                 bg="#26354b", fg="#ffcf8b", padx=14, pady=11,
                 font=("Segoe UI", 10)).pack(fill="x", pady=(16, 0))

    def show_new_order(self):
        self.clear()
        self.heading("Create an order", "Add a customer order and send it to the live queue.")
        panel = tk.Frame(self.content, bg="#19263a", padx=22, pady=20)
        panel.pack(anchor="nw", fill="x")
        self.customer_var = tk.StringVar()
        self.item_var = tk.StringVar(value=list(MENU)[0])
        self.qty_var = tk.IntVar(value=1)
        self.total_var = tk.StringVar(value="₹60")
        def field(label, widget):
            tk.Label(panel, text=label, bg="#19263a", fg="#a9b8cc",
                     font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(9, 5))
            widget.pack(anchor="w", fill="x")
        name_entry = tk.Entry(panel, textvariable=self.customer_var, font=("Segoe UI", 11),
                              bg="#26364e", fg="white", insertbackground="white",
                              relief="flat")
        field("CUSTOMER / STUDENT NAME", name_entry)
        item_box = ttk.Combobox(panel, textvariable=self.item_var, values=list(MENU),
                                state="readonly", font=("Segoe UI", 11))
        field("MENU ITEM", item_box)
        qty_spin = tk.Spinbox(panel, from_=1, to=20, textvariable=self.qty_var,
                              font=("Segoe UI", 11), width=8, command=self.update_total,
                              bg="#26364e", fg="white", buttonbackground="#344761",
                              relief="flat")
        field("QUANTITY", qty_spin)
        tk.Label(panel, textvariable=self.total_var, bg="#19263a", fg="#63d6bd",
                 font=("Segoe UI", 19, "bold")).pack(anchor="w", pady=15)
        item_box.bind("<<ComboboxSelected>>", lambda e: self.update_total())
        qty_spin.bind("<KeyRelease>", lambda e: self.update_total())
        tk.Button(panel, text="ADD TO LIVE QUEUE", command=self.place_order,
                  bg="#63d6bd", fg="#0b1725", activebackground="#8de8d4",
                  relief="flat", font=("Segoe UI", 10, "bold"),
                  padx=18, pady=12, cursor="hand2").pack(anchor="w", pady=(5, 0))
        tk.Label(self.content, text="Menu pricing is stored in the application. Inventory is tracked separately for this demo.",
                 bg="#101827", fg="#71839d", font=("Segoe UI", 9)).pack(anchor="w", pady=15)

    def update_total(self):
        try:
            total = MENU[self.item_var.get()]["price"] * max(1, int(self.qty_var.get()))
            self.total_var.set(f"₹{total}")
        except (ValueError, KeyError):
            self.total_var.set("Enter a valid quantity")

    def place_order(self):
        customer = self.customer_var.get().strip()
        item = self.item_var.get()
        try:
            qty = int(self.qty_var.get())
            if not customer:
                raise ValueError("Enter the customer name.")
            if qty < 1 or qty > 20:
                raise ValueError("Quantity must be between 1 and 20.")
        except ValueError as exc:
            messagebox.showerror("Invalid order", str(exc))
            return
        stock = self.fetch("SELECT stock FROM inventory WHERE item=?", (item,))[0][0]
        if qty > stock:
            messagebox.showwarning("Insufficient stock", f"Only {stock} unit(s) available.")
            return
        total = MENU[item]["price"] * qty
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.conn.execute("INSERT INTO orders(customer,item,quantity,total,status,created_at) VALUES(?,?,?,?,?,?)",
                          (customer, item, qty, total, "Pending", now))
        self.conn.execute("UPDATE inventory SET stock=stock-? WHERE item=?", (qty, item))
        self.conn.commit()
        order_id = self.conn.execute("SELECT last_insert_rowid()").fetchone()[0]
        messagebox.showinfo("Order placed", f"Order #{order_id} added to the live queue.\nTotal: ₹{total}")
        self.show_queue()

    def show_queue(self):
        self.clear()
        self.heading("Live order queue", "Move each order through the service workflow.")
        bar = tk.Frame(self.content, bg="#101827")
        bar.pack(fill="x", pady=(0, 12))
        tk.Button(bar, text="Refresh", command=self.show_queue, bg="#26364e", fg="white",
                  relief="flat", padx=14, pady=8).pack(side="left")
        tk.Button(bar, text="Advance selected status", command=self.advance_status,
                  bg="#63d6bd", fg="#0b1725", relief="flat",
                  padx=14, pady=8).pack(side="left", padx=8)
        columns = ("id", "customer", "item", "qty", "total", "status", "time", "eta")
        self.queue_tree = ttk.Treeview(self.content, columns=columns, show="headings")
        widths = [55, 145, 155, 55, 85, 110, 155, 95]
        headings = ["ID", "Customer", "Item", "Qty", "Total", "Status", "Placed at", "Est. wait"]
        for col, width, title in zip(columns, widths, headings):
            self.queue_tree.heading(col, text=title)
            self.queue_tree.column(col, width=width, anchor="center")
        self.queue_tree.pack(fill="both", expand=True)
        rows = self.fetch("SELECT id,customer,item,quantity,total,status,created_at FROM orders ORDER BY id DESC")
        for row in rows:
            eta = "Served" if row[5] == "Completed" else ("Ready" if row[5] == "Ready" else "≈ 8 min")
            self.queue_tree.insert("", "end", values=(*row[:5], row[5], row[6], eta))

    def advance_status(self):
        selected = self.queue_tree.selection()
        if not selected:
            messagebox.showwarning("Select an order", "Choose an order from the queue first.")
            return
        values = self.queue_tree.item(selected[0], "values")
        order_id, status = int(values[0]), values[5]
        transitions = {"Pending": "Preparing", "Preparing": "Ready", "Ready": "Completed"}
        if status not in transitions:
            messagebox.showinfo("Already completed", "This order has already been completed.")
            return
        self.conn.execute("UPDATE orders SET status=? WHERE id=?", (transitions[status], order_id))
        self.conn.commit()
        self.show_queue()

    def show_inventory(self):
        self.clear()
        self.heading("Inventory control", "Monitor available menu stock and restock low items.")
        actions = tk.Frame(self.content, bg="#101827")
        actions.pack(fill="x", pady=(0, 12))
        tk.Button(actions, text="Restock selected item", command=self.restock,
                  bg="#63d6bd", fg="#0b1725", relief="flat",
                  padx=14, pady=9).pack(side="left")
        tk.Button(actions, text="Refresh", command=self.show_inventory,
                  bg="#26364e", fg="white", relief="flat",
                  padx=14, pady=9).pack(side="left", padx=8)
        self.inventory_tree = ttk.Treeview(self.content, columns=("item", "category", "stock", "threshold", "status"),
                                           show="headings")
        for col, title, width in [("item","Menu item",220),("category","Category",170),
                                  ("stock","Available stock",150),("threshold","Restock threshold",170),
                                  ("status","Stock status",180)]:
            self.inventory_tree.heading(col, text=title)
            self.inventory_tree.column(col, width=width, anchor="center")
        self.inventory_tree.pack(fill="both", expand=True)
        rows = self.fetch("SELECT item,stock,threshold FROM inventory ORDER BY item")
        for item, stock, threshold in rows:
            status = "RESTOCK NEEDED" if stock <= threshold else "Healthy"
            self.inventory_tree.insert("", "end", values=(item, MENU[item]["category"], stock, threshold, status))

    def restock(self):
        selected = self.inventory_tree.selection()
        if not selected:
            messagebox.showwarning("Select an item", "Choose an inventory item first.")
            return
        item = self.inventory_tree.item(selected[0], "values")[0]
        dialog = tk.Toplevel(self.root)
        dialog.title("Restock inventory")
        dialog.configure(bg="#19263a")
        dialog.geometry("300x170")
        dialog.transient(self.root)
        tk.Label(dialog, text=f"Add stock for {item}", bg="#19263a", fg="white",
                 font=("Segoe UI", 11, "bold")).pack(pady=(20, 10))
        amount = tk.StringVar(value="20")
        tk.Entry(dialog, textvariable=amount, font=("Segoe UI", 12)).pack()
        def save():
            try:
                number = int(amount.get())
                if number <= 0 or number > 500:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Invalid amount", "Enter a number from 1 to 500.", parent=dialog)
                return
            self.conn.execute("UPDATE inventory SET stock=stock+? WHERE item=?", (number, item))
            self.conn.commit()
            dialog.destroy()
            self.show_inventory()
        tk.Button(dialog, text="Confirm restock", command=save, bg="#63d6bd",
                  fg="#0b1725", relief="flat", padx=12, pady=8).pack(pady=12)

    def show_insights(self):
        self.clear()
        self.heading("Insights & reports", "A quick view of sales performance and menu demand.")
        total = self.fetch("SELECT COALESCE(SUM(total),0) FROM orders")[0][0]
        count = self.fetch("SELECT COUNT(*) FROM orders")[0][0]
        avg = total / count if count else 0
        row = tk.Frame(self.content, bg="#101827")
        row.pack(fill="x", pady=(0, 18))
        self.card(row, "Gross sales", f"₹{total:,.0f}", "Across all orders", "#82aaff")
        self.card(row, "Average order", f"₹{avg:,.2f}", "Average bill value")
        self.card(row, "Orders served", count, "All order records", "#ffbf69")
        chart_panel = tk.Frame(self.content, bg="#19263a", padx=18, pady=15)
        chart_panel.pack(fill="both", expand=True)
        tk.Label(chart_panel, text="ITEM DEMAND", bg="#19263a", fg="#f2f6fc",
                 font=("Segoe UI", 11, "bold")).pack(anchor="w")
        canvas = tk.Canvas(chart_panel, bg="#19263a", highlightthickness=0, height=280)
        canvas.pack(fill="both", expand=True, pady=10)
        data = self.fetch("SELECT item, SUM(quantity) FROM orders GROUP BY item ORDER BY SUM(quantity) DESC")
        if not data:
            canvas.create_text(300, 110, text="Place orders to generate demand analytics.",
                               fill="#8fa0b8", font=("Segoe UI", 12))
        else:
            max_value = max(value for _, value in data) or 1
            canvas.update_idletasks()
            width = max(canvas.winfo_width(), 650)
            bar_width = max(25, int((width - 220) / max(1, len(data)) * 0.55))
            gap = max(15, int((width - 220) / max(1, len(data)) * 0.45))
            x = 95
            for item, value in data:
                height = int(175 * value / max_value)
                y0 = 215 - height
                canvas.create_rectangle(x, y0, x + bar_width, 215, fill="#63d6bd", outline="")
                canvas.create_text(x + bar_width/2, y0 - 13, text=str(value),
                                   fill="#e8eef8", font=("Segoe UI", 9, "bold"))
                canvas.create_text(x + bar_width/2, 232, text=item[:13], fill="#9aabc2",
                                   font=("Segoe UI", 8), width=bar_width + 25)
                x += bar_width + gap
        tk.Button(self.content, text="Export orders to CSV", command=self.export_csv,
                  bg="#63d6bd", fg="#0b1725", relief="flat",
                  padx=15, pady=10).pack(anchor="w", pady=14)

    def export_csv(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv",
                    filetypes=[("CSV files", "*.csv")], initialfile="campusflow_orders.csv")
        if not path:
            return
        rows = self.fetch("SELECT id,customer,item,quantity,total,status,created_at FROM orders ORDER BY id")
        with open(path, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["Order ID", "Customer", "Item", "Quantity", "Total", "Status", "Created At"])
            writer.writerows(rows)
        messagebox.showinfo("Export complete", f"Orders exported to:\n{path}")

    def close(self):
        self.conn.close()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = CampusFlow(root)
    root.protocol("WM_DELETE_WINDOW", app.close)
    root.mainloop()
