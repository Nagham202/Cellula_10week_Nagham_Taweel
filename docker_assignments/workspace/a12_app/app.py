import os

from tabulate import tabulate


def monthly_payment(loan, yearly_rate_percent, years):
    monthly_rate = yearly_rate_percent / 100 / 12
    months = years * 12
    if monthly_rate == 0:
        return loan / months
    return loan * monthly_rate / (1 - (1 + monthly_rate) ** -months)


def main():
    # can be changed when the container starts, e.g. -e LOAN=750000 -e RATE=5
    loan = float(os.environ.get("LOAN", 500000))
    rate = float(os.environ.get("RATE", 6.5))

    rows = []
    for years in (10, 15, 20, 30):
        payment = monthly_payment(loan, rate, years)
        total = payment * years * 12
        rows.append([years, f"${payment:,.2f}", f"${total:,.0f}", f"${total - loan:,.0f}"])

    print(f"Mortgage on ${loan:,.0f} at {rate}% per year\n")
    print(tabulate(rows, headers=["Years", "Monthly payment", "Total paid", "Total interest"], tablefmt="github"))


if __name__ == "__main__":
    main()
