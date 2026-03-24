from flask import Flask, render_template, redirect, url_for, request
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
# YEH LINE ZAROORI HAI:
from sqlalchemy import String, Float, DateTime

# 1. Base class setup
class Base(DeclarativeBase):
    pass

app = Flask(__name__)

# SQLite Setup
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///expenses_tracker.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(model_class=Base)
db.init_app(app)

# 2. Expense Model
class Expense(db.Model):
    __tablename__ = "expenses"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(100), nullable=False)
    date_spent: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    amount: Mapped[float] = mapped_column(Float, nullable=False)
    description: Mapped[str] = mapped_column(String(250), nullable=True)
    date_filed: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

# 3. Create Tables
with app.app_context():
    db.create_all()

# --- ROUTES ---

@app.route('/')
def index():
    # Database se saare expenses nikaal kar index page pe bhejein
    all_expenses = db.session.execute(db.select(Expense)).scalars().all()
    return render_template('index.html', expenses=all_expenses)

@app.route('/add', methods=['POST'])
def add_expense():  
    title = request.form.get('formTitle')
    amount = request.form.get('formNumber')
    date_str = request.form.get('formDate') # String format mein aayega HTML se
    desc = request.form.get('formDescription')
    
    # Simple validation
    if not title or not amount or not date_str:
        return "Please fill all fields", 400

    # Date string ko Python datetime object mein convert karna zaroori hai
    date_obj = datetime.strptime(date_str, '%Y-%m-%d')

    # Database mein save karein
    new_entry = Expense(
        title=title,
        amount=float(amount),
        date_spent=date_obj, # Yahan date_obj bhi use kar sakte hain agar date_spent ko DateTime type mein rakhna hai
        description=desc
    )
    
    db.session.add(new_entry)
    db.session.commit()
    
    return redirect(url_for('index')) # Index par wapas jayein list dekhne ke liye

# --- DELETE ROUTE ---
@app.route('/delete/<int:id>')
def delete_expense(id):
    expense_to_delete = db.get_or_404(Expense, id)
    db.session.delete(expense_to_delete)
    db.session.commit()
    return redirect(url_for('index'))\
    
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_expense(id):
    expense_to_update = db.get_or_404(Expense, id)
    
    if request.method == 'POST':
        expense_to_update.title = request.form.get('formTitle')
        expense_to_update.amount = float(request.form.get('formNumber'))
        date_str = request.form.get('formDate')
        expense_to_update.date_spent = datetime.strptime(date_str, '%Y-%m-%d')
        expense_to_update.description = request.form.get('formDescription')
        

        db.session.commit()
        return redirect(url_for('index'))
    
    return render_template('edit.html', expense=expense_to_update)   
# Baaki routes (Templates check kar lena ki folders mein hain ya nahi)
@app.route('/about')
def about(): return render_template('about.html')

@app.route('/contact')
def contact(): return render_template('contact.html')
from flask import jsonify

@app.route('/get_suggestions')
def get_suggestions():
    query = request.args.get('q', '')
    if query:
        # Database se titles search karein jo query se match karte ho
        results = db.session.execute(
            db.select(Expense.title).where(Expense.title.like(f'%{query}%'))
        ).scalars().all()
        # Duplicate titles hatane ke liye set use kar sakte hain
        return jsonify(list(set(results)))
    return jsonify([])



if __name__ == '__main__':
    app.run(debug=True)