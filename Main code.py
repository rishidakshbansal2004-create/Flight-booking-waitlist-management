import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
import csv
import random
from collections import deque
import threading
from datetime import datetime

# ----------------- Load Flights -----------------
def load_flights(filename="flights.csv"):
    flights = {}
    with open(filename, newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            flight_id = row["flight_id"]
            flights[flight_id] = {
                "source": row["source"].lower(),
                "destination": row["destination"].lower(),
                "duration": float(row["duration"]),
                "price": int(row["price"]),
                "total_seats": int(row["total_seats"]),
                "available_seats": row["available_seats"].split(",") if row["available_seats"] else [],
                "date": row["date"]
            }
    return flights

def update_flight_csv(flight_id, seats_to_remove=None, seats_to_add=None, filename="flights.csv"):
    rows = []
    with open(filename, newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["flight_id"] == flight_id:
                current_seats = row["available_seats"].split(",") if row["available_seats"] else []
                if seats_to_remove:
                    current_seats = [s for s in current_seats if s not in seats_to_remove]
                if seats_to_add:
                    current_seats += seats_to_add
                row["available_seats"] = ",".join(current_seats)
            rows.append(row)
    with open(filename, "w", newline='') as f:
        writer = csv.DictWriter(f, fieldnames=reader.fieldnames)
        writer.writeheader()
        writer.writerows(rows)

# ----------------- Load and Save Tickets -----------------
def load_tickets(filename="tickets.csv"):
    tickets = {}
    try:
        with open(filename, newline='') as f:
            reader = csv.DictReader(f)
            for row in reader:
                ticket_no = row["ticket_no"]
                passengers = eval(row["passengers"])
                seats = eval(row["seats"])
                flight_ids = row["flight_ids"].split(",")
                route = row["route"].split("->")
                tickets[ticket_no] = {
                    "passengers": passengers,
                    "status": row["status"],
                    "flight_ids": flight_ids,
                    "route": route,
                    "seats": seats
                }
    except FileNotFoundError:
        pass
    return tickets

def save_tickets(tickets, filename="tickets.csv"):
    with open(filename, "w", newline='') as f:
        fieldnames = ["ticket_no", "status", "flight_ids", "route", "passengers", "seats"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for tid, t in tickets.items():
            writer.writerow({
                "ticket_no": tid,
                "status": t["status"],
                "flight_ids": ",".join(t["flight_ids"]),
                "route": "->".join(t["route"]),
                "passengers": str(t["passengers"]),
                "seats": str(t["seats"])
            })

# ----------------- Load and Save Waitlists -----------------
def load_waitlists(filename="waitlists.csv"):
    waitlists = {}
    try:
        with open(filename, newline='') as f:
            reader = csv.DictReader(f)
            for row in reader:
                key = tuple(row["route_key"].split(","))
                queue_list = deque(row["tickets"].split(",")) if row["tickets"] else deque()
                waitlists[key] = queue_list
    except FileNotFoundError:
        pass
    return waitlists

def save_waitlists(waitlists, filename="waitlists.csv"):
    with open(filename, "w", newline='') as f:
        fieldnames = ["route_key", "tickets"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for route_key, queue in waitlists.items():
            writer.writerow({
                "route_key": ",".join(route_key),
                "tickets": ",".join(queue)
            })

# ----------------- Initialize Data -----------------
flights_data = load_flights()
tickets = load_tickets()
waitlists = load_waitlists()
paths = []

# ----------------- DFS -----------------
def dfs(current, destination, path, duration, price, flight_path, paths_list, depth=0, max_depth=2):
    path.append(current)
    if current == destination:
        paths_list.append({"route": path.copy(), "price": price, "duration": duration, "flight_ids": flight_path.copy()})
    else:
        for fid, f in flights_data.items():
            if f["source"] == current and f["destination"] not in path:
                dfs(f["destination"], destination, path, duration + f["duration"], price + f["price"],
                    flight_path + [fid], paths_list, depth+1, max_depth)
    path.pop()

# ----------------- Merge Sort -----------------
def merge_sort(arr, key):
    if len(arr) <= 1:
        return arr
    mid = len(arr)//2
    left = merge_sort(arr[:mid], key)
    right = merge_sort(arr[mid:], key)
    return merge(left, right, key)

def merge(left, right, key):
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i][key] <= right[j][key]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result

# ----------------- GUI -----------------
root = tk.Tk()
root.title("Flight Booking System")
root.geometry("700x750")

def clear_window():
    for widget in root.winfo_children():
        widget.destroy()

# ----------------- Home Screen -----------------
def show_home():
    clear_window()
    root.config(bg="#d5dfe8")
    tk.Label(root, text="BOOK YOUR FLIGHT:", bg="#d9e70c").grid(row=0, column=0, pady=30)
    tk.Label(root, text="Source:", bg="#d5dfe8").grid(row=1, column=1, pady=5, sticky="e")
    tk.Label(root, text="Destination:", bg="#d5dfe8").grid(row=2, column=1, pady=5, sticky="e")
    tk.Label(root, text="Date (YYYY-MM-DD):", bg="#d5dfe8").grid(row=3, column=1, pady=5, sticky="e")
    tk.Label(root, text="People:", bg="#d5dfe8").grid(row=4, column=1, pady=5, sticky="e")
    global source_entry, dest_entry, people_entry, date_entry
    source_entry = tk.Entry(root)
    source_entry.grid(row=1, column=2, pady=5)
    dest_entry = tk.Entry(root)
    dest_entry.grid(row=2, column=2, pady=5)
    date_entry = tk.Entry(root)
    date_entry.grid(row=3, column=2, pady=5)
    people_entry = tk.Entry(root)
    people_entry.grid(row=4, column=2, pady=5)

    tk.Button(root, text="Search Flights", bg="#6bc4e2", command=start_search_thread).grid(row=5, column=2, pady=10)
    tk.Button(root, text="Check Ticket / Cancel", bg="#D63737", command=show_ticket_search).grid(row=6, column=2, pady=5)

# ----------------- Threaded Search -----------------
def start_search_thread():
    try:
        source = source_entry.get().strip().lower()
        dest = dest_entry.get().strip().lower()
        people = int(people_entry.get())
        date_filter = date_entry.get().strip()

        if date_filter:
            try:
                datetime.strptime(date_filter, "%Y-%m-%d")
            except ValueError:
                messagebox.showerror("Error", "Enter date in correct format: YYYY-MM-DD")
                return

        threading.Thread(target=search_flights_thread, args=(source, dest, people, date_filter), daemon=True).start()
    except:
        messagebox.showerror("Error", "Enter valid number of people")

def search_flights_thread(source, dest, people, date_filter):
    global paths, last_routes
    paths = []
    dfs(source, dest, [], 0, 0, [], paths, max_depth=2)
    if date_filter:
        paths = [p for p in paths if all(flights_data[fid]["date"] == date_filter for fid in p["flight_ids"])]
    paths_sorted = merge_sort(paths, 'price')[:10]
    last_routes = paths_sorted[:]
    root.after(0, lambda: show_routes(people, paths_sorted))

# ----------------- Show Routes -----------------
def show_routes(people, routes):
    global last_routes
    last_routes = routes[:]
    clear_window()
    root.config(bg="#f0fff0")
    if not routes:
        tk.Label(root, text="No flights found", bg="#f0fff0").pack(pady=10)
        tk.Button(root, text="Back", bg="#add8e6", command=show_home).pack(pady=5)
        return
    tk.Label(root, text="Select Route:", bg="#f0fff0").pack(pady=5)
    sort_choice = tk.StringVar(value="price")
    def sort_routes():
        key = sort_choice.get()
        display_routes(merge_sort(routes, key))
    tk.Radiobutton(root, text="Sort by Price", variable=sort_choice, value="price", bg="#f0fff0").pack()
    tk.Radiobutton(root, text="Sort by Duration", variable=sort_choice, value="duration", bg="#f0fff0").pack()
    tk.Button(root, text="Sort Routes", bg="#add8e6", command=sort_routes).pack(pady=5)
    def display_routes(routes_to_display):
        for widget in root.winfo_children():
            if isinstance(widget, tk.Button) and widget.cget("text") not in ["Sort Routes", "Back to Home"]:
                widget.destroy()
        for p in routes_to_display:
            route = " -> ".join(p["route"])
            flight_ids = ",".join(p["flight_ids"])
            tickets_left_list = [len(flights_data[fid]["available_seats"]) for fid in p["flight_ids"]]
            tickets_left = min(tickets_left_list) if tickets_left_list else 0
            def make_cmd(p=p, people=people):
                if tickets_left >= people:
                    return lambda: select_seats_leg(p, people, 0, [])
                else:
                    return lambda: show_passengers(p, people,[],waitlist=True)
            tk.Button(root, text=f"{route} | Flight ID(s): {flight_ids} | Price: {p['price']} | Duration: {p['duration']:.2f} | Tickets Left: {tickets_left}",
                      bg="#15df3a"if tickets_left>=people else "#e51919",
                     command=make_cmd()).pack(pady=2)
    display_routes(routes)
    tk.Button(root, text="Back to Home", bg="#add8e6", command=show_home).pack(pady=10)

# ----------------- Seat Selection per Leg -----------------
def select_seats_leg(path, people, leg_index, seats_so_far):
    flight_ids = path['flight_ids']
    fid = flight_ids[leg_index]
    clear_window()
    root.config(bg="#f0f5ff")
    tk.Label(root, text=f"Select Seats for Flight {fid}", bg="#f0f5ff", font=("Arial", 12, "bold")).pack(pady=5)
    seat_frame = tk.Frame(root, bg="#f0f5ff")
    seat_frame.pack(pady=10)
    seats = flights_data[fid]["available_seats"]
    selected = []
    rows = ["A","B","C","D","E","F"]
    cols = ["1","2","3","4","5"]
    def seat_click(seat_id, btn):
        if seat_id in selected:
            selected.remove(seat_id)
            btn.config(bg="green")
        else:
            if len(selected) < people:
                selected.append(seat_id)
                btn.config(bg="blue")
            else:
                messagebox.showwarning("Limit reached", f"Select only {people} seats for this flight")
    for r in range(6):
        for c in range(5):
            seat_id = rows[r] + cols[c]
            color = "green" if seat_id in seats else "red"
            state = "normal" if seat_id in seats else "disabled"
            btn = tk.Button(seat_frame, text=seat_id, width=4, height=2, bg=color, state=state)
            btn.grid(row=r, column=c, padx=2, pady=2)
            if state == "normal":
                btn.config(command=lambda b=btn, s=seat_id: seat_click(s, b))
    def next_leg():
        if len(selected) != people:
            messagebox.showerror("Error", f"Select {people} seats for this flight")
            return
        seats_so_far.append(selected.copy())
        if leg_index + 1 < len(flight_ids):
            select_seats_leg(path, people, leg_index + 1, seats_so_far)
        else:
            show_passengers(path, people, seats_so_far)
    tk.Button(root, text="Next", bg="#add8e6", command=next_leg).pack(pady=5)
    tk.Button(root, text="Back to Routes", bg="#ffcccb", command=lambda: show_routes(people, last_routes)).pack(pady=5)

# ----------------- Passenger Info -----------------
def show_passengers(path, people, seats_selected,waitlist=False):
    clear_window()
    root.config(bg="#fff0f5")
    tk.Label(root, text=f"Booking: {' -> '.join(path['route'])}", bg="#fff0f5").pack(pady=5)
    passenger_entries_local = []
    for i in range(people):
        tk.Label(root, text=f"Enter Passenger {i+1} details:", bg="#fff0f5").pack()
        tk.Label(root, text="First Name", bg="#fff0f5").pack()
        fn = tk.Entry(root)
        fn.pack(pady=2)
        tk.Label(root, text="Last Name", bg="#fff0f5").pack()
        ln = tk.Entry(root)
        ln.pack(pady=2)
        tk.Label(root, text="Select Gender").pack()
        gender = ttk.Combobox(root, values=["Male","Female","Other"])
        gender.set("Male")
        gender.pack(pady=2)
        passenger_entries_local.append((fn, ln, gender))
    def proceed_to_booking():
        passengers_data = []
        for idx, (fn, ln, gender) in enumerate(passenger_entries_local):
            first, last, g = fn.get(), ln.get(), gender.get()
            if not first or not last or not g:
                messagebox.showerror("Error", "Please fill all passenger details before proceeding.")
                return
            passengers_data.append({"firstname": first, "lastname": last, "gender": g})
        handle_booking(path, passengers_data, seats_selected,waitlist)
    tk.Button(root, text="Confirm Booking", bg="#add8e6", command=proceed_to_booking).pack(pady=10)
    tk.Button(root, text="Back to Routes", bg="#ffcccb", command=lambda: show_routes(people, last_routes)).pack(pady=5)

# ----------------- Booking & Waitlist -----------------
def handle_booking(path, passengers_data, seats_selected,waitlist=False):
    flight_ids = path['flight_ids']
    group_ticket_no = f"{flight_ids[0]}-{random.randint(1000,9999)}"
    if waitlist:
        tickets[group_ticket_no] = {
            "passengers": passengers_data,
            "status": "Waitlisted",
            "flight_ids": path['flight_ids'],
            "route": path['route'],
            "seats": [None] * len(path['flight_ids'])
        }
        if tuple(path['flight_ids']) not in waitlists:
            waitlists[tuple(path['flight_ids'])] = deque()
        waitlists[tuple(path['flight_ids'])].append(group_ticket_no)
        save_tickets(tickets)
        save_waitlists(waitlists)
        messagebox.showinfo("Waitlist", f"Seats not available. Your group is waitlisted.\nTicket No: {group_ticket_no}")
        show_home()
        return
    enough_seats = all(len(seats_selected[i])==len(passengers_data) for i in range(len(flight_ids)))
    tickets[group_ticket_no] = {
        "passengers": passengers_data,
        "status": "Confirmed" if enough_seats else "Waitlisted",
        "flight_ids": flight_ids,
        "route": path['route'],
        "seats": seats_selected if enough_seats else [None]*len(flight_ids)
    }
    save_tickets(tickets)
    save_waitlists(waitlists)
    if enough_seats:
        for i, fid in enumerate(flight_ids):
            update_flight_csv(fid, seats_to_remove=seats_selected[i])
        flights_data.update(load_flights())
        show_confirm(path, group_ticket_no)
    else:
        if tuple(flight_ids) not in waitlists:
            waitlists[tuple(flight_ids)] = deque()
        waitlists[tuple(flight_ids)].append(group_ticket_no)
        save_tickets(tickets)
        save_waitlists(waitlists)
        messagebox.showinfo("Waitlist", f"Seats not available. Your group is waitlisted.\nTicket No: {group_ticket_no}")
        show_home()

# ----------------- Show Confirmation -----------------
def show_confirm(path,group_ticket_no):
    clear_window()
    t = tickets[group_ticket_no]
    root.config(bg="#e6e6fa")
    tk.Label(root, text="Booking Confirmed!", bg="#e6e6fa", font=("Arial", 16, "bold")).pack(pady=10)

    # Display ticket info
    tk.Label(root, text=f"Ticket No: {group_ticket_no}", bg="#e6e6fa").pack()
    tk.Label(root, text=f"Flight No: {', '.join(t['flight_ids'])}", bg="#e6e6fa").pack(pady=5)
    tk.Label(root, text=f"Route: {' -> '.join(t['route'])}", bg="#e6e6fa").pack(pady=5)
    tk.Label(root, text=f"Status: {t['status']}", bg="#e6e6fa").pack(pady=5)

    # Passenger details
    tk.Label(root, text="Passengers:", bg="#e6e6fa", font=("Arial", 12, "underline")).pack(pady=5)
    for p in t["passengers"]:
        tk.Label(root, text=f"{p['firstname']} {p['lastname']} | {p['gender']}", bg="#e6e6fa").pack()

    # Seat info
    seat_info = ", ".join([", ".join(s) for s in t["seats"] if s])
    tk.Label(root, text=f"Seats: {seat_info}", bg="#e6e6fa").pack(pady=5)

    tk.Button(root, text="Back to Home", bg="#add8e6", command=show_home).pack(pady=10)

# ----------------- Ticket Search & Cancellation -----------------
def show_ticket_search():
    clear_window()
    root.config(bg="#ffe4e1")
    tk.Label(root, text="Enter Ticket Number:", bg="#ffe4e1").pack(pady=10)
    ticket_entry = tk.Entry(root)
    ticket_entry.pack(pady=5)
    def search_ticket():
        tno = ticket_entry.get().strip()
        if tno in tickets:
            t = tickets[tno]
            clear_window()
            root.config(bg="#fff8dc")
            tk.Label(root, text=f"Ticket: {tno}", bg="#fff8dc", font=("Arial", 14, "bold")).pack(pady=5)
            tk.Label(root, text=f"Route: {' -> '.join(t['route'])}", bg="#fff8dc").pack()
            tk.Label(root, text=f"Status: {t['status']}", bg="#fff8dc").pack()
            tk.Label(root, text="Passengers:", bg="#fff8dc").pack()
            for p in t["passengers"]:
                tk.Label(root, text=f"{p['firstname']} {p['lastname']} | {p['gender']}", bg="#fff8dc").pack()
            tk.Button(root, text="Cancel Ticket", bg="#ff4444", command=lambda: cancel_ticket(tno)).pack(pady=10)
            tk.Button(root, text="Back to Home", bg="#add8e6", command=show_home).pack(pady=5)
        else:
            messagebox.showerror("Error", "Ticket not found")
    tk.Button(root, text="Search", bg="#add8e6", command=search_ticket).pack(pady=5)
    tk.Button(root, text="Back", bg="#ffcccb", command=show_home).pack(pady=5)

# ----------------- Cancel Ticket & Process Waitlist -----------------
def cancel_ticket(ticket_no):
    if ticket_no not in tickets:
        messagebox.showerror("Error", "Ticket not found")
        return
    t = tickets[ticket_no]
    if t["status"]=="Confirmed":
        for i, fid in enumerate(t["flight_ids"]):
            update_flight_csv(fid, seats_to_add=t["seats"][i])
        flights_data.update(load_flights())
    
    del tickets[ticket_no]
    messagebox.showinfo("Cancelled", "Your ticket has been cancelled successfully.")

    # Remove from any waitlists
    for q in waitlists.values():
        if ticket_no in q:
            q.remove(ticket_no)

    # ----------------- Process waitlists -----------------
    for route_key, q in waitlists.items():
        updated_q = deque()
        while q:
            w_ticket_no = q.popleft()
            w_ticket = tickets[w_ticket_no]
            flight_ids = w_ticket["flight_ids"]
            can_allocate = True
            new_seats_selected = []
            for i, fid in enumerate(flight_ids):
                available = flights_data[fid]["available_seats"]
                needed = len(w_ticket["passengers"])
                if len(available) < needed:
                    can_allocate = False
                    break
                new_seats_selected.append(available[:needed])
            if can_allocate:
                w_ticket["status"] = "Confirmed"
                w_ticket["seats"] = new_seats_selected
                tickets[w_ticket_no] = w_ticket
                for i, fid in enumerate(flight_ids):
                    update_flight_csv(fid, seats_to_remove=new_seats_selected[i])
                flights_data.update(load_flights())
                messagebox.showinfo("Waitlist Confirmed",
                                    f"Waitlisted ticket {w_ticket_no} has been confirmed!")
            else:
                updated_q.append(w_ticket_no)
        waitlists[route_key] = updated_q
    # ----------------- End Waitlist Processing -----------------

    save_tickets(tickets)
    save_waitlists(waitlists)
    show_home()

# ----------------- Start App -----------------
show_home()
root.mainloop()
