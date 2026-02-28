from flask import Flask, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.secret_key = "supersecretkey"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///books.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ----------------------
# Book Model
# ----------------------
class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)

# ----------------------
# Home Route
# ----------------------
@app.route("/")
def home():
    books = Book.query.all()
    return render_template("home.html", books=books)

# ----------------------
# Add Book Route
# ----------------------
@app.route("/add", methods=["GET", "POST"])
def add_book():
    if request.method == "POST":
        title = request.form["title"]
        price = request.form["price"]

        new_book = Book(title=title, price=float(price))
        db.session.add(new_book)
        db.session.commit()

        return redirect("/")

    return """
        <h2>Add Book</h2>
        <form method="POST">
            Title: <input type="text" name="title"><br><br>
            Price: <input type="number" name="price"><br><br>
            <button type="submit">Add Book</button>
        </form>
    """
@app.route("/delete/<int:id>")
def delete_book(id):
    book = Book.query.get_or_404(id)
    db.session.delete(book)
    db.session.commit()
    return redirect("/")

@app.route("/add-to-cart/<int:id>")
def add_to_cart(id):
    if "cart" not in session:
        session["cart"] = []

    session["cart"].append(id)
    session.modified = True

    return redirect("/")

@app.route("/cart")
def view_cart():
    if "cart" not in session:
        session["cart"] = []

    cart_books = Book.query.filter(Book.id.in_(session["cart"])).all()

    total = sum(book.price for book in cart_books)

    return render_template("cart.html", books=cart_books, total=total)
# ----------------------
# Run App
# ----------------------
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5500)

