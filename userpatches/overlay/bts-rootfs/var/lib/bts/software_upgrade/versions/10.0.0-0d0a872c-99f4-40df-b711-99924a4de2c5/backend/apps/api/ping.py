from flask import Response


def ping() -> Response:
    response = Response(response='pong', status=200, mimetype='text/plain')
    response.headers['Cache-Control'] = 'no-store, must-revalidate'
    return response
