from flask import Flask, render_template, request, redirect, url_for
import os

app = Flask(__name__)

HISTORY_FILE = "history.txt"

balance = 0
warehouse = {}


def load_history():
    if not os.path.exists(HISTORY_FILE):
        return []

    with open(HISTORY_FILE, "r") as file:
        return [line.strip() for line in file.readlines()]


def save_history(entry):
    with open(HISTORY_FILE, "a") as file:
        file.write(entry + "\n")



@app.route("/")
def index():
    return render_template(
        "index.html",
        balance=balance,
        warehouse=warehouse
    )


@app.route("/purchase", methods=["POST"])
def purchase():
    global balance

    try:
        product = request.form["product"]
        price = float(request.form["price"])
        quantity = int(request.form["quantity"])

        cost = price * quantity
        balance -= cost
        warehouse[product] = warehouse.get(product, 0) + quantity

        save_history(f"PURCHASE {product} {quantity} pcs for {cost}")

    except Exception:
        save_history("ERROR: Invalid purchase data")

    return redirect(url_for("index"))


@app.route("/sale", methods=["POST"])
def sale():
    global balance

    try:
        product = request.form["product"]
        price = float(request.form["price"])
        quantity = int(request.form["quantity"])

        if warehouse.get(product, 0) < quantity:
            raise ValueError("Not enough stock")

        income = price * quantity
        balance += income
        warehouse[product] -= quantity

        save_history(f"SALE {product} {quantity} pcs for {income}")

    except Exception:
        save_history("ERROR: Invalid sale data")

    return redirect(url_for("index"))


@app.route("/balance", methods=["POST"])
def balance_change():
    global balance

    try:
        operation = request.form["operation"]
        amount = float(request.form["amount"])

        if operation == "add":
            balance += amount
            save_history(f"BALANCE ADD {amount}")
        elif operation == "subtract":
            balance -= amount
            save_history(f"BALANCE SUBTRACT {amount}")
        else:
            raise ValueError

    except Exception:
        save_history("ERROR: Invalid balance operation")

    return redirect(url_for("index"))


@app.route("/history/")
@app.route("/history/<int:line_from>/<int:line_to>/")
def history(line_from=None, line_to=None):
    history = load_history()

    if line_from is not None and line_to is not None:
        history = history[line_from:line_to]

    return render_template("history.html", history=history)


if __name__ == "__main__":
    app.run(debug=True)