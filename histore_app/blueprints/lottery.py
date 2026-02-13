from flask import Blueprint, render_template, request, redirect, url_for, flash
from histore_app.models.database import get_db
from datetime import date, datetime
bp = Blueprint("lottery", __name__)

@bp.route("/")
def index():
    db=get_db(); today=date.today().isoformat()
    open_books=db.execute("SELECT * FROM lottery_books WHERE status='open' ORDER BY opened_date DESC").fetchall()
    closed_books=db.execute("SELECT * FROM lottery_books WHERE status='closed' ORDER BY closed_date DESC LIMIT 10").fetchall()
    online_today=db.execute("SELECT * FROM online_lottery WHERE sale_date=?",(today,)).fetchone()
    db.close()
    return render_template("lottery/index.html", now=datetime.now(), open_books=open_books, closed_books=closed_books, online_today=online_today)

@bp.route("/open-book", methods=["POST"])
def open_book():
    db=get_db()
    db.execute("INSERT INTO lottery_books(book_number,game_name,ticket_price,opening_balance,status,opened_date) VALUES(?,?,?,?,?,?)",
               (request.form.get("book_number"),request.form.get("game_name"),float(request.form.get("ticket_price",0)),float(request.form.get("opening_balance",0)),"open",date.today().isoformat()))
    db.commit(); db.close(); flash("Book opened","success"); return redirect(url_for("lottery.index"))

@bp.route("/close-book/<int:id>", methods=["POST"])
def close_book(id):
    db=get_db(); closing=float(request.form.get("closing_balance",0))
    opening=db.execute("SELECT opening_balance FROM lottery_books WHERE id=?",(id,)).fetchone()["opening_balance"]
    db.execute("UPDATE lottery_books SET closing_balance=?,sales=?,status='closed',closed_date=? WHERE id=?",(closing,opening-closing,date.today().isoformat(),id))
    db.commit(); db.close(); flash("Book closed","success"); return redirect(url_for("lottery.index"))

@bp.route("/online", methods=["POST"])
def online():
    sales=float(request.form.get("sales",0)); payouts=float(request.form.get("payouts",0)); today=date.today().isoformat()
    db=get_db()
    db.execute("INSERT OR REPLACE INTO online_lottery(sale_date,sales_amount,payouts,net) VALUES(?,?,?,?)",(today,sales,payouts,sales-payouts))
    db.commit(); db.close(); flash("Online lottery updated","success"); return redirect(url_for("lottery.index"))
