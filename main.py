from website import createa_app
import mysql.connector

database = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
)
cursor = database.cursor()

app = createa_app()

if __name__ == '__main__':   
    app.run(debug=True, port=5001)

