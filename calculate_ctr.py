import pandas as pd
import json

def calculate_ctr(log_file='metrics.log'):
    try:
        with open(log_file, 'r') as f:
            lines = f.readlines()
        if not lines:
            print("Log file is empty.")
            return

        data = [json.loads(line) for line in lines]
        df = pd.DataFrame(data)

        impressions = df[df['event_type'] == 'impression'].shape[0]
        clicks = df[df['event_type'] == 'click'].shape[0]

        if impressions == 0:
            ctr = 0
        else:
            ctr = (clicks / impressions) * 100

        print(f"Total Impressions: {impressions}")
        print(f"Total Clicks: {clicks}")
        print(f"Overall CTR: {ctr:.2f}%")

    except FileNotFoundError:
        print("metrics.log not found.")

if __name__ == "__main__":
    calculate_ctr()