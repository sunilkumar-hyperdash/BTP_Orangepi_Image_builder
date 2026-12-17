#!/usr/bin/env python3

import tkinter as tk
import sys

MAX_DIGITS = 5

root = tk.Tk()

# Fullscreen, no X11/Openbox title bar
root.overrideredirect(True)
root.attributes("-fullscreen", True)
root.geometry("1024x600+0+0")
root.configure(bg="#0879e8")

value = tk.StringVar(value="")


def update_display():
    display.config(text=value.get())


def press_digit(digit):
    current = value.get()

    if len(current) < MAX_DIGITS:
        value.set(current + str(digit))
        update_display()


def backspace():
    value.set(value.get()[:-1])
    update_display()


def clear():
    value.set("")
    update_display()

def submit():
    serial = value.get()

    if not serial:
        message.config(
            text="Please enter the serial number",
            fg="yellow"
        )
        return

    if not serial.isdigit() or len(serial) > 5:
        message.config(
            text="Enter numbers only (maximum 5 digits)",
            fg="yellow"
        )
        return

    # Switch keypad to confirmation screen
    show_confirmation(serial)


def show_confirmation(serial):
    # Hide keypad controls
    for widget in root.winfo_children():
        widget.pack_forget()

    confirm_title = tk.Label(
        root,
        text="Confirm Serial Number",
        font=("DejaVu Sans", 27, "bold"),
        fg="white",
        bg="#0879e8"
    )
    confirm_title.pack(pady=(65, 18))

    confirm_number = tk.Label(
        root,
        text=serial,
        font=("DejaVu Sans Mono", 46, "bold"),
        fg="black",
        bg="white",
        width=10,
        relief="sunken",
        bd=3
    )
    confirm_number.pack(pady=12)

    question = tk.Label(
        root,
        text="Do you want to use this serial number?",
        font=("DejaVu Sans", 15),
        fg="white",
        bg="#0879e8"
    )
    question.pack(pady=10)

    buttons = tk.Frame(root, bg="#0879e8")
    buttons.pack(pady=12)

    yes_button = tk.Button(
        buttons,
        text="YES",
        font=("DejaVu Sans", 22, "bold"),
        width=9,
        height=1,
        command=lambda: accept_serial(serial)
    )
    yes_button.pack(side="left", padx=20)

    no_button = tk.Button(
        buttons,
        text="NO",
        font=("DejaVu Sans", 20, "bold"),
        width=9,
        height=1,
        command=restore_keypad
    )
    no_button.pack(side="left", padx=20)


def accept_serial(serial):
    print(serial, flush=True)
    root.destroy()


def restore_keypad():
    # Simplest and safest way to return to keypad:
    root.destroy()
    sys.exit(2)


# ---------- HEADER ----------

title = tk.Label(
    root,
    text="BTS Device Serial Number",
    font=("DejaVu Sans", 25, "bold"),
    fg="white",
    bg="#0879e8"
)
title.pack(pady=(14, 3))

subtitle = tk.Label(
    root,
    text="Enter serial number (maximum 5 digits)",
    font=("DejaVu Sans", 18),
    fg="white",
    bg="#0879e8"
)
subtitle.pack(pady=(0, 8))


# ---------- DISPLAY ----------

display = tk.Label(
    root,
    text="",
    font=("DejaVu Sans Mono", 32, "bold"),
    bg="white",
    fg="black",
    width=12,
    height=1,
    relief="sunken",
    bd=3
)
display.pack(pady=(0, 8))


# ---------- KEYPAD ----------

keypad = tk.Frame(
    root,
    bg="#0879e8"
)
keypad.pack()


def make_button(text, row, column, command):
    button = tk.Button(
        keypad,
        text=text,
        command=command,
        font=("DejaVu Sans", 22, "bold"),
        width=7,
        height=1,
        bd=3,
        relief="raised",
        takefocus=False
    )

    button.grid(
        row=row,
        column=column,
        padx=8,
        pady=5
    )


make_button("1", 0, 0, lambda: press_digit(1))
make_button("2", 0, 1, lambda: press_digit(2))
make_button("3", 0, 2, lambda: press_digit(3))

make_button("4", 1, 0, lambda: press_digit(4))
make_button("5", 1, 1, lambda: press_digit(5))
make_button("6", 1, 2, lambda: press_digit(6))

make_button("7", 2, 0, lambda: press_digit(7))
make_button("8", 2, 1, lambda: press_digit(8))
make_button("9", 2, 2, lambda: press_digit(9))

make_button("CLEAR", 3, 0, clear)
make_button("0",     3, 1, lambda: press_digit(0))
make_button("⌫",     3, 2, backspace)


# ---------- OK ----------

ok_button = tk.Button(
    root,
    text="OK",
    command=submit,
    font=("DejaVu Sans", 22, "bold"),
    width=14,
    height=1,
    bd=4,
    relief="raised",
    takefocus=False
)
ok_button.pack(pady=(8, 2))


message = tk.Label(
    root,
    text="",
    font=("DejaVu Sans", 12, "bold"),
    fg="yellow",
    bg="#0879e8"
)
message.pack()


# Keep this screen above other installer windows
root.lift()
root.focus_force()

root.mainloop()
