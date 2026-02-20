cd /home/site/wwwroot

python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python manage.py runserver 0.0.0.0:8000