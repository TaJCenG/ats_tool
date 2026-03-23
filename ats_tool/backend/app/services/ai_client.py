import openai
import os
import logging
import json
import re
from typing import Type, TypeVar, Optional, Dict, Any
from pydantic import BaseModel, ValidationError
from tenacity import retry, stop_after_attempt, wait_exponential

logger = logging.getLogger(__name__)

T = TypeVar('T', bound=BaseModel)


class AIClient:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY not set")
        self.base_url = os.getenv("OPENAI_BASE_URL", "https://integrate.api.nvidia.com/v1")
        self.client = openai.OpenAI(
            api_key=self.api_key,
            base_url=self.base_url
        )
        self.model = os.getenv("OPENAI_MODEL", "openai/gpt-oss-120b")
        logger.info(f"AI client initialized with model: {self.model}")

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    def structured_completion(
            self,
            prompt: str,
            response_model: Type[T],
            system_prompt: Optional[str] = None,
            temperature: float = 0.0,
            max_tokens: int = 2000,
    ) -> T:
        # Build messages
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        # Attempt function calling (likely not supported by NVIDIA models)
        try:
            functions = [
                {
                    "name": response_model.__name__,
                    "description": f"Extract data into {response_model.__name__} schema",
                    "parameters": response_model.model_json_schema(),
                }
            ]
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                functions=functions,
                function_call={"name": response_model.__name__},
                temperature=temperature,
                max_tokens=max_tokens,
            )
            function_call = response.choices[0].message.function_call
            if function_call and function_call.name == response_model.__name__:
                arguments = function_call.arguments
                return response_model.model_validate_json(arguments)
            else:
                logger.warning("Function call not returned")
                raise ValueError("Function call not returned")
        except Exception as e:
            logger.warning(f"Function calling failed: {e}. Falling back to JSON extraction.")

        # Fallback: ask for JSON directly with schema in system prompt
        schema_json = response_model.model_json_schema()
        schema_str = json.dumps(schema_json, indent=2)
        enhanced_system = system_prompt or ""
        enhanced_system += f"""

        You must output a valid JSON object that exactly matches this schema:
        {schema_str}

        Respond with ONLY the JSON object, no additional text, no markdown, no explanation.
        """
        messages = [{"role": "system", "content": enhanced_system}]
        messages.append({"role": "user", "content": prompt})
        content = response.choices[0].message.content
        print("=== RAW MODEL RESPONSE ===")
        print(content)
        print("=== END RAW MODEL RESPONSE ===")
        data = self._extract_json(content)
        print(f"EXTRACTED JSON: {data}")
        try:
            validated = response_model.model_validate(data)
            print(f"VALIDATION SUCCESS: {validated}")
            return validated
        except Exception as val_err:
            print(f"VALIDATION ERROR: {val_err}")
            raise
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        content = response.choices[0].message.content
        logger.debug(f"Raw model response: {content}")

        # Extract JSON from content
        try:
            data = self._extract_json(content)
            # Validate against Pydantic model
            return response_model.model_validate(data)
        except Exception as e:
            logger.error(f"JSON extraction failed: {e}\nResponse content: {content}")
            raise

    def _extract_json(self, text: str) -> Dict[str, Any]:
        """Extract JSON from model response using multiple strategies."""
        # Try direct parsing
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass

        # Look for JSON in markdown code blocks
        patterns = [
            r'```(?:json)?\s*(\{.*?\})\s*```',
            r'```(?:json)?\s*(\[.*?\])\s*```',
        ]
        for pattern in patterns:
            match = re.search(pattern, text, re.DOTALL)
            if match:
                try:
                    return json.loads(match.group(1))
                except:
                    continue

        # Find first JSON-like object
        json_match = re.search(r'(\{.*\})', text, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group(1))
            except:
                pass

        # Try to fix common issues: trailing commas, unquoted keys
        cleaned = re.sub(r',\s*}', '}', text)
        cleaned = re.sub(r',\s*]', ']', cleaned)
        # Attempt to wrap unquoted keys
        cleaned = re.sub(r'([{,])\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*:', r'\1"\2":', cleaned)
        try:
            return json.loads(cleaned)
        except:
            pass

        # If everything fails, try to find something that looks like a JSON array or object
        maybe_json = re.search(r'(\[.*\]|\{.*\})', text, re.DOTALL)
        if maybe_json:
            try:
                return json.loads(maybe_json.group(1))
            except:
                pass

        raise ValueError("No valid JSON found in response")


# Lazy client holder
_ai_client = None


def get_ai_client() -> Optional[AIClient]:
    global _ai_client
    if _ai_client is None:
        try:
            _ai_client = AIClient()
        except ValueError as e:
            logger.warning(f"AI client not initialized: {e}")
            _ai_client = None
    return _ai_client