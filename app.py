from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime  # Import datetime to fix NameError
import os  # Import os for handling file paths

# Initialize Flask app
app = Flask(__name__)

# Set the absolute path for the SQLite database
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'instance', 'library.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Define models
class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    author = db.Column(db.String(100), nullable=False)
    isbn = db.Column(db.String(13), unique=True, nullable=False)
    loans = db.relationship('Loan', backref='book', lazy=True)

class Loan(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey('book.id'), nullable=False)
    user_name = db.Column(db.String(100), nullable=False)
    loan_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)  # Fixed typo: nullabale -> nullable

# Create the instance folder if it doesn't exist
os.makedirs(os.path.join(basedir, 'instance'), exist_ok=True)

# Create the database and tables
with app.app_context():
    db.create_all()

# Routes (add your routes here as previously provided)
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/books', methods=['GET', 'POST'])
def books():
    query = request.form.get('query', '')
    if query:
        books = Book.query.filter(
            (Book.title.ilike(f'%{query}%')) | (Book.author.ilike(f'%{query}%'))
        ).all()
    else:
        books = Book.query.all()
    return render_template('list_books.html', books=books, query=query)

@app.route('/add_book', methods=['GET', 'POST'])
def add_book():
    if request.method == 'POST':
        title = request.form['title']
        author = request.form['author']
        isbn = request.form['isbn']
        book = Book(title=title, author=author, isbn=isbn)
        db.session.add(book)
        db.session.commit()
        return redirect(url_for('books'))
    return render_template('add_book.html')

@app.route('/loans', methods=['GET', 'POST'])
def loans():
    if request.method == 'POST':
        book_id = request.form['book_id']
        user_name = request.form['user_name']
        loan = Loan(book_id=book_id, user_name=user_name)
        db.session.add(loan)
        db.session.commit()
        return redirect(url_for('loans'))
    books = Book.query.all()
    loans = Loan.query.all()
    return render_template('loans.html', books=books, loans=loans)

@app.route('/delete_book/<int:id>')
def delete_book(id):
    book = Book.query.get_or_404(id)
    db.session.delete(book)
    db.session.commit()
    return redirect(url_for('books'))

if __name__ == '__main__':
    app.run(debug=True)