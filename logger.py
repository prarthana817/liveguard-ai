import csv
from datetime import datetime

LOG_FILE = "motion_log.csv"

def log_event(event_type):
    with open(LOG_FILE, mode="a", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([datetime.now().strftime("%Y-%m-%d %H:%M:%S"), event_type])