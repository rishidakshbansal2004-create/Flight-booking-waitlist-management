import csv
import random
from datetime import datetime, timedelta

# Cities
cities = ["delhi", "mumbai", "bangalore", "chennai", "kolkata", "hyderabad","kochi"]

# Seat labels
seat_labels = [f"{row}{num}" for row in "ABCDEF" for num in range(1, 6)]  
filename = "flights.csv"

with open(filename, "w", newline="") as f:
    fieldnames = ["flight_id", "source", "destination", "duration", "price", "total_seats", "available_seats", "date"]
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()

    for i in range(200):
        source, destination = random.sample(cities, 2)
        duration = round(random.uniform(1.0, 5.0), 2)  # duration in hours
        price = random.randint(1000, 7000)
        total_seats = 30

        # Decide available seats
        rand_val = random.random()
        if rand_val < 0.1:
            # 20% flights have no seats
            available_seats = []
        elif rand_val < 0.4:
            # 30% flights have less than 10 seats
            num_seats = random.randint(1, 3)
            available_seats = random.sample(seat_labels, num_seats)
        elif rand_val < 0.8:
            # 40% flights have less than 10 seats
            num_seats = random.randint(1, 9)
            available_seats = random.sample(seat_labels, num_seats)
        else:
            # 20% flights have more than 10 seats
            num_seats = random.randint(10, 30)
            available_seats = random.sample(seat_labels, num_seats)

        # Random date in next 5 days
        flight_date = (datetime.today() + timedelta(days=random.randint(0, 5))).strftime("%Y-%m-%d")

        writer.writerow({
            "flight_id": f"F{i+1:04d}",
            "source": source,
            "destination": destination,
            "duration": duration,
            "price": price,
            "total_seats": total_seats,
            "available_seats": ",".join(available_seats),
            "date": flight_date
        })

print("flights.csv generated successfully!")
