from flask import Flask

from domain.service.game_service import IGameService
from web.route.game_route import GameRoute


def create_app(service: IGameService) -> Flask:
    app = Flask(__name__)
    app.add_url_rule("/game/<uuid>", view_func=GameRoute(service).post, methods=["POST"])
    return app
