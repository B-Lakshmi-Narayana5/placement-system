from flask import Flask, request, redirect, session, send_from_directory
import psycopg2
import os

# ================= CONFIG =================

app = Flask(__name__)
app.secret_key = "placement123"

UPLOAD_FOLDER = "resumes"

DATABASE_URL = "postgresql://placement_db_8dyk_user:dbaaQ71wxayJ09u4nxtzWBnbob8gQma0@dpg-d6dittbh46gs73d2nd6g-a.oregon-postgres.render.com/placement_db_8dyk"

if not DATABASE_URL:
    print("ERROR: DATABASE_URL is not set!")

if not os.path.exists(UPLOAD_FOLDER):
    os.mkdir(UPLOAD_FOLDER)


# ================= DATABASE =================

def get_db():
    return psycopg2.connect(DATABASE_URL, sslmode="require")

def init_db():

    con = get_db()
    cur = con.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS admin(
        id SERIAL PRIMARY KEY,
        username TEXT UNIQUE,
        password TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS students(
        id SERIAL PRIMARY KEY,
        name TEXT,
        email TEXT UNIQUE,
        password TEXT,
        branch TEXT,
        cgpa TEXT,
        resume TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS jobs(
        id SERIAL PRIMARY KEY,
        company TEXT,
        role TEXT,
        salary TEXT,
        apply_link TEXT
    )
    """)

    cur.execute("""
    INSERT INTO admin (username,password)
    VALUES ('admin','admin123')
    ON CONFLICT (username) DO NOTHING
    """)

    con.commit()
    cur.close()
    con.close()


# Create tables at startup
init_db()


# ================= COMMON PAGE =================

def page(title, body):

    return f"""
<!DOCTYPE html>
<html>
<head>

<title>{title}</title>

<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">

<style>

body{{
background:url('https://images.unsplash.com/photo-1521737604893-d14cc237f11d');
background-size:cover;
background-attachment:fixed;
}}

.box{{
background:white;
padding:25px;
border-radius:10px;
margin-top:80px;
box-shadow:0 0 10px black;
}}

.sidebar{{
background:#111827;
min-height:100vh;
color:white;
}}

.sidebar a{{
display:block;
padding:12px;
color:white;
text-decoration:none;
}}

.sidebar a:hover{{
background:#2563eb;
}}

.content{{
background:white;
border-radius:10px;
padding:20px;
}}

</style>

</head>

<body>

{body}

</body>
</html>
"""


# ================= HOME =================

@app.route("/")
def home():
    return redirect("/student/login")


# ================= STUDENT REGISTER =================

@app.route("/student/register", methods=["GET","POST"])
def student_register():

    msg=""

    if request.method=="POST":

        try:

            con = get_db()
            cur = con.cursor()

            cur.execute("""
            INSERT INTO students(name,email,password,branch,cgpa,resume)
            VALUES(%s,%s,%s,%s,%s,%s)
            """,(
                request.form["name"],
                request.form["email"],
                request.form["password"],
                request.form["branch"],
                request.form["cgpa"],
                ""
            ))

            con.commit()
            cur.close()
            con.close()

            return redirect("/student/login")

        except Exception as e:
            msg="Email Already Exists"


    return page("Register",f"""

<div class="container">
<div class="row justify-content-center">
<div class="col-md-5">

<div class="box">

<h3 class="text-center">Student Register</h3>

<form method="post">

<input class="form-control mb-2" name="name" required placeholder="Name">
<input class="form-control mb-2" name="email" required placeholder="Email">
<input class="form-control mb-2" type="password" name="password" required placeholder="Password">
<input class="form-control mb-2" name="branch" required placeholder="Branch">
<input class="form-control mb-3" name="cgpa" required placeholder="CGPA">

<button class="btn btn-success w-100">Register</button>

</form>

<p class="text-danger text-center">{msg}</p>

<a href="/student/login">Login</a>

</div>
</div>
</div>
</div>
""")


# ================= STUDENT LOGIN =================

@app.route("/student/login", methods=["GET","POST"])
def student_login():

    msg=""

    if request.method=="POST":

        con=get_db()
        cur=con.cursor()

        cur.execute("""
        SELECT id FROM students
        WHERE email=%s AND password=%s
        """,(
            request.form["email"],
            request.form["password"]
        ))

        u=cur.fetchone()

        cur.close()
        con.close()

        if u:
            session["sid"]=u[0]
            return redirect("/student/dashboard")
        else:
            msg="Invalid Login"


    return page("Login",f"""

<div class="container">
<div class="row justify-content-center">
<div class="col-md-4">

<div class="box">

<h3 class="text-center">Student Login</h3>

<form method="post">

<input class="form-control mb-3" name="email" required placeholder="Email">
<input class="form-control mb-3" type="password" name="password" required placeholder="Password">

<button class="btn btn-primary w-100">Login</button>

</form>

<p class="text-danger text-center">{msg}</p>

<a href="/student/register">Register</a><br>
<a href="/admin/login">Admin Login</a>

</div>
</div>
</div>
</div>
""")


# ================= STUDENT DASHBOARD =================

@app.route("/student/dashboard")
def student_dashboard():

    if not session.get("sid"):
        return redirect("/student/login")

    con=get_db()
    cur=con.cursor()

    cur.execute("SELECT * FROM students WHERE id=%s",(session["sid"],))
    s=cur.fetchone()

    cur.execute("SELECT * FROM jobs")
    jobs=cur.fetchall()

    cur.close()
    con.close()

    rows=""

    for j in jobs:

        rows+=f"""
        <tr>
        <td>{j[1]}</td>
        <td>{j[2]}</td>
        <td>{j[3]}</td>
        <td>
        <a href="{j[4]}" target="_blank" class="btn btn-primary btn-sm">
        Apply
        </a>
        </td>
        </tr>
        """


    resume_btn=""

    if s[6]:

        resume_btn=f"""
        <a href="/resume/{s[6]}" class="btn btn-success btn-sm">
        View Resume
        </a>
        """


    return page("Dashboard",f"""

<nav class="navbar navbar-dark bg-dark px-3">
<span class="navbar-brand">Student Dashboard</span>

<a href="/student/logout" class="btn btn-danger btn-sm">
Logout
</a>
</nav>

<div class="container mt-4">

<div class="box">

<h4>Welcome, {s[1]}</h4>

<p><b>Email:</b> {s[2]}</p>
<p><b>Branch:</b> {s[4]}</p>
<p><b>CGPA:</b> {s[5]}</p>

{resume_btn}

<hr>

<h5>Upload Resume</h5>

<form method="post" action="/upload" enctype="multipart/form-data">

<input type="file" name="resume" required class="form-control mb-2">

<button class="btn btn-warning">
Upload
</button>

</form>

<hr>

<h5>Available Jobs</h5>

<table class="table table-bordered">

<tr class="table-dark">

<th>Company</th>
<th>Role</th>
<th>Salary</th>
<th>Action</th>

</tr>

{rows}

</table>

</div>

</div>
""")


# ================= ADMIN LOGIN =================

@app.route("/admin/login", methods=["GET","POST"])
def admin_login():

    msg=""

    if request.method=="POST":

        con=get_db()
        cur=con.cursor()

        cur.execute("""
        SELECT id FROM admin
        WHERE username=%s AND password=%s
        """,(
            request.form["username"],
            request.form["password"]
        ))

        a=cur.fetchone()

        cur.close()
        con.close()

        if a:
            session["admin"]=a[0]
            return redirect("/admin/dashboard")
        else:
            msg="Invalid Login"


    return page("Admin Login",f"""

<div class="container">
<div class="row justify-content-center">
<div class="col-md-4">

<div class="box">

<h3 class="text-center">Admin Login</h3>

<form method="post">

<input class="form-control mb-3" name="username" required placeholder="Username">
<input class="form-control mb-3" type="password" name="password" required placeholder="Password">

<button class="btn btn-dark w-100">Login</button>

</form>

<p class="text-danger text-center">{msg}</p>

</div>
</div>
</div>
</div>
""")


# ================= ADMIN DASHBOARD =================

@app.route("/admin/dashboard", methods=["GET","POST"])
def admin_dashboard():

    if not session.get("admin"):
        return redirect("/admin/login")


    con=get_db()
    cur=con.cursor()

    if request.method=="POST":

        cur.execute("""
        INSERT INTO jobs(company,role,salary,apply_link)
        VALUES(%s,%s,%s,%s)
        """,(
            request.form["company"],
            request.form["role"],
            request.form["salary"],
            request.form["apply_link"]
        ))

        con.commit()


    cur.execute("SELECT * FROM students")
    students=cur.fetchall()

    cur.execute("SELECT * FROM jobs")
    jobs=cur.fetchall()

    cur.close()
    con.close()


    srows=""
    for s in students:
        srows+=f"<tr><td>{s[1]}</td><td>{s[2]}</td><td>{s[4]}</td><td>{s[5]}</td></tr>"


    jrows=""
    for j in jobs:
        jrows+=f"<tr><td>{j[1]}</td><td>{j[2]}</td><td>{j[3]}</td><td><a href='{j[4]}' target='_blank'>Open</a></td></tr>"


    return page("Admin",f"""

<nav class="navbar navbar-dark bg-dark px-3">
<span class="navbar-brand">Admin Panel</span>

<a href="/admin/logout" class="btn btn-danger btn-sm">
Logout
</a>
</nav>

<div class="container-fluid">

<div class="row">

<div class="col-md-2 sidebar">

<h5 class="text-center mt-3">Admin</h5>

<hr>

<a href="#add">Add Job</a>
<a href="#students">Students</a>
<a href="#jobs">Jobs</a>

</div>

<div class="col-md-10 p-4">

<div class="content">

<h4 id="add">Add Job</h4>

<form method="post">

<input class="form-control mb-2" name="company" required placeholder="Company">
<input class="form-control mb-2" name="role" required placeholder="Role">
<input class="form-control mb-2" name="salary" required placeholder="Salary">

<input class="form-control mb-3" name="apply_link" required placeholder="Application Link">

<button class="btn btn-success">Add Job</button>

</form>

<hr>

<h4 id="students">Students</h4>

<table class="table table-bordered">

<tr class="table-dark">
<th>Name</th>
<th>Email</th>
<th>Branch</th>
<th>CGPA</th>
</tr>

{srows}

</table>

<hr>

<h4 id="jobs">Jobs</h4>

<table class="table table-bordered">

<tr class="table-dark">
<th>Company</th>
<th>Role</th>
<th>Salary</th>
<th>Link</th>
</tr>

{jrows}

</table>

</div>

</div>
</div>
</div>
""")


# ================= LOGOUT =================

@app.route("/student/logout")
def logout():
    session.clear()
    return redirect("/student/login")


@app.route("/admin/logout")
def admin_logout():
    session.clear()
    return redirect("/admin/login")


# ================= UPLOAD =================

@app.route("/upload", methods=["POST"])
def upload():

    if not session.get("sid"):
        return redirect("/student/login")

    file=request.files["resume"]

    if file:

        filename=str(session["sid"])+"_"+file.filename
        path=os.path.join(UPLOAD_FOLDER,filename)

        file.save(path)

        con=get_db()
        cur=con.cursor()

        cur.execute("""
        UPDATE students SET resume=%s WHERE id=%s
        """,(filename,session["sid"]))

        con.commit()

        cur.close()
        con.close()


    return redirect("/student/dashboard")


# ================= RESUME =================

@app.route("/resume/<name>")
def resume(name):
    return send_from_directory(UPLOAD_FOLDER,name)


# ================= RUN =================

if __name__=="__main__":
    app.run(debug=True)