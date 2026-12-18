# DB 모듈
# - SQLite 급식 테이블 생성/저장/조회 담당

import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "docs.db")



# ===========================================================
#  1. init_db(): 문서 테이블 생성
# ===========================================================

def init_db():
    """
    docs 테이블이 없을 경우 docs 테이블을 생성합니다.
    """
    conn = None
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS docs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                text TEXT
            )
        """)

    except sqlite3.Error as e:
        print("DB 오류:", e)
        raise
 
    finally:
        if conn is not None:
            conn.close()



# ===========================================================
#  2. load_docs(): id를 입력하면 해당 문서를 반환함
# ===========================================================

def load_docs(id):
    """
    id를 입력하면 해당 문서를 반환합니다.
    """
    conn = None
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("SELECT * FROM docs WHERE id = ?", (id,))
        return cur.fetchall()

    except sqlite3.Error as e:
        print("DB 오류:", e)
        raise

    finally:
        if conn is not None:
            conn.close()



# ===========================================================
#  3. load_all_docs(): 저장된 모든 문서
# ===========================================================

def load_all_docs():
    conn = None
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("SELECT * FROM docs")
        return cur.fetchall()

    except sqlite3.Error as e:
        print("DB 오류:", e)
        raise

    finally:
        if conn is not None:
            conn.close()



# ===========================================================
#  4. save_new() : 새 문서 저장
# ===========================================================

def save_new(rows):
    conn = None
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("INSERT INTO docs (name, text) VALUES (?, ?)", rows)
        conn.commit()

    except sqlite3.Error as e:
        print("DB 오류:", e)
        if conn is not None:
            conn.rollback()
        raise

    finally:
        if conn is not None:
            conn.close()