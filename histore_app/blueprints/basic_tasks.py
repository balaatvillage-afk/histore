from flask import Blueprint, render_template, request, redirect, url_for, flash
from histore_app.models.database import get_db
from datetime import date, datetime
bp = Blueprint("basic_tasks", __name__)

@bp.route("/")
def index():
    db = get_db(); today = date.today().isoformat()
    txns  = db.execute("SELECT * FROM cash_transactions WHERE transaction_date=? ORDER BY created_at DESC",(today,)).fetchall()
    pouts = db.execute("SELECT * FROM paid_outs WHERE paidout_date=? ORDER BY created_at DESC",(today,)).fetchall()
    notes = db.execute("SELECT * FROM shift_notes WHERE note_date=? ORDER BY created_at DESC",(today,)).fetchall()
    tot = db.execute("SELECT SUM(CASE WHEN transaction_type='cash_in' THEN amount ELSE 0 END) as ti, SUM(CASE WHEN transaction_type='cash_out' THEN amount ELSE 0 END) as to_ FROM cash_transactions WHERE transaction_date=?",(today,)).fetchone()
    db.close()
    return render_template("basic_tasks/index.html", now=datetime.now(), today=today,
        cash_transactions=txns, paid_outs=pouts, notes=notes,
        total_in=tot["ti"] or 0, total_out=tot["to_"] or 0)

@bp.route("/cash-in", methods=["POST"])
def cash_in():
    db = get_db()
    db.execute("INSERT INTO cash_transactions(transaction_date,transaction_type,amount,description) VALUES(?,?,?,?)",
               (date.today().isoformat(),"cash_in",float(request.form.get("amount",0)),request.form.get("description","")))
    db.commit(); db.close(); flash("Cash in recorded","success")
    return redirect(url_for("basic_tasks.index"))

@bp.route("/cash-out", methods=["POST"])
def cash_out():
    db = get_db()
    db.execute("INSERT INTO cash_transactions(transaction_date,transaction_type,amount,description) VALUES(?,?,?,?)",
               (date.today().isoformat(),"cash_out",float(request.form.get("amount",0)),request.form.get("description","")))
    db.commit(); db.close(); flash("Cash out recorded","success")
    return redirect(url_for("basic_tasks.index"))

@bp.route("/paid-out", methods=["POST"])
def paid_out():
    db = get_db()
    db.execute("INSERT INTO paid_outs(paidout_date,description,amount,category) VALUES(?,?,?,?)",
               (date.today().isoformat(),request.form.get("description",""),float(request.form.get("amount",0)),request.form.get("category","")))
    db.commit(); db.close(); flash("Paid out recorded","success")
    return redirect(url_for("basic_tasks.index"))

@bp.route("/add-note", methods=["POST"])
def add_note():
    db = get_db()
    db.execute("INSERT INTO shift_notes(note_date,shift,note,author) VALUES(?,?,?,?)",
               (date.today().isoformat(),request.form.get("shift",""),request.form.get("note",""),request.form.get("author","")))
    db.commit(); db.close(); flash("Note added","success")
    return redirect(url_for("basic_tasks.index"))

@bp.route("/del-txn/<int:id>", methods=["POST"])
def del_txn(id):
    db=get_db(); db.execute("DELETE FROM cash_transactions WHERE id=?",(id,)); db.commit(); db.close()
    flash("Deleted","success"); return redirect(url_for("basic_tasks.index"))

@bp.route("/del-paidout/<int:id>", methods=["POST"])
def del_paidout(id):
    db=get_db(); db.execute("DELETE FROM paid_outs WHERE id=?",(id,)); db.commit(); db.close()
    flash("Deleted","success"); return redirect(url_for("basic_tasks.index"))
