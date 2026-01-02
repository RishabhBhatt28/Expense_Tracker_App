import matplotlib
matplotlib.use("TkAgg")

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import pandas as pd
import matplotlib.pyplot as plt
import os

# ================= FILE =================
USERS_FILE = "users.csv"
if not os.path.exists(USERS_FILE):
    pd.DataFrame(columns=["Username", "Password"]).to_csv(USERS_FILE, index=False)

# ================= THEME =================
BG = "#0b1220"
CARD = "#111827"
TEXT = "#e5e7eb"
MUTED = "#9ca3af"
ACCENT = "#3b82f6"
BTN = "#1f2933"
BTN_HOVER = "#273449"

# ================= ROOT =================
root = tk.Tk()
root.title("Expense Tracker")
root.geometry("460x380")
root.configure(bg=BG)
root.resizable(False, False)

# ================= TITLE =================
tk.Label(
    root,
    text="💼  Expense Tracker",
    bg=BG,
    fg=ACCENT,
    font=("Segoe UI", 26, "bold")
).pack(pady=24)

card = tk.Frame(root, bg=CARD)
card.pack(padx=40, pady=10, fill="x")

def field(lbl):
    tk.Label(
        card, text=lbl, bg=CARD, fg=MUTED,
        font=("Segoe UI", 10)
    ).pack(anchor="w", padx=24, pady=(14, 2))

field("👤  Username")
u_entry = ttk.Entry(card, width=34)
u_entry.pack(padx=24)

field("🔒  Password")
p_entry = ttk.Entry(card, width=34, show="*")
p_entry.pack(padx=24)

# ================= AUTH =================
def login():
    u = u_entry.get().strip()
    p = p_entry.get().strip()
    if not u or not p:
        messagebox.showerror("Error", "All fields required")
        return

    users = pd.read_csv(USERS_FILE, dtype=str)
    users["Username"] = users["Username"].str.strip()
    users["Password"] = users["Password"].str.strip()

    if not users[(users.Username == u) & (users.Password == p)].empty:
        root.withdraw()
        open_dashboard()
    else:
        messagebox.showerror("Login Failed", "Invalid username or password")

def register():
    u = u_entry.get().strip()
    p = p_entry.get().strip()
    if not u or not p:
        messagebox.showerror("Error", "All fields required")
        return

    users = pd.read_csv(USERS_FILE, dtype=str)
    users["Username"] = users["Username"].str.strip()

    if u in users["Username"].values:
        messagebox.showerror("Error", "User already exists")
        return

    users.loc[len(users)] = [u, p]
    users.to_csv(USERS_FILE, index=False)
    messagebox.showinfo("Success", "Registered successfully. Please login.")
    u_entry.delete(0, tk.END)
    p_entry.delete(0, tk.END)

# ================= BUTTONS =================
btns = tk.Frame(card, bg=CARD)
btns.pack(pady=22)

def soft_btn(txt, cmd):
    b = tk.Button(
        btns,
        text=txt,
        bg=BTN,
        fg=TEXT,
        width=15,
        height=1,
        font=("Segoe UI", 10, "bold"),
        relief="flat",
        command=cmd
    )
    b.pack(side="left", padx=10)
    b.bind("<Enter>", lambda e: b.config(bg=BTN_HOVER))
    b.bind("<Leave>", lambda e: b.config(bg=BTN))

soft_btn("🔓  Login", login)
soft_btn("📝  Register", register)

# ================= DASHBOARD =================
def open_dashboard():
    win = tk.Toplevel(root)
    win.title("Expense Tracker Dashboard")
    win.geometry("1150x700")
    win.configure(bg=BG)

    style = ttk.Style()
    style.theme_use("clam")
    style.configure(
        "Treeview",
        background=CARD,
        foreground=TEXT,
        fieldbackground=CARD,
        rowheight=34,
        font=("Segoe UI", 10)
    )
    style.configure(
        "Treeview.Heading",
        background=BTN,
        foreground=TEXT,
        font=("Segoe UI", 10, "bold")
    )
    style.map(
        "Treeview",
        background=[("selected", ACCENT)],
        foreground=[("selected", "#ffffff")]
    )

    expenses = pd.DataFrame(columns=["Date", "Category", "Amount", "Description"])

    tk.Label(
        win,
        text="📊  Expense Dashboard",
        bg=BG,
        fg=ACCENT,
        font=("Segoe UI", 28, "bold")
    ).pack(pady=18)

    form = tk.Frame(win, bg=CARD)
    form.pack(padx=32, pady=10, fill="x")

    def lbl(t, r, c):
        tk.Label(form, text=t, bg=CARD, fg=MUTED,
                 font=("Segoe UI", 10)).grid(row=r, column=c, padx=14, pady=10, sticky="w")

    lbl("📅 Date", 0, 0)
    date = ttk.Entry(form, width=22)
    date.grid(row=0, column=1)

    lbl("📂 Category", 0, 2)
    category = ttk.Combobox(
        form,
        values=["Food", "Transport", "Entertainment", "Utilities", "Other"],
        state="readonly",
        width=20
    )
    category.grid(row=0, column=3)

    lbl("💰 Amount", 1, 0)
    amount = ttk.Entry(form, width=22)
    amount.grid(row=1, column=1)

    lbl("📝 Description", 1, 2)
    desc = ttk.Entry(form, width=20)
    desc.grid(row=1, column=3)

    lbl("🔍 Search", 2, 0)
    search = ttk.Entry(form, width=22)
    search.grid(row=2, column=1)

    cols = ("Date", "Category", "Amount", "Description")
    table = ttk.Treeview(win, columns=cols, show="headings")

    for c in cols:
        table.heading(c, text=c)
        table.column(c, anchor="center", width=260)

    table.pack(fill="both", expand=True, padx=32, pady=20)

    def refresh(data=None):
        table.delete(*table.get_children())
        df = data if data is not None else expenses
        for _, r in df.iterrows():
            table.insert("", tk.END, values=list(r))

    def add_expense():
        nonlocal expenses
        try:
            expenses.loc[len(expenses)] = [
                date.get(),
                category.get(),
                float(amount.get()),
                desc.get()
            ]
            refresh()
        except:
            messagebox.showerror("Error", "Invalid input")

    def delete_expense():
        nonlocal expenses
        sel = table.selection()
        if not sel:
            return
        idx = table.index(sel[0])
        expenses.drop(expenses.index[idx], inplace=True)
        expenses.reset_index(drop=True, inplace=True)
        refresh()

    def edit_expense(event):
        sel = table.selection()
        if not sel:
            return
        v = table.item(sel[0])["values"]
        date.delete(0, tk.END); date.insert(0, v[0])
        category.set(v[1])
        amount.delete(0, tk.END); amount.insert(0, v[2])
        desc.delete(0, tk.END); desc.insert(0, v[3])
        delete_expense()

    table.bind("<Double-1>", edit_expense)

    def filter_data(e=None):
        t = search.get().lower()
        f = expenses[expenses.apply(lambda r: t in str(r).lower(), axis=1)]
        refresh(f)

    search.bind("<KeyRelease>", filter_data)

    def save_csv():
        f = filedialog.asksaveasfilename(defaultextension=".csv")
        if f:
            expenses.to_csv(f, index=False)

    def load_csv():
        nonlocal expenses
        f = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv")])
        if f:
            expenses = pd.read_csv(f)
            refresh()

    def show_graph():
        if expenses.empty:
            return
        plt.style.use("dark_background")
        data = expenses.groupby("Category")["Amount"].sum()
        plt.figure(figsize=(7, 5))
        plt.bar(data.index, data.values, color=ACCENT)
        plt.title("Expense by Category")
        plt.tight_layout()
        plt.show()

    actions = tk.Frame(win, bg=BG)
    actions.pack(pady=12)

    def action_btn(t, c):
        b = tk.Button(
            actions,
            text=t,
            bg=BTN,
            fg=TEXT,
            width=16,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            command=c
        )
        b.pack(side="left", padx=8)
        b.bind("<Enter>", lambda e: b.config(bg=BTN_HOVER))
        b.bind("<Leave>", lambda e: b.config(bg=BTN))

    action_btn("➕  Add Expense", add_expense)
    action_btn("🗑  Delete", delete_expense)
    action_btn("💾  Save", save_csv)
    action_btn("📂  Load", load_csv)
    action_btn("📊  Graph", show_graph)

root.mainloop()
