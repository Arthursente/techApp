# apps configuration for ads
from django.apps import AppConfig


class AdsConfig(AppConfig):
	default_auto_field = 'django.db.models.BigAutoField'
	name = 'ads'

	def ready(self):
		# import signal handlers
		try:
			from . import signals  # noqa: F401
		except Exception:
			# avoid breaking import in environments where signals may fail
			pass

