import sqlite3
from datetime import datetime
from config import DATABASE 
import os
import cv2

class DatabaseManager:
    def __init__(self, database):
        self.database = database

    def create_tables(self):
        conn = sqlite3.connect(self.database)
        try:
            with conn:
                conn.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    user_name TEXT
                )
            ''')

                conn.execute('''
                CREATE TABLE IF NOT EXISTS prizes (
                    prize_id INTEGER PRIMARY KEY,
                    image TEXT,
                    used INTEGER DEFAULT 0
                )
            ''')

                conn.execute('''
                CREATE TABLE IF NOT EXISTS winners (
                    user_id INTEGER,
                    prize_id INTEGER,
                    win_time TEXT,
                    FOREIGN KEY(user_id) REFERENCES users(user_id),
                    FOREIGN KEY(prize_id) REFERENCES prizes(prize_id)
                )
            ''')

                conn.commit()
        finally:
            conn.close()

    def add_user(self, user_id, user_name):
        conn = sqlite3.connect(self.database)
        try:
            with conn:
                conn.execute('INSERT INTO users VALUES (?, ?)', (user_id, user_name))
                conn.commit()
        finally:
            conn.close()

    def add_prize(self, data):
        conn = sqlite3.connect(self.database)
        try:
            with conn:
                conn.executemany('''INSERT INTO prizes (image) VALUES (?)''', data)
                conn.commit()
        finally:
            conn.close()

    def ensure_prizes(self):
        conn = sqlite3.connect(self.database)
        try:
            with conn:
                count = conn.execute('SELECT COUNT(*) FROM prizes').fetchone()[0]
                if count == 0:
                    img_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'img')
                    if os.path.isdir(img_dir):
                        prizes_img = sorted(os.listdir(img_dir))
                        if prizes_img:
                            data = [(x,) for x in prizes_img]
                            conn.executemany('''INSERT INTO prizes (image) VALUES (?)''', data)
                            conn.commit()
                return conn.execute('SELECT COUNT(*) FROM prizes').fetchone()[0]
        finally:
            conn.close()

    def add_winner(self, user_id, prize_id):
        win_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        conn = sqlite3.connect(self.database)
        try:
            with conn:
                cur = conn.cursor()
                cur.execute("SELECT * FROM winners WHERE user_id = ? AND prize_id = ?", (user_id, prize_id))
                if cur.fetchall():
                    return 0
                else:
                    conn.execute('''INSERT INTO winners (user_id, prize_id, win_time) VALUES (?, ?, ?)''', (user_id, prize_id, win_time))
                    conn.commit()
                    return 1
        finally:
            conn.close()

  
    def mark_prize_used(self, prize_id):
        conn = sqlite3.connect(self.database)
        try:
            with conn:
                conn.execute('''UPDATE prizes SET used = 1 WHERE prize_id = ?''', (prize_id,))
                conn.commit()
        finally:
            conn.close()

    def get_users(self):
        conn = sqlite3.connect(self.database)
        try:
            with conn:
                cur = conn.cursor()
                cur.execute('SELECT * FROM users')
                return [x[0] for x in cur.fetchall()]
        finally:
            conn.close()
        
    def get_prize_img(self, prize_id):
        conn = sqlite3.connect(self.database)
        try:
            with conn:
                cur = conn.cursor()
                cur.execute('SELECT image FROM prizes WHERE prize_id = ?', (prize_id, ))
                return cur.fetchall()[0][0]
        finally:
            conn.close()
            
    def get_random_prize(self):
        conn = sqlite3.connect(self.database)
        try:
            with conn:
                cur = conn.cursor()
                cur.execute('SELECT prize_id, image FROM prizes WHERE used = 0 ORDER BY RANDOM() LIMIT 1')
                return cur.fetchone()
        finally:
            conn.close()
    def get_winners_count(self, prize_id):
        conn = sqlite3.connect(self.database)
        try:
            with conn:
                cur = conn.cursor()
                cur.execute('SELECT COUNT(*) FROM winners WHERE prize_id = ?', (prize_id, ))
                return cur.fetchone()[0]
        finally:
            conn.close()

    def get_rating(self):
        conn = sqlite3.connect(self.database)
        try:
            with conn:
                cur = conn.cursor()
                cur.execute('''
                    SELECT users.user_name, COUNT(winners.prize_id) AS prize_count
                    FROM users
                    LEFT JOIN winners ON users.user_id = winners.user_id
                    GROUP BY users.user_id
                    ORDER BY prize_count DESC
                ''')
                return cur.fetchall()
        finally:
            conn.close()
    def un_login(self, user_id):
        conn = sqlite3.connect(self.database)
        try:
            with conn:
                conn.execute('DELETE FROM users WHERE user_id = ?', (user_id,))
                conn.commit()
        finally:
            conn.close()
    def get_user_name(self, user_id):
        conn = sqlite3.connect(self.database)
        try:
            with conn:
                cur = conn.cursor()
                cur.execute('SELECT user_name FROM users WHERE user_id = ?', (user_id,))
                result = cur.fetchone()
                return result[0] if result else None
        finally:
            conn.close()
    def get_user_prizes(self, user_id):
        conn = sqlite3.connect(self.database)
        try:
            with conn:
                cur = conn.cursor()
                cur.execute('''
                    SELECT prizes.image
                    FROM winners
                    JOIN prizes ON winners.prize_id = prizes.prize_id
                    WHERE winners.user_id = ?
                ''', (user_id,))
                return [x[0] for x in cur.fetchall()]
        finally:
            conn.close()

    def get_winners_img(self, user_id):
        conn = sqlite3.connect(self.database)
        try:
            with conn:
                cur = conn.cursor()
                cur.execute('''
                    SELECT prizes.image
                    FROM winners
                    INNER JOIN prizes ON winners.prize_id = prizes.prize_id
                    WHERE user_id = ?
                ''', (user_id, ))
                return [x[0] for x in cur.fetchall()]
        finally:
            conn.close()

def hide_img(img_name):
    image = cv2.imread(f'img/{img_name}')
    blurred_image = cv2.GaussianBlur(image, (15, 15), 0)
    pixelated_image = cv2.resize(blurred_image, (30, 30), interpolation=cv2.INTER_NEAREST)
    pixelated_image = cv2.resize(pixelated_image, (image.shape[1], image.shape[0]), interpolation=cv2.INTER_NEAREST)
    cv2.imwrite(f'hidden_img/{img_name}', pixelated_image)

if __name__ == '__main__':
    manager = DatabaseManager(DATABASE)
    manager.create_tables()
    prizes_img = os.listdir('img')
    data = [(x,) for x in prizes_img]
    manager.add_prize(data)