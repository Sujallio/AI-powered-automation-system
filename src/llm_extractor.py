"""
LLM Field Extractor
Uses LLM to dynamically extract fields from resume text
"""
import json
import os
from typing import Dict, List, Any
from openai import OpenAI

class LLMExtractor:
    """Extract structured data from text using LLM"""
    
    def __init__(self, api_key: str = None, model: str = "gpt-4-turbo-preview"):
        """
        Initialize LLM extractor
        
        Args:
            api_key: OpenAI API key (or loads from env)
            model: Model to use for extraction
        """
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        if not self.api_key:
            raise ValueError("OpenAI API key not provided and OPENAI_API_KEY not set in environment")
        
        self.client = OpenAI(api_key=self.api_key)
        self.model = model
    
    def extract_fields(self, text: str, fields_config: Dict[str, Any], 
                      context: str = "") -> Dict[str, Any]:
        """
        Extract fields from text using LLM
        
        Args:
            text: Resume or application text
            fields_config: Field definitions from config
            context: Additional context (e.g., email body)
            
        Returns:
            Dictionary with extracted field values
        """
        # Build the extraction prompt
        prompt = self._build_extraction_prompt(text, fields_config, context)
        
        try:
            # Call OpenAI API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert resume parser. Extract information accurately according to the field definitions. Return valid JSON only. If a field is not found in the text, use null."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.1,
                response_format={"type": "json_object"}
            )
            
            # Parse response
            result = json.loads(response.choices[0].message.content)
            
            # Validate and clean results
            return self._validate_extraction(result, fields_config)
        
        except Exception as e:
            print(f"Error extracting fields: {e}")
            return {}
    
    def _build_extraction_prompt(self, text: str, fields_config: Dict[str, Any], 
                                 context: str = "") -> str:
        """Build the prompt for field extraction"""
        
        # Get fields from config
        fields = fields_config.get('fields', [])
        instructions = fields_config.get('extraction_instructions', '')
        
        # Build field descriptions
        field_descriptions = []
        for field in fields:
            desc = f"- {field['name']} ({field['type']}): {field['description']}"
            if field.get('required'):
                desc += " [REQUIRED]"
            field_descriptions.append(desc)
        
        prompt = f"""Extract the following fields from the resume/application:

FIELDS TO EXTRACT:
{chr(10).join(field_descriptions)}

INSTRUCTIONS:
{instructions}

"""
        
        if context:
            prompt += f"""EMAIL CONTEXT:
{context[:500]}

"""
        
        prompt += f"""RESUME/APPLICATION TEXT:
{text[:4000]}

Return the extracted data as a JSON object with the field names as keys.
For array fields, return a JSON array. For missing fields, use null.
"""
        
        return prompt
    
    def _validate_extraction(self, result: Dict[str, Any], 
                            fields_config: Dict[str, Any]) -> Dict[str, Any]:
        """Validate and clean extraction results"""
        fields = fields_config.get('fields', [])
        validated = {}
        
        for field in fields:
            name = field['name']
            field_type = field['type']
            value = result.get(name)
            
            # Handle null values
            if value is None:
                validated[name] = None
                continue
            
            # Type-specific validation
            if field_type == 'number':
                try:
                    validated[name] = float(value) if value else None
                except (ValueError, TypeError):
                    validated[name] = None
            
            elif field_type == 'array':
                if isinstance(value, list):
                    validated[name] = value
                elif isinstance(value, str):
                    # Try to parse as comma-separated
                    validated[name] = [item.strip() for item in value.split(',')]
                else:
                    validated[name] = [str(value)]
            
            elif field_type in ['email', 'url', 'string', 'text']:
                validated[name] = str(value) if value else None
            
            else:
                validated[name] = value
        
        return validated
    
    def batch_extract(self, texts: List[str], fields_config: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Extract fields from multiple texts
        
        Args:
            texts: List of resume texts
            fields_config: Field definitions
            
        Returns:
            List of extracted field dictionaries
        """
        results = []
        
        for i, text in enumerate(texts):
            print(f"Processing document {i+1}/{len(texts)}...")
            extracted = self.extract_fields(text, fields_config)
            results.append(extracted)
        
        return results


if __name__ == "__main__":
    # Test the extractor
    sample_resume = """
    John Doe
    Email: john.doe@email.com
    Phone: +1-555-0123
    LinkedIn: linkedin.com/in/johndoe
    
    SUMMARY
    Experienced Software Engineer with 5 years of experience in full-stack development.
    
    EXPERIENCE
    Senior Software Engineer at Tech Corp (2021-Present)
    - Led development of microservices architecture
    
    Software Engineer at StartupXYZ (2019-2021)
    - Built React applications
    
    EDUCATION
    B.S. Computer Science, MIT, 2019
    
    SKILLS
    Python, JavaScript, React, Node.js, AWS, Docker
    """
    
    sample_config = {
        "fields": [
            {"name": "full_name", "description": "Full name", "type": "string"},
            {"name": "email", "description": "Email address", "type": "email"},
            {"name": "phone", "description": "Phone number", "type": "string"},
            {"name": "experience_years", "description": "Years of experience", "type": "number"},
            {"name": "skills", "description": "Technical skills", "type": "array"},
            {"name": "education", "description": "Highest degree", "type": "string"}
        ],
        "extraction_instructions": "Extract accurately, use null if not found"
    }
    
    try:
        extractor = LLMExtractor()
        result = extractor.extract_fields(sample_resume, sample_config)
        print("\n✓ Extraction Results:")
        print(json.dumps(result, indent=2))
    except Exception as e:
        print(f"✗ Test failed: {e}")
        print("Make sure OPENAI_API_KEY is set in your environment")
