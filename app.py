from flask import Flask, render_template
import sqlite3
from sqlite3 import Error

app = Flask(__name__)
DATABASE = 'Chess Openings'


def create_connection(db_file):
    """
    Creates a connection (bridge) to the database specified by db_file
    :param db_file: contains the data source
    :return: returns the connection made to the datasource
    """
    try:
        connection = sqlite3.connect(db_file)
        return connection
    except Error as e:
        print(e)
    return None


def create_table(database, query, field_parameters=''):
    """
    Creates a table following the query conditions in the database.
    :param database: contains the datasource we are connecting to
    :param query: contain the instructions/conditions we are taking data from
    :param field_parameters: if there are any special filters this will contain it
    :return:
    """
    con = create_connection(database)
    cur = con.cursor()
    # If there are specific filters set in the query we will run the special execute
    if field_parameters != '':
        cur.execute(query, (field_parameters,))
    else:
        cur.execute(query)

    table = cur.fetchall()
    con.close()
    return table


@app.route('/')
def render_home():  # put application's code here
    return render_template('home.html')


@app.route('/openings')
def render_openings():
    query = "SELECT * FROM chess_openings"
    openings = create_table(DATABASE, query)
    for opening in range(len(openings)): #unpacks the list to 1 list composed of
        for data in openings[opening]:
            if  == 0:


    return render_template('openings.html', openings=openings)


@app.route('/about')
def render_about():
    return render_template('base.html')


if __name__ == '__main__':
    app.run()
