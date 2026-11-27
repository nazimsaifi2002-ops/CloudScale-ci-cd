import os 
from flask_sqlalchemy import SQLAlchemy
from flask import Flask , request , render_template , jsonify 
import socket


app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///tracker.db")
db = SQLAlchemy(app)

class Item(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)

class Expense(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    description = db.Column(db.String(200), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    date = db.Column(db.String(10), nullable=False)

with app.app_context():
    db.create_all()

@app.route("/items", methods=["GET", "POST"])
def manage_items():
    if request.method == "POST":
        data = request.get_json()
        item = Item(name=data["name"], quantity=data["quantity"])
        db.session.add(item)
        db.session.commit()
        return jsonify({"id": item.id, "name": item.name, "quantity": item.quantity}), 201
    rows = Item.query.all()
    return jsonify([{"id": r.id, "name": r.name, "quantity": r.quantity} for r in rows])

def expense_to_dict(e):
    return {"id": e.id, "description": e.description, "amount": e.amount,
            "category": e.category, "date": e.date}

@app.route("/expenses", methods=["GET", "POST"])
def manage_expenses():
    if request.method == "POST":
        data = request.get_json()
        expense = Expense(description=data["description"], amount=data["amount"],
                          category=data["category"].capitalize(), date=data["date"])
        db.session.add(expense)
        db.session.commit()
        return jsonify(expense_to_dict(expense)), 201

    query = Expense.query
    start = request.args.get("start")
    end = request.args.get("end")
    category = request.args.get("category")
    if start:
        query = query.filter(Expense.date >= start)
    if end:
        query = query.filter(Expense.date <= end)
    if category:
        query = query.filter(Expense.category == category)
    return jsonify([expense_to_dict(e) for e in query.all()])

@app.route("/expenses/<int:expense_id>", methods=["DELETE"])
def delete_expense(expense_id):
    expense = db.session.get(Expense, expense_id)
    if expense is None:
        return jsonify({"error": "expense not found"}), 404
    db.session.delete(expense)
    db.session.commit()
    return "", 204

@app.route("/items/<int:item_id>", methods=["DELETE"])
def delete_item(item_id):
    item = db.session.get(Item, item_id)
    if item is None:
        return jsonify({"error": "item not found"}), 404
    db.session.delete(item)
    db.session.commit()
    return "", 204

@app.route("/items/<int:item_id>", methods=["PUT"])
def update_item(item_id):
    data = request.get_json()
    item = db.session.get(Item, item_id)
    if item is None:
        return jsonify({"error": "item not found"}), 404
    item.quantity = data["quantity"]
    db.session.commit()
    return jsonify({"id": item.id, "name": item.name, "quantity": item.quantity})


@app.route("/")
def home():
    return render_template("index.html", host=socket.gethostname())

@app.route("/burn")
def burn():
    total=0
    for i in range (2000000):
        total=(total+i*i)%1000003
    return f"burned CPU on container {socket.gethostname()}"

@app.route("/health")
def health():
    return jsonify({"status": "ok"})

app.run(host="0.0.0.0", port=5000)
