from flask import Flask, render_template, request, redirect, session, url_for, send_file
import csv
import os
import json

app = Flask(__name__)
app.secret_key = 'raam_secret'

problem_statements = [
    "Public Holiday Checker",
    "Weather Alert",
    "Simple Approval Workflow(emails)",
    "Email Subscription Management",
    "Scheduled Price Drop Alert System",
    "Manual Bulk Link Status Checker",
    "Sending mail regarding students report",
    "Conditional Payment Confirmation Email",
    "confirmation mails after submission",
    "Mathematical chatbot",
    "Sending mails regarding interview",
    "Sentimental Analysis",
    "Send a mail regarding project titles",
    "send the mail if the google link is not submitted , if yes do nothing",
    "check my submission chatbot",
    "About the deadline of the project",
    "About the interview selection process",
    "Attendance Tracker and Alert",
    "Create instant meeting room",
    "Auto-Reply to Specific Subject Lines",
    "Manual Syllabus Change Notification",
    "Contact Form Quick Email",
    "Student Report Card Distribution",
    "New Client Welcome",
    "Automatic reply from mail"
]

@app.route('/')
def index():
    return redirect(url_for('student_login'))

@app.route('/student/login', methods=['GET', 'POST'])
def student_login():
    error = None
    if request.method == 'POST':
        team_number = request.form['teamNumber']
        
        # Check if team number is valid (1-50)
        if team_number and team_number.isdigit() and 1 <= int(team_number) <= 50:
            # Check if team number is already taken
            taken_teams = set()
            if os.path.isfile('submissions.csv'):
                with open('submissions.csv', newline='') as file:
                    reader = csv.DictReader(file)
                    for row in reader:
                        taken_teams.add(row['Team Number'])
            
            if team_number in taken_teams:
                error = f"Team number {team_number} is already registered. Please use a different team number."
            else:
                session['student_logged_in'] = True
                session['team_number'] = team_number
                return redirect(url_for('team_details'))
        else:
            error = "Please select a valid team number between 1 and 50."
    
    return render_template('student_login.html', error=error)

@app.route('/student/team-details', methods=['GET', 'POST'])
def team_details():
    if not session.get('student_logged_in'):
        return redirect(url_for('student_login'))
    
    if request.method == 'POST':
        # Store team member details in session
        session['member1_name'] = request.form['member1_name']
        session['member1_mobile'] = request.form['member1_mobile']
        session['member1_register'] = request.form['member1_register']
        
        session['member2_name'] = request.form['member2_name']
        session['member2_mobile'] = request.form['member2_mobile']
        session['member2_register'] = request.form['member2_register']
        
        session['member3_name'] = request.form['member3_name']
        session['member3_mobile'] = request.form['member3_mobile']
        session['member3_register'] = request.form['member3_register']
        
        return redirect(url_for('problem_selection'))
    
    return render_template('team_details.html', 
                         team_number=session.get('team_number'),
                         error=None)

@app.route('/student/problem-selection', methods=['GET', 'POST'])
def problem_selection():
    if not session.get('student_logged_in'):
        return redirect(url_for('student_login'))
    
    # Check if team details are filled
    if not all([
        session.get('member1_name'), session.get('member2_name'), session.get('member3_name')
    ]):
        return redirect(url_for('team_details'))
    
    if request.method == 'POST':
        return submit()
    
    # GET request - show problem selection
    taken_problems = set()
    if os.path.isfile('submissions.csv'):
        with open('submissions.csv', newline='') as file:
            reader = csv.DictReader(file)
            for row in reader:
                taken_problems.add(row['Problem Statement'])
    
    return render_template(
        'problem_selection.html',
        problems=problem_statements,
        taken_problems=taken_problems,
        team_number=session.get('team_number'),
        error=None
    )

@app.route('/submit', methods=['POST'])
def submit():
    if not session.get('student_logged_in'):
        return redirect(url_for('student_login'))
    
    team_number = session.get('team_number')
    problem = request.form.get('problem', '').strip()

    taken_teams = set()
    taken_problems = set()
    if os.path.isfile('submissions.csv'):
        with open('submissions.csv', newline='') as file:
            reader = csv.DictReader(file)
            for row in reader:
                taken_teams.add(row['Team Number'])
                taken_problems.add(row['Problem Statement'])

    error = None
    if not problem:
        error = "Please select a problem statement."
    elif team_number in taken_teams:
        error = f"Team number {team_number} is already registered."
    elif problem in taken_problems:
        error = f"Problem statement '{problem}' is already taken."

    if error:
        return render_template(
            'problem_selection.html',
            problems=problem_statements,
            taken_problems=taken_problems,
            team_number=team_number,
            error=error
        )

    # Prepare data row with all team members
    data = [
        team_number,
        session.get('member1_name'),
        session.get('member1_mobile'),
        session.get('member1_register'),
        session.get('member2_name'),
        session.get('member2_mobile'),
        session.get('member2_register'),
        session.get('member3_name'),
        session.get('member3_mobile'),
        session.get('member3_register'),
        problem
    ]

    file_exists = os.path.isfile('submissions.csv')
    with open('submissions.csv', mode='a', newline='') as file:
        writer = csv.writer(file)
        if not file_exists:
            writer.writerow([
                'Team Number',
                'Member 1 Name', 'Member 1 Mobile', 'Member 1 Register No',
                'Member 2 Name', 'Member 2 Mobile', 'Member 2 Register No',
                'Member 3 Name', 'Member 3 Mobile', 'Member 3 Register No',
                'Problem Statement'
            ])
        writer.writerow(data)

    # Clear all session data after successful submission
    session.clear()
    
    return redirect(url_for('success'))

@app.route('/success')
def success():
    return render_template('success.html')

@app.route('/admin/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        with open('data.json') as f:
            users = json.load(f)
        uname = request.form['username']
        pwd = request.form['password']
        if uname == users['admin']['username'] and pwd == users['admin']['password']:
            session['admin_logged_in'] = True
            return redirect(url_for('admin'))
        error = "Invalid username or password. Please try again."
    return render_template('login.html', error=error)

@app.route('/admin')
def admin():
    if not session.get('admin_logged_in'):
        return redirect(url_for('login'))
    if not os.path.isfile('submissions.csv'):
        return render_template('admin.html', rows=[], headers=[])
    with open('submissions.csv', newline='') as file:
        reader = list(csv.reader(file))
        headers = reader[0]
        rows = reader[1:]
    return render_template('admin.html', headers=headers, rows=rows)

@app.route('/logout')
def logout():
    session.pop('admin_logged_in', None)
    return redirect(url_for('login'))

@app.route('/student/logout')
def student_logout():
    session.clear()
    return redirect(url_for('student_login'))

@app.route('/download')
def download():
    if not session.get('admin_logged_in'):
        return redirect(url_for('login'))

    if not os.path.exists("submissions.csv"):
        return "<h3>No data to download.</h3>"

    return send_file("submissions.csv", as_attachment=True, download_name="team_submissions.csv")

@app.route('/clear')
def clear():
    if not session.get('admin_logged_in'):
        return redirect(url_for('login'))

    if os.path.exists("submissions.csv"):
        os.remove("submissions.csv")
    return redirect(url_for('admin'))

if __name__ == '__main__':
    app.run(debug=True)
