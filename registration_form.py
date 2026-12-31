import csv
import os
import random
from datetime import datetime
import tkinter as tk
import unicodedata
from tkinter import messagebox, ttk
BACKUP_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "registration_backup.csv")
BG, CARD, BLUE = "#e8eefc", "white", "#2563eb"
FONT = ("Segoe UI", 11)
HOBBIES = [["Dancing", "Painting"],
           ["Cooking", "Gardening"],
           ["Listening Music", "Reading Books"]]


class Background(tk.Canvas):
    """Chalte hue bubbles wala background."""

    def __init__(self, parent, width, height):
        super().__init__(parent, bg="#1e3a8a", highlightthickness=0)
        self.bubbles = []
        for _ in range(30):
            x, y = random.randint(0, width), random.randint(0, height)
            size = random.randint(10, 50)
            item = self.create_oval(x, y, x + size, y + size, width=2,
                                    outline=random.choice(["#60a5fa", "#93c5fd", "#c4b5fd"]))
            self.bubbles.append((item, random.uniform(0.3, 1.5)))
        self.animate()

    def animate(self):
        for item, speed in self.bubbles:
            self.move(item, 0, -speed)
            if self.coords(item)[3] < 0:          # upar gaya to neeche se wapas
                self.move(item, 0, self.winfo_height() + 60)
        self.after(30, self.animate)


def is_name(text):
    """Sirf akshar (Hindi bhi), space aur dot."""
    return bool(text) and text[0].isalpha() and all(
        ch in " ." or unicodedata.category(ch)[0] in "LM" for ch in text)


class RegistrationForm:
    def __init__(self, root):
        self.root = root
        root.title("Registration Form")
        root.geometry("680x660")
        root.resizable(True, True)
        Background(root, 680, 660).place(relwidth=1, relheight=1)

        self.gender = tk.StringVar()
        self.hobbies = {}

        self.edit_index = None             # None = naya record
        self.show_form()

    def new_page(self, title):
        """Ek naya page (card) usi window me, background ke upar."""
        page = tk.Frame(self.root, bg=CARD)
        page.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(page, text=title, bg=BLUE, fg="white",
                 font=("Segoe UI", 18, "bold"), pady=8).pack(fill="x")
        body = tk.Frame(page, bg=CARD, padx=24, pady=12)
        body.pack()
        return page, body

    def show_form(self):
        self.gender.set("")
        self.hobbies = {}
        self.page, self.card = self.new_page("Registration Form")
        self.create_fields()
        self.name.focus()
        self.fit_window()

    def fit_window(self):
        """Window itni badi rakho ki poora page dikhe."""
        self.root.update_idletasks()
        width = max(680, self.page.winfo_reqwidth() + 40)
        height = max(660, self.page.winfo_reqheight() + 40)
        self.root.geometry(f"{width}x{height}")

    def label(self, text, row):
        tk.Label(self.card, text=text, bg=CARD, font=(FONT[0], 11, "bold")).grid(
            row=row, column=0, sticky="nw", pady=5, padx=(0, 12))

    def entry(self, text, row):
        self.label(text, row)
        box = tk.Entry(self.card, font=FONT, width=30, relief="solid", bd=1,
                       highlightthickness=2, highlightcolor=BLUE)
        box.grid(row=row, column=1, sticky="w", pady=5, ipady=2)
        return box

    def check(self, parent, text, **options):
        return tk.Checkbutton(parent, text=text, bg=CARD, font=FONT,
                              activebackground=BG, cursor="hand2", **options)

    def create_fields(self):
        self.name = self.entry("Name", 0)
        self.father = self.entry("Father's Name", 1)

        self.label("Address", 2)
        self.address = tk.Text(self.card, font=FONT, width=30, height=2,
                               relief="solid", bd=1,
                               highlightthickness=2, highlightcolor=BLUE)
        self.address.grid(row=2, column=1, sticky="w", pady=5)

        # Gender: checkbox, lekin ek hi select hoga
        self.label("Gender", 3)
        frame = tk.Frame(self.card, bg=CARD)
        frame.grid(row=3, column=1, sticky="w")
        for g in ("Male", "Female", "Others"):
            self.check(frame, g, variable=self.gender,
                       onvalue=g, offvalue="").pack(side="left")

        # Hobbies: nested loop
        self.label("Hobbies", 4)
        frame = tk.Frame(self.card, bg=CARD)
        frame.grid(row=4, column=1, sticky="w")
        for r, row in enumerate(HOBBIES):
            for c, hobby in enumerate(row):
                var = tk.BooleanVar()
                self.hobbies[hobby] = var
                self.check(frame, hobby, variable=var).grid(row=r, column=c, sticky="w")

        self.mobile = self.entry("Mobile Number", 5)

        button = tk.Button(self.card, text="SUBMIT", bg=BLUE, fg="white",
                           font=("Segoe UI", 12, "bold"), relief="flat",
                           cursor="hand2", command=self.submit)
        button.grid(row=6, column=1, sticky="ew", pady=(10, 4), ipady=4)
        tk.Button(self.card, text="VIEW DATA", font=("Segoe UI", 11, "bold"),
                  bg=BG, fg=BLUE, relief="flat", cursor="hand2",
                  command=self.view_data).grid(
            row=6, column=0, sticky="ew", padx=(0, 12), pady=(10, 4), ipady=4)
        self.submit_button = button
        button.bind("<Enter>", lambda e: button.config(bg="#1d4ed8"))
        button.bind("<Leave>", lambda e: button.config(bg=BLUE))

    def submit(self):
        name = self.name.get().strip()
        father = self.father.get().strip()
        address = self.address.get("1.0", "end").strip()
        mobile = self.mobile.get().strip()
        hobbies = [h for h, var in self.hobbies.items() if var.get()]

        fields = [("Name", name), ("Father's Name", father), ("Address", address),
                  ("Gender", self.gender.get()), ("Hobbies", hobbies),
                  ("Mobile Number", mobile)]
        missing = [label for label, value in fields if not value]

        if missing:
            error = "Please fill in the following:\n\n- " + "\n- ".join(missing)
        elif not (is_name(name) and is_name(father)):
            error = "Name and Father's Name should contain letters only."
        elif len(address) < 5:
            error = "Please enter your full address."
        elif not (len(mobile) == 10 and mobile.isascii() and mobile.isdigit()
                  and mobile[0] in "6789"):
            error = "Please enter a valid 10-digit mobile number."
        else:
            self.show_details([("Name", name), ("Father's Name", father),
                               ("Address", address), ("Gender", self.gender.get()),
                               ("Hobbies", ", ".join(hobbies)), ("Mobile", mobile)])
            return
        messagebox.showwarning("Incomplete or invalid details", error)

    def read_rows(self):
        """CSV ki saari rows (pehli row heading). Error par None."""
        try:
            with open(BACKUP_FILE, newline="", encoding="utf-8-sig") as file:
                return list(csv.reader(file))
        except FileNotFoundError:
            return []
        except (OSError, UnicodeError, csv.Error):
            messagebox.showerror("Backup", "Could not read the backup file.")
            return None

    def write_rows(self, rows):
        """Pehle temp file likho, phir asli file badlo (data safe rahe)."""
        try:
            with open(BACKUP_FILE + ".tmp", "w", newline="", encoding="utf-8-sig") as file:
                csv.writer(file).writerows(rows)
            os.replace(BACKUP_FILE + ".tmp", BACKUP_FILE)
        except OSError:
            messagebox.showerror("Backup", "Could not save. If the CSV file is open "
                                 "in Excel, close it and try again.")
            return False
        return True

    def save_backup(self, details):
        """Naya record jodta hai ya purana record badalta hai."""
        rows = self.read_rows()
        if rows is None:
            return False
        if not rows:
            rows = [["Date"] + [key for key, _ in details]]
        values = [value for _, value in details]
        if self.edit_index is None:
            rows.append([datetime.now().strftime("%d-%m-%Y %H:%M")] + values)
        else:
            old_date = rows[self.edit_index][0]
            rows[self.edit_index] = [old_date] + values
        return self.write_rows(rows)

    def edit_record(self, index):
        """Purana data form me wapas bharta hai."""
        rows = self.read_rows()
        if not rows:
            return
        _, name, father, address, gender, hobbies, mobile = rows[index]
        self.edit_index = index
        self.page.destroy()
        self.show_form()
        self.name.insert(0, name)
        self.father.insert(0, father)
        self.address.insert("1.0", address)
        self.gender.set(gender)
        for hobby in hobbies.split(", "):
            if hobby in self.hobbies:
                self.hobbies[hobby].set(True)
        self.mobile.insert(0, mobile)
        self.submit_button.config(text="UPDATE")

    def delete_record(self, index):
        if not messagebox.askyesno("Delete", "Do you want to delete this record?"):
            return
        rows = self.read_rows()
        if not rows:
            return
        del rows[index]
        if self.write_rows(rows):
            self.view_data()

    def view_data(self):
        """Saare saved records dikhata hai."""
        rows = self.read_rows()
        if rows is None:
            return
        if not rows:
            messagebox.showinfo("View Data", "No data has been saved yet.")
            return
        self.edit_index = None

        self.page.destroy()
        header, records = rows[0], rows[1:]
        self.page, body = self.new_page(f"Saved Records: {len(records)}")

        box = tk.Frame(body, width=600, height=320, bg=CARD)
        box.pack()
        box.pack_propagate(False)
        table = ttk.Treeview(box, columns=header, show="headings")
        for r_scroll, side, fill in ((table.xview, "bottom", "x"),
                                     (table.yview, "right", "y")):
            bar = ttk.Scrollbar(box, command=r_scroll,
                                orient="horizontal" if fill == "x" else "vertical")
            bar.pack(side=side, fill=fill)
            table.config(**{fill + "scrollcommand": bar.set})
        table.pack(side="left", fill="both", expand=True)

        for column in header:
            table.heading(column, text=column)
            table.column(column, width=140, stretch=False)
        for index, record in enumerate(records, start=1):     # index = CSV row
            table.insert("", "end", iid=str(index),
                         values=[v.replace("\n", " ") for v in record])

        def selected(action):
            if table.selection():
                action(int(table.selection()[0]))
            else:
                messagebox.showinfo("Select", "Please click a record in the table first.")

        actions = tk.Frame(body, bg=CARD)
        actions.pack(fill="x", pady=(10, 0))
        for text, color, action in (("EDIT", "#d97706", self.edit_record),
                                    ("DELETE", "#dc2626", self.delete_record)):
            tk.Button(actions, text=text, bg=color, fg="white", relief="flat",
                      font=("Segoe UI", 12, "bold"), cursor="hand2",
                      command=lambda a=action: selected(a)).pack(
                side="left", expand=True, fill="x", padx=4, ipady=3)

        tk.Button(body, text="BACK TO FORM", bg=BLUE, fg="white", relief="flat",
                  font=("Segoe UI", 12, "bold"), cursor="hand2",
                  command=self.new_form).pack(fill="x", pady=(12, 4), ipady=4)

    def show_details(self, details):
        if not self.save_backup(details):
            return
        self.page.destroy()                       # form wala page band
        self.page, body = self.new_page("Submitted Details")
        for i, (key, value) in enumerate(details):
            tk.Label(body, text=key + ":", bg=CARD, font=(FONT[0], 11, "bold")).grid(
                row=i, column=0, sticky="nw", pady=6)
            tk.Label(body, text=value, bg=CARD, font=FONT, wraplength=300,
                     justify="left").grid(row=i, column=1, sticky="w", padx=16)
        tk.Button(body, text="NEW FORM", bg=BLUE, fg="white", relief="flat",
                  font=("Segoe UI", 12, "bold"), cursor="hand2",
                  command=self.new_form).grid(
            row=len(details), column=0, columnspan=2, sticky="ew", pady=(14, 4), ipady=4)

    def new_form(self):
        self.edit_index = None
        self.page.destroy()
        self.show_form()


if __name__ == "__main__":
    root = tk.Tk()
    app = RegistrationForm(root)
    root.mainloop()
