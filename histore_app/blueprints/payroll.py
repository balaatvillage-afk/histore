from flask import Blueprint, render_template, request, redirect, url_for, flash
from histore_app.models.database import get_db
from datetime import date, datetime, timedelta
bp = Blueprint("payroll", __name__)

@bp.route("/")
def index():
    db=get_db()
    employees=db.execute("SELECT * FROM employees WHERE active=1 ORDER BY name").fetchall()
    start=(date.today()-timedelta(days=14)).isoformat(); end=date.today().isoformat()
    summary=db.execute("SELECT e.name,e.hourly_rate,COALESCE(SUM(ph.hours_worked),0) as total_hours,COALESCE(SUM(ph.hours_worked*e.hourly_rate),0) as total_pay FROM employees e LEFT JOIN payroll_hours ph ON e.id=ph.employee_id AND ph.work_date BETWEEN ? AND ? WHERE e.active=1 GROUP BY e.id,e.name,e.hourly_rate",(start,end)).fetchall()
    db.close()
    return render_template("payroll/index.html", now=datetime.now(), employees=employees, payroll_summary=summary, start_date=start, end_date=end)

@bp.route("/add-employee", methods=["POST"])
def add_employee():
    db=get_db()
    db.execute("INSERT INTO employees(name,role,hourly_rate) VALUES(?,?,?)",
               (request.form.get("name"),request.form.get("role"),float(request.form.get("hourly_rate",0))))
    db.commit(); db.close(); flash("Employee added","success"); return redirect(url_for("payroll.index"))

@bp.route("/add-hours", methods=["POST"])
def add_hours():
    db=get_db()
    db.execute("INSERT INTO payroll_hours(employee_id,work_date,hours_worked,notes) VALUES(?,?,?,?)",
               (int(request.form.get("employee_id")),request.form.get("work_date",date.today().isoformat()),float(request.form.get("hours",0)),request.form.get("notes","")))
    db.commit(); db.close(); flash("Hours recorded","success"); return redirect(url_for("payroll.index"))

@bp.route("/deactivate/<int:id>", methods=["POST"])
def deactivate(id):
    db=get_db(); db.execute("UPDATE employees SET active=0 WHERE id=?",(id,)); db.commit(); db.close()
    flash("Employee deactivated","warning"); return redirect(url_for("payroll.index"))
