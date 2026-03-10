from django.apps import AppConfig


class BanjiConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'banji'

    def ready(self):
       import banji.signals
