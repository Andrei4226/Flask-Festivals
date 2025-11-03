from flask_script import Manager
from demo_flask_oracle_app.app import create_app

app = create_app()

manager = Manager(app)
manager.add_command('db', MigrateCommand)

if __name__ == '__main__':
    manager.run()
