from flask import Flask, render_template

app = Flask(__name__)


@app.route('/')
def hello_world():  # put application's code here
    return render_template('base.html')


@app.route('/openings')
def render_openings():
    return render_template('base.html')

@app.route('/about')
def render_about():
    return render_template('base.html')


if __name__ == '__main__':
    app.run()
