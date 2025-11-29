from tkinter import *
from tkinter import messagebox
from tkcalendar import Calendar
from datetime import datetime, date
import os

# ================== MAIN WINDOW ==================
root = Tk()
root.title('Budget Manager')
root.config(bg='#223441')
root.resizable(width=False, height=False)

# Create two main containers
left_frame = Frame(root, bg='#223441', width=400, height=500)
right_frame = Frame(root, bg='#223441', width=400, height=500)

left_frame.grid(row=0, column=0, pady=20, padx=20)
right_frame.grid(row=0, column=1, pady=20, padx=20)

# ================== LISTBOX ==================
lb = Listbox(
    left_frame,
    width=35,
    height=18,
    borderwidth=0,
    selectmode=SINGLE,
    font=('Times', 14),
    bd=0,
    fg='#464646',
    highlightthickness=0,
    selectbackground='#a6a6a6',
    activestyle="none"
)
lb.grid(row=0, column=0)

# ================== INPUT FIELDS ==================
# Përshkrimi i shpenzimit
Label(right_frame, text="Përshkrimi:", bg='#223441', fg='white', font=('Times', 12)).grid(row=0, column=0, sticky=W)
desc_entry = Entry(right_frame, font=('Times', 12), width=25)
desc_entry.grid(row=1, column=0, sticky=W, pady=5)

# Shuma e shpenzimit
Label(right_frame, text="Shuma (€):", bg='#223441', fg='white', font=('Times', 12)).grid(row=2, column=0, sticky=W)
amount_entry = Entry(right_frame, font=('Times', 12), width=25)
amount_entry.grid(row=3, column=0, sticky=W, pady=5)

# Kalendari për datën
Label(right_frame, text="Data e shpenzimit:", bg='#223441', fg='white', font=('Times', 12)).grid(row=4, column=0, sticky=W)
cal = Calendar(right_frame, selectmode='day', date_pattern='mm/dd/yy')
cal.grid(row=5, column=0, sticky=W, pady=5)

today = date.today()

total_label = Label(right_frame, text="Totali: 0 €", bg='#223441', fg='white', font=('Times', 14, 'bold'))
total_label.grid(row=6, column=0, sticky=W, pady=10)

FILE_NAME = 'expenses.txt'


# ================== HELPERS ==================
def ensure_file_exists():
    if not os.path.exists(FILE_NAME):
        with open(FILE_NAME, 'w') as f:
            pass


def load_expenses():
    """Lexon shpenzimet nga file dhe i kthen si lista."""
    ensure_file_exists()
    expenses = []
    with open(FILE_NAME, 'r') as file:
        for line in file:
            line = line.strip()
            if not line:
                continue
            # format: description,amount,date
            parts = line.split(',')
            if len(parts) == 3:
                desc = parts[0]
                try:
                    amount = float(parts[1])
                except ValueError:
                    continue
                date_str = parts[2]
                expenses.append([desc, amount, date_str])
    return expenses


def refresh_listbox():
    """E pastron Listbox-in dhe i rishfaq të gjitha shpenzimet."""
    lb.delete(0, END)
    expenses = load_expenses()
    for e in expenses:
        lb.insert(END, f"{e[0]} - {e[1]}€ - {e[2]}")


def update_total_label():
    expenses = load_expenses()
    total = sum(e[1] for e in expenses)
    total_label.config(text=f"Totali: {total:.2f} €")


# ================== ACTIONS ==================
def add_expense():
    desc = desc_entry.get().strip()
    amount_str = amount_entry.get().strip()
    date_str = cal.get_date()

    if desc == "" or amount_str == "":
        messagebox.showwarning("Warning", "Ju lutem shkruani përshkrimin dhe shumën.")
        return

    try:
        amount = float(amount_str)
    except ValueError:
        messagebox.showwarning("Warning", "Shuma duhet të jetë numër (p.sh. 2.5).")
        return

    ensure_file_exists()
    filesize = os.path.getsize(FILE_NAME)

    with open(FILE_NAME, 'a') as file:
        line = f"{desc},{amount},{date_str}"
        if filesize == 0:
            file.write(line)
        else:
            file.write('\n' + line)

    # pastro fushat
    desc_entry.delete(0, END)
    amount_entry.delete(0, END)

    refresh_listbox()
    update_total_label()


def delete_expense():
    """Fshin shpenzimin e selektuar nga lista + file."""
    selected = lb.get(ANCHOR)
    if not selected:
        messagebox.showwarning("Warning", "Ju lutem zgjidhni një shpenzim për ta fshirë.")
        return

    # selected ka formën: desc - amount€ - date
    parts = selected.split(' - ')
    if len(parts) != 3:
        return
    desc_selected = parts[0]
    date_selected = parts[2]

    ensure_file_exists()
    with open(FILE_NAME, 'r') as inp, open('temp.txt', 'w') as out:
        for line in inp:
            line_strip = line.strip()
            if not line_strip:
                continue
            desc, amount, date_str = line_strip.split(',')
            # nëse përshkrimi + data përputhen me shpenzimin e selektuar, mos e shkruaj
            if not (desc == desc_selected and date_str == date_selected):
                out.write(line_strip + '\n')

    os.replace('temp.txt', FILE_NAME)

    refresh_listbox()
    update_total_label()


def check_days_difference():
    """Sa ditë kanë kaluar që nga shpenzimi i selektuar."""
    selected = lb.get(ANCHOR)
    if not selected:
        messagebox.showwarning("Warning", "Ju lutem zgjidhni një shpenzim.")
        return

    parts = selected.split(' - ')
    if len(parts) != 3:
        return

    date_str = parts[2]  # mm/dd/yy
    try:
        expense_date = datetime.strptime(date_str, '%m/%d/%y').date()
    except ValueError:
        messagebox.showwarning("Error", "Data nuk është në formatin e duhur.")
        return

    diff = today - expense_date
    messagebox.showinfo("Info", f"Kanë kaluar {diff.days} ditë nga ky shpenzim.")


def calculate_total():
    """Llogarit totalin e shpenzimeve (edhe pse labeli përditësohet, kjo është shtesë)."""
    update_total_label()
    messagebox.showinfo("Totali", total_label.cget("text"))


# ================== BUTTONS ==================
add_btn = Button(
    right_frame,
    text='Shto shpenzim',
    font=('Times', 12),
    width=20,
    bg='#c5f776',
    padx=10,
    pady=5,
    command=add_expense
)
add_btn.grid(row=7, column=0, sticky=W, pady=5)

del_btn = Button(
    right_frame,
    text='Fshi shpenzim',
    font=('Times', 12),
    width=20,
    bg='#ff8b61',
    padx=10,
    pady=5,
    command=delete_expense
)
del_btn.grid(row=8, column=0, sticky=W, pady=5)

days_btn = Button(
    right_frame,
    text='Sa ditë kanë kaluar?',
    font=('Times', 12),
    width=20,
    bg='#008CBA',
    padx=10,
    pady=5,
    command=check_days_difference
)
days_btn.grid(row=9, column=0, sticky=W, pady=5)

total_btn = Button(
    right_frame,
    text='Llogarit totalin',
    font=('Times', 12),
    width=20,
    bg='#f7d26b',
    padx=10,
    pady=5,
    command=calculate_total
)
total_btn.grid(row=10, column=0, sticky=W, pady=5)

# ================== LOAD DATA ON START ==================
refresh_listbox()
update_total_label()

root.mainloop()
