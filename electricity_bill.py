"""A simple CSV-based electricity billing project.

File handling uses only the csv module: csv.reader() for reading and
csv.writer() with writerow()/writerows() for writing. Every row read from
the file is a list of strings, so each function works with lists instead of
dictionaries, and the file is opened with a plain name (no pathlib).
"""

import csv

BILL_FILE = 'bills.csv'
DELIMITER = ','  # optional separator, used by both the reader and the writer
HEADINGS = ['Bill ID', 'Customer', 'Previous Reading', 'Current Reading',
            'Units', 'Amount (Rs.)']

# Position of each value inside a row returned by csv.reader().
ID, NAME, PREVIOUS, CURRENT, UNITS, AMOUNT = range(6)


def calculate_bill(units):
    """Apply sample rates to each block of units, plus a fixed charge."""
    if units <= 100:
        return 50 + units * 4
    if units <= 200:
        return 50 + 100 * 4 + (units - 100) * 6
    return 50 + 100 * 4 + 100 * 6 + (units - 200) * 8


def load_bills():
    """Read the file row by row and return the bills as a list of lists."""
    try:
        with open(BILL_FILE, 'r', newline='', encoding='utf-8') as file:
            rows = list(csv.reader(file, delimiter=DELIMITER))
    except FileNotFoundError:
        return []

    bills = []
    for row in rows[1:]:  # rows[0] is the heading row written by the program
        if row:  # skip the blank line that some editors leave at the end
            bills.append(row)
    return bills


def save_bills(bills):
    """Rewrite the whole file (heading row first) after a confirmed change."""
    with open(BILL_FILE, 'w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file, delimiter=DELIMITER)
        writer.writerow(HEADINGS)
        writer.writerows(bills)


def append_bill(bill):
    """Add one row to the end of the file without disturbing saved records."""
    with open(BILL_FILE, 'a', newline='', encoding='utf-8') as file:
        csv.writer(file, delimiter=DELIMITER).writerow(bill)


def make_bill(bill_id, name, previous, current):
    """Build one bill as a list of strings, in the order of HEADINGS."""
    units = current - previous
    return [str(bill_id), name, str(previous), str(current), str(units),
            f'{calculate_bill(units):.2f}']


def ensure_bill_file():
    """Create bills.csv with its heading row when it is missing or empty."""
    try:
        with open(BILL_FILE, 'r', newline='', encoding='utf-8') as file:
            rows = list(csv.reader(file, delimiter=DELIMITER))
    except FileNotFoundError:
        rows = []

    if not rows or not rows[0]:
        save_bills([])


def next_bill_id(bills):
    """One more than the largest bill ID already saved, or 1 when empty."""
    largest = 0
    for bill in bills:
        if int(bill[ID]) > largest:
            largest = int(bill[ID])
    return largest + 1


def show_bill(bill):
    """Print every value of one bill next to its heading."""
    print('\n--- Electricity Bill ---')
    for index in range(len(HEADINGS)):
        print(HEADINGS[index] + ': ' + bill[index])


def print_table(bills):
    """Print a compact table for a list of bill rows."""
    if not bills:
        print('No matching bills.')
        return

    row_format = '{:<8} {:<24} {:>8} {:>14}'
    print()
    print(row_format.format('Bill ID', 'Customer', 'Units', 'Amount (Rs.)'))
    print('-' * 57)
    for bill in bills:
        print(row_format.format(bill[ID], bill[NAME][:24], bill[UNITS],
                                bill[AMOUNT]))


def read_readings():
    """Read and validate a pair of meter readings."""
    try:
        previous = int(input('Previous meter reading: '))
        current = int(input('Current meter reading: '))
    except ValueError:
        print('Please enter whole-number meter readings.')
        return None

    if previous < 0 or current < previous:
        print('Readings must be non-negative and current cannot be below previous.')
        return None

    return previous, current


def select_bill(bills):
    """Return the position of a bill with the requested ID."""
    bill_id = input('Enter bill ID: ').strip()
    for index in range(len(bills)):
        if bills[index][ID] == bill_id:
            return index

    print('Bill not found.')
    return None


def add_bill():
    """Ask for details, calculate the charge and write one new row."""
    name = input('Customer name: ').strip()
    if not name:
        print('Customer name cannot be empty.')
        return

    readings = read_readings()
    if readings is None:
        return

    previous, current = readings
    bill = make_bill(next_bill_id(load_bills()), name, previous, current)
    append_bill(bill)
    print('Bill saved.')
    show_bill(bill)


def list_bills():
    """Show every saved bill as a table."""
    bills = load_bills()
    if not bills:
        print('No bills saved yet.')
        return

    print_table(bills)


def find_bill():
    """Show the complete record of one bill."""
    bills = load_bills()
    index = select_bill(bills)
    if index is not None:
        show_bill(bills[index])


def search_customer():
    """Find bills even if the user enters only part of a name."""
    name = input('Enter all or part of a customer name: ').strip().lower()
    if not name:
        print('Enter at least one letter or character.')
        return

    matches = []
    for bill in load_bills():
        if name in bill[NAME].lower():
            matches.append(bill)
    print_table(matches)


def correct_bill():
    """Correct a saved bill without changing its ID."""
    bills = load_bills()
    index = select_bill(bills)
    if index is None:
        return

    old_bill = bills[index]
    show_bill(old_bill)
    name = input('Customer name (Enter to keep it): ').strip()
    if not name:
        name = old_bill[NAME]

    readings = read_readings()
    if readings is None:
        return

    previous, current = readings
    corrected = make_bill(old_bill[ID], name, previous, current)
    show_bill(corrected)
    answer = input('Save this correction? (y/n): ').strip().lower()
    if answer != 'y':
        print('No changes saved.')
        return

    bills[index] = corrected
    save_bills(bills)
    print('Bill updated.')


def show_summary():
    """Calculate totals and find the bill with the highest usage."""
    bills = load_bills()
    if not bills:
        print('No bills saved yet.')
        return

    total_units = 0
    total_amount = 0
    highest = bills[0]
    for bill in bills:
        units = int(bill[UNITS])
        total_units += units
        total_amount += float(bill[AMOUNT])
        if units > int(highest[UNITS]):
            highest = bill

    print('\n--- Billing Summary ---')
    print('Bills saved:', len(bills))
    print('Total units:', total_units)
    print(f'Total billed: Rs. {total_amount:.2f}')
    print(f'Average bill: Rs. {total_amount / len(bills):.2f}')
    print(f'Highest usage: {highest[UNITS]} units (bill {highest[ID]})')


def estimate_bill():
    """Try the rates without saving a customer record."""
    try:
        units = int(input('Enter expected units: '))
    except ValueError:
        print('Enter a whole number.')
        return

    if units < 0:
        print('Units cannot be negative.')
        return

    first = min(units, 100)
    second = min(max(units - 100, 0), 100)
    third = max(units - 200, 0)
    print('\n--- Estimated Bill (not saved) ---')
    print(f'First block: {first} x Rs. 4 = Rs. {first * 4}')
    print(f'Second block: {second} x Rs. 6 = Rs. {second * 6}')
    print(f'Third block: {third} x Rs. 8 = Rs. {third * 8}')
    print('Fixed charge: Rs. 50')
    print(f'Total: Rs. {calculate_bill(units):.2f}')


def filter_by_usage():
    """List bills whose usage meets a minimum number of units."""
    try:
        minimum = int(input('Minimum units to show: '))
    except ValueError:
        print('Enter a whole number.')
        return

    if minimum < 0:
        print('Minimum units cannot be negative.')
        return

    matches = []
    for bill in load_bills():
        if int(bill[UNITS]) >= minimum:
            matches.append(bill)
    print_table(matches)


def more_options():
    while True:
        print('\n--- More Billing Tools ---')
        print('1. Search by customer name')
        print('2. Correct a saved bill')
        print('3. Show billing summary')
        print('4. Estimate a bill')
        print('5. Filter bills by usage')
        print('6. Back to main menu')
        choice = input('Choose an option: ').strip()
        if choice == '1':
            search_customer()
        elif choice == '2':
            correct_bill()
        elif choice == '3':
            show_summary()
        elif choice == '4':
            estimate_bill()
        elif choice == '5':
            filter_by_usage()
        elif choice == '6':
            return
        else:
            print('Choose a number from 1 to 6.')


def main():
    ensure_bill_file()

    while True:
        print('\n=== Electricity Bill System ===')
        print('1. Add bill\n2. List bills\n3. Find bill by ID\n4. Exit\n5. More billing tools')
        choice = input('Choose an option: ').strip()
        if choice == '1':
            add_bill()
        elif choice == '2':
            list_bills()
        elif choice == '3':
            find_bill()
        elif choice == '4':
            print('Goodbye!')
            break
        elif choice == '5':
            more_options()
        else:
            print('Choose a number from 1 to 5.')


if __name__ == '__main__':
    main()
