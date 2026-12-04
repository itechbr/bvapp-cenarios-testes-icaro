"""
Pacote de testes funcionais (Selenium) do BVapp.
Autor: Ícaro Pontes
"""

import os
import django
from django.conf import settings

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
if not settings.configured:
    django.setup()
