from flask import Blueprint, render_template, request, redirect, url_for, flash
from histore_app.models.database import get_db
from datetime import date, datetime
bp = Blueprint("services", __name__)

@bp.route("/")
def index():
    db=get_db(); today=date.today().isoformat()
    svcs=db.execute("SELECT * FROM services WHERE service_date=? ORDER BY created_at DESC",(today,)).fetchall()
    totals=db.execute("SELECT service_type,SUM(amount) as total FROM services WHERE service_date=? GROUP BY service_type",(today,)).fetchall()
    db.close()
    return render_template("services/index.html", now=datetime.now(), today_services=svcs, totals=totals)

@bp.route("/add", methods=["POST"])
def add():
    amount=float(request.form.get("amount",0)); today=date.today().isoformat()
    db=get_db()
    db.execute("INSERT INTO services(service_date,service_type,amount,description) VALUES(?,?,?,?)",
               (today,request.form.get("service_type"),amount,request.form.get("description","")))
    db.execute("UPDATE daily_sales SET service_sales=service_sales+?,total_sales=total_sales+? WHERE sale_date=?",(amount,amount,today))
    db.commit(); db.close(); flash("Service recorded","success"); return redirect(url_for("services.index"))

@bp.route("/delete/<int:id>", methods=["POST"])
def delete(id):
    db=get_db(); db.execute("DELETE FROM services WHERE id=?",(id,)); db.commit(); db.close()
    flash("Deleted","success"); return redirect(url_for("services.index"))
