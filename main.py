from website import create_app
import mysql.connector

database = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
)
cursor = database.cursor()

app = create_app()

if __name__ == '__main__':   
    app.run(debug=True, port=5001)

