import os
from datetime import date

from dotenv import load_dotenv
from flask import Flask, flash, redirect, render_template, request, url_for
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import bindparam, text
from sqlalchemy.exc import IntegrityError

load_dotenv()

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ["DATABASE_URL"]
app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]

db = SQLAlchemy(app)


# Dropdown / checkbox data, always read from the database (no hard-coding)

def get_applicants():
    return db.session.execute(text(
        "SELECT userID, name, email FROM Applicants ORDER BY name"
    )).mappings().all()


def get_jobs():
    return db.session.execute(text("""
        SELECT j.jobID, j.title, d.name AS department
        FROM Job j
        JOIN Departments d ON j.departmentID = d.departmentID
        ORDER BY d.name, j.title
    """)).mappings().all()


def get_statuses():
    return db.session.execute(text(
        "SELECT statusID, name FROM Status ORDER BY statusID"
    )).mappings().all()


def get_departments():
    return db.session.execute(text(
        "SELECT departmentID, name FROM Departments ORDER BY name"
    )).mappings().all()



# Requirement 1: list, add, edit, delete Applications

@app.route("/")
def home():
    return redirect(url_for("list_applications"))


@app.route("/applications")
def list_applications():
    rows = db.session.execute(text("""
        SELECT a.applicationsID, ap.name AS applicant, j.title AS job,
               d.name AS department, s.name AS status, a.applied_date
        FROM Applications a
        JOIN Applicants  ap ON a.userID = ap.userID
        JOIN Job j ON a.jobID = j.jobID
        JOIN Departments d ON j.departmentID = d.departmentID
        JOIN Status s ON a.statusID = s.statusID
        ORDER BY a.applied_date DESC, a.applicationsID DESC
    """)).mappings().all()
    return render_template("applications.html", applications=rows)


def read_form():
    """Read and check the add/edit form. Returns (values, error_message)."""
    values = {
        "userID": request.form.get("userID", ""),
        "jobID": request.form.get("jobID", ""),
        "statusID": request.form.get("statusID", ""),
        "applied_date": request.form.get("applied_date", ""),
    }
    for field in ("userID", "jobID", "statusID"):
        if not values[field].isdigit():
            return values, "Please choose an applicant, a job, and a status."
    try:
        date.fromisoformat(values["applied_date"])
    except ValueError:
        return values, "Please enter a valid applied date."
    return values, None


def show_form(values, application_id=None):
    return render_template(
        "application_form.html",
        form=values,
        application_id=application_id,
        applicants=get_applicants(),
        jobs=get_jobs(),
        statuses=get_statuses(),
    )


@app.route("/applications/new", methods=["GET", "POST"])
def new_application():
    if request.method == "GET":
        return show_form({"applied_date": date.today().isoformat()})

    values, error = read_form()
    if error:
        flash(error, "error")
        return show_form(values)

    try:
        #prevent if someone typed ' OR 1=1 --;
        db.session.execute(text("""
            INSERT INTO Applications (statusID, applied_date, userID, jobID)
            VALUES (:statusID, :applied_date, :userID, :jobID)
        """), values)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        flash("This applicant has already applied to that job.", "error")
        return show_form(values)

    flash("Application added.", "ok")
    return redirect(url_for("list_applications"))


@app.route("/applications/<int:application_id>/edit", methods=["GET", "POST"])
def edit_application(application_id):
    if request.method == "GET":
        row = db.session.execute(text("""
            SELECT userID, jobID, statusID, applied_date
            FROM Applications WHERE applicationsID = :id
        """), {"id": application_id}).mappings().first()
        if row is None:
            flash("That application does not exist.", "error")
            return redirect(url_for("list_applications"))
        values = {
            "userID": str(row["userID"]),
            "jobID": str(row["jobID"]),
            "statusID": str(row["statusID"]),
            "applied_date": row["applied_date"].isoformat(),
        }
        return show_form(values, application_id)

    values, error = read_form()
    if error:
        flash(error, "error")
        return show_form(values, application_id)

    try:
        db.session.execute(text("""
            UPDATE Applications
            SET statusID = :statusID, applied_date = :applied_date,
                userID = :userID, jobID = :jobID
            WHERE applicationsID = :id
        """), {**values, "id": application_id})
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        flash("This applicant has already applied to that job.", "error")
        return show_form(values, application_id)

    flash("Application updated.", "ok")
    return redirect(url_for("list_applications"))


@app.route("/applications/<int:application_id>/delete", methods=["POST"])
def delete_application(application_id):
    db.session.execute(text(
        "DELETE FROM Applications WHERE applicationsID = :id"
    ), {"id": application_id})
    db.session.commit()
    flash("Application deleted.", "ok")
    return redirect(url_for("list_applications"))


# Requirement 2: report with filters and statistics


REPORT_FROM = """
    FROM Applications a
    JOIN Applicants  ap ON a.userID = ap.userID
    JOIN Job j ON a.jobID = j.jobID
    JOIN Departments d ON j.departmentID = d.departmentID
    JOIN Status s ON a.statusID = s.statusID
"""


def build_filters(args):
    """Turn the report form into a WHERE clause + parameters.
    Only fixed SQL pieces are joined together; every user value is a :parameter."""
    conditions = []
    params = {}

    if args.get("start_date"):
        conditions.append("a.applied_date >= :start_date")
        params["start_date"] = args["start_date"]
    if args.get("end_date"):
        conditions.append("a.applied_date <= :end_date")
        params["end_date"] = args["end_date"]
    if args.get("departmentID", "").isdigit():
        conditions.append("j.departmentID = :departmentID")
        params["departmentID"] = int(args["departmentID"])
    if args.get("jobID", "").isdigit():
        conditions.append("a.jobID = :jobID")
        params["jobID"] = int(args["jobID"])

    status_ids = [int(s) for s in args.getlist("statusID") if s.isdigit()]
    if status_ids:
        conditions.append("a.statusID IN :status_ids")
        params["status_ids"] = status_ids

    where = " AND ".join(conditions) if conditions else "1 = 1"
    return where, params


def run_report_query(sql, params):
    stmt = text(sql)
    if "status_ids" in params:
        stmt = stmt.bindparams(bindparam("status_ids", expanding=True))
    return db.session.execute(stmt, params).mappings()


@app.route("/report")
def report():
    statuses = get_statuses()
    filters = request.args
    selected_statuses = {int(s) for s in filters.getlist("statusID") if s.isdigit()}
    result = None

    if "run" in filters:
        if filters.get("start_date") and filters.get("end_date") \
                and filters["start_date"] > filters["end_date"]:
            flash("Start date must be before end date.", "error")
        else:
            where, params = build_filters(filters)
            params["hired"] = "Hired"

            summary = run_report_query(f"""
                SELECT COUNT(*) AS total,
                       COUNT(DISTINCT a.userID) AS applicants,
                       AVG(j.salary) AS avg_salary,
                       COALESCE(SUM(s.name = :hired), 0) AS hired
                {REPORT_FROM} WHERE {where}
            """, params).one()

            by_status = run_report_query(f"""
                SELECT s.name AS status, COUNT(*) AS total
                {REPORT_FROM} WHERE {where}
                GROUP BY s.statusID, s.name
                ORDER BY s.statusID
            """, params).all()

            rows = run_report_query(f"""
                SELECT a.applicationsID, ap.name AS applicant, j.title AS job,
                       d.name AS department, s.name AS status,
                       a.applied_date, j.salary
                {REPORT_FROM} WHERE {where}
                ORDER BY a.applied_date DESC
            """, params).all()

            hire_rate = summary["hired"] / summary["total"] if summary["total"] else None
            result = {"summary": summary, "hire_rate": hire_rate,
                      "by_status": by_status, "rows": rows}
    else:
        selected_statuses = {s["statusID"] for s in statuses}

    return render_template(
        "report.html",
        f=filters,
        selected_statuses=selected_statuses,
        departments=get_departments(),
        jobs=get_jobs(),
        statuses=statuses,
        result=result,
    )


if __name__ == "__main__":
    app.run(debug=True, port=5001)
