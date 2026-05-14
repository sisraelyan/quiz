from flask import Flask, render_template, request, session, redirect, url_for, flash
import random

app = Flask(__name__)
app.secret_key = "geography_secret_key_123"

QUIZ_DATA = {
    "France": "Paris", "Japan": "Tokyo", "Brazil": "Brasilia", "Canada": "Ottawa",
    "Australia": "Canberra", "Egypt": "Cairo", "Germany": "Berlin", "Italy": "Rome",
    "India": "New Delhi", "Mexico": "Mexico City"
}

def get_options(correct_answer):
    """Generates 4 multiple choice options (1 correct, 3 wrong)."""
    all_capitals = list(QUIZ_DATA.values())
    all_capitals.remove(correct_answer)
    wrong_options = random.sample(all_capitals, 3)
    options = wrong_options + [correct_answer]
    random.shuffle(options)
    return options

@app.route('/')
def index():
    session['score'] = 0
    session['remaining'] = list(QUIZ_DATA.keys())
    session['total_questions'] = len(QUIZ_DATA)
    random.shuffle(session['remaining'])
    return redirect(url_for('quiz'))

@app.route('/quiz', methods=['GET', 'POST'])
def quiz():
    if not session.get('remaining'):
        return redirect(url_for('results'))

    current_country = session['remaining'][0]
    correct_answer = QUIZ_DATA[current_country]
    
    # We store the current options in the session so they don't change if the page refreshes
    if 'current_options' not in session or session.get('last_country') != current_country:
        session['current_options'] = get_options(correct_answer)
        session['last_country'] = current_country

    if request.method == 'POST':
        user_answer = request.form.get('answer')
        
        if user_answer == correct_answer:
            session['score'] += 1
            flash(f"✅ Correct! {correct_answer} is right.", "success")
        else:
            flash(f"❌ Incorrect. The capital of {current_country} is {correct_answer}.", "danger")
        
        session['remaining'].pop(0)
        session.pop('current_options', None) # Clear options for next question
        session.modified = True
        return redirect(url_for('quiz'))

    return render_template('quiz.html', 
                           country=current_country, 
                           options=session['current_options'],
                           q_num=session['total_questions'] - len(session['remaining']) + 1, 
                           total=session['total_questions'])

@app.route('/results')
def results():
    return render_template('results.html', score=session.get('score', 0), total=session.get('total_questions', 0))

if __name__ == "__main__":
    app.run(debug=True)
