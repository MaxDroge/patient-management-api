from datetime import date
from typing import List, Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, field_validator
from sqlalchemy import create_engine, Integer, String, Text, Date
from sqlalchemy.orm import declarative_base, sessionmaker, Mapped, mapped_column


# -----------------------------
# DATABASE SETUP
# -----------------------------

DATABASE_URL = "sqlite:///./patients.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()


# -----------------------------
# DATABASE MODEL
# -----------------------------

class Patient(Base):
    __tablename__ = "patients"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    dob: Mapped[date] = mapped_column(Date, nullable=False)
    appointment_date: Mapped[date] = mapped_column(Date, nullable=False)
    notes: Mapped[str] = mapped_column(Text, default="")
    email: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    phone: Mapped[str] = mapped_column(String, nullable=False)


Base.metadata.create_all(bind=engine)


# -----------------------------
# PYDANTIC SCHEMAS
# -----------------------------

class PatientCreate(BaseModel):
    name: str
    dob: date
    appointment_date: date
    notes: Optional[str] = ""
    email: str
    phone: str

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Name cannot be empty")
        return value

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        value = value.strip()
        if "@" not in value or "." not in value:
            raise ValueError("Email must be valid")
        return value

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 7:
            raise ValueError("Phone number must be at least 7 characters")
        return value


class PatientUpdate(BaseModel):
    name: Optional[str] = None
    dob: Optional[date] = None
    appointment_date: Optional[date] = None
    notes: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return value
        value = value.strip()
        if not value:
            raise ValueError("Name cannot be empty")
        return value

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return value
        value = value.strip()
        if "@" not in value or "." not in value:
            raise ValueError("Email must be valid")
        return value

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return value
        value = value.strip()
        if len(value) < 7:
            raise ValueError("Phone number must be at least 7 characters")
        return value


class PatientResponse(BaseModel):
    id: int
    name: str
    dob: date
    appointment_date: date
    notes: str
    email: str
    phone: str

    class Config:
        from_attributes = True


# -----------------------------
# FASTAPI APP
# -----------------------------

app = FastAPI(title="Patient Management API")


# -----------------------------
# ROUTES
# -----------------------------

@app.get("/")
def home():
    return {"message": "Patient Management API is running"}


@app.post("/patients", response_model=PatientResponse)
def create_patient(patient: PatientCreate):
    db = SessionLocal()

    existing_patient = db.query(Patient).filter(Patient.email == patient.email).first()
    if existing_patient:
        db.close()
        raise HTTPException(status_code=400, detail="A patient with this email already exists")

    new_patient = Patient(
        name=patient.name,
        dob=patient.dob,
        appointment_date=patient.appointment_date,
        notes=patient.notes or "",
        email=patient.email,
        phone=patient.phone
    )

    db.add(new_patient)
    db.commit()
    db.refresh(new_patient)
    db.close()

    return new_patient


@app.get("/patients", response_model=List[PatientResponse])
def get_patients():
    db = SessionLocal()
    patients = db.query(Patient).all()
    db.close()
    return patients


@app.get("/patients/{patient_id}", response_model=PatientResponse)
def get_patient(patient_id: int):
    db = SessionLocal()
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    db.close()

    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    return patient


@app.put("/patients/{patient_id}", response_model=PatientResponse)
def update_patient(patient_id: int, updated_patient: PatientUpdate):
    db = SessionLocal()
    patient = db.query(Patient).filter(Patient.id == patient_id).first()

    if not patient:
        db.close()
        raise HTTPException(status_code=404, detail="Patient not found")

    if updated_patient.email is not None:
        existing_patient = db.query(Patient).filter(
            Patient.email == updated_patient.email,
            Patient.id != patient_id
        ).first()
        if existing_patient:
            db.close()
            raise HTTPException(status_code=400, detail="Another patient already uses this email")
        patient.email = updated_patient.email

    if updated_patient.name is not None:
        patient.name = updated_patient.name

    if updated_patient.dob is not None:
        patient.dob = updated_patient.dob

    if updated_patient.appointment_date is not None:
        patient.appointment_date = updated_patient.appointment_date

    if updated_patient.notes is not None:
        patient.notes = updated_patient.notes

    if updated_patient.phone is not None:
        patient.phone = updated_patient.phone

    db.commit()
    db.refresh(patient)
    db.close()

    return patient


@app.delete("/patients/{patient_id}")
def delete_patient(patient_id: int):
    db = SessionLocal()
    patient = db.query(Patient).filter(Patient.id == patient_id).first()

    if not patient:
        db.close()
        raise HTTPException(status_code=404, detail="Patient not found")

    db.delete(patient)
    db.commit()
    db.close()

    return {"message": f"Patient {patient_id} deleted successfully"}