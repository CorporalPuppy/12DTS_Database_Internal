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
    """
    This function gets results from a query and changes the color_side values from 1 to White and 0 to Black
    :param nested_list: This contains the results from the query which is in the form of a Nested List
    :return: Returns an updated Nested List that has been corrected and updated.
    """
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


def get_proper_display_name(text):
    """
    Formats the text by removing underscores and spaces.
    :param text: Contains the text that we would like to format
    :return: Returns a formatted text.
    """
    stripped_text = text.replace("_", " ")
    final_text = stripped_text.title()

    return final_text


def get_proper_field_names(column_list):
    """
    Formats the field names in the global variable
    :param column_list: Contains the list of columns that we would format
    :return: Returns a formatted list.
    """
    updated_column_list = []
    for column in column_list:
        updated_column = get_proper_display_name(column)  # strips underscores and spaces
        updated_column_list.append(updated_column)

    return updated_column_list


def highlight_term(text, term):
    """
    This function is made to
    :param text: The text that contains the thing we want to highlight
    :param term: The thing we want to highlight
    :return:
    """
    lower_text = text.lower()
    lower_term = term.lower().strip("%")

    index = lower_text.find(lower_term)  # gets the index of where the term starts at in the text
    if index == -1:
        return text  # find() returns -1 if it cannot find the term in the text

    # splits the 3 parts of the line into 3 different parts
    before_term = text[:index]  # content before the match
    matched_term = text[index:index + len(term.strip("%"))]  # the matched content
    after_term = text[index + len(term.strip("%")):]  # the content after the match

    final_result = before_term + f"<span class='highlight'>{matched_term}</span>" + after_term

    return final_result


@app.route('/')
def render_home():
    """
    Renders the welcome and main html.
    :return: a rendered html
    """
    return render_template('home.html')


@app.route('/search', methods=['GET', 'POST'])
def render_search_result():
    """
    renders a page that will contain the search results of the POST method.
    :return: a rendered page
    """
    search = request.form['search']  # contains the inputted words in the search bar
    title = "Search Results for '" + search + "'"

    stringed_fields = ""
    for field in field_names[1:]:
        if field == field_names[-1]:
            stringed_fields = stringed_fields + " " + field
        else:
         stringed_fields = stringed_fields + " " + field + ","

    query = "SELECT" + stringed_fields + " FROM chess_openings WHERE "

    # The following is an addition to the query
    # We loop through all the field names and search every single one
    for i in range(len(field_names)):
        if field_names[i] != field_names[0]:
            if i == len(field_names) - 1:  # checks if it is the last field name to add
                query = query + field_names[i] + " like ?"
            else:
                query = query + field_names[i] + " like ? OR "

    search = "%" + search + "%"  # contains the subject of the search

    # The following code is intended to create 11 search values in a tuple
    # This methods will create said tuple without manually typing 11 %search% values
    field_param = []
    for k in range(len(field_names) - 1):  # iterate through every single field
        field_param.append(search)
    field_param = tuple(field_param)  # convert list to tuple

    search_results = create_table(DATABASE, query, field_parameters=field_param)  # returns a list of openings that returns the results
    updated_results = get_updated_color_side(search_results)  # changes 1 to White and 0 to Black
    proper_field_names = get_proper_field_names(field_names[1:])

    # Highlight the specific words that match the search
    highlighted_results = []
    for opening in updated_results:
        new_opening = []
        for data in opening:
            # checks if search condition can be found in any of the result from the query
            if (search.strip("%")).lower() in (str(data)).lower():
                new_opening.append(highlight_term(str(data), str(search)))
            else:
                new_opening.append(data)
        highlighted_results.append(new_opening)

    return render_template('openings_list.html', openings=highlighted_results, title=title, headers=proper_field_names, search_term=request.form['search'])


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
    updated_openings = get_updated_color_side(openings)

    proper_field_names = get_proper_field_names(field_names[1:])

    return render_template('openings_list.html', openings=updated_openings, headers=proper_field_names, title=title)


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

        title = get_proper_display_name(sort_type)

        query = "SELECT opening_name, " + sort_type + " FROM chess_openings ORDER BY " + sort_type  # adds the sort attached to the query
        # checks if the sort_type argument contains an argument that requires to be in DESC order
        if sort_type in ['games_played', 'performance_rating', 'average_rating', 'win_rate', 'draw_rate', 'loss_rate']:
            query = query + " DESC"

        header_title = title
    else:
        query = "SELECT opening_name, white_side FROM chess_openings WHERE white_side= " + sort_type
        if int(sort_type) == 1:
            title = "White Openings"
        else:
            title = "Black Openings"
        header_title = "Color Side"

    raw_openings = create_table(DATABASE, query)
    updated_openings = get_updated_color_side(raw_openings)  # changes 1 to White and 0 to Black

    return render_template('openings_list.html', openings=updated_openings, headers=["Opening Name", header_title], title=title)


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

    proper_field_names = get_proper_field_names(field_names)

    return render_template('opening.html', details=updated_opening_data, column_names=proper_field_names)


@app.route('/statistics/')
def render_statistics():
    """
    renders the comparison pages by stated arguments
    :return:
    """
    compare_condition = request.args.get('compare')

    query = "SELECT * FROM chess_openings ORDER BY " + compare_condition + " DESC LIMIT 2"
    compared_openings = create_table(DATABASE, query)
    updated_openings = get_updated_color_side(compared_openings)

    proper_field_names = get_proper_field_names(field_names)
    return render_template('compare_openings.html', details=updated_openings, column_names=proper_field_names)


@app.route('/about')
def render_about():
    """
    renders the about page
    :return:
    """
    query = "SELECT role, name FROM website_credits"
    credit_table = create_table(DATABASE, query)
    return render_template('about.html', credits=credit_table)


if __name__ == '__main__':
    app.run()
