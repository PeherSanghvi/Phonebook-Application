from fastapi import APIRouter

from app.controllers.contact import contact_controller

router = contact_controller.router