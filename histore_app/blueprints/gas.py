from flask import Blueprint, render_template, request, redirect, url_for, flash
from histore_app.models.database import get_db
from datetime import date, datetime
bp = Blueprint("gas", __name__)

@bp.route("/")
def index():
    db=get_db(); today=date.today().isoformat()
    fuel_types=db.execute("SELECT * FROM fuel_types WHERE active=1").fetchall()
    today_sales=db.execute("SELECT fs.*,ft.name as fuel_name FROM fuel_sales fs JOIN fuel_types ft ON fs.fuel_type_id=ft.id WHERE fs.sale_date=? ORDER BY fs.created_at DESC",(today,)).fetchall()
    db.close()
    return render_template("gas/index.html", now=datetime.now(), fuel_types=fuel_types, today_sales=today_sales)

@bp.route("/update-price/<int:id>", methods=["POST"])
def update_price(id):
    db=get_db(); db.execute("UPDATE fuel_types SET current_price=? WHERE id=?",(float(request.form.get("price",0)),id))
    db.commit(); db.close(); flash("Price updated","success"); return redirect(url_for("gas.index"))

@bp.route("/add-sale", methods=["GET","POST"])
def add_sale():
    db=get_db()
    if request.method=="POST":
        ft=int(request.form.get("fuel_type_id")); gallons=float(request.form.get("gallons",0))
        price=float(request.form.get("price",0)); total=gallons*price; today=date.today().isoformat()
        db.execute("INSERT INTO fuel_sales(fuel_type_id,sale_date,gallons_sold,price_per_gallon,total_amount) VALUES(?,?,?,?,?)",(ft,today,gallons,price,total))
        db.execute("UPDATE daily_sales SET fuel_sales=fuel_sales+?,total_sales=total_sales+? WHERE sale_date=?",(total,total,today))
        db.commit(); db.close(); flash("Sale recorded","success"); return redirect(url_for("gas.index"))
    fuel_types=db.execute("SELECT * FROM fuel_types WHERE active=1").fetchall(); db.close()
    return render_template("gas/add_sale.html", now=datetime.now(), fuel_types=fuel_types)
