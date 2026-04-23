from flask import Flask, render_template, request, redirect, url_for, jsonify
import pandas as pd
from datetime import datetime

app = Flask(__name__)

# In-memory database
study_tasks = []
study_sessions = []

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/add', methods=['POST'])
def add_task():
    subject = request.form.get('subject')
    deadlines = int(request.form.get('deadline')) # in days
    hours_needed = float(request.form.get('hours'))
    
    days_left = max(deadlines, 0.1) 
    priority_score = hours_needed / days_left
    
    study_tasks.append({
        'subject': subject,
        'deadline': deadlines,
        'hours_needed': hours_needed,
        'priority_score': round(priority_score, 2)
    })
    
    return redirect(url_for('schedule'))

@app.route('/schedule')
def schedule():
    if not study_tasks:
        return render_template('schedule.html', tasks=[])
    
    df = pd.DataFrame(study_tasks)
    df_sorted = df.sort_values(by='priority_score', ascending=False)
    tasks = df_sorted.to_dict(orient='records')
    return render_template('schedule.html', tasks=tasks)

@app.route('/clear', methods=['POST'])
def clear_tasks():
    study_tasks.clear()
    return redirect(url_for('index'))

@app.route('/timer')
def timer():
    subjects = list(set([task['subject'] for task in study_tasks]))
    return render_template('timer.html', subjects=subjects)

@app.route('/save_session', methods=['POST'])
def save_session():
    data = request.json
    subject = data.get('subject')
    duration = data.get('duration_minutes')
    date = datetime.now().strftime('%Y-%m-%d')
    
    if subject and duration:
        study_sessions.append({
            'subject': subject,
            'duration_minutes': duration,
            'date': date
        })
        return jsonify({'status': 'success'})
    return jsonify({'status': 'error'}), 400

@app.route('/analytics')
def analytics():
    if not study_sessions:
        return render_template('analytics.html', history=[], subject_stats=[], productive_day="N/A")
    
    df = pd.DataFrame(study_sessions)
    
    # Subject stats: total time per subject
    subject_group = df.groupby('subject')['duration_minutes'].sum().reset_index()
    subject_stats = subject_group.to_dict(orient='records')
    
    # Most productive day
    date_group = df.groupby('date')['duration_minutes'].sum().reset_index()
    most_productive = date_group.loc[date_group['duration_minutes'].idxmax()]
    productive_day = f"{most_productive['date']} ({most_productive['duration_minutes']:.1f} mins)"
    
    history = df.sort_index(ascending=False).to_dict(orient='records')
    
    return render_template('analytics.html', history=history, subject_stats=subject_stats, productive_day=productive_day)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
