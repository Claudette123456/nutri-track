import os
import base64
from typing import Optional
from openai import OpenAI

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

async def analyze_food_image(image_path: str) -> dict:
    """
    Analyse une image de nourriture et retourne les infos nutritionnelles.
    """
    # Lire et encoder l'image en base64
    with open(image_path, "rb") as image_file:
        base64_image = base64.b64encode(image_file.read()).decode('utf-8')
    
    prompt = """Analyse cette image de nourriture et estime :
1. La description des aliments visibles
2. Les calories totales estimées
3. Les protéines en grammes
4. Les glucides en grammes
5. Les lipides en grammes

Réponds UNIQUEMENT au format JSON suivant :
{
  "description": "description détaillée",
  "calories": nombre,
  "proteins": nombre,
  "carbs": nombre,
  "fats": nombre
}"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",  # ou gpt-4o si disponible
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{base64_image}"
                            }
                        }
                    ]
                }
            ],
            max_tokens=500
        )
        
        # Extraire le JSON de la réponse
        import json
        content = response.choices[0].message.content
        
        # Nettoyer si nécessaire (enlever markdown)
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0]
        elif "```" in content:
            content = content.split("```")[1].split("```")[0]
            
        result = json.loads(content.strip())
        return result
        
    except Exception as e:
        print(f"Erreur analyse: {e}")
        # Valeurs par défaut en cas d'erreur
        return {
            "description": "Impossible d'analyser l'image",
            "calories": 0,
            "proteins": 0,
            "carbs": 0,
            "fats": 0
        }
