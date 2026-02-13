from flask import Blueprint, render_template, request, redirect, url_for, flash
from histore_app.models.database import get_db
from datetime import date, datetime
bp = Blueprint("tender_types", __name__)

@bp.route("/")
def index():
    db=get_db(); today=date.today().isoformat()
    types=db.execute("SELECT * FROM tender_types ORDER BY name").fetchall()
    totals=db.execute("SELECT t.name, COALESCE(SUM(te.amount),0) as total FROM tender_types t LEFT JOIN tender_entries te ON t.id=te.tender_type_id AND te.sale_date=? WHERE t.active=1 GROUP BY t.id,t.name",(today,)).fetchall()
    db.close()
    return render_template("tender_types/index.html", now=datetime.now(), tender_types=types, today_totals=totals)

@bp.route("/add", methods=["POST"])
def add():
    db=get_db()
    try: db.execute("INSERT INTO tender_types(name) VALUES(?)",(request.form.get("name"),)); db.commit(); flash("Added","success")
    except: flash("Already exists","danger")
    db.close(); return redirect(url_for("tender_types.index"))

@bp.route("/add-entry", methods=["POST"])
def add_entry():
    db=get_db()
    db.execute("INSERT INTO tender_entries(sale_date,tender_type_id,amount) VALUES(?,?,?)",
               (date.today().isoformat(),int(request.form.get("tender_type_id")),float(request.form.get("amount",0))))
    db.commit(); db.close(); flash("Entry recorded","success"); return redirect(url_for("tender_types.index"))
