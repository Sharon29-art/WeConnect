from app import create_app, db
from app.models.v2 import Business
from utils.geocode import geocode_location
import os

app = create_app(os.getenv('APP_SETTINGS'))
app.app_context().push()

for biz in Business.query.filter(Business.latitude.is_(None)).all():
    lat, lng = geocode_location(biz.location)
    biz.latitude = lat
    biz.longitude = lng
    print(f"{biz.name}: {lat}, {lng}")

db.session.commit()