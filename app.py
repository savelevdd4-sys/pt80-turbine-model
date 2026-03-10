from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sys
import os

# Добавляем путь к родительской папке для импорта модулей
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import calculate_mode

app = FastAPI(title="Turbine Calculation Service", description="Microservice for turbine calculations")

class CalculationRequest(BaseModel):
    mode_id: str
    Nz: float  # Мощность, МВт
    Gprom: float  # Промышленный отбор, т/ч
    Qtf: float  # Теплофикационная нагрузка, Гкал/ч
    shema_tf: int  # Схема теплофикации

@app.post("/calculate")
async def calculate(request: CalculationRequest):
    try:
        # Подготавливаем данные для расчета
        mode_data = {
            'mode_id': request.mode_id,
            'Nz': request.Nz,
            'Gprom': request.Gprom,
            'Qtf': request.Qtf,
            'shema_tf': request.shema_tf
        }
        
        # Вызываем функцию расчета
        result = calculate_mode(mode_data)
        
        return {
            "status": "success",
            "result": result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
async def root():
    return {"message": "Turbine Calculation Microservice is running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)