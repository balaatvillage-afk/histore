from flask import Blueprint, render_template, request, redirect, url_for, flash
from histore_app.models.database import get_db
from datetime import date, datetime
bp = Blueprint("other_entries", __name__)

@bp.route("/")
def index():
    db=get_db(); today=date.today().isoformat()
    entries=db.execute("SELECT * FROM other_entries WHERE entry_date=? ORDER BY created_at DESC",(today,)).fetchall()
    totals=db.execute("SELECT entry_type,SUM(amount) as total FROM other_entries WHERE entry_date=? GROUP BY entry_type",(today,)).fetchall()
    db.close()
    return render_template("other_entries/index.html", now=datetime.now(), today_entries=entries, totals=totals)

@bp.route("/add", methods=["POST"])
def add():
    db=get_db()
    db.execute("INSERT INTO other_entries(entry_date,entry_type,amount,description) VALUES(?,?,?,?)",
               (date.today().isoformat(),request.form.get("entry_type"),float(request.form.get("amount",0)),request.form.get("description","")))
    db.commit(); db.close(); flash("Entry recorded","success"); return redirect(url_for("other_entries.index"))

@bp.route("/delete/<int:id>", methods=["POST"])
def delete(id):
    db=get_db(); db.execute("DELETE FROM other_entries WHERE id=?",(id,)); db.commit(); db.close()
    flash("Deleted","success"); return redirect(url_for("other_entries.index"))
