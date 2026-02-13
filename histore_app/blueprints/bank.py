from flask import Blueprint, render_template, request, redirect, url_for, flash
from histore_app.models.database import get_db
from datetime import date, datetime
bp = Blueprint("bank", __name__)

@bp.route("/")
def index():
    db=get_db()
    txns=db.execute("SELECT * FROM bank_transactions ORDER BY transaction_date DESC,created_at DESC LIMIT 50").fetchall()
    bal=db.execute("SELECT SUM(CASE WHEN transaction_type='deposit' THEN amount ELSE -amount END) as b FROM bank_transactions").fetchone()
    db.close()
    return render_template("bank/index.html", now=datetime.now(), transactions=txns, balance=bal["b"] or 0)

@bp.route("/add", methods=["POST"])
def add():
    db=get_db()
    db.execute("INSERT INTO bank_transactions(transaction_date,transaction_type,amount,description) VALUES(?,?,?,?)",
               (request.form.get("transaction_date",date.today().isoformat()),request.form.get("transaction_type"),float(request.form.get("amount",0)),request.form.get("description","")))
    db.commit(); db.close(); flash("Transaction recorded","success"); return redirect(url_for("bank.index"))

@bp.route("/delete/<int:id>", methods=["POST"])
def delete(id):
    db=get_db(); db.execute("DELETE FROM bank_transactions WHERE id=?",(id,)); db.commit(); db.close()
    flash("Deleted","success"); return redirect(url_for("bank.index"))
