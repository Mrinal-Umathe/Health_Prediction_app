from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import date
import models, database, ai_service
from pydantic import BaseModel, EmailStr, field_validator

models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="Health Prediction API")

# Pydantic Schema for Input Validation
class PatientCreate(BaseModel):
    full_name: str
    dob: date
    email: EmailStr  # Handles basic email pattern validation automatically
    glucose: float
    haemoglobin: float
    cholesterol: float

    @field_validator('dob')
    def birth_date_cannot_be_future(cls, v):
        if v > date.today():
            raise ValueError('Date of birth cannot be in the future')
        return v

    @field_validator('glucose', 'haemoglobin', 'cholesterol')
    def must_be_positive(cls, v):
        if v <= 0:
            raise ValueError('Biometric values must be greater than 0')
        return v

@app.post("/records/", status_code=status.HTTP_201_CREATED)
def create_record(patient: PatientCreate, db: Session = Depends(database.get_db)):
    # 1. Get AI insights
    remarks = ai_service.generate_health_remarks(patient.glucose, patient.haemoglobin, patient.cholesterol)
    
    # 2. Save to Database
    db_record = models.PatientRecord(**patient.model_dump(), remarks=remarks)
    db.add(db_record)
    db.commit()
    db.refresh(db_record)
    return db_record

@app.get("/records/")
def read_records(db: Session = Depends(database.get_db)):
    return db.query(models.PatientRecord).all()

@app.put("/records/{record_id}")
def update_record(record_id: int, updated_patient: PatientCreate, db: Session = Depends(database.get_db)):
    db_record = db.query(models.PatientRecord).filter(models.PatientRecord.id == record_id).first()
    if not db_record:
        raise HTTPException(status_code=404, detail="Record not found")
    
    # Recalculate AI remarks if values changed
    remarks = ai_service.generate_health_remarks(updated_patient.glucose, updated_patient.haemoglobin, updated_patient.cholesterol)
    
    for key, value in updated_patient.model_dump().items():
        setattr(db_record, key, value)
    db_record.remarks = remarks
    
    db.commit()
    return db_record

@app.delete("/records/{record_id}")
def delete_record(record_id: int, db: Session = Depends(database.get_db)):
    db_record = db.query(models.PatientRecord).filter(models.PatientRecord.id == record_id).first()
    if not db_record:
        raise HTTPException(status_code=404, detail="Record not found")
    db.delete(db_record)
    db.commit()
    return {"message": "Record deleted successfully"}