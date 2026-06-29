from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import sqlite3
import random
import os
import sys
import webbrowser
import threading
from datetime import datetime

if getattr(sys, "frozen", False):
    APP_DIR = os.path.dirname(sys.executable)
    RESOURCE_DIR = sys._MEIPASS
else:
    APP_DIR = os.path.dirname(os.path.abspath(__file__))
    RESOURCE_DIR = APP_DIR

DIST_DIR = os.path.join(RESOURCE_DIR, "dist")
DB_NAME = os.path.join(APP_DIR, "oral_calc.db")

app = Flask(__name__, static_folder=DIST_DIR, static_url_path="")
CORS(app)

def get_conn():
    return sqlite3.connect(DB_NAME)


def init_db():
    conn = get_conn()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS practice_record (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        mode TEXT,
        grade INTEGER,
        question_type TEXT,
        total_count INTEGER,
        correct_count INTEGER,
        accuracy REAL,
        duration INTEGER,
        created_at TEXT
    )
    """)

    # 兼容旧数据库：如果旧表没有 mode / duration 字段，就自动补上
    try:
        cursor.execute("ALTER TABLE practice_record ADD COLUMN mode TEXT DEFAULT 'practice'")
    except sqlite3.OperationalError:
        pass

    try:
        cursor.execute("ALTER TABLE practice_record ADD COLUMN duration INTEGER DEFAULT 0")
    except sqlite3.OperationalError:
        pass

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS wrong_question (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        grade INTEGER,
        question_type TEXT,
        question TEXT,
        user_answer TEXT,
        correct_answer TEXT,
        created_at TEXT
    )
    """)

    conn.commit()
    conn.close()


def calc_left_to_right(a, op1, b, op2, c):
    if op1 == "+":
        first = a + b
    else:
        first = a - b

    if op2 == "+":
        return first + c
    else:
        return first - c


def generate_one_question(grade, question_type):
    """
    题型：
    add_10          10以内加法
    sub_10          10以内减法
    add_sub_20      20以内加减法
    add_sub_100     100以内加减法
    mul_table       表内乘法
    div_table       表内除法
    add_sub_mix     加减混合
    mul_div_mix     乘除混合
    mixed_easy      简单四则混合
    paren_easy      带小括号运算
    """

    old_type_map = {
        "+": "add_sub_20",
        "-": "add_sub_20",
        "*": "mul_table",
        "/": "div_table",
        "mixed": "mixed_easy",
        "add_sub": "add_sub_mix",
        "mul_div": "mul_div_mix"
    }

    question_type = old_type_map.get(question_type, question_type)

    # 一年级不出乘除和括号，防止超纲
    if grade == 1 and question_type not in ["add_10", "sub_10", "add_sub_20", "add_sub_100"]:
        question_type = "add_sub_20"

    if question_type == "add_10":
        a = random.randint(0, 10)
        b = random.randint(0, 10 - a)
        answer = a + b
        question = f"{a} + {b}"

    elif question_type == "sub_10":
        a = random.randint(0, 10)
        b = random.randint(0, a)
        answer = a - b
        question = f"{a} - {b}"

    elif question_type == "add_sub_20":
        op = random.choice(["+", "-"])

        if op == "+":
            a = random.randint(0, 20)
            b = random.randint(0, 20 - a)
            answer = a + b
            question = f"{a} + {b}"
        else:
            a = random.randint(0, 20)
            b = random.randint(0, a)
            answer = a - b
            question = f"{a} - {b}"

    elif question_type == "add_sub_100":
        op = random.choice(["+", "-"])

        if op == "+":
            a = random.randint(1, 100)
            b = random.randint(0, 100 - a)
            answer = a + b
            question = f"{a} + {b}"
        else:
            a = random.randint(1, 100)
            b = random.randint(0, a)
            answer = a - b
            question = f"{a} - {b}"

    elif question_type == "mul_table":
        a = random.randint(1, 9)
        b = random.randint(1, 9)
        answer = a * b
        question = f"{a} × {b}"

    elif question_type == "div_table":
        b = random.randint(1, 9)
        answer = random.randint(1, 9)
        a = b * answer
        question = f"{a} ÷ {b}"

    elif question_type == "add_sub_mix":
        while True:
            a = random.randint(1, 80)
            b = random.randint(1, 20)
            c = random.randint(1, 20)
            op1 = random.choice(["+", "-"])
            op2 = random.choice(["+", "-"])

            answer = calc_left_to_right(a, op1, b, op2, c)

            if 0 <= answer <= 100:
                question = f"{a} {op1} {b} {op2} {c}"
                break

    elif question_type == "mul_div_mix":
        while True:
            a = random.randint(1, 9)
            b = random.randint(1, 9)
            c = random.randint(1, 9)

            value = a * b

            if value % c == 0:
                answer = value // c
                question = f"{a} × {b} ÷ {c}"
                break

    elif question_type == "mixed_easy":
        pattern = random.choice([
            "a_plus_b_mul_c",
            "a_mul_b_plus_c",
            "a_minus_b_mul_c",
            "a_mul_b_minus_c",
            "a_plus_b_div_c",
            "a_div_b_plus_c"
        ])

        if pattern == "a_plus_b_mul_c":
            a = random.randint(1, 50)
            b = random.randint(1, 9)
            c = random.randint(1, 9)
            answer = a + b * c
            question = f"{a} + {b} × {c}"

        elif pattern == "a_mul_b_plus_c":
            a = random.randint(1, 9)
            b = random.randint(1, 9)
            c = random.randint(1, 50)
            answer = a * b + c
            question = f"{a} × {b} + {c}"

        elif pattern == "a_minus_b_mul_c":
            b = random.randint(1, 9)
            c = random.randint(1, 9)
            temp = b * c
            a = random.randint(temp, temp + 50)
            answer = a - temp
            question = f"{a} - {b} × {c}"

        elif pattern == "a_mul_b_minus_c":
            a = random.randint(1, 9)
            b = random.randint(1, 9)
            max_c = a * b
            c = random.randint(0, max_c)
            answer = a * b - c
            question = f"{a} × {b} - {c}"

        elif pattern == "a_plus_b_div_c":
            c = random.randint(1, 9)
            div_answer = random.randint(1, 9)
            b = c * div_answer
            a = random.randint(1, 50)
            answer = a + div_answer
            question = f"{a} + {b} ÷ {c}"

        else:
            b = random.randint(1, 9)
            div_answer = random.randint(1, 9)
            a = b * div_answer
            c = random.randint(1, 50)
            answer = div_answer + c
            question = f"{a} ÷ {b} + {c}"

    elif question_type == "paren_easy":
        pattern = random.choice([
            "paren_add_mul",
            "paren_sub_mul",
            "mul_paren_add",
            "paren_add_div",
            "a_minus_paren_add"
        ])

        if pattern == "paren_add_mul":
            a = random.randint(1, 20)
            b = random.randint(1, 20)
            c = random.randint(2, 9)
            answer = (a + b) * c
            question = f"({a} + {b}) × {c}"

        elif pattern == "paren_sub_mul":
            a = random.randint(10, 50)
            b = random.randint(1, a)
            c = random.randint(2, 9)
            answer = (a - b) * c
            question = f"({a} - {b}) × {c}"

        elif pattern == "mul_paren_add":
            a = random.randint(2, 9)
            b = random.randint(1, 20)
            c = random.randint(1, 20)
            answer = a * (b + c)
            question = f"{a} × ({b} + {c})"

        elif pattern == "paren_add_div":
            divisor = random.randint(2, 9)
            answer = random.randint(2, 9)
            total = divisor * answer
            a = random.randint(1, total - 1)
            b = total - a
            question = f"({a} + {b}) ÷ {divisor}"

        else:
            b = random.randint(1, 20)
            c = random.randint(1, 20)
            total = b + c
            a = random.randint(total, total + 50)
            answer = a - total
            question = f"{a} - ({b} + {c})"

    else:
        a = random.randint(0, 20)
        b = random.randint(0, 20 - a)
        answer = a + b
        question = f"{a} + {b}"

    return {
        "question": question,
        "answer": answer
    }


@app.route("/")
def index():
    index_path = os.path.join(DIST_DIR, "index.html")

    if os.path.exists(index_path):
        return send_from_directory(DIST_DIR, "index.html")

    return jsonify({
        "code": 200,
        "message": "后端已启动，但没有找到前端页面。请先运行 build_frontend.bat。"
    })


@app.route("/api/generate", methods=["POST"])
def generate_questions():
    data = request.get_json() or {}

    grade = int(data.get("grade", 1))
    question_type = data.get("question_type", "add_sub_20")
    count = int(data.get("count", 10))

    questions = []

    for i in range(count):
        q = generate_one_question(grade, question_type)
        questions.append({
            "id": i + 1,
            "question": q["question"],
            "answer": q["answer"]
        })

    return jsonify({
        "code": 200,
        "message": "题目生成成功",
        "questions": questions
    })


@app.route("/api/submit", methods=["POST"])
def submit_answers():
    data = request.get_json() or {}

    username = data.get("username", "未命名学生")
    mode = data.get("mode", "practice")
    grade = int(data.get("grade", 1))
    question_type = data.get("question_type", "add_sub_20")
    duration = int(data.get("duration", 0))
    answers = data.get("answers", [])

    total_count = len(answers)
    correct_count = 0
    wrong_list = []

    for item in answers:
        question = item.get("question", "")
        correct_answer = str(item.get("correct_answer", "")).strip()
        user_answer = str(item.get("user_answer", "")).strip()

        try:
            is_correct = float(user_answer) == float(correct_answer)
        except ValueError:
            is_correct = user_answer == correct_answer

        if is_correct:
            correct_count += 1
        else:
            wrong_list.append({
                "question": question,
                "user_answer": user_answer,
                "correct_answer": correct_answer
            })

    accuracy = round(correct_count / total_count * 100, 2) if total_count > 0 else 0
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    conn = get_conn()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO practice_record
    (username, mode, grade, question_type, total_count, correct_count, accuracy, duration, created_at)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        username,
        mode,
        grade,
        question_type,
        total_count,
        correct_count,
        accuracy,
        duration,
        created_at
    ))

    for wrong in wrong_list:
        cursor.execute("""
        INSERT INTO wrong_question
        (username, grade, question_type, question, user_answer, correct_answer, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            username,
            grade,
            question_type,
            wrong["question"],
            wrong["user_answer"],
            wrong["correct_answer"],
            created_at
        ))

    conn.commit()
    conn.close()

    return jsonify({
        "code": 200,
        "message": "批改完成",
        "mode": mode,
        "total_count": total_count,
        "correct_count": correct_count,
        "wrong_count": total_count - correct_count,
        "accuracy": accuracy,
        "duration": duration,
        "wrong_questions": wrong_list
    })


@app.route("/api/history", methods=["GET"])
def get_history():
    username = request.args.get("username", "")
    mode = request.args.get("mode", "")

    conn = get_conn()
    cursor = conn.cursor()

    sql = """
    SELECT id, username, mode, grade, question_type,
           total_count, correct_count, accuracy, duration, created_at
    FROM practice_record
    WHERE 1 = 1
    """
    params = []

    if username:
        sql += " AND username = ?"
        params.append(username)

    if mode:
        sql += " AND mode = ?"
        params.append(mode)

    sql += " ORDER BY id DESC"

    cursor.execute(sql, params)
    rows = cursor.fetchall()
    conn.close()

    records = []

    for row in rows:
        records.append({
            "id": row[0],
            "username": row[1],
            "mode": row[2],
            "grade": row[3],
            "question_type": row[4],
            "total_count": row[5],
            "correct_count": row[6],
            "accuracy": row[7],
            "duration": row[8],
            "created_at": row[9]
        })

    return jsonify({
        "code": 200,
        "records": records
    })


@app.route("/api/history", methods=["DELETE"])
def clear_history():
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM practice_record")
    conn.commit()
    conn.close()

    return jsonify({
        "code": 200,
        "message": "历史记录已清空"
    })


@app.route("/api/wrong", methods=["GET"])
def get_wrong_questions():
    username = request.args.get("username", "")

    conn = get_conn()
    cursor = conn.cursor()

    if username:
        cursor.execute("""
        SELECT id, username, grade, question_type,
               question, user_answer, correct_answer, created_at
        FROM wrong_question
        WHERE username = ?
        ORDER BY id DESC
        """, (username,))
    else:
        cursor.execute("""
        SELECT id, username, grade, question_type,
               question, user_answer, correct_answer, created_at
        FROM wrong_question
        ORDER BY id DESC
        """)

    rows = cursor.fetchall()
    conn.close()

    wrong_questions = []

    for row in rows:
        wrong_questions.append({
            "id": row[0],
            "username": row[1],
            "grade": row[2],
            "question_type": row[3],
            "question": row[4],
            "user_answer": row[5],
            "correct_answer": row[6],
            "created_at": row[7]
        })

    return jsonify({
        "code": 200,
        "wrong_questions": wrong_questions
    })


@app.route("/api/wrong", methods=["DELETE"])
def clear_wrong_questions():
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM wrong_question")
    conn.commit()
    conn.close()

    return jsonify({
        "code": 200,
        "message": "错题记录已清空"
    })


@app.route("/<path:path>")
def serve_frontend(path):
    file_path = os.path.join(DIST_DIR, path)

    if os.path.exists(file_path):
        return send_from_directory(DIST_DIR, path)

    index_path = os.path.join(DIST_DIR, "index.html")
    if os.path.exists(index_path):
        return send_from_directory(DIST_DIR, "index.html")

    return jsonify({
        "code": 404,
        "message": "前端文件不存在，请先运行 build_frontend.bat。"
    }), 404


def open_browser():
    webbrowser.open("http://127.0.0.1:5000")


if __name__ == "__main__":
    init_db()
    threading.Timer(1.0, open_browser).start()
    app.run(host="127.0.0.1", port=5000, debug=False)