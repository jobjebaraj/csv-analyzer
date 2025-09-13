import csv

with open('MOCK_DATA.csv', 'r') as file:
    reader = csv.DictReader(file)
    for row in reader:
        print(row['first_name'])