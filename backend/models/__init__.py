from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

from models.application import Application
from models.company_profile import CompanyProfile
from models.placement_drive import PlacementDrive
from models.student_profile import StudentProfile
from models.user import User
