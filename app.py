from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import os
from datetime import datetime, date
from functools import wraps

app = Flask(__name__)
app.secret_key = 'rural_health_secret_key_2024'
DATABASE = 'health.db'

# ─── DB Helpers ───────────────────────────────────────────────────────────────

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.executescript('''
            CREATE TABLE IF NOT EXISTS users (
                id       INTEGER PRIMARY KEY AUTOINCREMENT,
                name     TEXT    NOT NULL,
                email    TEXT    UNIQUE NOT NULL,
                password TEXT    NOT NULL,
                is_admin INTEGER DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS doctors (
                id             INTEGER PRIMARY KEY AUTOINCREMENT,
                name           TEXT NOT NULL,
                specialization TEXT NOT NULL,
                location       TEXT NOT NULL,
                latitude       REAL DEFAULT 0.0,
                longitude      REAL DEFAULT 0.0,
                availability   TEXT NOT NULL,
                phone          TEXT,
                experience     INTEGER DEFAULT 0,
                fee            INTEGER DEFAULT 0,
                image_url      TEXT
            );

            CREATE TABLE IF NOT EXISTS appointments (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id   INTEGER NOT NULL,
                doctor_id INTEGER NOT NULL,
                date      TEXT    NOT NULL,
                time      TEXT    NOT NULL,
                status    TEXT    DEFAULT 'upcoming',
                notes     TEXT,
                FOREIGN KEY (user_id)   REFERENCES users(id),
                FOREIGN KEY (doctor_id) REFERENCES doctors(id)
            );
        ''')
        seed_data(conn)

def seed_data(conn):
    # Only seed if empty
    if conn.execute('SELECT COUNT(*) FROM doctors').fetchone()[0] > 0:
        return

    # Admin user
    conn.execute(
        'INSERT OR IGNORE INTO users (name, email, password, is_admin) VALUES (?,?,?,?)',
        ('Admin', 'admin@health.com', generate_password_hash('admin123'), 1)
    )

    doctors = [
        ('Dr. Ananya Sharma',   'Cardiologist',     'Hyderabad',   17.385, 78.486, 'Mon-Fri 9AM-5PM',  '+91-9876543210', 15, 800,  None),
        ('Dr. Ravi Patel',      'General Physician','Warangal',    17.977, 79.601, 'Mon-Sat 8AM-2PM',  '+91-9876543211', 10, 300,  None),
        ('Dr. Priya Nair',      'Pediatrician',     'Nizamabad',   18.672, 78.094, 'Tue-Sat 10AM-6PM', '+91-9876543212', 8,  400,  None),
        ('Dr. Suresh Kumar',    'Orthopedist',      'Karimnagar',  18.438, 79.128, 'Mon-Fri 11AM-7PM', '+91-9876543213', 12, 600,  None),
        ('Dr. Meena Reddy',     'Gynecologist',     'Nalgonda',    17.057, 79.267, 'Mon-Sat 9AM-3PM',  '+91-9876543214', 9,  500,  None),
        ('Dr. Arun Verma',      'Dermatologist',    'Adilabad',    19.664, 78.532, 'Wed-Sun 10AM-5PM', '+91-9876543215', 7,  450,  None),
        ('Dr. Kavitha Rao',     'ENT Specialist',   'Khammam',     17.247, 80.150, 'Mon-Fri 8AM-4PM',  '+91-9876543216', 11, 550,  None),
        ('Dr. Mohan Das',       'Neurologist',      'Mahbubnagar', 16.737, 77.983, 'Tue-Sat 9AM-5PM',  '+91-9876543217', 14, 700,  None),
        ('Dr. Sunita Joshi',    'Ophthalmologist',  'Medak',       17.998, 78.264, 'Mon-Sat 10AM-4PM', '+91-9876543218', 6,  400,  None),
        ('Dr. Rajesh Iyer',     'Psychiatrist',     'Sangareddy',  17.620, 78.089, 'Mon-Fri 10AM-6PM', '+91-9876543219', 13, 650,  None),
    ]
    conn.executemany(
        'INSERT INTO doctors (name,specialization,location,latitude,longitude,availability,phone,experience,fee,image_url) VALUES (?,?,?,?,?,?,?,?,?,?)',
        doctors
    )

# ─── Auth Decorators ──────────────────────────────────────────────────────────

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to continue.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('is_admin'):
            flash('Admin access required.', 'danger')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated

# ─── Routes ───────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    db = get_db()
    total_doctors = db.execute('SELECT COUNT(*) FROM doctors').fetchone()[0]
    total_users   = db.execute('SELECT COUNT(*) FROM users WHERE is_admin=0').fetchone()[0]
    total_apts    = db.execute('SELECT COUNT(*) FROM appointments').fetchone()[0]
    specializations = [r[0] for r in db.execute('SELECT DISTINCT specialization FROM doctors ORDER BY specialization').fetchall()]
    featured = db.execute('SELECT * FROM doctors LIMIT 6').fetchall()
    return render_template('index.html',
        total_doctors=total_doctors,
        total_users=total_users,
        total_apts=total_apts,
        specializations=specializations,
        featured=featured
    )

# ── Auth ──────────────────────────────────────────────────────────────────────

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        name     = request.form.get('name','').strip()
        email    = request.form.get('email','').strip().lower()
        password = request.form.get('password','')
        confirm  = request.form.get('confirm_password','')

        if not all([name, email, password]):
            flash('All fields are required.', 'danger')
        elif password != confirm:
            flash('Passwords do not match.', 'danger')
        elif len(password) < 6:
            flash('Password must be at least 6 characters.', 'danger')
        else:
            db = get_db()
            if db.execute('SELECT id FROM users WHERE email=?', (email,)).fetchone():
                flash('Email already registered.', 'danger')
            else:
                db.execute(
                    'INSERT INTO users (name,email,password) VALUES (?,?,?)',
                    (name, email, generate_password_hash(password))
                )
                db.commit()
                flash('Registration successful! Please log in.', 'success')
                return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        email    = request.form.get('email','').strip().lower()
        password = request.form.get('password','')
        db   = get_db()
        user = db.execute('SELECT * FROM users WHERE email=?', (email,)).fetchone()
        if user and check_password_hash(user['password'], password):
            session['user_id']  = user['id']
            session['user_name']= user['name']
            session['is_admin'] = bool(user['is_admin'])
            flash(f'Welcome back, {user["name"]}!', 'success')
            return redirect(url_for('admin') if user['is_admin'] else url_for('dashboard'))
        flash('Invalid email or password.', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('index'))

# ── Doctors ───────────────────────────────────────────────────────────────────

@app.route('/doctors')
def doctors():
    db   = get_db()
    spec = request.args.get('specialization','')
    loc  = request.args.get('location','')
    q    = request.args.get('q','')

    query  = 'SELECT * FROM doctors WHERE 1=1'
    params = []
    if spec:
        query += ' AND specialization=?'; params.append(spec)
    if loc:
        query += ' AND location LIKE ?';  params.append(f'%{loc}%')
    if q:
        query += ' AND (name LIKE ? OR specialization LIKE ?)'; params += [f'%{q}%', f'%{q}%']

    docs  = db.execute(query, params).fetchall()
    specs = [r[0] for r in db.execute('SELECT DISTINCT specialization FROM doctors ORDER BY specialization').fetchall()]
    locs  = [r[0] for r in db.execute('SELECT DISTINCT location FROM doctors ORDER BY location').fetchall()]
    return render_template('doctors.html', doctors=docs, specializations=specs, locations=locs,
                           selected_spec=spec, selected_loc=loc, search_q=q)

@app.route('/doctor/<int:doc_id>')
def doctor_detail(doc_id):
    db  = get_db()
    doc = db.execute('SELECT * FROM doctors WHERE id=?', (doc_id,)).fetchone()
    if not doc:
        flash('Doctor not found.', 'danger')
        return redirect(url_for('doctors'))
    return render_template('doctor_detail.html', doctor=doc)

# ── Appointments ──────────────────────────────────────────────────────────────

@app.route('/book/<int:doc_id>', methods=['GET','POST'])
@login_required
def book(doc_id):
    db  = get_db()
    doc = db.execute('SELECT * FROM doctors WHERE id=?', (doc_id,)).fetchone()
    if not doc:
        flash('Doctor not found.', 'danger')
        return redirect(url_for('doctors'))

    if request.method == 'POST':
        apt_date = request.form.get('date','')
        apt_time = request.form.get('time','')
        notes    = request.form.get('notes','')

        if not apt_date or not apt_time:
            flash('Please select both date and time.', 'danger')
        else:
            try:
                chosen = datetime.strptime(apt_date, '%Y-%m-%d').date()
                if chosen < date.today():
                    flash('Cannot book appointments in the past.', 'danger')
                else:
                    # Check slot conflict
                    clash = db.execute(
                        'SELECT id FROM appointments WHERE doctor_id=? AND date=? AND time=? AND status != "cancelled"',
                        (doc_id, apt_date, apt_time)
                    ).fetchone()
                    if clash:
                        flash('That slot is already booked. Please choose another time.', 'warning')
                    else:
                        db.execute(
                            'INSERT INTO appointments (user_id,doctor_id,date,time,notes) VALUES (?,?,?,?,?)',
                            (session['user_id'], doc_id, apt_date, apt_time, notes)
                        )
                        db.commit()
                        flash('Appointment booked successfully! 🎉', 'success')
                        return redirect(url_for('dashboard'))
            except ValueError:
                flash('Invalid date format.', 'danger')

    return render_template('book.html', doctor=doc)

@app.route('/cancel/<int:apt_id>', methods=['POST'])
@login_required
def cancel_appointment(apt_id):
    db  = get_db()
    apt = db.execute('SELECT * FROM appointments WHERE id=? AND user_id=?',
                     (apt_id, session['user_id'])).fetchone()
    if apt:
        db.execute('UPDATE appointments SET status="cancelled" WHERE id=?', (apt_id,))
        db.commit()
        flash('Appointment cancelled.', 'info')
    else:
        flash('Appointment not found.', 'danger')
    return redirect(url_for('dashboard'))

# ── Dashboard ─────────────────────────────────────────────────────────────────

@app.route('/dashboard')
@login_required
def dashboard():
    db   = get_db()
    uid  = session['user_id']
    apts = db.execute('''
        SELECT a.*, d.name as doc_name, d.specialization, d.location
        FROM appointments a JOIN doctors d ON a.doctor_id = d.id
        WHERE a.user_id = ?
        ORDER BY a.date DESC, a.time DESC
    ''', (uid,)).fetchall()

    today = date.today().isoformat()
    for apt in apts:
        if apt['status'] == 'upcoming' and apt['date'] < today:
            db.execute('UPDATE appointments SET status="completed" WHERE id=?', (apt['id'],))
    db.commit()

    upcoming  = [a for a in apts if a['status'] == 'upcoming']
    completed = [a for a in apts if a['status'] == 'completed']
    cancelled = [a for a in apts if a['status'] == 'cancelled']
    return render_template('dashboard.html',
        upcoming=upcoming, completed=completed, cancelled=cancelled)

# ── Admin ─────────────────────────────────────────────────────────────────────

@app.route('/admin')
@login_required
@admin_required
def admin():
    db   = get_db()
    docs = db.execute('SELECT * FROM doctors ORDER BY name').fetchall()
    apts = db.execute('''
        SELECT a.*, u.name as user_name, d.name as doc_name
        FROM appointments a
        JOIN users u ON a.user_id = u.id
        JOIN doctors d ON a.doctor_id = d.id
        ORDER BY a.date DESC LIMIT 20
    ''').fetchall()
    stats = {
        'doctors':      db.execute('SELECT COUNT(*) FROM doctors').fetchone()[0],
        'users':        db.execute('SELECT COUNT(*) FROM users WHERE is_admin=0').fetchone()[0],
        'appointments': db.execute('SELECT COUNT(*) FROM appointments').fetchone()[0],
        'upcoming':     db.execute("SELECT COUNT(*) FROM appointments WHERE status='upcoming'").fetchone()[0],
    }
    return render_template('admin.html', doctors=docs, appointments=apts, stats=stats)

@app.route('/admin/doctor/add', methods=['POST'])
@login_required
@admin_required
def add_doctor():
    db = get_db()
    db.execute(
        'INSERT INTO doctors (name,specialization,location,availability,phone,experience,fee) VALUES (?,?,?,?,?,?,?)',
        (request.form['name'], request.form['specialization'], request.form['location'],
         request.form['availability'], request.form.get('phone',''),
         int(request.form.get('experience',0)), int(request.form.get('fee',0)))
    )
    db.commit()
    flash('Doctor added successfully!', 'success')
    return redirect(url_for('admin'))

@app.route('/admin/doctor/edit/<int:doc_id>', methods=['POST'])
@login_required
@admin_required
def edit_doctor(doc_id):
    db = get_db()
    db.execute(
        'UPDATE doctors SET name=?,specialization=?,location=?,availability=?,phone=?,experience=?,fee=? WHERE id=?',
        (request.form['name'], request.form['specialization'], request.form['location'],
         request.form['availability'], request.form.get('phone',''),
         int(request.form.get('experience',0)), int(request.form.get('fee',0)), doc_id)
    )
    db.commit()
    flash('Doctor updated.', 'success')
    return redirect(url_for('admin'))

@app.route('/admin/doctor/delete/<int:doc_id>', methods=['POST'])
@login_required
@admin_required
def delete_doctor(doc_id):
    db = get_db()
    db.execute('DELETE FROM doctors WHERE id=?', (doc_id,))
    db.execute('DELETE FROM appointments WHERE doctor_id=?', (doc_id,))
    db.commit()
    flash('Doctor removed.', 'info')
    return redirect(url_for('admin'))

# ── API (offline cache support) ───────────────────────────────────────────────

@app.route('/api/doctors')
def api_doctors():
    db   = get_db()
    docs = db.execute('SELECT id,name,specialization,location,availability,fee FROM doctors').fetchall()
    return jsonify([dict(d) for d in docs])

# ─── Main ──────────────────────────────────────────────────────────────────────

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)