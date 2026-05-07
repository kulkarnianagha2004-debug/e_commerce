from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"

# ---------- DATABASE ----------
def init_db():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            price INTEGER,
            image TEXT
        )
    ''')

    # Check if products already exist
    c.execute("SELECT COUNT(*) FROM products")
    count = c.fetchone()[0]

    if count == 0:
        c.execute("INSERT INTO products (name, price, image) VALUES ('Laptop', 50000, 'laptop.png')")
        c.execute("INSERT INTO products (name, price, image) VALUES ('Phone', 20000, 'phone.png')")
        c.execute("INSERT INTO products (name, price, image) VALUES ('Headphones', 2000, 'headphones.png')")

    conn.commit()
    conn.close()

# ---------- HOME ----------
@app.route('/')
def home():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("SELECT * FROM products")
    products = c.fetchall()

    conn.close()

    return render_template("home.html", products=products)

# ---------- ADD TO CART ----------
@app.route('/add/<int:id>')
def add_to_cart(id):

    if 'cart' not in session:
        session['cart'] = {}

    cart = session['cart']

    if str(id) in cart:
        cart[str(id)] += 1
    else:
        cart[str(id)] = 1

    session['cart'] = cart

    return redirect('/')

# ---------- CART ----------
@app.route('/cart')
def cart():

    cart_items = []
    total = 0

    if 'cart' in session:

        conn = sqlite3.connect("database.db")
        c = conn.cursor()

        for pid, qty in session['cart'].items():

            c.execute("SELECT * FROM products WHERE id=?", (pid,))
            product = c.fetchone()

            if product:
                subtotal = product[2] * qty
                total += subtotal

                cart_items.append((product, qty, subtotal))

        conn.close()

    return render_template("cart.html", cart=cart_items, total=total)

# ---------- CHECKOUT ----------
@app.route('/checkout', methods=['GET', 'POST'])
def checkout():

    if request.method == 'POST':

        session.pop('cart', None)

        return "Payment Successful!"

    return render_template("checkout.html")

# ---------- ADMIN PANEL ----------
@app.route('/admin', methods=['GET', 'POST'])
def admin():

    if request.method == 'POST':

        name = request.form['name']
        price = request.form['price']
        image = request.form['image']

        conn = sqlite3.connect("database.db")
        c = conn.cursor()

        c.execute(
            "INSERT INTO products (name, price, image) VALUES (?, ?, ?)",
            (name, price, image)
        )

        conn.commit()
        conn.close()

        return redirect('/admin')

    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("SELECT * FROM products")
    products = c.fetchall()

    conn.close()

    return render_template("admin.html", products=products)

# ---------- RUN ----------
if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=10000)