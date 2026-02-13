from flask import Blueprint, render_template, request, redirect, url_for, flash
from histore_app.models.database import get_db
from datetime import datetime
bp = Blueprint("settings", __name__)

@bp.route("/")
def index():
    db=get_db()
    settings=db.execute("SELECT * FROM store_settings ORDER BY id DESC LIMIT 1").fetchone()
    db.close()
    return render_template("settings/index.html", now=datetime.now(), settings=settings)

@bp.route("/update", methods=["POST"])
def update():
    f=request.form; db=get_db()
    if db.execute("SELECT COUNT(*) FROM store_settings").fetchone()[0]==0:
        db.execute("INSERT INTO store_settings(store_name,address,city,state,zip_code,phone,tax_rate,business_start,business_end) VALUES(?,?,?,?,?,?,?,?,?)",
                   (f.get("store_name"),f.get("address"),f.get("city"),f.get("state"),f.get("zip_code"),f.get("phone"),float(f.get("tax_rate",0)),f.get("business_start","06:00"),f.get("business_end","23:00")))
    else:
        db.execute("UPDATE store_settings SET store_name=?,address=?,city=?,state=?,zip_code=?,phone=?,tax_rate=?,business_start=?,business_end=?,updated_at=datetime('now') WHERE id=(SELECT id FROM store_settings ORDER BY id DESC LIMIT 1)",
                   (f.get("store_name"),f.get("address"),f.get("city"),f.get("state"),f.get("zip_code"),f.get("phone"),float(f.get("tax_rate",0)),f.get("business_start","06:00"),f.get("business_end","23:00")))
    db.commit(); db.close(); flash("Settings saved","success"); return redirect(url_for("settings.index"))
