import os
from flask import Flask, render_template, request, redirect, url_for, flash, session
import database as db
from auth import auth_bp

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'chave-secreta-provisoria')

app.register_blueprint(auth_bp)
db.init_db()

# Middleware para verificar autenticação
@app.before_request
def require_login():
    allowed_routes = ['auth.login', 'auth.register', 'index', 'static']
    if request.endpoint not in allowed_routes and 'user_id' not in session:
        return redirect(url_for('auth.login'))

@app.route('/')
def index():
    conn = db.get_db_connection()
    
    if 'user_id' in session:
        tasks = conn.execute(
            'SELECT * FROM tasks WHERE user_id = ? ORDER BY created_at DESC', 
            (session['user_id'],)
        ).fetchall()
    else:
        tasks = []
    
    conn.close()
    return render_template('index.html', tasks=tasks)

@app.route('/add', methods=['GET', 'POST'])
def add_task():
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        
        if not title:
            flash('Título é obrigatório!', 'error')
            return redirect(url_for('add_task'))
        
        conn = db.get_db_connection()
        conn.execute(
            'INSERT INTO tasks (title, description, user_id) VALUES (?, ?, ?)',
            (title, description, session['user_id'])
        )
        conn.commit()
        conn.close()
        
        flash('Tarefa adicionada com sucesso!', 'success')
        return redirect(url_for('index'))
    
    return render_template('add_task.html')

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_task(id):
    conn = db.get_db_connection()
    task = conn.execute('SELECT * FROM tasks WHERE id = ?', (id,)).fetchone()
    
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        
        if not title:
            flash('Título é obrigatório!', 'error')
            return redirect(url_for('edit_task', id=id))
        
        conn.execute('UPDATE tasks SET title = ?, description = ? WHERE id = ?',
                    (title, description, id))
        conn.commit()
        conn.close()
        
        flash('Tarefa atualizada com sucesso!', 'success')
        return redirect(url_for('index'))
    
    conn.close()
    return render_template('edit_task.html', task=task)


@app.route('/complete/<int:id>')
def complete_task(id):
    conn = db.get_db_connection()
    
    # Alternar o status de concluído (marca/desmarca)
    conn.execute('UPDATE tasks SET completed = NOT completed WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    
    flash('Status da tarefa atualizado!', 'info')
    return redirect(url_for('index'))

@app.route('/delete/<int:id>')
def delete_task(id):
    conn = db.get_db_connection()
    conn.execute('DELETE FROM tasks WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    
    flash('Tarefa excluída com sucesso!', 'success')
    return redirect(url_for('index'))

@app.route('/profile')
def profile():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    conn = db.get_db_connection()
    user = conn.execute(
        'SELECT * FROM users WHERE id = ?', (session['user_id'],)
    ).fetchone()
    
    task_count = conn.execute(
        'SELECT COUNT(*) FROM tasks WHERE user_id = ?', (session['user_id'],)
    ).fetchone()[0]
    
    completed_count = conn.execute(
        'SELECT COUNT(*) FROM tasks WHERE user_id = ? AND completed = TRUE', 
        (session['user_id'],)
    ).fetchone()[0]
    
    conn.close()
    
    return render_template('profile.html', 
                         user=user, 
                         task_count=task_count, 
                         completed_count=completed_count)

if __name__ == '__main__':
    app.run(debug=True)