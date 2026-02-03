import tkinter as tk
from tkinter import ttk,messagebox
import random
import string
import json
import base64 

class PasswordManager:
    def __init__(self,master):
        self.master = master
        self.master.title("Password Manager")
        self.master.geometry("400x500")

        self.notebook= ttk.Notebook(master)
        self.notebook.pack(expand=True, fill="both", padx=10, pady=10)

        self.generator_frame = ttk.Frame(self.notebook)
        self.manager_frame = ttk.Frame(self.notebook)

        self.notebook.add(self.generator_frame, text="Generator")
        self.notebook.add(self.manager_frame, text="Manager")

        self.setup_generator()
        self.setup_manager()
        self.load_passwords()

    def setup_generator(self):
        self.length_var = tk.StringVar(value="12")
        self.uppercase_var = tk.BooleanVar(value=True)
        self.lowercase_var = tk.BooleanVar(value=True)
        self.digits_var = tk.BooleanVar(value=True)
        self.symbols_var = tk.BooleanVar(value=True)
        self.password_var = tk.StringVar()

        ttk.Label(self.generator_frame, text="Password Length:").pack(pady=5)
        ttk.Entry(self.generator_frame, textvariable=self.length_var, width=5).pack(pady=5)
        ttk.Checkbutton(self.generator_frame, text="Include Uppercase", variable=self.uppercase_var).pack(pady=5)
        ttk.Checkbutton(self.generator_frame, text="Include Lowercase", variable=self.lowercase_var).pack(pady=5)
        ttk.Checkbutton(self.generator_frame, text="Include Digits", variable=self.digits_var).pack(pady=5)
        ttk.Checkbutton(self.generator_frame, text="Include Symbols", variable=self.symbols_var).pack(pady=5)
        ttk.Button(self.generator_frame, text="Generate Password", command=self.generate_password).pack(pady=10)
        ttk.Entry(self.generator_frame, textvariable=self.password_var, width=30).pack(pady=5)
        ttk.Button(self.generator_frame, text="Copy to Clipboard", command=self.copy_to_clipboard).pack(pady=10)

    def setup_manager(self):
        self.service_var = tk.StringVar()
        self.username_var = tk.StringVar()
        self.password_var = tk.StringVar()

        ttk.Label(self.manager_frame, text="Service:").pack(pady=5)
        ttk.Entry(self.manager_frame, textvariable=self.service_var, width=30).pack(pady=5)

        ttk.Label(self.manager_frame, text="Username:").pack(pady=5)
        ttk.Entry(self.manager_frame, textvariable=self.username_var, width=30).pack(pady=5)

        ttk.Label(self.manager_frame, text="Password:").pack(pady=5)
        ttk.Entry(self.manager_frame, textvariable=self.password_var, width=30).pack(pady=5)

        ttk.Button(self.manager_frame, text="Save Password", command=self.save_password).pack(pady=10)

        self.password_tree = ttk.Treeview(self.manager_frame, columns=("Service", "Username"), show="headings", height=10)
        self.password_tree.heading("Service", text="Service")
        self.password_tree.heading("Username", text="Username")
        self.password_tree.pack(pady=10, fill="both", expand=True)

    def generate_password(self):
        length = int(self.length_var.get())
        characters = ""
        if self.uppercase_var.get():
            characters += string.ascii_uppercase
        if self.lowercase_var.get():
            characters += string.ascii_lowercase
        if self.digits_var.get():
            characters += string.digits
        if self.symbols_var.get():
            characters += string.punctuation

        if not characters:
            messagebox.showwarning("Warning", "Select at least one character type!")
            return

        password = ''.join(random.choice(characters) for _ in range(length))
        self.password_var.set(password)
        
    def copy_to_clipboard(self):
            self.master.clipboard_clear()
            self.master.clipboard_append(self.password_var.get())
            self.master.update()
    
    def save_password(self):
            service = self.service_var.get()
            username = self.username_var.get()
            password = self.password_var.get()
    
            if service and username and password:
                encrypted_password = self.encrypt(password)
                self.passwords[service] = {"username": username,"password": encrypted_password}
                self.save_passwords_to_file()
                self.update_password_tree()
                messagebox.showinfo("Success", "Password saved successfully!")
                self.service_var.set("")
                self.username_var.set("")
                self.password_var.set("")
            else:
                messagebox.showerror("Error", "All fields are required!")
    
    def load_passwords(self):
            try:
                with open("passwords.json", "r") as f:
                    self.passwords = json.load(f)
            except FileNotFoundError:
                self.passwords = {}
            self.update_password_tree()
    
    def save_passwords_to_file(self):
            with open("passwords.json", "w") as f:
                json.dump(self.passwords, f)
    
    def update_password_tree(self):
        self.password_tree.delete(*self.password_tree.get_children())
        for service, data in self.passwords.items():
            self.password_tree.insert("", "end", values=(service, data["username"]))
    
    def on_tree_double_click(self, event):
            selected_item = self.password_tree.selection()[0]
            service = self.password_tree.item(selected_item, "values")[0]
            username = self.passwords[service]["username"]  
            encrypted_password = self.passwords[service]["password"]
            decrypted_password = self.decrypt(encrypted_password)
            messagebox.showinfo("Password", f"Service: {service}\nUsername: {username}\nPassword: {decrypted_password}")
    
    def encrypt(self, password):
            return base64.b64encode(password.encode()).decode()
    
    def decrypt(self, encrypted_password):
            return base64.b64decode(encrypted_password.encode()).decode()

if __name__ == "__main__":
    root = tk.Tk()
    app = PasswordManager(root)
    root.mainloop()