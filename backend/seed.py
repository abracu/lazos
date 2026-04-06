"""Seed script - insert demo data into Lazos database."""

import sys
sys.path.insert(0, ".")

from sqlalchemy import text
from database import SessionLocal, engine, Base
from models.user import User
from models.pet import Pet
from models.medical_record import MedicalRecord
from models.appointment import Appointment
from utils.auth import hash_password

# Create all tables (also ensures uuid-ossp extension for Cloud SQL)
with engine.connect() as conn:
    conn.execute(text("CREATE EXTENSION IF NOT EXISTS \"uuid-ossp\""))
    conn.commit()

Base.metadata.create_all(bind=engine)

db = SessionLocal()

try:
    # Create users
    user1 = db.query(User).filter(User.email == "owner1@example.com").first()
    if not user1:
        user1 = User(
            email="owner1@example.com",
            name="María González",
            phone="+34 612 345 678",
            hashed_password=hash_password("demo1234"),
        )
        db.add(user1)
        db.flush()

    user2 = db.query(User).filter(User.email == "owner2@example.com").first()
    if not user2:
        user2 = User(
            email="owner2@example.com",
            name="Ana Martínez",
            phone="+34 655 111 222",
            hashed_password=hash_password("demo1234"),
        )
        db.add(user2)
        db.flush()

    # Create pets
    pets_data = [
        {
            "name": "Firulais",
            "slug": "firulais",
            "species": "dog",
            "breed": "Golden Retriever",
            "birthday": "2022-06-15",
            "bio": "Amante del agua y las aventuras. Cada paseo es una exploración y cada baño un sueño hecho realidad. Mi comida favorita es el salmón.",
            "is_lost": False,
            "owner": user1,
            "medical_info": {
                "alergias": ["Polen", "Carne de cerdo"],
                "dieta": "Royal Canin Golden Retriever Adult, 350g/da divididos en 2 comidas",
                "medicacion": "Antiparasitario Trifexis mensual",
                "notas": "Tendencia a otitis, revisar orejas tras cada baño.",
            },
        },
        {
            "name": "Luna",
            "slug": "luna",
            "species": "dog",
            "breed": "Husky Siberiano",
            "birthday": "2023-12-03",
            "bio": "Reina de la nieve con alma aventurera. Me encanta correr libres por el campo y cantar a la luna (literalmente). No me pierdas de vista!",
            "is_lost": False,
            "owner": user1,
            "medical_info": {
                "alergias": [],
                "dieta": "Orijen Original, 300g/da. Suplemento de omega-3 semanal.",
                "medicacion": "Ninguna de forma regular",
                "notas": "Muy sensible al calor. En verano, pasear sólo por la maana o noche.",
            },
        },
        {
            "name": "Max",
            "slug": "max",
            "species": "dog",
            "breed": "Pastor Alemán",
            "birthday": "2020-03-22",
            "bio": "Fiel guardin y mejor amigo. Protector por naturaleza pero un peluche con los suyos. Amo los juguetes de cuerda y jugar al fetch.",
            "is_lost": True,
            "lost_location": "Parque Central, Madrid",
            "owner": user2,
            "medical_info": {
                "alergias": ["Polvo de csped"],
                "dieta": "Hill's Science Diet Large Breed, 400g/da. Snacks de entrenamiento limitados.",
                "medicacion": "Condroprotectores diarios (Cosequin) para articulaciones.",
                "notas": "Displasia de cadera leve controlada. Necesita ejercicio moderado.",
            },
        },
    ]

    from datetime import date, datetime, timezone

    for pd in pets_data:
        existing = db.query(Pet).filter(Pet.slug == pd["slug"]).first()
        if not existing:
            pet = Pet(
                owner_id=pd["owner"].id,
                name=pd["name"],
                slug=pd["slug"],
                species=pd["species"],
                breed=pd["breed"],
                birthday=date.fromisoformat(pd["birthday"]) if pd.get("birthday") else None,
                bio=pd["bio"],
                is_lost=pd["is_lost"],
                lost_location=pd.get("lost_location"),
                lost_date=datetime.now(timezone.utc) if pd["is_lost"] else None,
                medical_info=pd["medical_info"],
            )
            db.add(pet)
            db.flush()

    # Medical records for Firulais
    firulais = db.query(Pet).filter(Pet.slug == "firulais").first()
    if firulais:
        medical_firulais = [
            {"visit_date": "2024-01-15", "type": "checkup", "name": "Revisión anual", "veterinarian": "Dr. García", "clinic": "VetMadrid", "weight": 32.5, "diagnosis": "Todo bien, estado óptimo", "notes": "Próxima revisin en 12 meses"},
            {"visit_date": "2024-06-10", "type": "emergency", "name": "Otitis aguda", "veterinarian": "Dr. García", "clinic": "VetUrgencias Madrid", "weight": 33.1, "diagnosis": "Inflamación del canal auditivo", "notes": "Otomicina gotas 2x/día por 10 días. Curada completamente. Prevenir con limpiador post-baño", "follow_up_date": "2024-06-20"},
            {"visit_date": "2024-12-01", "type": "checkup", "name": "Revisión anual + vacunas", "veterinarian": "Dr. García", "clinic": "VetMadrid", "weight": 34.0, "diagnosis": "Sobrepeso leve", "notes": "Reducir 10% la ración. Añadir suplemento articular."},
            {"visit_date": "2025-03-15", "type": "vaccination", "name": "Rabia anual", "veterinarian": "Dr. López", "clinic": "VetMadrid", "weight": 33.5, "diagnosis": "Vacunación correcta sin reacciones adversas", "notes": "Próxima vacuna: marzo 2026"},
        ]
        for mr in medical_firulais:
            existing_mr = db.query(MedicalRecord).filter(
                MedicalRecord.pet_id == firulais.id,
                MedicalRecord.name == mr["name"],
                MedicalRecord.visit_date == date.fromisoformat(mr["visit_date"]),
            ).first()
            if not existing_mr:
                db.add(MedicalRecord(pet_id=firulais.id, **mr))

    # Medical records for Max
    max_pet = db.query(Pet).filter(Pet.slug == "max").first()
    if max_pet:
        medical_max = [
            {"visit_date": "2024-02-20", "type": "checkup", "name": "Control displasia de cadera", "veterinarian": "Dr. Ruiz", "clinic": "Ortopedia Canina", "weight": 38.0, "diagnosis": "Displasia leve, sin dolor actual", "notes": "Mantener condroprotectores de por vida"},
            {"visit_date": "2024-08-05", "type": "surgery", "name": "Limpieza dental profesional", "veterinarian": "Dr. Fernández", "clinic": "DentalVet", "weight": 37.5, "diagnosis": "Sarro sin complicaciones", "notes": "Repetir limpieza anual"},
            {"visit_date": "2025-01-10", "type": "checkup", "name": "Revisión general", "veterinarian": "Dr. Ruiz", "clinic": "Ortopedia Canina", "weight": 37.2, "diagnosis": "Buen estado general, leve rigidez articular", "notes": "Iniciar fisioterapia suave si empeora"},
        ]
        for mr in medical_max:
            db.add(MedicalRecord(pet_id=max_pet.id, **mr))

    # Appointments for Firulais
    if firulais:
        appts_firulais = [
            {"type": "vaccination", "name": "Rabia anual", "scheduled_date": "2026-03-15", "reminder_days": 7, "recurrence_months": 12, "notes": "Recordatorio vacuna antirrábica"},
            {"type": "checkup", "name": "Revisión general anual", "scheduled_date": "2026-06-15", "reminder_days": 7, "recurrence_months": 12},
        ]
        for ap in appts_firulais:
            db.add(Appointment(pet_id=firulais.id, **ap))

    # Appointments for Max (lost, pending urgent)
    if max_pet:
        appts_max = [
            {"type": "checkup", "name": "Revisión post-pérdida", "scheduled_date": "2026-04-10", "reminder_days": 1, "notes": "Revisión urgente tras ser encontrado"},
            {"type": "specialist", "name": "Reevaluación displasia", "scheduled_date": "2026-04-15", "reminder_days": 3, "notes": "Revisar con especialista si persiste rigidez"},
        ]
        for ap in appts_max:
            db.add(Appointment(pet_id=max_pet.id, **ap))

    # Appointments for Luna
    luna = db.query(Pet).filter(Pet.slug == "luna").first()
    if luna:
        appts_luna = [
            {"type": "checkup", "name": "Revisión anual", "scheduled_date": "2026-07-01", "reminder_days": 7, "recurrence_months": 12},
        ]
        for ap in appts_luna:
            db.add(Appointment(pet_id=luna.id, **ap))

    # Completed appointment (demo)
    if firulais:
        db.add(Appointment(
            pet_id=firulais.id,
            type="vaccination",
            name="Rabia anual 2025",
            scheduled_date="2025-03-15",
            reminder_days=7,
            completed=True,
            completed_date=date.fromisoformat("2025-03-15"),
            recurrence_months=12,
            notes="Aplicada sin incidentes",
        ))

    db.commit()
    print("Seed data inserted successfully!")
    print("Users: owner1@example.com, owner2@example.com (password: demo1234)")
    print("Pets: firulais, luna, max")
    print("Medical records: 7")
    print("Appointments: 6 (1 completed, 5 pending)")

except Exception as e:
    db.rollback()
    print(f"Error: {e}")
    raise
finally:
    db.close()
