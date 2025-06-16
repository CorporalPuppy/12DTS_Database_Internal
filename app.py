from flask import Flask, render_template, request
import sqlite3
from sqlite3 import Error

app = Flask(__name__)
DATABASE = 'Chess Openings'

field_names = ["id", "opening_name", "white_side", "games_played", "eco_code", "last_played", "performance_rating",
               "average_rating", "win_rate", "draw_rate", "loss_rate"]  # list of all the column names in the database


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
        cur.execute(query, field_parameters)
    else:
        cur.execute(query)

    table = cur.fetchall()
    con.close()
    return table


def get_updated_color_side(nested_list):
    # The following changes the list of data of 1 record which is a tuple into a list.
    # We then modify the list to replace 1 with White and 0 for Black
    # create a new list after converting the list back to a tuple
    updated_nested_list = []
    for row in nested_list:
        data_list = list(row)  # converts 1 record of an opening which is a tuple to a list

        #  the following will check each data in the list for 1 or 0 and replace it with White or Black
        for i in range(len(data_list)):
            if data_list[i] == 1:
                data_list[i] = "White"
            elif data_list[i] == 0:
                data_list[i] = "Black"

        updated_nested_list.append(tuple(data_list))  # converts the list of data of 1 record back to tuple

    return updated_nested_list


@app.route('/')
def render_home():  # put application's code here
    return render_template('home.html')


@app.route('/search', methods=['GET', 'POST'])
def render_search_result():
    """
    renders a page that will contain the search results of the POST method.
    :return: a rendered page
    """
    search = request.form['search']  # contains the inputted words in the search bar
    title = "Search Results for " + search

    query = "SELECT * FROM chess_openings WHERE "

    # The following is an addition to the query
    # We loop through all the field names and search every single one
    for i in range(len(field_names)):
        if i == len(field_names) - 1:  # checks if it is the last field name to add
            query = query + field_names[i] + " like ?"
        else:
            query = query + field_names[i] + " like ? OR "

    search = "%" + search + "%"  # contains the subject of the search

    # The following code is intended to create 11 search values in a tuple
    # This methods will create said tuple without manually typing 11 %search% values
    field_param = []
    for k in field_names:  # iterate through every single field
        field_param.append(search)
    field_param = tuple(field_param)  # convert list to tuple

    search_results = create_table(DATABASE, query,
                                  field_parameters=field_param)  # returns a list of openings that returns the results
    updated_results = get_updated_color_side(search_results)  # changes 1 to White and 0 to Black
    return render_template('openings_list.html', openings=updated_results, title=title)


@app.route('/openings')
def render_all_openings():
    """
    This function renders all the openings available in the database.
    :return: Returns a rendered html file of all the openings.
    """
    title = "All Openings"

    fields_included = []
    for field in field_names:
        if field != 'id':
            fields_included.append(field)
    fields_included = ", ".join(fields_included)

    query = "SELECT " + fields_included + " FROM chess_openings"
    openings = create_table(DATABASE, query)

    return render_template('openings_list.html', openings=openings, headers=field_names[1:], title=title)


@app.route('/openings/')
def render_filtered_openings():
    """
    This function is run as a hub or a main all openings for the main openings page.
    Parameters are not included in this function.
    :return: Renders and passes information to the html.
    """
    sort_type = request.args.get('color_side')  # get the argument set in the href properties in the anchor tags

    # The immediate below if statement checks if there is a valid argument stated in the color_side
    # It then follows up with a custom query if the argument set needs to be in Descending order
    # Else if the argument is valid for color_side then we filter out the openings
    if sort_type is None:
        sort_type = request.args.get('sort')  # replace the sort_type with a valid argument

        title = sort_type.strip("_")
        print(title)

        query = "SELECT opening_name, " + sort_type + " FROM chess_openings ORDER BY " + sort_type  # adds the sort attached to the query
        # checks if the sort_type argument contains an argument that requires to be in DESC order
        if sort_type in ['games_played', 'performance_rating', 'average_rating', 'win_rate', 'draw_rate', 'loss_rate']:
            query = query + " DESC"
    else:
        query = "SELECT opening_name, white_side FROM chess_openings WHERE white_side= " + sort_type

    raw_openings = create_table(DATABASE, query)
    updated_openings = get_updated_color_side(raw_openings)  # changes 1 to White and 0 to Black

    return render_template('openings_list.html', openings=updated_openings, headers=["Opening Name", sort_type])


@app.route('/openings/<opening>')
def render_detailed_opening(opening):
    """
    This function is designed to display more information on the opening in a separate page.
    :param opening: contains the name of the opening
    :return: returns a rendered html file
    """
    query = "SELECT * FROM chess_openings WHERE opening_name=?"
    opening_details = create_table(DATABASE, query, field_parameters=(opening,))
    updated_opening_data = get_updated_color_side(opening_details)  # changes 1 to white and 0 to black

    return render_template('opening.html', details=updated_opening_data, column_names=field_names)


@app.route('/about')
def render_about():
    return render_template('base.html')


if __name__ == '__main__':
    app.run()
