import sqlite3
from datetime import datetime
from typing import List, Dict, Optional

DB_PATH = "eduq_ai.db"

DEFAULT_SUBJECTS = [
    "Introduction to AI",
    "DAA",
    "DBMS",
    "Machine Learning",
]

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT NOT NULL,
            topic TEXT NOT NULL,
            subtopic TEXT,
            question TEXT NOT NULL,
            difficulty TEXT NOT NULL,
            question_type TEXT NOT NULL,
            source_file TEXT,
            created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()

    # Seed demo data on first run (keeps MVP usable without model input).
    cursor.execute("SELECT COUNT(*) FROM questions")
    if cursor.fetchone()[0] == 0:
        _seed_demo_data(cursor)
        conn.commit()

    conn.close()

def _seed_demo_data(cursor) -> None:
    now = datetime.now().isoformat()
    demo_rows = [
        ("Introduction to AI", "AI Basics", "History", "Explain the difference between narrow AI and general AI.", "Easy", "descriptive", "demo", now),
        ("Introduction to AI", "Search", "Uninformed search", "What is the difference between BFS and DFS in state-space search?", "Medium", "short", "demo", now),
        ("DAA", "Sorting", "Complexity", "Compare quicksort and mergesort in terms of time complexity and stability.", "Medium", "descriptive", "demo", now),
        ("DAA", "Greedy", "", "State the greedy-choice property and optimal substructure with an example.", "Hard", "descriptive", "demo", now),
        ("DBMS", "Normalization", "2NF/3NF", "Define 1NF, 2NF, and 3NF with a simple example.", "Medium", "short", "demo", now),
        ("DBMS", "Transactions", "ACID", "Explain ACID properties and why they matter in transactions.", "Easy", "descriptive", "demo", now),
        ("Machine Learning", "Supervised Learning", "Regression", "Differentiate between linear regression and logistic regression.", "Medium", "short", "demo", now),
        ("Machine Learning", "Model Evaluation", "Metrics", "When would you prefer F1-score over accuracy? Explain.", "Hard", "descriptive", "demo", now),
    ]
    cursor.executemany(
        '''
        INSERT INTO questions (subject, topic, subtopic, question, difficulty, question_type, source_file, created_date)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''',
        demo_rows,
    )

def save_questions(questions_data: List[Dict]) -> None:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    for q in questions_data:
        cursor.execute('''
            INSERT INTO questions (subject, topic, subtopic, question, difficulty, question_type, source_file, created_date)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            q['subject'], q['topic'], q.get('subtopic', ''), q['question'],
            q['difficulty'], q['question_type'], q.get('source_file', ''),
            q.get('created_date', datetime.now().isoformat())
        ))
    conn.commit()
    conn.close()

def get_questions(filters: Optional[Dict] = None) -> List[Dict]:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    query = "SELECT * FROM questions WHERE 1=1"
    params = []
    
    if filters:
        if filters.get('subject'):
            query += " AND subject = ?"
            params.append(filters['subject'])
        if filters.get('topic'):
            query += " AND topic = ?"
            params.append(filters['topic'])
        if filters.get('topic_contains'):
            query += " AND topic LIKE ?"
            params.append(f"%{filters['topic_contains']}%")
        if filters.get('question_contains'):
            query += " AND question LIKE ?"
            params.append(f"%{filters['question_contains']}%")
        if filters.get('difficulty'):
            query += " AND difficulty = ?"
            params.append(filters['difficulty'])
    
    query += " ORDER BY created_date DESC"
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]

def delete_questions(ids: List[int]) -> None:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    placeholders = ','.join('?' * len(ids))
    cursor.execute(f"DELETE FROM questions WHERE id IN ({placeholders})", ids)
    conn.commit()
    conn.close()

def get_analytics() -> Dict:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) as count FROM questions")
    total = cursor.fetchone()['count']
    
    cursor.execute("SELECT subject, COUNT(*) as count FROM questions GROUP BY subject")
    by_subject = {row['subject']: row['count'] for row in cursor.fetchall()}
    
    cursor.execute("SELECT difficulty, COUNT(*) as count FROM questions GROUP BY difficulty")
    by_difficulty = {row['difficulty']: row['count'] for row in cursor.fetchall()}
    
    cursor.execute("SELECT topic, COUNT(*) as count FROM questions GROUP BY topic")
    by_topic = {row['topic']: row['count'] for row in cursor.fetchall()}
    
    conn.close()
    
    return {
        'total_questions': total,
        'by_subject': by_subject,
        'by_difficulty': by_difficulty,
        'by_topic': by_topic
    }

def get_subjects() -> List[str]:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT subject FROM questions WHERE subject IS NOT NULL AND subject <> ''")
    subjects = sorted({row[0] for row in cursor.fetchall() if row[0]})
    conn.close()
    merged = sorted(set(DEFAULT_SUBJECTS).union(subjects))
    return merged

def get_topics(subject: Optional[str] = None) -> List[str]:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    if subject:
        cursor.execute(
            "SELECT DISTINCT topic FROM questions WHERE topic IS NOT NULL AND topic <> '' AND subject = ?",
            (subject,),
        )
    else:
        cursor.execute("SELECT DISTINCT topic FROM questions WHERE topic IS NOT NULL AND topic <> ''")
    topics = sorted({row[0] for row in cursor.fetchall() if row[0]})
    conn.close()
    return topics

init_db()
