# import sqlite3

# # соединение
# conn = sqlite3.connect("mydb.sqlite3")
# cursor = conn.cursor()

# # создаём таблицу
# cursor.execute("""
#     CREATE TABLE IF NOT EXISTS users (
#         id INTEGER PRIMARY KEY AUTOINCREMENT,
#         name TEXT NOT NULL,
#         age INTEGER,
#         email TEXT UNIQUE
#     );
# """)

# # удаление дубликатов
# cursor.execute("DELETE FROM users")

# # cursor.execute("DELETE FROM users WHERE id = ?", (23,))
# # conn.commit()


# # добавляем одного пользователя
# cursor.execute(
#     "INSERT INTO users (name, age, email) VALUES (?, ?, ?)",
#     ("Bekbolot", 18, "test@example.com")
# )

# # список пользователей
# users = [
#     ("Aibek", 19, "aibek19@gmail.com"),
#     ("Nursultan", 18, "nursultan.dev@gmail.com"),
#     ("Erbol", 17, "erbol.student@gmail.com"),
#     ("Almaz", 20, "almaz.code@gmail.com"),
#     ("Timur", 16, "timur.tech@gmail.com"),
# ]

# # вставка нескольких
# cursor.executemany(
#     "INSERT INTO users (name, age, email) VALUES (?, ?, ?)",
#     users
# )

# #фильтрация

# cursor.execute("SELECT  * FROM  users WHERE age > ?", (15,))
# print(cursor.fetchall())

# # получение одного строки
# cursor.execute("SELECT * FROM users WHERE id = ?", (11,))
# print(cursor.fetchone())


# cursor.execute("UPDATE users SET age = ? WHERE id = ?", (26, 1))
# conn.commit()



# # сохраняем
# conn.commit()

# # читаем
# cursor.execute("SELECT * FROM users")
# rows = cursor.fetchall()



# # вывод результата
# for r in rows:
#     print(r)

# # закрываем соединение
# conn.close()
