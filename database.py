import sqlite3
from datetime import datetime

# 连接（或创建）数据库文件

conn = sqlite3.connect('tasks.db', check_same_thread=False)
cursor = conn.cursor()

def init_db():
    """初始化任务表"""
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        content TEXT NOT NULL,
        deadline TEXT,
        status TEXT DEFAULT '未完成',
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
         )
        ''')
    conn.commit()

def add_task(content, deadline=None):
    """添加任务到数据库"""
    if deadline is None:
        deadline = "未设定"
    cursor.execute('INSERT INTO tasks (content, deadline) VALUES (?, ?)', (content, deadline))
    conn.commit()
    return f"任务已记录：{content}，截止时间：{deadline}"

def get_pending_tasks():
    """获取所有未完成的任务"""
    cursor.execute("SELECT content, deadline FROM tasks WHERE status = '未完成'")
    tasks = cursor.fetchall()
    if not tasks:
        return "目前没有未完成的任务。"
    return "\n".join([f"- {t[0]} (截止: {t[1]})" for t in tasks])

# 初始化数据库

init_db()
def init_diary_db():
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS diaries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT NOT NULL,
            category TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()

def add_diary(content, category="日常"):
    cursor.execute(
        'INSERT INTO diaries (content, category) VALUES (?, ?)',
        (content, category)
    )
    conn.commit()
    return f"成长记录已保存：{content}"

def get_all_diaries():
    cursor.execute(
        "SELECT category, content, created_at FROM diaries ORDER BY created_at DESC"
    )
    rows = cursor.fetchall()
    if not rows:
        return "还没有任何记录"
    return "\n".join(
        [f"[{r[0]}] {r[2]}｜{r[1]}" for r in rows]
    )