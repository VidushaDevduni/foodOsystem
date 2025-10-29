import tkinter as tk
import sqlite3
from tkinter import messagebox
from tkinter import ttk

# Establish connection to the SQLite database
conn = sqlite3.connect('food_order.db')
c = conn.cursor()

# Create tables if they don't exist
c.execute('''CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                username TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL
            )''')

c.execute('''CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY,
                user_id INTEGER NOT NULL,
                item TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                FOREIGN KEY(user_id) REFERENCES users(id)
            )''')

# Dummy data for restaurants and menus
restaurants = {
    1: {"name": "Pizza Palace", "menu": {"Margherita Pizza": 10.99, "Pepperoni Pizza": 12.99, "Veggie Supreme Pizza": 11.99}},
    2: {"name": "Sushi Heaven", "menu": {"California Roll": 8.99, "Spicy Tuna Roll": 9.99, "Salmon Nigiri": 6.99}},
    3: {"name": "Burger Barn", "menu": {"Classic Burger": 9.99, "Cheeseburger": 10.99, "Veggie Burger": 8.99}}
}

# Function to register a new user
def register_user(username, password):
    try:
        c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
        conn.commit()
        messagebox.showinfo("Registration Successful", "You have been successfully registered!")
    except sqlite3.IntegrityError:
        messagebox.showerror("Registration Error", "Username already exists. Please choose a different one.")

# Dummy function for user authentication
def authenticate(username, password):
    c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
    return c.fetchone() is not None

# Dummy function for placing orders
def place_order(user_id, item, quantity):
    c.execute("INSERT INTO orders (user_id, item, quantity) VALUES (?, ?, ?)", (user_id, item, quantity))
    conn.commit()
    messagebox.showinfo("Order Placed", f"Order placed successfully! You ordered {quantity} {item}(s).")

class FoodOrderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Food Ordering System")
        self.root.geometry("400x300")

        self.create_widgets()
        self.cart = []

    def create_widgets(self):
        self.label_username = tk.Label(self.root, text="Username:")
        self.label_username.pack()
        self.entry_username = tk.Entry(self.root)
        self.entry_username.pack()

        self.label_password = tk.Label(self.root, text="Password:")
        self.label_password.pack()
        self.entry_password = tk.Entry(self.root, show="*")
        self.entry_password.pack()

        self.btn_register = tk.Button(self.root, text="Register", command=self.register)
        self.btn_register.pack()

        self.btn_login = tk.Button(self.root, text="Login", command=self.login)
        self.btn_login.pack()

    def register(self):
        username = self.entry_username.get()
        password = self.entry_password.get()

        if username and password:
            register_user(username, password)
        else:
            messagebox.showerror("Registration Error", "Please enter both username and password.")

    def login(self):
        username = self.entry_username.get()
        password = self.entry_password.get()

        if authenticate(username, password):
            self.show_restaurants(username)
        else:
            messagebox.showerror("Login Failed", "Invalid username or password.")

    def show_restaurants(self, username):
        self.clear_widgets()

        self.label_restaurants = tk.Label(self.root, text="Available Restaurants:")
        self.label_restaurants.pack()

        for id, restaurant in restaurants.items():
            tk.Button(self.root, text=restaurant["name"], command=lambda id=id: self.show_menu(username, id)).pack()

    def show_menu(self, username, restaurant_id):
        self.clear_widgets()

        restaurant = restaurants[restaurant_id]
        self.label_menu = tk.Label(self.root, text=f"Menu for {restaurant['name']}:")
        self.label_menu.pack()

        for item, price in restaurant["menu"].items():
            tk.Label(self.root, text=f"{item} - ${price}").pack()
            quantity_var = tk.IntVar(value=0)
            quantity_entry = tk.Entry(self.root, textvariable=quantity_var)
            quantity_entry.pack()
            tk.Button(self.root, text="Add to Cart", command=lambda item=item, price=price, quantity_var=quantity_var: self.add_to_cart(username, item, price, quantity_var)).pack()

    def add_to_cart(self, username, item, price, quantity_var):
        quantity = quantity_var.get()
        if quantity > 0:
            place_order(username, item, quantity)
            self.cart.append({"item": item, "price": price, "quantity": quantity})
            messagebox.showinfo("Item Added", f"{quantity} {item}(s) added to cart.")
        else:
            messagebox.showerror("Invalid Quantity", "Please enter a valid quantity.")

    def clear_widgets(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def show_cart(self):
        self.clear_widgets()

        self.label_cart = tk.Label(self.root, text="Your Cart:")
        self.label_cart.pack()

        # Create a frame to hold the Treeview widget
        frame = tk.Frame(self.root)
        frame.pack(pady=10)

        # Create a Treeview widget
        self.tree = ttk.Treeview(frame, columns=("Item", "Price", "Quantity"), show="headings")
        self.tree.heading("Item", text="Item")
        self.tree.heading("Price", text="Price")
        self.tree.heading("Quantity", text="Quantity")
        self.tree.pack()

        # Populate tree with cart items
        for item in self.cart:
            self.tree.insert("", "end", values=(item["item"], f"${item['price']}", item["quantity"]))

def main():
    root = tk.Tk()
    app = FoodOrderApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()


