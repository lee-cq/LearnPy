# coding: utf-8

from bottle import Bottle, run

app = Bottle()


@app.route('/')
def index():
    return


run(app, host='127.0.0.1', port=8080, debug=True, reloader=True)
