# Creating project files for the Smart Attendance System with a Python (Flask) backend and a simple CSP "AI tools" solver.
project_files = {
    "/mnt/data/index.html": """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Smart Attendance System - Client</title>
<style>
/* Minimal styles (kept compact) */
body{font-family:Arial, sans-serif;background:#f4f4f4;margin:0}
.navbar{background:#2c3e50;color:#fff;padding:10px;display:flex;justify-content:space-between}
.container{max-width:900px;margin:20px auto;padding:18px;background:#fff;box-shadow:0 0 10px rgba(0,0,0,0.08)}
.hidden{display:none}
ul{list-style:none;padding:0}
li{padding:10px;background:#ecf0f1;margin:8px 0;border-radius:6px;display:flex;align-items:center;justify-content:space-between}
button{padding:8px 12px;border:none;border-radius:6px;cursor:pointer;background:#3498db;color:#fff}
button.warn{background:#e74c3c}
.badge{font-weight:700}
.popup{position:fixed;left:50%;top:50%;transform:translate(-50%,-50%);background:#fff;padding:16px;border-radius:8px;box-shadow:0 6px 24px rgba(0,0,0,0.15);z-index:999}
.form-row{margin:8px 0}
input,select{padding:8px;width:100%;box-sizing:border-box}
small.hint{color:#666}
</style>
</head>
<body>
<div class="navbar">
  <div>Smart Attendance System (Client)</div>
  <div id="userInfo"></div>
</div>

<div class="container" id="loginScreen">
  <h2>Login</h2>
  <div class="form-row">
    <input id="username" placeholder="Username" />
  </div>
  <div class="form-row">
    <input id="password" placeholder="Password" type="password" />
  </div>
  <div class="form-row">
    <button onclick="doLogin()">Login</button>
    <small class="hint">Default demo user: <b>admin / admin</b></small>
  </div>
</div>

<div class="container hidden" id="appScreen">
  <h2>Attendance Dashboard</h2>
  <div style="display:flex;gap:8px;margin-bottom:12px">
    <select id="classSelector" onchange="loadStudents()"></select>
    <button onclick="showAddClass()">Add Class</button>
    <button onclick="showAddStudent()">Add Student</button>
    <button onclick="logout()" style="margin-left:auto">Logout</button>
  </div>

  <div id="studentsArea">
    <h3>Students</h3>
    <ul id="studentsList"></ul>
  </div>

  <div id="summaryArea">
    <h3>Summary</h3>
    <p>Total: <span id="total">0</span> | Present: <span id="present">0</span> | Absent: <span id="absent">0</span> | Leave: <span id="leave">0</span></p>
    <button onclick="submitAttendance()">Submit Attendance</button>
  </div>

  <hr />
  <h3>AI Tools (CSP Solver)</h3>
  <p>Provide a small CSP (variables/domains/inequality constraints) and press Solve (demo uses a simple backtracking solver).</p>
  <textarea id="cspInput" style="width:100%;height:120px">{ "variables": ["A","B","C"], "domains": {"A":[1,2], "B":[1,2], "C":[1,2]}, "constraints": [["!=", "A", "B"], ["!=", "B", "C"]] }</textarea>
  <div style="margin-top:8px">
    <button onclick="solveCSP()">Solve CSP</button>
    <pre id="cspResult"></pre>
  </div>
</div>

<!-- Popups -->
<div id="addClassPopup" class="popup hidden">
  <h4>Add Class</h4>
  <input id="newClassName" placeholder="Class name (e.g. 10A)" />
  <div style="margin-top:8px">
    <button onclick="addClass()">Add</button>
    <button onclick="hidePopup('addClassPopup')">Cancel</button>
  </div>
</div>

<div id="addStudentPopup" class="popup hidden">
  <h4>Add Student</h4>
  <input id="stuName" placeholder="Student name" />
  <input id="stuRoll" placeholder="Roll number" style="margin-top:8px" />
  <div style="margin-top:8px">
    <button onclick="addStudent()">Add</button>
    <button onclick="hidePopup('addStudentPopup')">Cancel</button>
  </div>
</div>

<script>
const API_BASE = (location.hostname === 'localhost' || location.hostname === '127.0.0.1') ? 'http://127.0.0.1:5000' : '';

let authToken = null;
function show(id){document.getElementById(id).classList.remove('hidden')}
function hide(id){document.getElementById(id).classList.add('hidden')}
function showPopup(id){document.getElementById(id).classList.remove('hidden')}
function hidePopup(id){document.getElementById(id).classList.add('hidden')}

function doLogin(){
  const u=document.getElementById('username').value;
  const p=document.getElementById('password').value;
  fetch(API_BASE + '/api/login', {
    method:'POST',
    headers:{'Content-Type':'application/json'},
    body:JSON.stringify({username:u,password:p})
  }).then(r=>r.json()).then(j=>{
    if(j.success){
      authToken=j.token;
      localStorage.setItem('token', authToken);
      document.getElementById('userInfo').innerText = j.user;
      hide('loginScreen'); show('appScreen');
      loadClasses();
    } else alert('Login failed: '+(j.error||''));
  }).catch(e=>alert('Error: '+e));
}

function logout(){
  authToken=null; localStorage.removeItem('token');
  hide('appScreen'); show('loginScreen');
  document.getElementById('username').value=''; document.getElementById('password').value='';
}

function loadClasses(){
  fetch(API_BASE + '/api/classes', {headers:{'Authorization':authToken||''}})
    .then(r=>r.json()).then(data=>{
      const sel=document.getElementById('classSelector'); sel.innerHTML='';
      data.classes.forEach(c=>{
        const opt=document.createElement('option'); opt.value=c; opt.innerText=c; sel.appendChild(opt);
      });
      if(data.classes.length) loadStudents();
    });
}

function showAddClass(){ showPopup('addClassPopup'); }
function addClass(){
  const name=document.getElementById('newClassName').value;
  fetch(API_BASE + '/api/classes', {method:'POST',headers:{'Content-Type':'application/json','Authorization':authToken||''},body:JSON.stringify({name})})
    .then(r=>r.json()).then(j=>{ if(j.success){ hide('addClassPopup'); loadClasses(); } else alert(j.error); });
}

function showAddStudent(){ showPopup('addStudentPopup'); }
function addStudent(){
  const name=document.getElementById('stuName').value;
  const roll=document.getElementById('stuRoll').value;
  const klass=document.getElementById('classSelector').value;
  fetch(API_BASE + '/api/students', {method:'POST',headers:{'Content-Type':'application/json','Authorization':authToken||''},body:JSON.stringify({class:klass,name,roll})})
    .then(r=>r.json()).then(j=>{ if(j.success){ hide('addStudentPopup'); loadStudents(); } else alert(j.error); });
}

function loadStudents(){
  const klass=document.getElementById('classSelector').value;
  fetch(API_BASE + '/api/students?class=' + encodeURIComponent(klass), {headers:{'Authorization':authToken||''}})
    .then(r=>r.json()).then(data=>{
      const ul=document.getElementById('studentsList'); ul.innerHTML='';
      data.students.forEach(s=>{
        const li=document.createElement('li');
        li.innerHTML = '<div><b>'+s.name+'</b> <small>('+s.roll+')</small></div>';
        const btnP=document.createElement('button'); btnP.innerText='P'; btnP.onclick=()=>mark(s,'present',li);
        const btnA=document.createElement('button'); btnA.innerText='A'; btnA.className='warn'; btnA.onclick=()=>mark(s,'absent',li);
        const btnL=document.createElement('button'); btnL.innerText='L'; btnL.onclick=()=>mark(s,'leave',li);
        li.appendChild(btnP); li.appendChild(btnA); li.appendChild(btnL);
        ul.appendChild(li);
      });
      refreshSummary();
    });
}

function mark(student,status,li){
  const klass=document.getElementById('classSelector').value;
  fetch(API_BASE + '/api/attendance', {method:'POST',headers:{'Content-Type':'application/json','Authorization':authToken||''},body:JSON.stringify({class:klass,name:student.name,roll:student.roll,status})})
    .then(r=>r.json()).then(j=>{ if(j.success){ li.style.background = (status==='present'?'#2ecc71':status==='absent'?'#e74c3c':'#f39c12'); refreshSummary(); } else alert(j.error); });
}

function refreshSummary(){
  const klass=document.getElementById('classSelector').value;
  fetch(API_BASE + '/api/summary?class=' + encodeURIComponent(klass), {headers:{'Authorization':authToken||''}})
    .then(r=>r.json()).then(j=>{
      document.getElementById('total').innerText = j.total;
      document.getElementById('present').innerText = j.present;
      document.getElementById('absent').innerText = j.absent;
      document.getElementById('leave').innerText = j.leave;
    });
}

function submitAttendance(){
  alert('Attendance saved on server (demo). Use summary/records endpoints to view stored data.');
}

/* CSP solver UI */
function solveCSP(){
  let input=null;
  try{ input = JSON.parse(document.getElementById('cspInput').value); }catch(e){ alert('Invalid JSON'); return; }
  fetch(API_BASE + '/api/csp_solve', {method:'POST',headers:{'Content-Type':'application/json','Authorization':authToken||''},body:JSON.stringify(input)})
    .then(r=>r.json()).then(j=>{
      document.getElementById('cspResult').innerText = JSON.stringify(j, null, 2);
    }).catch(e=>document.getElementById('cspResult').innerText = 'Error: ' + e);
}

/* Auto-login if token present (simple demo) */
window.addEventListener('load', ()=>{
  const t = localStorage.getItem('token');
  if(t){ authToken = t; hide('loginScreen'); show('appScreen'); document.getElementById('userInfo').innerText='(demo)'; loadClasses(); }
});
</script>
</body>
</html>
""",
    "/mnt/data/app.py": """from flask import Flask, request, jsonify, send_from_directory
import json, os
from datetime import datetime
from functools import wraps

DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')
os.makedirs(DATA_DIR, exist_ok=True)

def load_json(name, default):
    path = os.path.join(DATA_DIR, name + '.json')
    if os.path.exists(path):
        with open(path,'r') as f:
            return json.load(f)
    return default

def save_json(name, data):
    path = os.path.join(DATA_DIR, name + '.json')
    with open(path,'w') as f:
        json.dump(data, f, indent=2)

# simple users (demo)
USERS = load_json('users', {"admin": {"password": "admin", "display": "Administrator"}})

app = Flask(__name__, static_folder='.')

def require_auth(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        token = request.headers.get('Authorization','')
        # in demo token is just username
        if not token or token not in USERS:
            return jsonify({"error":"unauthorized"}), 401
        request.user = token
        return f(*args, **kwargs)
    return wrapper

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json or {}
    u = data.get('username'); p = data.get('password')
    if not u or not p: return jsonify({"success":False,"error":"missing"}), 400
    user = USERS.get(u)
    if not user or user.get('password') != p:
        return jsonify({"success":False,"error":"invalid credentials"}), 401
    # token is username for demo
    return jsonify({"success":True, "token":u, "user": user.get('display','user')})

@app.route('/api/classes', methods=['GET','POST'])
@require_auth
def classes():
    classes = load_json('classes', [])
    if request.method == 'GET':
        return jsonify({"classes": classes})
    data = request.json or {}
    name = (data.get('name') or '').strip()
    if not name:
        return jsonify({"success":False,"error":"missing name"}), 400
    if name in classes:
        return jsonify({"success":False,"error":"already exists"}), 400
    classes.append(name)
    save_json('classes', classes)
    return jsonify({"success":True})

@app.route('/api/students', methods=['GET','POST'])
@require_auth
def students():
    students = load_json('students', {})
    if request.method == 'GET':
        klass = request.args.get('class') or ''
        return jsonify({"students": students.get(klass, [])})
    data = request.json or {}
    klass = data.get('class'); name = data.get('name'); roll = data.get('roll')
    if not klass or not name or not roll:
        return jsonify({"success":False,"error":"missing fields"}), 400
    students.setdefault(klass, [])
    students[klass].append({"name":name, "roll": roll})
    save_json('students', students)
    return jsonify({"success":True})

@app.route('/api/attendance', methods=['POST'])
@require_auth
def attendance():
    records = load_json('attendance', [])
    data = request.json or {}
    klass = data.get('class'); name = data.get('name'); roll = data.get('roll'); status = data.get('status')
    if not klass or not name or not status:
        return jsonify({"success":False,"error":"missing"}), 400
    # store simple record with timestamp and user
    records.append({
        "class": klass, "name": name, "roll": roll,
        "status": status, "by": request.user,
        "ts": datetime.utcnow().isoformat()
    })
    save_json('attendance', records)
    return jsonify({"success":True})

@app.route('/api/summary', methods=['GET'])
@require_auth
def summary():
    klass = request.args.get('class') or ''
    records = load_json('attendance', [])
    filtered = [r for r in records if r.get('class')==klass]
    names = set([r.get('name') for r in filtered])
    present = len([r for r in filtered if r.get('status')=='present'])
    absent = len([r for r in filtered if r.get('status')=='absent'])
    leave = len([r for r in filtered if r.get('status')=='leave'])
    return jsonify({"total": len(names), "present": present, "absent": absent, "leave": leave})

# ----------------------
# Simple CSP solver (backtracking)
# Accepts JSON: { "variables": [...], "domains": {var:[...],...}, "constraints": [ ["!=", "A","B"], ["!=", "B","C"] ] }
# Only supports binary '!=' constraints and simple '!=' to all (can be extended).
# ----------------------
def csp_backtrack(variables, domains, constraints):
    # prepare adjacency list of inequality constraints
    neq = {}
    for c in constraints:
        if len(c)>=3 and c[0] == "!=":
            a,b = c[1], c[2]
            neq.setdefault(a, set()).add(b)
            neq.setdefault(b, set()).add(a)
    assignment = {}
    vars_order = list(variables)

    def consistent(var, val):
        for other, v in assignment.items():
            if other in neq.get(var, set()) and v == val:
                return False
        return True

    def backtrack(i=0):
        if i >= len(vars_order):
            return assignment.copy()
        var = vars_order[i]
        for val in domains.get(var, []):
            if consistent(var, val):
                assignment[var] = val
                res = backtrack(i+1)
                if res:
                    return res
                del assignment[var]
        return None
    return backtrack()

@app.route('/api/csp_solve', methods=['POST'])
@require_auth
def csp_solve():
    data = request.json or {}
    variables = data.get('variables', [])
    domains = data.get('domains', {})
    constraints = data.get('constraints', [])
    # basic validation
    if not variables or not domains:
        return jsonify({"success":False,"error":"variables/domains required"}),400
    sol = csp_backtrack(variables, domains, constraints)
    if sol is None:
        return jsonify({"success":False,"error":"no solution"})
    return jsonify({"success":True,"solution":sol})

# static serving helpers
@app.route('/data/<path:fname>')
def data_files(fname):
    return send_from_directory(DATA_DIR, fname)

if __name__ == '__main__':
    print("Starting Flask app. Open http://127.0.0.1:5000 in your browser.")
    app.run(debug=True)
""",
    "/mnt/data/requirements.txt": "flask\n"
}

# write files
for path, content in project_files.items():
    with open(path, 'w', encoding='utf-8') as f : path = "index.html"

 f.write(content)

# show created files and provide instructions
created = list(project_files.keys())
print("Created files:")
for p in created:
    print("-", p)
print()
print("You can download them from the paths above in this environment (sandbox).")
print("To run locally:")
print("1) Ensure Python 3.8+ is installed.")
print("2) Create a virtualenv, install requirements: pip install -r /mnt/data/requirements.txt")
print("3) Run: python /mnt/data/app.py")
print("4) Open http://127.0.0.1:5000 in your browser.")

