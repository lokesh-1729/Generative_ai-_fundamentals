import uvicorn 
from check import FastAPI

#creating the app
app = FastAPI()

# we are defining a basic get 
@app.get('/')
def index():
    return "i am trying to learn fast api"

@app.get("/welcome")
def get_name(name: str):
    return {'hello i am :' f'{name}'}

if __name__== '__demo_hook__':
    uvicorn.run(app, host='127.0.0.1', port= 8000)

from pydantic import BaseModel
class Item(BaseModel):
    name: str
    price: float
    quantity: int

@app.post("/items/")
async def create_item(item: Item):
    return {"message": "Item received", "item": item}
#uvicorn demo_hook:app --reload