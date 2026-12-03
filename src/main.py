from di.container import Container
from web.module.game_module import create_app

if __name__ == "__main__":
    container = Container()
    app = create_app(container.service)
    app.run()
