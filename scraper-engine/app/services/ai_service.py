import google.generativeai as genai
from google.generativeai.types import GenerationConfig
import os
import json
from PIL import Image
import io
from dotenv import load_dotenv

load_dotenv()

class AIService:
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-1.5-flash')

    async def analyze_flyer(self, image_bytes: bytes):
        image = Image.open(io.BytesIO(image_bytes))
        
        generation_config = GenerationConfig(
            response_mime_type="application/json",
            temperature=0.1 ## Small temperature = less creative and more precision
        )
        
        prompt = """
        Analise esta imagem de um folheto/oferta de supermercado e extraia os itens seguindo estas regras:

        1. **Campos Requeridos**:
        - `product_name`: Nome completo do produto (incluindo marca e peso/volume se disponível).
        - `price`: O valor numérico (use float, ex: 10.99).
        - `unit`: A unidade de medida (kg, un, pack, etc.).
        - `promotion_type`: Se houver (ex: "Leve 3 Pague 2", "Clube de Desconto", "Preço Normal").

        2. **Tratamento de Ofertas**:
        - Para "Leve X Pague Y", calcule o valor unitário no campo `price` e descreva a oferta original no campo `notes`.
        - Se o preço for condicionado a um aplicativo/clube, use o preço do clube.

        3. **Restrições**:
        - Se não houver preço claro, ignore o item.
        - Retorne apenas os dados presentes na imagem, sem suposições.

        Responda no formato JSON:
        [
            {"product_name": "Exemplo", "price": 0.00, "unit": "un", "promotion_type": "Normal", "notes": ""}
        ]
        """

        response = self.model.generate_content([prompt, image])
        
        # Clean JSON to ensure it's properly formatted before parsing
        clean_json = response.text.replace('```json', '').replace('```', '').strip()
        return json.loads(clean_json)